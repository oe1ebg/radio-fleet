"""The radioid.net user dump (R14): download, the filtered snapshot `snapshots/radioid-users.csv`, and its users.

The dump holds the callsigns and names of persons. The snapshot keeps only the countries that profiles name
and the owner's own contacts, and lives in the owner's private data root (G2).
"""

from __future__ import annotations

import csv
import io
import urllib.error
import urllib.request
from collections.abc import Collection, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from radio_fleet.snapshot import SnapshotError

URL = "https://radioid.net/static/users.csv"
SNAPSHOT = "radioid-users"
COLUMNS = ("id", "callsign", "first_name", "city", "state", "country")
# The dump's columns for the snapshot's, in the snapshot's order.
_DUMP_COLUMNS = ("RADIO_ID", "CALLSIGN", "FIRST_NAME", "CITY", "STATE", "COUNTRY")
MAX_ID = 16_777_215


class DownloadError(RuntimeError):
    pass


class Downloader(Protocol):
    def download(self) -> str:
        """Return the user dump as CSV text."""
        ...


class RadioidHttp:
    """Downloads the user dump over HTTPS."""

    def __init__(self, url: str = URL, timeout: float = 120) -> None:
        self._url = url
        self._timeout = timeout

    def download(self) -> str:
        request = urllib.request.Request(self._url, headers={"User-Agent": "radio-fleet"})
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                return bytes(response.read()).decode("utf-8")
        except (urllib.error.URLError, OSError, UnicodeDecodeError) as error:
            raise DownloadError(f"radioid.net user dump {self._url}: {error}") from None


@dataclass(frozen=True, slots=True)
class User:
    id: int
    callsign: str
    first_name: str
    city: str
    state: str
    country: str


def path_for(snapshots_dir: Path) -> Path:
    return snapshots_dir / f"{SNAPSHOT}.csv"


def normalize(dump: str, countries: Collection[str], ids: Collection[int], callsigns: Collection[str]) -> str:
    """The snapshot of a dump: the users of `countries`, `ids` and `callsigns`, by ID, one row per ID."""
    reader = csv.DictReader(io.StringIO(dump))
    missing = [column for column in _DUMP_COLUMNS if column not in (reader.fieldnames or ())]
    if missing:
        raise SnapshotError(f"the radioid.net user dump has no column {missing[0]}")
    wanted = {callsign.upper() for callsign in callsigns}
    rows: dict[int, list[str]] = {}
    for line, row in enumerate(reader, 2):
        values = [(row.get(column) or "").strip() for column in _DUMP_COLUMNS]
        number = _id(values[0], f"the radioid.net user dump, line {line}")
        if values[5] in countries or number in ids or values[1].upper() in wanted:
            rows.setdefault(number, [str(number), *values[1:]])
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows[number] for number in sorted(rows))
    return out.getvalue()


def write(snapshots_dir: Path, text: str) -> Path:
    path = path_for(snapshots_dir)
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def read(path: Path) -> tuple[User, ...]:
    """The users of a snapshot, in ID order."""
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise SnapshotError(f"{path}: expected the columns {', '.join(COLUMNS)}")
        return tuple(_users(reader, path))


def _users(rows: Iterable[dict[str, str]], path: Path) -> Iterable[User]:
    for line, row in enumerate(rows, 2):
        values = {column: row.get(column) or "" for column in COLUMNS}
        yield User(
            id=_id(values["id"], f"{path}: line {line}"),
            callsign=values["callsign"],
            first_name=values["first_name"],
            city=values["city"],
            state=values["state"],
            country=values["country"],
        )


def _id(text: str, place: str) -> int:
    if not text.isdigit() or not 1 <= int(text) <= MAX_ID:
        raise SnapshotError(f"{place}: {text!r} is not a DMR ID")
    return int(text)
