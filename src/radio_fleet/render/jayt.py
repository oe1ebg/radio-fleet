"""jayt renderer (R8): writes a radio's selection into the channel part of its jayt radio document.

The document is the export of the radio's base file; every key other than `channels` stays as it is, and
`jayt import --template BASE` builds the radio file from it. The channel list is the whole memory: a slot
the document does not list is blank in the file. The document's `radio` names the radio: FT-3185 or FTX-1.

An FT-3185 channel carries FM and its power. An FTX-1 channel carries FM or C4FM, one tone, and its TX
frequency as a split, since a shift direction would transmit on the radio's menu shift; it has no power, so an
FTX-1 profile sets none, and the FTX-1 has no zones, so each zone is reported as dropped. jayt keeps the
template's bytes of a slot for every key an FTX-1 channel entry lacks, so each entry starts as a copy of the
base's first FM or C4FM channel, whose settings (DG-ID, filters, memory group, scan skip and the rest) fill
the keys radio-fleet does not write.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, replace
from typing import Any

import yaml

from radio_fleet.model import Channel, Ctcss, Dcs, Mode, Tone
from radio_fleet.selection import Drop, Selection

FT3185 = "FT-3185"
FTX1 = "FTX-1"

_FTX1_MODES = {Mode.FM, Mode.C4FM}
_FTX1_TEMPLATE_MODES = {"FM", "FM-N", "C4FM"}
_FTX1_EXPORT_ONLY = ("number", "tx_hz", "tx_derived_by", "unknown_hex", "record_hex")
"""Keys of an exported FTX-1 entry that describe its own slot: its label, its derived TX and its raw bytes."""


class RenderError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Rendered:
    document: str
    selection: Selection
    """The selection as the document holds it, with the channels and zones the radio does not take dropped."""


def render(selection: Selection, document: str) -> Rendered:
    """Return the document with the selection as its channels."""
    try:
        parsed = yaml.safe_load(document)
    except yaml.YAMLError as error:
        raise RenderError(f"the document is not valid YAML: {error}") from None
    if not isinstance(parsed, dict) or not isinstance(parsed.get("channels"), list):
        raise RenderError("not a jayt radio document: expected a mapping with a channel list")
    radio = parsed.get("radio")
    if radio == FT3185:
        parsed["channels"] = [_channel(channel, slot) for slot, channel in enumerate(selection.channels)]
    elif radio == FTX1:
        parsed["channels"], selection = _ftx1(selection, parsed["channels"])
    else:
        raise RenderError(f"the jayt renderer writes {FT3185} and {FTX1} channels, not those of radio {radio!r}")
    return Rendered(yaml.safe_dump(parsed, sort_keys=False, allow_unicode=True, default_flow_style=False), selection)


def _channel(channel: Channel, slot: int) -> dict[str, Any]:
    if channel.mode is not Mode.FM:
        raise RenderError(f"channel {channel.name}: the {FT3185} carries FM, not {channel.mode}")
    narrow = channel.bandwidth_hz is not None and channel.bandwidth_hz <= 12_500
    shift = channel.tx_hz - channel.rx_hz
    fields: dict[str, Any] = {
        "slot": slot,
        "name": channel.name,
        "freq_hz": channel.rx_hz,
        "tx_hz": channel.tx_hz,
        "rpt": "SIMP" if shift == 0 else "+" if shift > 0 else "-",
        "offset_hz": abs(shift),
        "mode": "FM-N" if narrow else "FM",
        **_tone(channel),
    }
    if channel.power is not None:
        fields["tx_power"] = str(channel.power).upper()
    return fields


def _tone(channel: Channel) -> dict[str, str]:
    """The FT-3185 sends a CTCSS tone, or squelches on the tone it sends, or uses one DCS code both ways."""
    tx, rx = channel.tone_tx, channel.tone_rx
    if tx is None and rx is None:
        return {"tone": "OFF"}
    if isinstance(tx, Ctcss) and rx is None:
        return {"tone": "ENC", "ctcss_hz": f"{tx.hz:.1f}"}
    if isinstance(tx, Ctcss) and rx == tx:
        return {"tone": "TSQ", "ctcss_hz": f"{tx.hz:.1f}", "ctcss_dec_hz": f"{tx.hz:.1f}"}
    if isinstance(tx, Dcs) and rx in (None, tx):
        return {"tone": "DCS", "dcs": f"{tx.code:03d}", "dcs_dec": f"{tx.code:03d}"}
    raise RenderError(f"channel {channel.name}: the {FT3185} cannot carry tone TX {_text(tx)}, tone RX {_text(rx)}")


def _text(tone: Tone | None) -> str:
    if tone is None:
        return "none"
    return f"CTCSS {tone.hz:g}" if isinstance(tone, Ctcss) else f"DCS {tone.code:03d}"


def _ftx1(selection: Selection, base_channels: list[Any]) -> tuple[list[dict[str, Any]], Selection]:
    keys = selection.radio.power_keys
    if keys:
        raise RenderError(
            f"the {FTX1} memory channel has no transmit power; remove {', '.join(keys)} from {selection.radio.place}"
        )
    template = _ftx1_template(base_channels)
    kept = [replace(channel, power=None) for channel in selection.channels if channel.mode in _FTX1_MODES]
    drops = [
        *selection.drops,
        *(
            Drop(channel.name, f"the {FTX1} carries FM and C4FM, not {channel.mode}")
            for channel in selection.channels
            if channel.mode not in _FTX1_MODES
        ),
        *(Drop(f"zone {zone.name}", f"the {FTX1} has no zones") for zone in selection.zones),
    ]
    carried = replace(selection, channels=tuple(kept), zones=(), drops=tuple(drops), power_notes=())
    return [_ftx1_channel(channel, slot, template) for slot, channel in enumerate(kept)], carried


def _ftx1_template(channels: list[Any]) -> dict[str, Any]:
    for entry in channels:
        if isinstance(entry, dict) and entry.get("used") is not False and entry.get("mode") in _FTX1_TEMPLATE_MODES:
            return {key: value for key, value in entry.items() if key not in _FTX1_EXPORT_ONLY}
    raise RenderError(
        f"the {FTX1} base holds no FM or C4FM channel: store one in the radio; its settings (DG-ID, filters, "
        "memory group, scan skip and the rest) fill the keys radio-fleet does not write"
    )


def _ftx1_channel(channel: Channel, slot: int, template: dict[str, Any]) -> dict[str, Any]:
    if channel.mode is Mode.C4FM:
        mode = "C4FM"
    else:
        mode = "FM-N" if channel.bandwidth_hz is not None and channel.bandwidth_hz <= 12_500 else "FM"
    return copy.deepcopy(template) | {
        "slot": slot,
        "used": True,
        "name": channel.name,
        "freq_hz": channel.rx_hz,
        "tx_freq_hz": channel.tx_hz,
        "split": channel.tx_hz != channel.rx_hz,
        "rpt": "SIMP",
        "mode": mode,
        **_ftx1_tone(channel),
    }


def _ftx1_tone(channel: Channel) -> dict[str, str]:
    """The FTX-1 holds one tone: it sends a CTCSS tone, or squelches on the tone it sends, or uses one DCS
    code. The tone key the channel does not use keeps the template's value, which the radio ignores."""
    tx, rx = channel.tone_tx, channel.tone_rx
    if tx is None and rx is None:
        return {"tone": "OFF"}
    if isinstance(tx, Ctcss) and rx is None:
        return {"tone": "ENC", "ctcss_hz": f"{tx.hz:.1f}"}
    if isinstance(tx, Ctcss) and rx == tx:
        return {"tone": "TSQ", "ctcss_hz": f"{tx.hz:.1f}"}
    if isinstance(tx, Dcs) and rx in (None, tx):
        return {"tone": "DCS", "dcs": f"{tx.code:03d}"}
    raise RenderError(f"channel {channel.name}: the {FTX1} cannot carry tone TX {_text(tx)}, tone RX {_text(rx)}")
