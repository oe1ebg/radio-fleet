# verify-gate Specification

## Purpose

Check every output of a build with the tool or check of its format, and fail the build for a radio whose check fails.

## Requirements

### Requirement: R10.1 Every output is checked
The program SHALL run the check of each output in `fleet build`: `dmrconf verify` for qdmr, `jayt check` for jayt, the post-check of the import for the Hytera tool, and the CSV row and column checks for CHIRP and FT5D.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_hytera.py, tests/test_chirp.py, tests/test_ft5d.py

#### Scenario: qdmr output
- **WHEN** a qdmr radio is built
- **THEN** `dmrconf verify` runs with the radio and the file

#### Scenario: CSV output
- **WHEN** a CHIRP radio is built
- **THEN** the CSV check runs on the file before it is kept

### Requirement: R10.2 A failed check fails the build
The program SHALL fail the build for a radio whose check fails, SHALL exit with a non-zero status, SHALL name the radio and the message of the tool, and SHALL NOT leave the output of that radio.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_hytera.py, tests/test_ft5d.py

#### Scenario: Failing fake check
- **WHEN** a fake check fails
- **THEN** the exit status is 1, the message names the radio and its output is removed

### Requirement: R10.3 A verified file only
The program SHALL write the output of a radio to `build/<radio>/` only after its check has passed.

Tests: tests/test_build.py, tests/test_build_jayt.py

#### Scenario: Passing check
- **WHEN** the check passes
- **THEN** the file is in `build/<radio>/`

### Requirement: R10.4 The dmrconf adapter reports the refusal
The program SHALL give the message of `dmrconf` without colours when it refuses a file, the exit status when it says nothing, and `not installed` when `dmrconf` is missing.

Tests: tests/test_dmrconf.py

#### Scenario: Refusal
- **WHEN** `dmrconf verify` prints a message and fails
- **THEN** the error holds the message without colours

#### Scenario: Missing
- **WHEN** `dmrconf` is not installed
- **THEN** the error says so
