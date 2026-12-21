"""The CHIRP adapter (R8, R10) and its script, run for real against a small synthetic stand-in package named
`chirp` that is installed in a throw-away virtual environment. No CHIRP code and no network are used (G2)."""

import re
import stat
import subprocess
import sys
import venv
from pathlib import Path

import pytest

from radio_fleet.chirp_tool import ChirpCli, ChirpError, Memory, MemoryRefused

SOURCE = Path(__file__).resolve().parents[1] / "src" / "radio_fleet"

COMMON = """
import json


class PowerLevel:
    def __init__(self, label):
        self.label = label

    def __str__(self):
        return self.label
"""
CHIRP_COMMON = (
    COMMON
    + """

class Memory:
    def __init__(self, number=0):
        self.number = number
        self.name = ""
        self.freq = 0
        self.duplex = ""
        self.offset = 0
        self.mode = "FM"
        self.tmode = ""
        self.rtone = 88.5
        self.ctone = 88.5
        self.dtcs = 23
        self.rx_dtcs = 23
        self.cross_mode = "Tone->Tone"
        self.dtcs_polarity = "NN"
        self.power = None
        self.tuning_step = 5.0
        self.skip = ""
        self.empty = False
"""
)
DIRECTORY = """
import json
import sys

from chirp import chirp_common

LEVELS = [chirp_common.PowerLevel("High"), chirp_common.PowerLevel("Low")]
FIELDS = ("name", "freq", "duplex", "offset", "mode", "tmode", "rtone", "ctone", "dtcs", "rx_dtcs", "cross_mode",
          "dtcs_polarity", "tuning_step", "skip")


class Features:
    valid_modes = ["FM", "NFM"]
    valid_tmodes = ["", "Tone"]
    valid_cross_modes = ["Tone->Tone"]
    valid_tones = {67.0, 88.5}
    valid_dtcs_codes = (23, 25)
    valid_duplexes = ["", "+", "-"]
    valid_power_levels = LEVELS
    valid_tuning_steps = [5.0, 12.5]
    valid_skips = ["", "S"]
    valid_bands = [(136000000, 174000000)]
    valid_characters = "ABC"
    valid_name_length = 6
    memory_bounds = (1, 4)
    has_tuning_step = True
    has_sub_devices = False
    valid_special_chans = ["home"]


class Radio:
    MODEL = "FT-3185"

    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8") as stream:
            first = stream.readline()
            if first.strip() != "STANDIN":
                raise ValueError("not an image of the stand-in driver")
            self.data = json.load(stream)

    def get_features(self):
        return Features()

    def get_memory(self, key):
        if isinstance(key, str):
            return self._memory(-1, self.data["special"][key])
        return self._memory(key, self.data["memories"].get(str(key)))

    def _memory(self, number, stored):
        memory = chirp_common.Memory(number)
        if stored is None:
            memory.empty = True
            return memory
        for key, value in stored.items():
            setattr(memory, key, chirp_common.PowerLevel(value) if key == "power" and value else value)
        return memory

    def set_memory(self, memory):
        if memory.freq == 999:
            raise ValueError("Frequency 999 is not valid")
        if memory.empty:
            self.data["memories"].pop(str(memory.number), None)
            return
        stored = {key: getattr(memory, key) for key in FIELDS}
        stored["power"] = None if memory.power is None else str(memory.power)
        self.data["memories"][str(memory.number)] = stored

    def save_mmap(self, path):
        with open(path, "w", encoding="utf-8") as stream:
            stream.write("STANDIN\\n")
            json.dump(self.data, stream)

    def sync_in(self):
        raise RuntimeError("the script must never download from a radio")

    def sync_out(self):
        raise RuntimeError("the script must never upload to a radio")


def import_drivers():
    print("loading drivers: this line is not data")


def get_radio_by_image(path):
    return Radio(path)
"""

BASE = (
    'STANDIN\n{"memories": {"3": {"name": "OLD", "freq": 145000000, "power": "Low"}},'
    ' "special": {"home": {"name": "HOME", "freq": 145500000}}}'
)


@pytest.fixture(scope="module")
def interpreter(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The python of a virtual environment with the stand-in `chirp` package."""
    root = tmp_path_factory.mktemp("chirp-venv")
    venv.create(root, with_pip=False, symlinks=True)
    package = next((root / "lib").glob("python*/site-packages")) / "chirp"
    package.mkdir()
    (package / "__init__.py").write_text("")
    (package / "chirp_common.py").write_text(CHIRP_COMMON)
    (package / "directory.py").write_text(DIRECTORY)
    return root / "bin" / "python"


@pytest.fixture
def base(tmp_path: Path) -> Path:
    file = tmp_path / "base.img"
    file.write_text(BASE, encoding="utf-8")
    return file


@pytest.fixture
def tool(interpreter: Path) -> ChirpCli:
    return ChirpCli(interpreter, "abc1234")


def test_the_features_of_a_file(tool: ChirpCli, base: Path) -> None:
    features = tool.features(base)
    assert features.model == "FT-3185"
    assert features.values["valid_power_levels"] == ["High", "Low"]
    assert features.values["valid_tones"] == [67.0, 88.5]
    assert features.values["valid_bands"] == [[136_000_000, 174_000_000]]
    assert features.values["memory_bounds"] == [1, 4]


def test_write_replaces_the_memories_of_a_copy_and_read_gives_them_back(
    tool: ChirpCli, base: Path, tmp_path: Path
) -> None:
    output = tmp_path / "out.img"
    memories = [
        Memory(1, "A", 145_500_000, "-", 600_000, "NFM", "Tone", rtone=67.0, power="High", tuning_step=12.5, skip="S"),
        Memory(2, "B", 145_600_000),
    ]
    tool.write(base, output, memories)
    assert base.read_text(encoding="utf-8") == BASE
    dump = tool.read(output)
    assert dump.model == "FT-3185"
    assert [memory.number for memory in dump.memories] == [1, 2, 3, 4]
    first = dump.memories[0]
    assert (first.name, first.freq, first.duplex, first.offset, first.mode, first.tmode) == (
        "A", 145_500_000, "-", 600_000, "NFM", "Tone"
    )  # fmt: skip
    assert (first.rtone, first.power, first.tuning_step, first.skip, first.tx_freq) == (
        67.0,
        "High",
        12.5,
        "S",
        144_900_000,
    )
    assert dump.memories[2].empty
    assert dump.special["home"].name == "HOME"
    assert tool.read(base).memories[2].name == "OLD"


def test_relative_paths_are_read_from_the_current_directory(
    tool: ChirpCli, base: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(base.parent)
    assert tool.features(Path(base.name)).model == "FT-3185"
    tool.write(Path(base.name), Path("out.img"), [Memory(1, "A", 145_500_000)])
    assert tool.read(Path("out.img")).memories[0].name == "A"


def test_the_driver_refusing_a_memory_is_reported_with_its_number(tool: ChirpCli, base: Path, tmp_path: Path) -> None:
    with pytest.raises(MemoryRefused, match="chirp abc1234 refused memory 2: Frequency 999 is not valid") as refused:
        tool.write(base, tmp_path / "out.img", [Memory(1, "A", 145_500_000), Memory(2, "B", 999)])
    assert refused.value.number == 2


def test_a_file_no_driver_opens_gives_the_adapter_error(tool: ChirpCli, tmp_path: Path) -> None:
    other = tmp_path / "other.bin"
    other.write_bytes(b"synthetic")
    with pytest.raises(ChirpError, match=r"chirp abc1234 features failed:\n.*\nValueError: not an image"):
        tool.features(other)


def test_a_missing_interpreter_and_a_chirp_that_cannot_be_imported(tmp_path: Path, base: Path) -> None:
    with pytest.raises(ChirpError, match="chirp abc1234 is not installed: no file"):
        ChirpCli(tmp_path / "missing", "abc1234").features(base)
    with pytest.raises(ChirpError, match="chirp abc1234 features failed:\nCHIRP cannot be imported"):
        ChirpCli(Path(sys.executable), "abc1234").features(base)


def test_output_that_is_not_the_expected_data_gives_the_adapter_error(tmp_path: Path, base: Path) -> None:
    quiet = tmp_path / "quiet"
    quiet.write_text("#!/bin/sh\necho noise\nexit 0\n")
    quiet.chmod(quiet.stat().st_mode | stat.S_IXUSR)
    with pytest.raises(ChirpError, match="chirp abc1234 features gave unexpected data: no data"):
        ChirpCli(quiet, "abc1234").features(base)
    failing = tmp_path / "failing"
    failing.write_text("#!/bin/sh\necho broken >&2\nexit 3\n")
    failing.chmod(failing.stat().st_mode | stat.S_IXUSR)
    with pytest.raises(ChirpError, match="chirp abc1234 read failed:\nbroken"):
        ChirpCli(failing, "abc1234").read(base)


def test_the_interpreter_is_isolated_from_the_environment_and_the_directory(
    tool: ChirpCli, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shadow = tmp_path / "shadow" / "chirp"
    shadow.mkdir(parents=True)
    (shadow / "__init__.py").write_text("raise RuntimeError('shadowed')\n")
    monkeypatch.setenv("PYTHONPATH", str(shadow.parent))
    monkeypatch.chdir(shadow.parent)
    assert tool.features(base).model == "FT-3185"
    runs: list[list[str]] = []
    original = subprocess.run

    def record(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        runs.append(argv)
        return original(argv, **kwargs)  # type: ignore[call-overload, no-any-return]

    monkeypatch.setattr(subprocess, "run", record)
    tool.features(base)
    tool.write(base, tmp_path / "out.img", [Memory(1, "A", 145_500_000)])
    tool.read(tmp_path / "out.img")
    assert len(runs) == 3
    assert all(argv[1] == "-I" for argv in runs)


def test_the_chirp_path_never_talks_to_a_radio(
    tool: ChirpCli, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs: list[list[str]] = []
    original = subprocess.run

    def record(argv: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        runs.append(argv)
        return original(argv, **kwargs)  # type: ignore[call-overload, no-any-return]

    monkeypatch.setattr(subprocess, "run", record)
    # The stand-in driver raises when sync_in or sync_out is called; all three commands must pass.
    tool.features(base)
    tool.write(base, tmp_path / "out.img", [Memory(1, "A", 145_500_000)])
    tool.read(tmp_path / "out.img")
    for argv in runs:
        assert not {"--serial", "--download-mmap", "--upload-mmap"} & set(argv)
        assert not any(arg.startswith(("/dev/", "COM")) for arg in argv)
    script = (SOURCE / "chirp_script.py").read_text(encoding="utf-8")
    assert not re.search(r"sync_in|sync_out|serial", script, re.IGNORECASE)


def test_no_module_that_runs_in_the_package_process_imports_chirp() -> None:
    for file in SOURCE.rglob("*.py"):
        text = file.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(import|from)\s+chirp\b", text, re.MULTILINE), file.name
    assert "radio_fleet" not in re.sub(r'"""[\s\S]*?"""', "", (SOURCE / "chirp_script.py").read_text(encoding="utf-8"))
