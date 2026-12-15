# fetch-snapshot Specification

## Purpose

Read the upstream repeater lists through memory-channels-processor and keep one reproducible snapshot per source in the data root, so that a build can run offline from the snapshot.

## Requirements

### Requirement: R1.1 Read upstream sources through memory-channels-processor
The program SHALL read each upstream source through memory-channels-processor (MCP), pinned in `pyproject.toml`. The first source is `oevsv-repeater-db`; `fleet.yaml` names the others.

Tests: tests/test_fetch.py

#### Scenario: Fetch runs MCP
- **WHEN** `fleet fetch` runs for a source of the fleet
- **THEN** the program calls MCP and writes the snapshot of that source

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

### Requirement: R1.4 The fetch option --offline reads the snapshot
The program SHALL read the existing snapshot of each source, without a call to MCP or the network, when `fleet fetch --offline` is given.

Tests: tests/test_fetch.py

#### Scenario: Offline with a snapshot
- **WHEN** `fleet fetch --offline` runs and the snapshot exists
- **THEN** the program reads the snapshot and does not call MCP

### Requirement: R1.5 A failed fetch keeps the snapshot
The program SHALL keep the existing snapshot of a source whose fetch fails.

Tests: tests/test_fetch.py, tests/test_snapshot.py

#### Scenario: One source fails
- **WHEN** one of two sources fails in MCP
- **THEN** the old snapshot of the failed source stays

#### Scenario: A row cannot be converted
- **WHEN** a row has a frequency that is not a number
- **THEN** the snapshot is not replaced and the error names the callsign

### Requirement: R1.6 MCP gives CSV output
The program SHALL ask MCP for CSV output.

Tests: tests/test_fetch.py

#### Scenario: CSV output
- **WHEN** the program fetches a source
- **THEN** the call to MCP asks for CSV output

### Requirement: R1.7 Offline without a snapshot fails
The program SHALL fail and name the source when `fleet fetch --offline` finds no snapshot for it.

Tests: tests/test_fetch.py

#### Scenario: Offline without a snapshot
- **WHEN** `fleet fetch --offline` runs and the snapshot does not exist
- **THEN** the program fails and says so

### Requirement: R1.8 Select and build read snapshots only
The program SHALL read only the snapshots in the data root when `fleet select` or `fleet build` runs. These commands never fetch. These commands have no `--offline` option.

Tests: no test

#### Scenario: Build with the option
- **WHEN** `fleet build --offline` runs
- **THEN** the program reports a usage error

### Requirement: R1.9 A failed fetch does not stop the other sources
The program SHALL go on with the other sources when a fetch of one source fails.

Tests: tests/test_fetch.py

#### Scenario: One source fails
- **WHEN** one of two sources fails in MCP
- **THEN** the other source is written

### Requirement: R1.10 A failed fetch exits with status 1
The program SHALL exit with status 1 when a fetch of any source fails.

Tests: tests/test_fetch.py

#### Scenario: One source fails
- **WHEN** one of two sources fails in MCP
- **THEN** the exit status is 1
