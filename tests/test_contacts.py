"""DMR contacts (R14) and talkgroup networks (R3), with synthetic IDs and callsigns only."""

from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import FM_REPEATER, mcp_csv
from test_hytera import EXPORT
from test_qdmr import BASE

from radio_fleet import fleet, radioid, record, sources
from radio_fleet.changes import write as write_changes
from radio_fleet.cli import main
from radio_fleet.config import ConfigError
from radio_fleet.contacts import Contact, Contacts
from radio_fleet.render import hytera, qdmr
from radio_fleet.selection import Selection, select
from radio_fleet.snapshot import SnapshotError

# A dump as radioid.net writes it: its own column names and order, a last name the snapshot leaves out,
# rows out of ID order, and users of a country no profile names.
DUMP = """\
RADIO_ID,CALLSIGN,FIRST_NAME,LAST_NAME,CITY,STATE,COUNTRY
9990003,XX1CCC,Cy,Synth,Testburg,South,Synthland
9990001,XX1AAA,Alex,Synth,Synthville,North,Synthland
9990201,XX7OUT,Out,Synth,Far,,Otherland
9990102,XX9ABC,Dee,Synth,Elsewhere,,Otherland
9990002,XX1BBB,Bo,Synth,Synthville,North,Synthland
9990101,XX9ABC,Dee,Synth,Elsewhere,,Otherland
9990301,XX8ID,Id,Synth,Far,,Otherland
"""

FLEET = """
sources: [synthetic-db]
radios:
  dmr:
    model: Synthetic DMR radio
    renderer: {renderer}
    capability:
      bands: [{{name: 70cm, rx: [400, 480], tx: [430, 440]}}]
      modes: [FM, DMR]
      channels: 10
      name_length: 10
    region: {{prefixes: [XX]}}
    contacts: {contacts}
"""


def write(directory: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (directory / name).parent.mkdir(parents=True, exist_ok=True)
        (directory / name).write_text(text)
    return directory


def radio(tmp_path: Path, contacts: str = "{countries: [Synthland], limit: 5}", renderer: str = "qdmr") -> fleet.Radio:
    path = write(tmp_path, {"fleet.yaml": FLEET.format(renderer=renderer, contacts=contacts)}) / "fleet.yaml"
    return fleet.load(path, tmp_path).radios["dmr"]


def users(tmp_path: Path) -> tuple[radioid.User, ...]:
    """The users of the whole dump, through the snapshot."""
    countries = {"Synthland", "Otherland"}
    return radioid.read(radioid.write(tmp_path / "snapshots", radioid.normalize(DUMP, countries, (), ())))


def own(tmp_path: Path, contacts: str) -> sources.Sources:
    return sources.load(write(tmp_path / "sources", {"contacts.yaml": contacts}))


def selected(tmp_path: Path, contacts: str, rule: str = "{countries: [Synthland], limit: 5}") -> Contacts:
    selection = select(radio(tmp_path, rule), [], own(tmp_path, contacts), users(tmp_path))
    assert selection.contacts is not None
    return selection.contacts


# Snapshot and fetch


def test_the_snapshot_keeps_the_countries_and_the_owners_ids_and_callsigns_in_id_order() -> None:
    text = radioid.normalize(DUMP, {"Synthland"}, {9990301}, {"xx9abc"})
    assert text == (
        "id,callsign,first_name,city,state,country\n"
        "9990001,XX1AAA,Alex,Synthville,North,Synthland\n"
        "9990002,XX1BBB,Bo,Synthville,North,Synthland\n"
        "9990003,XX1CCC,Cy,Testburg,South,Synthland\n"
        "9990101,XX9ABC,Dee,Elsewhere,,Otherland\n"
        "9990102,XX9ABC,Dee,Elsewhere,,Otherland\n"
        "9990301,XX8ID,Id,Far,,Otherland\n"
    )


def test_a_dump_without_a_needed_column_or_with_a_bad_id_is_refused() -> None:
    with pytest.raises(SnapshotError, match="no column COUNTRY"):
        radioid.normalize("RADIO_ID,CALLSIGN,FIRST_NAME,CITY,STATE\n", {"Synthland"}, (), ())
    with pytest.raises(SnapshotError, match=r"line 2: 'x1' is not a DMR ID"):
        radioid.normalize("RADIO_ID,CALLSIGN,FIRST_NAME,LAST_NAME,CITY,STATE,COUNTRY\nx1,,,,,,\n", (), (), ())


class FakeDump:
    def __init__(self) -> None:
        self.calls = 0

    def download(self) -> str:
        self.calls += 1
        return DUMP


class NoNetwork:
    def fetch_csv(self, source: str) -> str:
        raise AssertionError("offline fetch must not call MCP")

    def download(self) -> str:
        raise AssertionError("offline fetch must not download the radioid.net dump")


class FakeMcp:
    def fetch_csv(self, source: str) -> str:
        return mcp_csv([FM_REPEATER])


def data_root(tmp_path: Path) -> Path:
    write(tmp_path, {"fleet.yaml": FLEET.format(renderer="qdmr", contacts="{countries: [Synthland], limit: 5}")})
    write(tmp_path / "sources", {"contacts.yaml": "contacts: [{callsign: XX9ABC}]\n"})
    return tmp_path


def test_two_fetches_give_byte_identical_snapshots_and_offline_needs_no_network(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = data_root(tmp_path)
    dump = FakeDump()
    assert main(["fetch", "--data", str(root)], fetcher=FakeMcp(), radioid_dump=dump) == 0
    first = (root / "snapshots" / "radioid-users.csv").read_bytes()
    assert main(["fetch", "--data", str(root)], fetcher=FakeMcp(), radioid_dump=dump) == 0
    assert (root / "snapshots" / "radioid-users.csv").read_bytes() == first
    assert dump.calls == 2
    assert first.count(b"\n") == 6  # the header, three of Synthland and the two IDs of XX9ABC
    assert main(["fetch", "--data", str(root), "--offline"], fetcher=NoNetwork(), radioid_dump=NoNetwork()) == 0
    assert capsys.readouterr().out.endswith(f"radioid-users: 5 users in {root / 'snapshots' / 'radioid-users.csv'}\n")


def test_a_fleet_without_contacts_downloads_nothing(tmp_path: Path) -> None:
    write(tmp_path, {"fleet.yaml": "sources: [synthetic-db]\nradios: {}\n"})
    assert main(["fetch", "--data", str(tmp_path)], fetcher=FakeMcp(), radioid_dump=NoNetwork()) == 0
    assert not (tmp_path / "snapshots" / "radioid-users.csv").exists()


def test_select_of_a_radio_with_contacts_needs_the_snapshot(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = data_root(tmp_path)
    assert main(["fetch", "--data", str(root)], fetcher=FakeMcp(), radioid_dump=FakeDump()) == 0
    assert main(["select", "--data", str(root), "--radio", "dmr"]) == 0
    out = capsys.readouterr().out
    assert "DMR contacts: 5 contacts: 2 from the owner's list, 3 by country\n" in out
    (root / "snapshots" / "radioid-users.csv").unlink()
    assert main(["select", "--data", str(root), "--radio", "dmr"]) == 1
    assert "no radioid.net snapshot" in capsys.readouterr().err


# Selection


def test_the_owners_contacts_come_first_then_the_country_ids_in_order_up_to_the_limit(tmp_path: Path) -> None:
    contacts = selected(
        tmp_path, "contacts: [{id: 9990999, name: Club}, {id: 9990003}]\n", "{countries: [Synthland], limit: 3}"
    )
    assert contacts.contacts == (Contact(9990999, "Club"), Contact(9990003, "XX1CCC"), Contact(9990001, "XX1AAA"))
    assert (contacts.own, contacts.dropped) == (2, 1)
    assert contacts.summary() == (
        "3 contacts: 2 from the owner's list, 1 by country; the limit of 3 dropped 1 country IDs"
    )


def test_a_callsign_with_two_ids_gives_two_contacts_named_apart(tmp_path: Path) -> None:
    contacts = selected(tmp_path, "contacts: [{callsign: xx9abc}]\n", "{limit: 5}")
    assert contacts.contacts == (Contact(9990101, "XX 9990101"), Contact(9990102, "XX 9990102"))


def test_an_unknown_callsign_fails_with_its_name(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match=r"contacts\[0\]: callsign 'XX0NONE' is not in the radioid.net snapshot"):
        selected(tmp_path, "contacts: [{callsign: XX0NONE}]\n")


def test_an_id_needs_no_snapshot_row(tmp_path: Path) -> None:
    contacts = selected(tmp_path, "contacts: [{id: 9990777, callsign: XX0NEW}]\n", "{limit: 1}")
    assert contacts.contacts == (Contact(9990777, "XX0NEW"),)


def test_an_owners_list_longer_than_the_limit_fails_with_the_profile(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match=r"radios\.dmr\.contacts\.limit: the owner's contact list has 2 contacts"):
        selected(tmp_path, "contacts: [{callsign: XX9ABC}]\n", "{limit: 1}")


def test_a_contact_entry_needs_an_id_or_a_callsign(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="a contact has an id, a callsign or both"):
        own(tmp_path, "contacts: [{name: Nobody}]\n")


@pytest.mark.parametrize("renderer", ["chirp", "ft5d", "jayt"])
def test_only_qdmr_and_hytera_take_contacts(tmp_path: Path, renderer: str) -> None:
    with pytest.raises(ConfigError, match="only the qdmr and hytera renderers take DMR contacts"):
        radio(tmp_path, renderer=renderer)


# Renderers


def contact_selection(tmp_path: Path, renderer: str) -> Selection:
    contacts = Contacts((Contact(232, "Someone"), Contact(9990001, "XX1AAA")), 0, 0, 2)
    return Selection(radio(tmp_path, renderer=renderer), (), (), (), (), (), contacts=contacts)


def test_qdmr_writes_private_calls_and_reuses_a_hand_made_one_with_the_number(tmp_path: Path) -> None:
    rendered: Any = qdmr.load(qdmr.render(contact_selection(tmp_path, "qdmr"), sources.load(tmp_path), BASE))
    private = [c["dmr"] for c in rendered["contacts"] if c["dmr"]["type"] == "PrivateCall"]
    assert private == [
        {"id": "cont2", "name": "Person", "ring": False, "type": "PrivateCall", "number": 232},
        {"id": "gen_pc9990001", "name": "XX1AAA", "ring": False, "type": "PrivateCall", "number": 9990001},
    ]


def test_hytera_writes_private_calls_and_reuses_a_base_one_with_the_number(tmp_path: Path) -> None:
    rendered = yaml.safe_load(hytera.render(contact_selection(tmp_path, "hytera"), sources.load(tmp_path), EXPORT))
    private = [c for c in rendered["tables"]["contacts"]["entries"] if c["call_type"] == "private"]
    assert [(c["name"], c["dmr_id"]) for c in private] == [("Person", 232), ("XX1AAA", 9990001)]


def test_hytera_refuses_a_base_contact_with_the_name_and_another_number(tmp_path: Path) -> None:
    selection = contact_selection(tmp_path, "hytera")
    selection = Selection(selection.radio, (), (), (), (), (), contacts=Contacts((Contact(1, "Person"),), 0, 0, 1))
    with pytest.raises(hytera.RenderError, match="contact 'Person' of the base is not the private call 1"):
        hytera.render(selection, sources.load(tmp_path), EXPORT)


def test_the_change_report_gives_the_contacts_and_the_drops(tmp_path: Path) -> None:
    selection = contact_selection(tmp_path, "qdmr")
    selection = Selection(selection.radio, (), (), (), (), (), contacts=Contacts((Contact(1, "A"),), 0, 4, 1))
    record.write_build(selection, tmp_path / "build" / "dmr")
    path = write_changes([selection.radio], tmp_path / "build", tmp_path / "applied.yaml")
    assert "### DMR contacts\n\n1 contacts: 0 from the owner's list, 1 by country; the limit of 1 dropped 4" in (
        path.read_text()
    )


# Talkgroup networks (R3)


def test_a_talkgroup_with_a_network_loads(tmp_path: Path) -> None:
    text = "talkgroups: {TG99: 99}\nnetworks: {net-a: {A9: 9}, net-b: {B9: 9}}\n"
    loaded = sources.load(write(tmp_path, {"talkgroups.yaml": text}))
    assert loaded.talkgroups == {"TG99": 99, "A9": 9, "B9": 9}
    assert loaded.networks == {"A9": "net-a", "B9": "net-b"}


def test_a_name_that_two_networks_define_is_an_error(tmp_path: Path) -> None:
    write(tmp_path, {"talkgroups.yaml": "networks: {net-a: {TG9: 9}, net-b: {TG9: 9}}\n"})
    with pytest.raises(ConfigError, match=r"networks\.net-b\.TG9: talkgroup 'TG9' is defined in the network 'net-a'"):
        sources.load(tmp_path)


def test_a_template_that_mixes_networks_is_refused(tmp_path: Path) -> None:
    write(
        tmp_path,
        {
            "talkgroups.yaml": "networks: {net-a: {A9: 9}, net-b: {B232: 232}}\nrx_group_lists: {B: [B232]}\n",
            "dmr_templates.yaml": (
                "templates:\n  mixed:\n    - {name: X, time_slot: 1, tx_talkgroup: A9, rx_group_list: B}\n"
            ),
        },
    )
    with pytest.raises(ConfigError, match=r"templates\.mixed: a template uses the talkgroups of one network"):
        sources.load(tmp_path)
