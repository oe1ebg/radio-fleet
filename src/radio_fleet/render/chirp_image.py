"""chirp-image renderer (R8): writes a radio's selection as the memory channels of its CHIRP radio file.

The base is the radio's file. CHIRP's driver for it reports what a memory can hold (its features), and a channel
the features do not allow is dropped with a reason that names CHIRP. The rules of the radios are those of the jayt
renderer: an FT-3185 channel carries FM and its power; an FTX-1 channel carries FM or C4FM, its TX frequency as a
split (never a shift, which follows the radio's menu), no power, and no zones.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, fields, replace
from typing import Any

from radio_fleet.chirp_tool import Dump, Features, Memory
from radio_fleet.model import Channel, Ctcss, Dcs, Mode, Tone
from radio_fleet.render.jayt import FT3185, FTX1
from radio_fleet.selection import Drop, Selection

_FTX1_MODES = {Mode.FM, Mode.C4FM}
_POWER_LABELS = {
    "HIGH": ("high", "hi"),
    "LOW": ("low", "low1", "l1"),
    "LOW2": ("low2", "l2"),
    "LOW3": ("low3", "l3"),
}
_STEPS_KHZ = (12.5, 6.25, 5.0, 2.5)
"""The steps a channel gets when it sets none, the coarsest first; then any other step the driver lists."""
CHIRP = "CHIRP"


class RenderError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class Rendered:
    memories: tuple[Memory, ...]
    channels: tuple[Channel, ...]
    """The channel of each memory."""
    selection: Selection
    """The selection as the file holds it, with the channels and zones the radio does not take dropped."""


def radio_of(model: str) -> str:
    """FT-3185 or FTX-1 for the driver's model (without case and hyphens, a variant suffix allowed)."""
    plain = re.sub(r"[\s\-_]", "", model).lower()
    for name in (FT3185, FTX1):
        if plain.startswith(re.sub(r"-", "", name).lower()):
            return name
    raise RenderError(f"the chirp-image renderer writes {FT3185} and {FTX1} files, not those of model {model!r}")


def render(selection: Selection, features: Features) -> Rendered:
    name = radio_of(features.model)
    values = features.values
    if values.get("has_sub_devices"):
        raise RenderError(f"the CHIRP driver for model {features.model!r} has sub-devices; none is written")
    channels: Sequence[Channel] = selection.channels
    carried = selection
    if name == FTX1:
        keys = selection.radio.power_keys
        if keys:
            raise RenderError(
                f"the {FTX1} memory channel has no transmit power; "
                f"remove {', '.join(keys)} from {selection.radio.place}"
            )
        channels = [replace(channel, power=None) for channel in selection.channels if channel.mode in _FTX1_MODES]
        drops = [
            *selection.drops,
            *(
                Drop(channel.name, f"the {FTX1} carries FM and C4FM, not {channel.mode}")
                for channel in selection.channels
                if channel.mode not in _FTX1_MODES
            ),
            *(Drop(f"zone {zone.name}", f"the {FTX1} has no zones") for zone in selection.zones),
        ]
        carried = replace(selection, zones=(), drops=tuple(drops), power_notes=())
    low, high = (int(number) for number in values["memory_bounds"])
    kept: list[Channel] = []
    memories: list[Memory] = []
    dropped: list[Drop] = []
    for channel in channels:
        reason = f"{CHIRP}'s {features.model} driver has {high - low + 1} memories" if len(kept) > high - low else None
        memory = None
        if reason is None:
            try:
                memory = _memory(channel, name, low + len(kept), values)
            except _Unfit as error:
                reason = f"{CHIRP}'s {features.model} driver does not carry {error}"
        if reason is not None or memory is None:
            dropped.append(Drop(channel.name, reason or ""))
        else:
            kept.append(channel)
            memories.append(memory)
    carried = replace(carried, channels=tuple(kept), drops=(*carried.drops, *dropped))
    return Rendered(tuple(memories), tuple(kept), carried)


class _Unfit(Exception):
    pass


def _listed(values: Mapping[str, Any], key: str, value: object, what: str) -> None:
    if value not in (values.get(key) or ()):
        raise _Unfit(f"{what} {value}")


def _memory(channel: Channel, radio: str, number: int, values: Mapping[str, Any]) -> Memory:
    mode = _mode(channel, values)
    name_length = values.get("valid_name_length")
    if isinstance(name_length, int) and len(channel.name) > name_length:
        raise _Unfit(f"a name of more than {name_length} characters ({channel.name!r})")
    characters = values.get("valid_characters")
    if isinstance(characters, str) and any(char not in characters for char in channel.name):
        raise _Unfit(f"the characters of the name {channel.name!r}")
    bands = values.get("valid_bands") or ()
    for hz in {channel.rx_hz, channel.tx_hz}:
        if not any(low <= hz <= high for low, high in bands):
            raise _Unfit(f"the frequency {hz / 1_000_000:.6f} MHz")
    shift = channel.tx_hz - channel.rx_hz
    if shift == 0:
        duplex, offset = "", 0
    elif radio == FTX1:
        duplex, offset = "split", channel.tx_hz
    else:
        duplex, offset = ("+" if shift > 0 else "-"), abs(shift)
    if duplex:
        _listed(values, "valid_duplexes", duplex, "the duplex")
    fields: dict[str, Any] = {"name": channel.name, "freq": channel.rx_hz, "duplex": duplex, "offset": offset}
    fields |= {"mode": mode, **_tones(channel, values)}
    power = _power(channel, values) if radio == FT3185 else None
    step = _step(channel, shift, values)
    skip = "S" if channel.skip else ""
    if skip:
        _listed(values, "valid_skips", skip, "the skip")
    return Memory(number=number, power=power, tuning_step=step, skip=skip, **fields)


def _mode(channel: Channel, values: Mapping[str, Any]) -> str:
    listed = values.get("valid_modes") or ()
    if channel.mode is Mode.FM:
        mode = "NFM" if channel.bandwidth_hz is not None and channel.bandwidth_hz <= 12_500 else "FM"
        choices = [mode]
    elif channel.mode is Mode.C4FM:
        choices = ["C4FM", "DN"]
    else:
        raise _Unfit(f"the mode {channel.mode}")
    for choice in choices:
        if choice in listed:
            return choice
    raise _Unfit(f"the mode {choices[0]}")


def _part(tone: Tone | None) -> str:
    return "" if tone is None else "Tone" if isinstance(tone, Ctcss) else "DTCS"


def _tones(channel: Channel, values: Mapping[str, Any]) -> dict[str, Any]:
    tx, rx = channel.tone_tx, channel.tone_rx
    fields: dict[str, Any] = {}
    if tx is None and rx is None:
        tmode = ""
    elif isinstance(tx, Ctcss) and rx is None:
        tmode, fields = "Tone", {"rtone": tx.hz}
    elif isinstance(tx, Ctcss) and rx == tx:
        tmode, fields = "TSQL", {"rtone": tx.hz, "ctone": tx.hz}
    elif isinstance(tx, Dcs) and rx in (None, tx):
        tmode, fields = "DTCS", {"dtcs": tx.code, "rx_dtcs": tx.code}
    else:
        tmode = "Cross"
        fields = {"cross_mode": f"{_part(tx)}->{_part(rx)}"}
        if isinstance(tx, Ctcss):
            fields["rtone"] = tx.hz
        if isinstance(rx, Ctcss):
            fields["ctone"] = rx.hz
        if isinstance(tx, Dcs):
            fields["dtcs"] = tx.code
        if isinstance(rx, Dcs):
            fields["rx_dtcs"] = rx.code
    if tmode:
        _listed(values, "valid_tmodes", tmode, "the tone mode")
    if "cross_mode" in fields:
        _listed(values, "valid_cross_modes", fields["cross_mode"], "the cross mode")
    tones = {round(float(tone), 1) for tone in values.get("valid_tones") or ()}
    for key in ("rtone", "ctone"):
        if key in fields and round(fields[key], 1) not in tones:
            raise _Unfit(f"the CTCSS tone {fields[key]:g}")
    for key in ("dtcs", "rx_dtcs"):
        if key in fields:
            _listed(values, "valid_dtcs_codes", fields[key], "the DCS code")
    return {"tmode": tmode, **fields}


def _power(channel: Channel, values: Mapping[str, Any]) -> str | None:
    if channel.power is None:
        return None
    wanted = _POWER_LABELS.get(str(channel.power).upper())
    for label in values.get("valid_power_levels") or ():
        if wanted is not None and re.sub(r"[\s\-_]", "", str(label)).lower() in wanted:
            return str(label)
    raise _Unfit(f"the power {channel.power}")


def _step(channel: Channel, shift: int, values: Mapping[str, Any]) -> float | None:
    listed = [float(step) for step in values.get("valid_tuning_steps") or ()]
    if not values.get("has_tuning_step") or not listed:
        return None
    if channel.step_hz is not None:
        step = channel.step_hz / 1000
        if step not in listed:
            raise _Unfit(f"the step {step:g} kHz")
        return step
    preferred = [step for step in _STEPS_KHZ if step in listed]
    for step in (*preferred, *sorted(set(listed) - set(preferred), reverse=True)):
        hz = round(step * 1000)
        if channel.rx_hz % hz == 0 and shift % hz == 0:
            return step
    sent = f" and the TX frequency {channel.tx_hz / 1_000_000:.6f} MHz" if shift else ""
    raise _Unfit(f"a tuning step that fits {channel.rx_hz / 1_000_000:.6f} MHz{sent}")


def _tone_fields(memory: Memory) -> tuple[str, ...]:
    if memory.tmode == "Tone":
        return ("rtone",)
    if memory.tmode == "TSQL":
        return ("ctone",)
    if memory.tmode == "DTCS":
        return ("dtcs", "dtcs_polarity")
    if memory.tmode != "Cross":
        return ()
    send, _, receive = memory.cross_mode.partition("->")
    names = ["cross_mode"]
    names += ["rtone"] if send == "Tone" else ["dtcs"] if send == "DTCS" else []
    names += ["ctone"] if receive == "Tone" else ["rx_dtcs"] if receive == "DTCS" else []
    return (*names, "dtcs_polarity") if "DTCS" in memory.cross_mode else tuple(names)


def verify(written: Sequence[Memory], dump: Dump, base: Dump, first: int) -> None:
    """Every memory of the file read back must be as written. Raises RenderError with the first difference."""
    by_number = {memory.number: memory for memory in dump.memories}
    for expected in written:
        _compare(expected, by_number.get(expected.number), expected.name)
    for memory in dump.memories:
        if memory.number >= first + len(written) and not memory.empty:
            raise RenderError(f"memory {memory.number} ({memory.name}): empty: written True, read False")
    for name, memory in base.special.items():
        found = dump.special.get(name)
        if found != memory:
            detail = "missing"
            if found is not None:
                for item in fields(memory):
                    was, now = getattr(memory, item.name), getattr(found, item.name)
                    if was != now:
                        detail = f"{item.name}: written {was!r}, read {now!r}"
                        break
            raise RenderError(f"special memory {name}: differs from the base: {detail}")


def _compare(expected: Memory, found: Memory | None, name: str) -> None:
    place = f"memory {expected.number} ({name})"
    if found is None or found.empty:
        raise RenderError(f"{place}: missing: written {name!r}, read nothing")
    checks: list[tuple[str, object, object]] = [
        ("name", expected.name.rstrip(), found.name.rstrip()),
        ("freq", expected.freq, found.freq),
        ("duplex", expected.duplex, found.duplex),
        ("mode", expected.mode, found.mode),
        ("tmode", expected.tmode, found.tmode),
        *((key, getattr(expected, key), getattr(found, key)) for key in _tone_fields(expected)),
        ("skip", expected.skip, found.skip),
    ]
    if expected.duplex == "split":
        checks.append(("tx freq", expected.tx_freq, found.tx_freq))
    elif expected.duplex:
        checks.append(("offset", expected.offset, found.offset))
    if expected.power is not None:
        checks.append(("power", expected.power, found.power))
    if expected.tuning_step is not None:
        checks.append(("tuning step", expected.tuning_step, found.tuning_step))
    for field, written, read in checks:
        if written != read:
            raise RenderError(f"{place}: {field}: written {written!r}, read {read!r}")
