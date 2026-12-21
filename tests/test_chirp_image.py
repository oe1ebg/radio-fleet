"""The chirp-image renderer and its build (R8, R10) with a fake CHIRP and synthetic data."""

import shutil
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from test_build_jayt import DOCUMENT, FTX1_DOCUMENT, FakeJayt

from radio_fleet import fleet
from radio_fleet.chirp_tool import ChirpError, Dump, Features, Memory, MemoryRefused
from radio_fleet.cli import main
from radio_fleet.config import ConfigError
from radio_fleet.model import Channel, Ctcss, Dcs, Mode
from radio_fleet.render import chirp_image
from radio_fleet.selection import Selection

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
NAME_CHARACTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -"
TONES = [67.0, 88.5, 100.0, 123.0, 141.3]

FT3185_FEATURES: dict[str, Any] = {
    "valid_modes": ["FM", "NFM"],
    "valid_tmodes": ["", "Tone", "TSQL", "DTCS", "Cross"],
    "valid_cross_modes": ["Tone->Tone", "Tone->DTCS", "DTCS->Tone", "->Tone", "->DTCS", "DTCS->", "DTCS->DTCS"],
    "valid_tones": TONES,
    "valid_dtcs_codes": [23, 25, 26],
    "valid_duplexes": ["", "+", "-", "split"],
    "valid_power_levels": ["High", "Low3", "Low2", "Low1"],
    "valid_tuning_steps": [5.0, 6.25, 12.5, 25.0],
    "valid_skips": ["", "S"],
    "valid_bands": [[136_000_000, 174_000_000], [400_000_000, 480_000_000]],
    "valid_characters": NAME_CHARACTERS,
    "valid_name_length": 6,
    "memory_bounds": [1, 200],
    "has_tuning_step": True,
    "has_sub_devices": False,
}
FTX1_FEATURES: dict[str, Any] = FT3185_FEATURES | {
    "valid_modes": ["FM", "NFM", "C4FM"],
    "valid_power_levels": [],
    "valid_bands": [[28_000_000, 54_000_000], [144_000_000, 148_000_000], [430_000_000, 450_000_000]],
    "valid_name_length": 12,
    "memory_bounds": [1, 900],
    "has_tuning_step": False,
}
BASE_SPECIAL = {"home": Memory(-1, name="HOME", freq=145_000_000), "pms": Memory(-2, name="PMS L", freq=144_000_000)}


class FakeChirp:
    """Remembers what is written and gives it back, as a driver that stores every field would."""

    def __init__(
        self,
        model: str = "FT-3185",
        features: dict[str, Any] | None = None,
        tamper: dict[str, Any] | None = None,
        tamper_name: str = "",
        refuse: int | None = None,
        fail: str = "",
        special: dict[str, Any] | None = None,
    ) -> None:
        self.model = model
        self.features_values = features or (FTX1_FEATURES if model.startswith("FTX") else FT3185_FEATURES)
        self.tamper = tamper or {}
        self.tamper_name = tamper_name
        self.refuse = refuse
        self.fail = fail
        self.special = special or {}
        self.calls: list[tuple[str, ...]] = []
        self.written: list[Memory] = []
        self.base: Path | None = None

    def features(self, file: Path) -> Features:
        self._call("features", file.name)
        self.base = file
        return Features(self.model, self.features_values)

    def write(self, base: Path, output: Path, memories: Sequence[Memory]) -> None:
        self._call("write", base.name, output.name)
        self.written = list(memories)
        if self.refuse is not None:
            raise MemoryRefused("chirp 0000000", self.refuse, "frequency out of range")
        output.write_bytes(b"synthetic chirp file")

    def read(self, file: Path) -> Dump:
        self._call("read", file.name)
        low, high = self.features_values["memory_bounds"]
        if file == self.base:
            return Dump(self.model, (), BASE_SPECIAL)
        stored = {memory.number: memory for memory in self.written}
        memories = tuple(stored.get(number, Memory(number, empty=True)) for number in range(low, high + 1))
        if self.tamper:
            index = next(i for i, m in enumerate(memories) if self.tamper_name in ("", m.name))
            memories = (*memories[:index], replace(memories[index], **self.tamper), *memories[index + 1 :])
        special = dict(BASE_SPECIAL)
        special["home"] = replace(special["home"], **self.special)
        return Dump(self.model, memories, special)

    def _call(self, command: str, *args: str) -> None:
        self.calls.append((command, *args))
        if command == self.fail:
            raise ChirpError(f"chirp 0000000 {command} failed:\nno driver opens the file")


def make_data(tmp_path: Path, renderer: str = "chirp-image") -> Path:
    """The example data root with a base for each Yaesu radio (synthetic bytes; the fakes read none)."""
    root = tmp_path / "data"
    shutil.copytree(EXAMPLES, root)
    bases = root / "bases" / "yaesu"
    bases.mkdir()
    (bases / "ft3185.img").write_bytes(b"synthetic base")
    (bases / "ftx1.FTX-1").write_bytes(b"synthetic base")
    text = (root / "fleet.yaml").read_text()
    for radio, base in (("ft3185", "ft3185.img"), ("ftx1", "ftx1.FTX-1")):
        text = text.replace(f"  {radio}:\n", f"  {radio}:\n    base: bases/yaesu/{base}\n")
    before, ft3185 = text.split("  ft3185:\n")
    ft3185, ftx1 = ft3185.split("  ftx1:\n")
    ftx1, rest = ftx1.split("  hp785:\n")
    text = (
        before
        + "  ft3185:\n"
        + ft3185.replace("renderer: jayt", f"renderer: {renderer}")
        + "  ftx1:\n"
        + ftx1.replace("renderer: jayt", f"renderer: {renderer}")
        + "  hp785:\n"
        + rest
    )
    (root / "fleet.yaml").write_text(text)
    return root


@pytest.fixture
def data(tmp_path: Path) -> Path:
    return make_data(tmp_path)


def build(data: Path, radio: str, chirp: FakeChirp) -> int:
    return main(["build", "--data", str(data), "--radio", radio], chirp=chirp, jayt=FakeJayt())


def edit(data: Path, old: str, new: str, radio: str = "") -> None:
    """Replace the first `old`, or the first `old` after the key of the radio's profile."""
    fleet_file = data / "fleet.yaml"
    key = f"  {radio}:\n" if radio else ""
    before, _, profile = fleet_file.read_text().partition(key) if key else ("", "", fleet_file.read_text())
    assert old in profile
    fleet_file.write_text(before + key + profile.replace(old, new, 1))


def record_of(data: Path, radio: str) -> dict[str, Any]:
    document: dict[str, Any] = yaml.safe_load((data / "build" / radio / "selection.yaml").read_text())
    return document


# --- the profile and the fleet file


def test_the_renderer_loads_and_an_unknown_one_lists_it(data: Path) -> None:
    assert fleet.load(data / "fleet.yaml", data).radios["ft3185"].renderer is fleet.Renderer.CHIRP_IMAGE
    edit(data, "renderer: chirp-image", "renderer: nothing")
    with pytest.raises(ConfigError, match=r"renderer must be one of .*chirp, .*jayt, chirp-image"):
        fleet.load(data / "fleet.yaml", data)


@pytest.mark.parametrize("renderer", ["jayt", "chirp-image"])
def test_the_power_values_and_defaults_are_those_of_jayt(tmp_path: Path, renderer: str) -> None:
    root = make_data(tmp_path, renderer)
    radio = fleet.load(root / "fleet.yaml", root).radios["ft3185"]
    assert radio.power is not None
    assert {level: radio.power.levels[level] for level in radio.power.levels} == {
        **{level: "HIGH" for level in ("Max", "High")},
        **{level: "LOW" for level in ("Low", "Min")},
    }
    edit(root, "power_levels: {Max: HIGH, High: HIGH, Low: LOW}", "power_levels: {Low: LOW2}")
    assert fleet.load(root / "fleet.yaml", root).radios["ft3185"].power is not None
    edit(root, "power_levels: {Low: LOW2}", "power: nope")
    with pytest.raises(ConfigError, match="takes the power as LOW, LOW2, LOW3 or HIGH"):
        fleet.load(root / "fleet.yaml", root)


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ("    scan_lists: [{name: A}]\n", "only the qdmr and chirp renderers take scan lists"),
        ("    step: 5\n", "only the chirp renderer takes a tuning step"),
        ("    contacts: {limit: 5}\n", "only the qdmr and hytera renderers take DMR contacts"),
        ("    factory: f.rcdx\n", "only the hytera renderer takes a factory image"),
        ("    dmrconf_radio: uv\n", "only the qdmr renderer takes a dmrconf radio"),
    ],
)
def test_keys_of_other_renderers_are_refused(data: Path, line: str, message: str) -> None:
    edit(data, "    own_lists: [simplex]\n    power_levels", line + "    own_lists: [simplex]\n    power_levels")
    with pytest.raises(ConfigError, match=message):
        fleet.load(data / "fleet.yaml", data)


def test_the_chirp_tool_path_and_commit(data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    the_fleet = fleet.load(data / "fleet.yaml", data)
    assert the_fleet.chirp == fleet.Tool(data / "tools" / "chirp-venv" / "bin" / "python", "0000000")
    edit(data, "path: tools/chirp-venv/bin/python", "path: python")
    monkeypatch.chdir(data)
    tool = fleet.load(Path("fleet.yaml"), Path(".")).chirp
    assert tool is not None and tool.path == data.absolute() / "python"
    edit(data, "chirp: {path: python, commit: '0000000'}", "chirp: {path: python, commit: main}")
    with pytest.raises(ConfigError, match=r"tools\.chirp\.commit: expected a git commit"):
        fleet.load(Path("fleet.yaml"), Path("."))


def test_a_link_to_the_interpreter_is_not_resolved(data: Path) -> None:
    (data / "tools").mkdir(exist_ok=True)
    (data / "tools" / "real").write_text("")
    (data / "tools" / "python").symlink_to(data / "tools" / "real")
    edit(data, "path: tools/chirp-venv/bin/python", "path: tools/python")
    tool = fleet.load(data / "fleet.yaml", data).chirp
    assert tool is not None and tool.path == data.absolute() / "tools" / "python"


def test_a_fleet_without_tools_chirp_loads_and_builds_as_before(tmp_path: Path) -> None:
    root = make_data(tmp_path, "jayt")
    edit(root, "  chirp: {path: tools/chirp-venv/bin/python, commit: '0000000'}\n", "")
    assert fleet.load(root / "fleet.yaml", root).chirp is None
    assert main(["build", "--data", str(root), "--radio", "ft3185"], jayt=FakeJayt(DOCUMENT)) == 0


def test_a_chirp_image_radio_needs_a_base_and_the_tool(data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    edit(data, "    base: bases/yaesu/ftx1.FTX-1\n", "")
    assert build(data, "ftx1", FakeChirp("FTX-1")) == 1
    assert (
        capsys.readouterr().err
        == "fleet build: ftx1: the chirp-image renderer needs a base (the radio file) in the profile\n"
    )
    edit(data, "  chirp: {path: tools/chirp-venv/bin/python, commit: '0000000'}\n", "")
    assert main(["build", "--data", str(data), "--radio", "ft3185"]) == 1
    assert capsys.readouterr().err == (
        "fleet build: ft3185: the chirp-image renderer needs tools.chirp (path and commit) in the fleet file\n"
    )


# --- the build


def test_an_ft3185_build_replaces_the_memories_and_keeps_the_base(
    data: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    edit(
        data,
        "power_levels: {Max: HIGH, High: HIGH, Low: LOW}",
        "power: High\n    power_levels: {Low: LOW2, High: HIGH}",
    )
    chirp = FakeChirp()
    assert build(data, "ft3185", chirp) == 0
    output = data / "build" / "ft3185" / "ft3185.img"
    assert capsys.readouterr().out == f"ft3185: {output}\n"
    assert output.read_bytes() == b"synthetic chirp file"
    assert (data / "bases" / "yaesu" / "ft3185.img").read_bytes() == b"synthetic base"
    assert chirp.calls == [
        ("features", "ft3185.img"),
        ("write", "ft3185.img", "ft3185.img"),
        ("read", "ft3185.img"),
        ("read", "ft3185.img"),
    ]
    assert [memory.number for memory in chirp.written] == [1, 2, 3, 4, 5]
    by_name = {memory.name: memory for memory in chirp.written}
    assert by_name["2m Cal"] == Memory(1, "2m Cal", 145_500_000, "", 0, "FM", power="High", tuning_step=12.5)
    assert by_name["XX1AA"] == Memory(
        3, "XX1AA", 145_600_000, "-", 600_000, "NFM", "TSQL", 88.5, 88.5, power="High", tuning_step=12.5
    )
    assert by_name["XX1CC"].tmode == "DTCS" and by_name["XX1CC"].dtcs == 23
    assert by_name["XX3DD"].tmode == "Tone" and by_name["XX3DD"].rtone == 123.0
    assert (data / "build" / "ft3185" / "selection.yaml").is_file()
    assert "## ft3185: Yaesu FT-3185 (chirp-image)" in (data / "build" / "CHANGES.md").read_text()


@pytest.mark.parametrize("name", ["ftx1.FTX-1", "ftx1.img"])
def test_an_ftx1_build_writes_a_split_for_either_base_suffix(data: Path, name: str) -> None:
    if name != "ftx1.FTX-1":
        (data / "bases" / "yaesu" / name).write_bytes(b"synthetic base")
        edit(data, "bases/yaesu/ftx1.FTX-1", f"bases/yaesu/{name}")
    chirp = FakeChirp("FTX-1")
    assert build(data, "ftx1", chirp) == 0
    assert (data / "build" / "ftx1" / name).is_file()
    repeater = next(memory for memory in chirp.written if memory.name == "XX1AA 2m")
    assert (repeater.duplex, repeater.offset, repeater.freq) == ("split", 145_000_000, 145_600_000)
    assert next(memory for memory in chirp.written if memory.name == "C4FM Call").mode == "C4FM"
    assert all(memory.power is None for memory in chirp.written)


def test_ftx1_rules_are_those_of_jayt(data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    edit(data, "modes: [FM, C4FM]", "modes: [FM, C4FM, DMR]", "ftx1")
    assert build(data, "ftx1", FakeChirp("FTX-1")) == 0
    drops = record_of(data, "ftx1")["drops"]
    assert {"name": "DMR Simplex", "reason": "the FTX-1 carries FM and C4FM, not DMR"} in drops
    assert {"name": "zone Simplex", "reason": "the FTX-1 has no zones"} in drops
    edit(
        data, "    own_lists: [simplex]\n    # The FTX-1", "    own_lists: [simplex]\n    power: High\n    # The FTX-1"
    )
    assert build(data, "ftx1", FakeChirp("FTX-1")) == 1
    assert capsys.readouterr().err.endswith(f"remove power from {data / 'fleet.yaml'}: radios.ftx1\n")


def test_a_model_of_another_radio_or_with_sub_devices_fails(data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert build(data, "ft3185", FakeChirp("FT-991A")) == 1
    assert "not those of model 'FT-991A'" in capsys.readouterr().err
    assert build(data, "ft3185", FakeChirp("FT-3185", FT3185_FEATURES | {"has_sub_devices": True})) == 1
    assert "has sub-devices" in capsys.readouterr().err
    assert build(data, "ft3185", FakeChirp("ft3185d")) == 0


def test_what_the_driver_does_not_list_is_dropped_with_a_reason_that_names_chirp(data: Path) -> None:
    chirp = FakeChirp(features=FT3185_FEATURES | {"valid_modes": ["FM"], "valid_tones": [67.0]})
    assert build(data, "ft3185", chirp) == 0
    drops = {drop["name"]: drop["reason"] for drop in record_of(data, "ft3185")["drops"]}
    assert drops["XX1AA"] == "CHIRP's FT-3185 driver does not carry the mode NFM"
    assert drops["XX3DD"] == "CHIRP's FT-3185 driver does not carry the CTCSS tone 123"
    assert {memory.name for memory in chirp.written} == {"2m Cal", "70cm C", "XX1CC"}
    assert {channel["name"] for channel in record_of(data, "ft3185")["channels"]} == {"2m Cal", "70cm C", "XX1CC"}
    assert "- XX1AA: CHIRP's FT-3185 driver does not carry the mode NFM" in (data / "build" / "CHANGES.md").read_text()


def test_a_channel_beyond_the_memories_of_the_driver_is_dropped(data: Path) -> None:
    chirp = FakeChirp(features=FT3185_FEATURES | {"memory_bounds": [1, 2]})
    assert build(data, "ft3185", chirp) == 0
    assert len(chirp.written) == 2
    drops = {drop["name"]: drop["reason"] for drop in record_of(data, "ft3185")["drops"]}
    assert drops["XX1CC"] == "CHIRP's FT-3185 driver has 2 memories"


def test_a_difference_on_read_back_fails_the_build_and_removes_the_output(
    data: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert build(data, "ft3185", FakeChirp()) == 0
    capsys.readouterr()
    assert build(data, "ft3185", FakeChirp(tamper={"freq": 145_000_000})) == 1
    assert capsys.readouterr().err == (
        "fleet build: ft3185: the read-back of the written file failed: "
        "memory 1 (2m Cal): freq: written 145500000, read 145000000\n"
    )
    assert not list((data / "build" / "ft3185").iterdir())
    assert "## ft3185: Yaesu FT-3185 (chirp-image)\n\nNot built.\n" in (data / "build" / "CHANGES.md").read_text()


def test_the_read_back_finds_a_missing_a_stale_and_a_changed_special_memory(data: Path) -> None:
    memories = (Memory(1, "A", 145_500_000),)
    stale = Dump("FT-3185", (Memory(1, "A", 145_500_000), Memory(2, "OLD", 145_000_000)), BASE_SPECIAL)
    base = Dump("FT-3185", (), BASE_SPECIAL)
    with pytest.raises(chirp_image.RenderError, match=r"memory 2 \(OLD\): empty: written True, read False"):
        chirp_image.verify(memories, stale, base, 1)
    with pytest.raises(chirp_image.RenderError, match=r"memory 1 \(A\): missing"):
        chirp_image.verify(memories, Dump("FT-3185", (), BASE_SPECIAL), base, 1)
    with pytest.raises(chirp_image.RenderError, match="special memory home: differs from the base"):
        chirp_image.verify(memories, Dump("FT-3185", memories, {}), base, 1)


OWN_CHANNELS = """\
  - {name: Power, rx: 145.525, mode: FM, power: High, skip: true}
  - {name: Plus, rx: 145.525, tx: 145.625, mode: FM}
  - {name: CrossA, rx: 145.525, mode: FM, tone_tx: {ctcss: 88.5}, tone_rx: {dcs: 25}}
  - {name: CrossB, rx: 145.525, mode: FM, tone_tx: {dcs: 25}, tone_rx: {ctcss: 88.5}}
"""


@pytest.mark.parametrize(
    ("radio", "name", "change", "detail"),
    [
        ("ft3185", "2m Cal", {"name": "2m Ca"}, "name: written '2m Cal', read '2m Ca'"),
        ("ft3185", "2m Cal", {"mode": "NFM"}, "mode: written 'FM', read 'NFM'"),
        ("ft3185", "2m Cal", {"tmode": "Tone"}, "tmode: written '', read 'Tone'"),
        ("ft3185", "XX3DD", {"rtone": 67.0}, "rtone: written 123.0, read 67.0"),
        ("ft3185", "XX1AA", {"ctone": 67.0}, "ctone: written 88.5, read 67.0"),
        ("ft3185", "XX1CC", {"dtcs": 26}, "dtcs: written 23, read 26"),
        ("ft3185", "XX1CC", {"dtcs_polarity": "NR"}, "dtcs_polarity: written 'NN', read 'NR'"),
        ("ft3185", "CrossA", {"cross_mode": "DTCS->DTCS"}, "cross_mode: written 'Tone->DTCS', read 'DTCS->DTCS'"),
        ("ft3185", "CrossA", {"rtone": 67.0}, "rtone: written 88.5, read 67.0"),
        ("ft3185", "CrossA", {"rx_dtcs": 26}, "rx_dtcs: written 25, read 26"),
        ("ft3185", "CrossA", {"dtcs_polarity": "NR"}, "dtcs_polarity: written 'NN', read 'NR'"),
        ("ft3185", "CrossB", {"dtcs": 26}, "dtcs: written 25, read 26"),
        ("ft3185", "CrossB", {"ctone": 67.0}, "ctone: written 88.5, read 67.0"),
        ("ft3185", "Power", {"skip": ""}, "skip: written 'S', read ''"),
        ("ft3185", "2m Cal", {"skip": "S"}, "skip: written '', read 'S'"),
        ("ft3185", "Power", {"power": "Low1"}, "power: written 'High', read 'Low1'"),
        ("ft3185", "2m Cal", {"tuning_step": 5.0}, "tuning step: written 12.5, read 5.0"),
        ("ft3185", "Plus", {"duplex": "-"}, "duplex: written '+', read '-'"),
        ("ft3185", "Plus", {"duplex": "split", "offset": 145_625_000}, "duplex: written '+', read 'split'"),
        ("ft3185", "Plus", {"offset": 600_000}, "offset: written 100000, read 600000"),
        ("ft3185", "2m Cal", {"duplex": "off"}, "duplex: written '', read 'off'"),
        ("ftx1", "XX1AA 2m", {"offset": 145_100_000}, "tx freq: written 145000000, read 145100000"),
        ("ftx1", "XX1AA 2m", {"duplex": "-", "offset": 600_000}, "duplex: written 'split', read '-'"),
    ],
)
def test_the_read_back_names_the_memory_and_the_one_field_that_differs(
    data: Path, radio: str, name: str, change: dict[str, Any], detail: str, capsys: pytest.CaptureFixture[str]
) -> None:
    with (data / "sources" / "own" / "simplex.yaml").open("a") as stream:
        stream.write(OWN_CHANNELS)
    model = "FTX-1" if radio == "ftx1" else "FT-3185"
    chirp = FakeChirp(model, tamper=change, tamper_name=name)
    assert build(data, radio, chirp) == 1
    number = next(memory.number for memory in chirp.written if memory.name == name)
    assert capsys.readouterr().err == (
        f"fleet build: {radio}: the read-back of the written file failed: memory {number} ({name}): {detail}\n"
    )
    assert not list((data / "build" / radio).glob("*"))


def test_the_offset_of_a_simplex_memory_is_not_compared(data: Path) -> None:
    assert build(data, "ft3185", FakeChirp(tamper={"offset": 600_000}, tamper_name="2m Cal")) == 0


@pytest.mark.parametrize(
    ("change", "detail"),
    [
        ({"freq": 145_025_000}, "freq: written 145000000, read 145025000"),
        ({"power": "Low1"}, "power: written None, read 'Low1'"),
    ],
)
def test_a_special_memory_that_differs_in_one_field_fails_the_build(
    data: Path, change: dict[str, Any], detail: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert build(data, "ft3185", FakeChirp(special=change)) == 1
    assert capsys.readouterr().err == (
        "fleet build: ft3185: the read-back of the written file failed: "
        f"special memory home: differs from the base: {detail}\n"
    )


def test_the_driver_refusing_a_memory_names_the_channel(data: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert build(data, "ft3185", FakeChirp(refuse=2)) == 1
    assert capsys.readouterr().err == (
        "fleet build: ft3185: channel 70cm C: chirp 0000000 refused memory 2: frequency out of range\n"
    )


def test_the_driver_refusing_to_clear_an_unused_memory_names_no_channel(
    data: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert build(data, "ft3185", FakeChirp(refuse=6)) == 1
    assert capsys.readouterr().err == (
        "fleet build: ft3185: chirp 0000000 refused to clear the unused memory 6: frequency out of range\n"
    )


@pytest.mark.parametrize("stage", ["features", "write", "read"])
def test_an_adapter_error_fails_the_build_and_names_the_radio(
    data: Path, stage: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert build(data, "ft3185", FakeChirp(fail=stage)) == 1
    assert capsys.readouterr().err == f"fleet build: ft3185: chirp 0000000 {stage} failed:\nno driver opens the file\n"
    assert not (data / "build" / "ft3185" / "ft3185.img").exists()


# --- one selection, two tools


@pytest.mark.parametrize(
    ("radio", "model", "document"), [("ft3185", "FT-3185", DOCUMENT), ("ftx1", "FTX-1", FTX1_DOCUMENT)]
)
def test_jayt_and_chirp_give_the_same_record_and_report(
    tmp_path: Path, radio: str, model: str, document: dict[str, Any]
) -> None:
    jayt_root, chirp_root = make_data(tmp_path / "j", "jayt"), make_data(tmp_path / "c")
    assert main(["build", "--data", str(jayt_root), "--radio", radio], jayt=FakeJayt(document)) == 0
    assert main(["applied", "--data", str(jayt_root), radio]) == 0
    chirp = FakeChirp(model)
    assert build(chirp_root, radio, chirp) == 0
    assert record_of(jayt_root, radio) == record_of(chirp_root, radio)
    # The same data after the jayt build was applied: nothing added, removed or changed.
    shutil.copyfile(jayt_root / "applied.yaml", chirp_root / "applied.yaml")
    assert build(chirp_root, radio, chirp) == 0
    section = (chirp_root / "build" / "CHANGES.md").read_text().split(f"## {radio}: ")[1].split("\n## ")[0]
    assert main(["build", "--data", str(jayt_root), "--radio", radio], jayt=FakeJayt(document)) == 0
    jayt_section = (jayt_root / "build" / "CHANGES.md").read_text().split(f"## {radio}: ")[1].split("\n## ")[0]
    assert "### Added (0)" in section and "### Removed (0)" in section and "### Changed (0)" in section
    assert section.replace("(chirp-image)", "(jayt)") == jayt_section


# --- the memory fields of one channel


def render(radio: str, channel: Channel, features: dict[str, Any] | None = None) -> chirp_image.Rendered:
    root = EXAMPLES
    radio_profile = fleet.load(root / "fleet.yaml", root).radios[radio]
    selection = Selection(radio_profile, (channel,), (), (), (), ())
    model = "FTX-1" if radio == "ftx1" else "FT-3185"
    values = features or (FTX1_FEATURES if radio == "ftx1" else FT3185_FEATURES)
    return chirp_image.render(selection, Features(model, values))


def one(channel: Channel, radio: str = "ft3185", features: dict[str, Any] | None = None) -> Memory:
    rendered = render(radio, channel, features)
    assert rendered.memories, rendered.selection.drops
    return rendered.memories[0]


def test_tone_combinations() -> None:
    base = Channel("T", 145_500_000, 145_500_000, Mode.FM)
    assert one(base).tmode == ""
    assert one(replace(base, tone_tx=Ctcss(88.5))).tmode == "Tone"
    assert one(replace(base, tone_tx=Ctcss(88.5), tone_rx=Ctcss(88.5))).tmode == "TSQL"
    assert one(replace(base, tone_tx=Dcs(23), tone_rx=Dcs(23))).tmode == "DTCS"
    only = one(replace(base, tone_tx=Dcs(23)))
    assert (only.tmode, only.dtcs, only.rx_dtcs) == ("DTCS", 23, 23)
    cross = one(replace(base, tone_tx=Ctcss(88.5), tone_rx=Dcs(25)))
    assert (cross.tmode, cross.cross_mode, cross.rtone, cross.rx_dtcs) == ("Cross", "Tone->DTCS", 88.5, 25)
    rx_only = one(replace(base, tone_rx=Ctcss(123.0)))
    assert (rx_only.cross_mode, rx_only.ctone) == ("->Tone", 123.0)


def test_power_label_step_and_skip() -> None:
    base = Channel("P", 145_500_000, 145_600_000, Mode.FM, power="LOW2", skip=True)
    memory = one(base)
    assert (memory.power, memory.skip, memory.duplex, memory.offset, memory.tuning_step) == (
        "Low2",
        "S",
        "+",
        100_000,
        12.5,
    )
    assert one(replace(base, power="LOW")).power == "Low1"
    assert one(replace(base, power=None, skip=False)).power is None
    assert one(replace(base, rx_hz=145_506_250, tx_hz=145_506_250)).tuning_step == 6.25
    assert one(replace(base, step_hz=25_000)).tuning_step == 25.0
    labels = FT3185_FEATURES | {"valid_power_levels": ["Hi"]}
    drops = render("ft3185", base, labels).selection.drops
    assert [drop.reason for drop in drops] == ["CHIRP's FT-3185 driver does not carry the power LOW2"]


def test_a_channel_on_no_listed_step_is_dropped() -> None:
    base = Channel("Off", 145_501_000, 145_501_000, Mode.FM)
    reason = "CHIRP's FT-3185 driver does not carry a tuning step that fits "
    assert [drop.reason for drop in render("ft3185", base).selection.drops] == [reason + "145.501000 MHz"]
    shifted = replace(base, rx_hz=145_600_000, tx_hz=145_001_000)
    assert [drop.reason for drop in render("ft3185", shifted).selection.drops] == [
        reason + "145.600000 MHz and the TX frequency 145.001000 MHz"
    ]


def test_a_listed_step_outside_the_preferred_ones_is_used_when_only_it_fits() -> None:
    base = Channel("Any", 145_501_000, 145_501_000, Mode.FM)
    assert one(base, features=FT3185_FEATURES | {"valid_tuning_steps": [0.5, 1.0, 5.0]}).tuning_step == 1.0
    on_grid = replace(base, rx_hz=145_500_000, tx_hz=145_500_000)
    assert one(on_grid, features=FT3185_FEATURES | {"valid_tuning_steps": [10.0, 25.0]}).tuning_step == 25.0


@pytest.mark.parametrize(
    "no_steps", [{"has_tuning_step": False}, {"valid_tuning_steps": []}, {"valid_tuning_steps": None}]
)
@pytest.mark.parametrize("step_hz", [None, 25_000])
def test_a_driver_without_tuning_steps_drops_no_channel_for_its_step(
    no_steps: dict[str, Any], step_hz: int | None
) -> None:
    channel = Channel("Off", 145_501_000, 145_501_000, Mode.FM, step_hz=step_hz)
    assert one(channel, features=FT3185_FEATURES | no_steps).tuning_step is None


@pytest.mark.parametrize(
    ("change", "text"),
    [
        ({"name": "Seven77"}, "a name of more than 6 characters ('Seven77')"),
        ({"name": "A_"}, "the characters of the name 'A_'"),
        ({"rx_hz": 100_000_000, "tx_hz": 100_000_000}, "the frequency 100.000000 MHz"),
        ({"step_hz": 9_000}, "the step 9 kHz"),
        ({"tone_tx": Dcs(99)}, "the DCS code 99"),
        ({"mode": Mode.DMR}, "the mode DMR"),
    ],
)
def test_what_the_features_do_not_list_is_dropped(change: dict[str, Any], text: str) -> None:
    channel = replace(Channel("Cal", 145_500_000, 145_500_000, Mode.FM), **change)
    drops = render("ft3185", channel).selection.drops
    assert [drop.reason for drop in drops] == [f"CHIRP's FT-3185 driver does not carry {text}"]


def test_c4fm_falls_back_to_dn_and_the_ftx1_split_is_never_a_shift() -> None:
    channel = Channel("Y", 145_600_000, 145_000_000, Mode.C4FM)
    assert one(channel, "ftx1").mode == "C4FM"
    dn = FTX1_FEATURES | {"valid_modes": ["FM", "DN"]}
    memory = one(channel, "ftx1", dn)
    assert (memory.mode, memory.duplex, memory.offset) == ("DN", "split", 145_000_000)
    assert one(replace(channel, mode=Mode.FM, bandwidth_hz=12_500), "ftx1").mode == "NFM"
