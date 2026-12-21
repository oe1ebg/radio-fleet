"""Adapter for CHIRP, the separate install that reads and writes radio files (R8, R10).

The adapter runs the interpreter of the CHIRP install as a subprocess with `chirp_script.py` of this package.
The script uses CHIRP's file API only and exchanges plain data (JSON) with the adapter. No module of this
package that runs in the package's own process imports `chirp`, and nothing here opens a port (G1).
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any, Protocol

SCRIPT = Path(__file__).with_name("chirp_script.py")


class ChirpError(RuntimeError):
    """A CHIRP call failed; the message names the tool and the commit."""


class MemoryRefused(ChirpError):
    """The driver refused to set one memory."""

    def __init__(self, tool: str, number: int, message: str) -> None:
        super().__init__(f"{tool} refused memory {number}: {message}")
        self.tool = tool
        self.number = number
        self.message = message


@dataclass(frozen=True, slots=True)
class Memory:
    """The CHIRP memory fields radio-fleet writes and reads back. `power` and `tuning_step` None are left as the
    driver has them; `duplex` `split` holds the TX frequency in `offset`."""

    number: int
    name: str = ""
    freq: int = 0
    duplex: str = ""
    offset: int = 0
    mode: str = "FM"
    tmode: str = ""
    rtone: float = 88.5
    ctone: float = 88.5
    dtcs: int = 23
    rx_dtcs: int = 23
    cross_mode: str = "Tone->Tone"
    dtcs_polarity: str = "NN"
    power: str | None = None
    tuning_step: float | None = None
    skip: str = ""
    empty: bool = False

    @property
    def tx_freq(self) -> int:
        if self.duplex == "split":
            return self.offset
        if self.duplex == "+":
            return self.freq + self.offset
        if self.duplex == "-":
            return self.freq - self.offset
        return self.freq


_FIELDS = {field.name for field in fields(Memory)}


def memory_of(data: Mapping[str, Any]) -> Memory:
    """A memory from the script's data; raises ValueError for data of another shape."""
    try:
        return Memory(**{key: value for key, value in data.items() if key in _FIELDS})
    except TypeError as error:
        raise ValueError(str(error)) from None


@dataclass(frozen=True, slots=True)
class Features:
    """The model and what the driver reports of itself: `values` holds `valid_modes`, `valid_tmodes`,
    `valid_cross_modes`, `valid_tones`, `valid_dtcs_codes`, `valid_duplexes`, `valid_power_levels` (labels),
    `valid_tuning_steps`, `valid_skips`, `valid_bands` (pairs of Hz), `valid_characters`, `valid_name_length`,
    `memory_bounds`, `has_tuning_step` and `has_sub_devices`."""

    model: str
    values: Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class Dump:
    """Every ordinary memory in the driver's bounds (an empty one has `empty` set) and every special memory."""

    model: str
    memories: tuple[Memory, ...]
    special: Mapping[str, Memory]


class Chirp(Protocol):
    def features(self, file: Path) -> Features:
        """The model and features of the driver that opens `file`."""
        ...

    def write(self, base: Path, output: Path, memories: Sequence[Memory]) -> None:
        """Write `output`: a copy of `base` whose ordinary memories are `memories` from the first memory of the
        bounds, and every other ordinary memory is empty. `base` is not changed."""
        ...

    def read(self, file: Path) -> Dump:
        """Read the memories of `file`."""
        ...


class ChirpCli:
    def __init__(self, interpreter: Path, commit: str) -> None:
        self._interpreter = interpreter
        self._name = f"chirp {commit}"

    def features(self, file: Path) -> Features:
        data = self._run("features", file)
        values, model = data.get("features"), data.get("model")
        if not isinstance(values, dict) or not isinstance(model, str):
            raise self._bad("features", "no model and features")
        return Features(model, values)

    def write(self, base: Path, output: Path, memories: Sequence[Memory]) -> None:
        data = self._run("write", base, output, payload={"memories": [asdict(memory) for memory in memories]})
        refused = data.get("refused")
        if refused is not None:
            if not isinstance(refused, dict) or not isinstance(refused.get("number"), int):
                raise self._bad("write", "a refusal without a memory number")
            raise MemoryRefused(self._name, refused["number"], str(refused.get("message", "")))
        if not output.is_file():
            raise self._bad("write", "no output file")

    def read(self, file: Path) -> Dump:
        data = self._run("read", file)
        try:
            memories = tuple(memory_of(item) for item in data["memories"])
            special = {str(name): memory_of(item) for name, item in data["special"].items()}
            model = data["model"]
        except (KeyError, TypeError, AttributeError, ValueError):
            raise self._bad("read", "memories of another shape") from None
        if not isinstance(model, str):
            raise self._bad("read", "no model")
        return Dump(model, memories, special)

    def _bad(self, command: str, what: str) -> ChirpError:
        return ChirpError(f"{self._name} {command} gave unexpected data: {what}")

    def _run(self, command: str, *files: Path, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        with tempfile.TemporaryDirectory(prefix="fleet-chirp-") as tmp:
            result = Path(tmp) / "result.json"
            argv = [str(self._interpreter), "-I", str(SCRIPT), command, str(result)]
            if payload is not None:
                spec = Path(tmp) / "spec.json"
                spec.write_text(json.dumps(payload), encoding="utf-8")
                argv.append(str(spec))
            argv += [str(file.absolute()) for file in files]
            try:
                process = subprocess.run(argv, capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=tmp)
            except FileNotFoundError:
                raise ChirpError(f"{self._name} is not installed: no file {self._interpreter}") from None
            except (OSError, UnicodeDecodeError) as error:
                raise ChirpError(f"{self._name} {command} failed: {error}") from None
            if process.returncode != 0:
                output = process.stderr.strip() or process.stdout.strip() or f"exit status {process.returncode}"
                raise ChirpError(f"{self._name} {command} failed:\n{output}")
            try:
                data = json.loads(result.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                raise self._bad(command, "no data") from None
        if not isinstance(data, dict):
            raise self._bad(command, "no mapping")
        return data
