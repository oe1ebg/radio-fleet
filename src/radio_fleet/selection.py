"""Selection (R4): the channels, zones and scan lists one radio carries, and every channel it cannot carry, with
the reason; and its DMR contacts (R14)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace

from radio_fleet import contacts as dmr_contacts
from radio_fleet import geo
from radio_fleet.config import ConfigError
from radio_fleet.contacts import Contacts
from radio_fleet.fleet import (
    RX_ONLY_RENDERERS,
    UNIQUE_NAME_RENDERERS,
    Capability,
    DistanceRegion,
    GroupRule,
    Radio,
    Region,
)
from radio_fleet.model import Channel, Power, Watts
from radio_fleet.power import PowerError
from radio_fleet.radioid import User
from radio_fleet.sources import (
    AppliedOverride,
    Override,
    Sources,
    TemplateChannel,
    apply_overrides,
    expand_dmr,
    own_list_path,
)


@dataclass(frozen=True, slots=True)
class Drop:
    """A channel the radio does not carry, a channel a zone or scan list does not take, or a zone or scan list
    the radio does not get."""

    name: str
    reason: str


@dataclass(frozen=True, slots=True)
class Group:
    """A zone or a scan list. Its members are the hand-made channels of the base, by name, then `channels`."""

    name: str
    channels: tuple[Channel, ...]
    base_channels: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Selection:
    radio: Radio
    channels: tuple[Channel, ...]
    zones: tuple[Group, ...]
    scan_lists: tuple[Group, ...]
    drops: tuple[Drop, ...]
    overrides: tuple[AppliedOverride, ...]
    unmatched_overrides: tuple[Override, ...] = ()
    """The overrides for this radio that match no upstream channel, in or outside its region."""
    power_notes: tuple[str, ...] = ()
    """Each power in watts that the radio sets to another value, such as `XX1AA: 25W -> Max (5W)`."""
    contacts: Contacts | None = None
    """None for a radio without DMR contacts."""


def select(radio: Radio, upstream: Sequence[Channel], sources: Sources, users: Sequence[User] = ()) -> Selection:
    """Own lists come first, in the profile's order, then the upstream channels of the region.

    `users` is the radioid.net snapshot; only a profile with `contacts` reads it.

    The region applies to upstream channels only. It reads the callsign, and so do the overrides and the
    choice of the DMR template. An upstream channel takes its name from the profile before the overrides,
    which can set another one, and the DMR template appends to it.
    """
    capability = radio.capability

    def band_name(channel: Channel) -> str | None:
        band = capability.band_of(channel)
        return band.name if band is not None else None

    drops: list[Drop] = []
    regional: list[Channel] = []
    for channel in upstream:
        reason = _outside(radio.region, channel)
        if reason:
            drops.append(Drop(channel.name, reason))
        else:
            regional.append(_upstream_named(radio, channel, band_name(channel)))
    overrides = [override for override in sources.overrides if override.applies_to(radio.id)]
    unmatched = tuple(o for o in overrides if not any(o.matches(c, band_name(c)) for c in upstream))
    regional, applied = apply_overrides(regional, overrides, band_name)

    def template_of(channel: Channel) -> tuple[TemplateChannel, ...] | None:
        name = radio.template_for(channel.callsign)
        return sources.dmr_templates[name] if name is not None else None

    regional = expand_dmr(regional, template_of)
    own = [
        (channel, f"the own list {own_list_path(sources.directory, name)}")
        for name in radio.own_lists
        for channel in sources.own_lists[name].channels
    ]

    kept: list[Channel] = []
    notes = _default_power_note(radio)
    for channel, origin in [*own, *((channel, channel.source) for channel in regional)]:
        reason = _unfit(radio, channel)
        if reason is None and len(kept) == capability.channels:
            reason = f"channel limit of {capability.channels} reached"
        if reason:
            drops.append(Drop(channel.name, reason))
        else:
            fitted, note = _fitted(radio, channel, origin)
            kept.append(fitted)
            notes += [f"{channel.name}: {note}"] if note else []
    if radio.renderer in UNIQUE_NAME_RENDERERS:
        kept = _unique_names(kept, capability.name_length)
    zones = _groups("zone", radio.zones, capability.zones, capability.zone_channels, capability, kept, drops)
    scan_lists = _groups(
        "scan list", radio.scan_lists, capability.scan_lists, capability.scan_list_channels, capability, kept, drops
    )
    contacts = (
        dmr_contacts.select(radio, radio.contacts, sources.contacts, users) if radio.contacts is not None else None
    )
    return Selection(
        radio, tuple(kept), zones, scan_lists, tuple(drops), tuple(applied), unmatched, tuple(notes), contacts
    )


def _outside(region: Region, channel: Channel) -> str | None:
    callsign = channel.callsign or ""
    if callsign in region.exclude:
        return f"excluded: {region.exclude[callsign]}"
    area = region.area_of(channel.mode)
    if isinstance(area, DistanceRegion):
        if channel.position is None:
            return "no position to place it in the region"
        km = geo.distance_km(area.centre, channel.position)
        return f"{km:.0f} km from {area.locator}, beyond {area.max_km:g} km" if km > area.max_km else None
    if callsign.startswith(area.prefixes):
        return None
    return f"callsign outside the region prefixes {', '.join(area.prefixes)}"


def _upstream_named(radio: Radio, channel: Channel, band: str | None) -> Channel:
    name = radio.upstream_name.format(callsign=channel.callsign or "", band=band or "", site=channel.site or "")
    return replace(channel, name=" ".join(name.split()) or channel.name)


def _unfit(radio: Radio, channel: Channel) -> str | None:
    capability = radio.capability
    if channel.mode not in capability.modes:
        return f"mode {channel.mode} not supported"
    if capability.band_of(channel) is None:
        return f"RX {mhz(channel.rx_hz)} MHz outside the RX bands"
    if channel.rx_only:
        if radio.renderer not in RX_ONLY_RENDERERS:
            return f"receive-only, and the {radio.renderer} renderer cannot write a channel that never transmits"
        return None
    if not any(band.transmits(channel.tx_hz) for band in capability.bands):
        return f"TX {mhz(channel.tx_hz)} MHz outside the TX bands"
    return None


def _fitted(radio: Radio, channel: Channel, origin: str) -> tuple[Channel, str | None]:
    """The channel as the radio holds it: its name rewritten and cut, its power (or the profile's when it has
    none) as the radio's value, and a receive-only channel's TX frequency at its RX frequency. The note tells
    how the radio's value differs from the channel's own watts; `origin` names where the channel comes from in
    an error."""
    name = channel.name
    for old, new in radio.name_replacements:
        name = name.replace(old, new)
    name = name[: radio.capability.name_length].rstrip()
    power, note = _power(radio, channel, origin)
    tx_hz = channel.rx_hz if channel.rx_only else channel.tx_hz
    return replace(channel, name=name, power=power, tx_hz=tx_hz), note


def _unique_names(channels: list[Channel], length: int) -> list[Channel]:
    """The channels with a unique name per mode: the second channel of a name ends in " 2", the third in " 3",
    the name cut to make room, such as the two DMR repeaters of one callsign. A channel equal to an earlier one
    keeps its name; the renderer writes it once."""
    taken = {(channel.mode, channel.name) for channel in channels}
    seen: dict[tuple[object, str], Channel] = {}
    result = []
    for channel in channels:
        key = (channel.mode, channel.name)
        first = seen.setdefault(key, channel)
        if first is channel or first == channel:
            result.append(channel)
            continue
        number = 2
        while True:
            suffix = f" {number}"
            name = channel.name[: max(length - len(suffix), 0)].rstrip() + suffix
            if (channel.mode, name) not in taken:
                break
            number += 1
        taken.add((channel.mode, name))
        result.append(replace(channel, name=name))
    return result


def _power(radio: Radio, channel: Channel, origin: str) -> tuple[str | None, str | None]:
    profile, own = radio.power, channel.power
    if own is not None and not isinstance(own, Power | Watts):
        raise AssertionError(f"channel {channel.name!r} holds the radio value {own!r} already")
    if profile is None:
        return None, None
    if profile.fixed is not None:
        if own is not None:
            raise ConfigError(
                f"{radio.place}.power: {profile.fixed!r} is the power of every channel, but channel "
                f"{channel.name!r} from {origin} sets the power {own}; make power a level or watts and "
                "map the levels in power_levels"
            )
        return profile.fixed, None
    request = own if own is not None else profile.default
    if request is None:
        return None, None
    try:
        resolved = profile.resolve(request)
    except PowerError as error:
        raise ConfigError(f"{radio.place}.power_levels: {error} of channel {channel.name!r} from {origin}") from None
    return resolved.value, resolved.note if own is not None else None


def _default_power_note(radio: Radio) -> list[str]:
    """The profile's own `power` is reported once, not for every channel that takes it."""
    profile = radio.power
    if profile is None or profile.default is None or profile.fixed is not None:
        return []
    note = profile.resolve(profile.default).note
    return [f"power of the profile: {note}"] if note else []


def _groups(
    kind: str,
    rules: Sequence[GroupRule],
    limit: int | None,
    member_limit: int | None,
    capability: Capability,
    channels: Sequence[Channel],
    drops: list[Drop],
) -> tuple[Group, ...]:
    """The zones or scan lists of the rules; a limit of `None` is no limit."""
    groups: list[Group] = []
    for rule in rules:
        members = [channel for channel in channels if rule.matches(channel, capability.band_of(channel))]
        if not members and not rule.base_channels:
            drops.append(Drop(f"{kind} {rule.name}", "matches no channel"))
            continue
        if len(groups) == limit:
            drops.append(Drop(f"{kind} {rule.name}", f"{kind} limit of {limit} reached"))
            continue
        base, generated = list(rule.base_channels), [channel.name for channel in members]
        if member_limit is not None:
            reason = f"not in {kind} {rule.name}: it holds {member_limit} channels at most"
            drops.extend(Drop(name, reason) for name in [*base, *generated][member_limit:])
            base, members = base[:member_limit], members[: max(member_limit - len(base), 0)]
        groups.append(Group(rule.name, tuple(members), tuple(base)))
    return tuple(groups)


def mhz(hz: int) -> str:
    return f"{hz / 1_000_000:.5f}"
