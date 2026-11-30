"""DMR contacts (R14): the private-call contacts one radio gets from the owner's contact list and the
radioid.net snapshot."""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from radio_fleet.config import ConfigError
from radio_fleet.fleet import ContactRule, Radio
from radio_fleet.radioid import User
from radio_fleet.sources import ContactEntry


@dataclass(frozen=True, slots=True)
class Contact:
    number: int
    name: str


@dataclass(frozen=True, slots=True)
class Contacts:
    """The contacts of one radio: the owner's first, then the country IDs in ID order."""

    contacts: tuple[Contact, ...]
    own: int
    """How many of `contacts` come from the owner's contact list."""
    dropped: int
    """How many country IDs the limit dropped."""
    limit: int

    def summary(self) -> str:
        by_country = len(self.contacts) - self.own
        text = f"{len(self.contacts)} contacts: {self.own} from the owner's list, {by_country} by country"
        if self.dropped:
            text += f"; the limit of {self.limit} dropped {self.dropped} country IDs"
        return text


def select(radio: Radio, rule: ContactRule, entries: Sequence[ContactEntry], users: Sequence[User]) -> Contacts:
    by_callsign: dict[str, list[User]] = {}
    by_id: dict[int, User] = {}
    for user in users:
        by_callsign.setdefault(user.callsign.upper(), []).append(user)
        by_id.setdefault(user.id, user)
    chosen: dict[int, str] = {}
    for entry in entries:
        for number, name in _resolve(entry, by_id, by_callsign):
            chosen.setdefault(number, name)
    own = len(chosen)
    if own > rule.limit:
        raise ConfigError(
            f"{radio.place}.contacts.limit: the owner's contact list has {own} contacts, more than the limit of "
            f"{rule.limit}"
        )
    countries = set(rule.countries)
    by_country = [user for user in users if user.country in countries and user.id not in chosen]
    room = rule.limit - own
    for user in by_country[:room]:
        chosen[user.id] = user.callsign or str(user.id)
    named = _names([Contact(number, name) for number, name in chosen.items()], radio.capability.name_length)
    return Contacts(named, own, max(len(by_country) - room, 0), rule.limit)


def _resolve(entry: ContactEntry, by_id: dict[int, User], by_callsign: dict[str, list[User]]) -> list[tuple[int, str]]:
    """An entry with an ID is that ID; an entry with a callsign only is every ID the snapshot has for it."""
    if entry.id is not None:
        known = by_id.get(entry.id)
        callsign = entry.callsign or (known.callsign if known else None)
        return [(entry.id, entry.name or callsign or str(entry.id))]
    assert entry.callsign is not None
    found = by_callsign.get(entry.callsign)
    if not found:
        raise ConfigError(
            f"{entry.place}: callsign {entry.callsign!r} is not in the radioid.net snapshot; give its id, "
            "or run `fleet fetch`"
        )
    return [(user.id, entry.name or user.callsign) for user in found]


def _names(contacts: list[Contact], length: int) -> tuple[Contact, ...]:
    """Names cut to the radio's name length; a name that repeats, such as a callsign with two IDs, ends in the
    ID."""
    cut = [contact.name[:length].rstrip() for contact in contacts]
    repeated = {name for name, count in Counter(cut).items() if count > 1}
    result = []
    for contact, name in zip(contacts, cut, strict=True):
        if name in repeated:
            suffix = f" {contact.number}"
            name = contact.name[: max(length - len(suffix), 0)].rstrip() + suffix
        result.append(Contact(contact.number, name))
    return tuple(result)
