"""Runs inside the CHIRP install's Python, never in radio-fleet's own process (R8, R10).

`python -I chirp_script.py COMMAND RESULT [SPEC] FILE...` with the commands `features FILE`, `read FILE` and
`write SPEC BASE OUTPUT`. The result is JSON in the file RESULT; what a driver prints is sent to standard error.
The script uses CHIRP's file API only: it builds a radio from a file and never passes a port or a pipe to a
driver (G1). It does not import radio_fleet.
"""

from __future__ import annotations

import importlib
import json
import shutil
import sys
from typing import Any

_FEATURES = (
    "valid_modes",
    "valid_tmodes",
    "valid_cross_modes",
    "valid_tones",
    "valid_dtcs_codes",
    "valid_duplexes",
    "valid_power_levels",
    "valid_tuning_steps",
    "valid_skips",
    "valid_bands",
    "valid_characters",
    "valid_name_length",
    "memory_bounds",
    "has_tuning_step",
    "has_sub_devices",
    "valid_special_chans",
)
_MEMORY = (
    "number",
    "name",
    "freq",
    "duplex",
    "offset",
    "mode",
    "tmode",
    "rtone",
    "ctone",
    "dtcs",
    "rx_dtcs",
    "cross_mode",
    "dtcs_polarity",
    "tuning_step",
    "skip",
    "empty",
)


def _plain(value: Any) -> Any:
    if isinstance(value, (set, frozenset)):
        return sorted((_plain(item) for item in value), key=str)
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    return str(value)


def _open(file: str) -> Any:
    directory = importlib.import_module("chirp.directory")
    directory.import_drivers()
    return directory.get_radio_by_image(file)


def _features(radio: Any) -> dict[str, Any]:
    features = radio.get_features()
    return {key: _plain(getattr(features, key, None)) for key in _FEATURES}


def _memory(radio: Any, number: Any) -> dict[str, Any]:
    memory = radio.get_memory(number)
    data = {key: _plain(getattr(memory, key, None)) for key in _MEMORY}
    power = getattr(memory, "power", None)
    data["power"] = None if power is None else str(power)
    return data


def _bounds(radio: Any) -> tuple[int, int]:
    low, high = radio.get_features().memory_bounds
    return int(low), int(high)


def features(result: str, file: str) -> dict[str, Any]:
    radio = _open(file)
    return {"model": str(radio.MODEL), "features": _features(radio)}


def read(result: str, file: str) -> dict[str, Any]:
    radio = _open(file)
    low, high = _bounds(radio)
    special = list(getattr(radio.get_features(), "valid_special_chans", None) or [])
    return {
        "model": str(radio.MODEL),
        "memories": [_memory(radio, number) for number in range(low, high + 1)],
        "special": {str(name): _memory(radio, name) for name in special},
    }


def write(result: str, spec: str, base: str, output: str) -> dict[str, Any]:
    chirp_common = importlib.import_module("chirp.chirp_common")
    with open(spec, encoding="utf-8") as stream:
        memories = json.load(stream)["memories"]
    shutil.copyfile(base, output)
    radio = _open(output)
    low, high = _bounds(radio)
    levels = {str(level): level for level in radio.get_features().valid_power_levels or []}
    if len(memories) > high - low + 1:
        return {"refused": {"number": high + 1, "message": "more memories than the driver holds"}}
    for number in range(low, high + 1):
        index = number - low
        memory = chirp_common.Memory(number)
        if index >= len(memories):
            memory.empty = True
        else:
            data = memories[index]
            for key in _MEMORY:
                if key in data and key not in ("number", "empty") and data[key] is not None:
                    setattr(memory, key, data[key])
            if data.get("power") is not None:
                memory.power = levels[data["power"]]
        try:
            radio.set_memory(memory)
        except Exception as error:
            return {"refused": {"number": number, "message": str(error)}}
    radio.save_mmap(output)
    return {}


def main(argv: list[str]) -> int:
    real_stdout, sys.stdout = sys.stdout, sys.stderr
    try:
        command, result, *rest = argv
        handlers: dict[str, Any] = {"features": features, "read": read, "write": write}
        data = handlers[command](result, *rest)
        with open(result, "w", encoding="utf-8") as stream:
            json.dump(data, stream)
    except ImportError as error:
        print(f"CHIRP cannot be imported: {error}", file=sys.stderr)
        return 2
    except Exception as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 1
    finally:
        sys.stdout = real_stdout
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
