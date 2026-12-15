# fetch-snapshot Specification

## Purpose

Read the upstream repeater lists through memory-channels-processor and keep one reproducible snapshot per source in the data root, so that a build can run offline from the snapshot.

## Requirements

### Requirement: R1.1 Read upstream sources through memory-channels-processor
The program SHALL read each upstream source through memory-channels-processor (MCP), pinned in `pyproject.toml`, and SHALL ask it for CSV output. The first source is `oevsv-repeater-db`; `fleet.yaml` names the others.

Tests: tests/test_fetch.py

#### Scenario: Fetch runs MCP with CSV output
- **WHEN** `fleet fetch` runs for a source of the fleet
- **THEN** the program calls MCP with its CSV output and writes the snapshot of that source

#### Scenario: MCP is not installed
- **WHEN** `fleet fetch` runs and MCP is not found
- **THEN** the program reports a missing tool and exits with status 1

### Requirement: R1.2 Write one snapshot per source
The program SHALL write one snapshot per source to `snapshots/<source>.csv` in the data root, sorted by callsign and then by frequency as a number, with a fixed column order.

Tests: tests/test_snapshot.py, tests/test_fetch.py

#### Scenario: Rows sort by frequency as a number
- **WHEN** two rows of one callsign have the frequencies 70.9 and 145.6
- **THEN** the 70.9 row comes before the 145.6 row

#### Scenario: One snapshot per source
- **WHEN** the fleet has two sources
- **THEN** `snapshots/` holds one CSV file for each

### Requirement: R1.3 Byte-identical snapshots
The program SHALL give byte-identical snapshot files when two fetches read the same data.

Tests: tests/test_snapshot.py

#### Scenario: Same data twice
- **WHEN** two fetches read the same rows
- **THEN** the two snapshot files are byte-identical

#### Scenario: Input order does not matter
- **WHEN** rows with equal callsign and frequency arrive in a different order
- **THEN** the snapshot file is the same

### Requirement: R1.4 Offline build from the snapshot
The program SHALL build from the snapshot without network when `--offline` is given, and SHALL fail when the snapshot does not exist.

Tests: tests/test_fetch.py

#### Scenario: Offline with a snapshot
- **WHEN** `fleet fetch --offline` runs and the snapshot exists
- **THEN** the program reads the snapshot and does not call MCP

#### Scenario: Offline without a snapshot
- **WHEN** `fleet fetch --offline` runs and the snapshot does not exist
- **THEN** the program fails and says so

### Requirement: R1.5 A failed fetch keeps the snapshot
The program SHALL keep the existing snapshot of a source whose fetch fails, SHALL go on with the other sources and SHALL exit with status 1.

Tests: tests/test_fetch.py, tests/test_snapshot.py

#### Scenario: One source fails
- **WHEN** one of two sources fails in MCP
- **THEN** the other source is written, the old snapshot of the failed source stays and the exit status is 1

#### Scenario: A row cannot be converted
- **WHEN** a row has a frequency that is not a number
- **THEN** the snapshot is not replaced and the error names the callsign
