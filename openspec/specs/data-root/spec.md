# data-root Specification

## Purpose

Keep all of the owner's data in one directory, the data root, that the commands find by a fixed order, with synthetic example data in this repository.

## Requirements

### Requirement: R13.1 The data root is one directory
The program SHALL take the owner's data from one directory with `fleet.yaml`, `sources/`, `snapshots/`, `bases/`, `applied.yaml` and `build/`.

Tests: tests/test_select_cli.py

#### Scenario: Example data root
- **WHEN** `examples/` is used as the data root
- **THEN** `fleet select` loads it

### Requirement: R13.2 Where the data root comes from
The program SHALL take the data root from `--data`, else from `FLEET_DATA`, else from the current directory.

Tests: tests/test_select_cli.py

#### Scenario: From another directory
- **WHEN** `fleet select --data examples --radio R` runs elsewhere
- **THEN** it gives the same output as `fleet select --radio R` in `examples/`

#### Scenario: Environment
- **WHEN** `FLEET_DATA` is set and `--data` is given
- **THEN** `--data` wins

### Requirement: R13.3 Single path options win
The program SHALL let `--fleet`, `--sources` and `--snapshots` win over the data root for their own path.

Tests: tests/test_select_cli.py

#### Scenario: Own sources
- **WHEN** `--sources` names a directory
- **THEN** the program reads the sources there

### Requirement: R13.4 Paths are relative to the data root
The program SHALL read the paths in `fleet.yaml` (bases, tool paths) relative to the data root.

Tests: tests/test_build_jayt.py, tests/test_hytera.py

#### Scenario: Jayt path
- **WHEN** `fleet.yaml` gives a jayt path
- **THEN** it is read relative to the data root

#### Scenario: Tool commands
- **WHEN** a Hytera command is run
- **THEN** it runs in the data root

### Requirement: R13.5 A named file must exist
The program SHALL fail with the file name when `fleet.yaml` names an own list, a base, a factory file or a template that does not exist, and SHALL NOT skip it.

Tests: tests/test_select_cli.py, tests/test_selection.py

#### Scenario: Missing own list
- **WHEN** an own list is named but missing
- **THEN** the command fails with its file name

#### Scenario: Missing base
- **WHEN** a base is named but missing
- **THEN** the command fails with its path in `fleet.yaml`

### Requirement: R13.6 The repository has only synthetic data
The program SHALL come with synthetic example data in `examples/` and SHALL NOT hold the owner's real data.

Tests: tests/test_select_cli.py, tests/test_hytera.py

#### Scenario: Example fleet
- **WHEN** the example `fleet.yaml` is read
- **THEN** it names every radio of the table and no Hytera file
