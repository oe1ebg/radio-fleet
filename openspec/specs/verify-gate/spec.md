# verify-gate Specification

## Purpose

Check every output of a build with the tool or check of its format, and fail the build for a radio whose check fails.

## Requirements

### Requirement: R10.1 Every output is checked
The program SHALL run the check of each output in `fleet build`: `dmrconf verify` for qdmr, `jayt check` for jayt, the read-back of the written file for chirp-image, the post-check of the import for the Hytera tool, and the CSV row and column checks for CHIRP and FT5D.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_chirp_image.py, tests/test_hytera.py, tests/test_chirp.py, tests/test_ft5d.py

#### Scenario: qdmr output
- **WHEN** a qdmr radio is built
- **THEN** `dmrconf verify` runs with the radio and the file

#### Scenario: CSV output
- **WHEN** a CHIRP radio is built
- **THEN** the CSV check runs on the file before it is kept

#### Scenario: Read-back
- **WHEN** a chirp-image radio is built
- **THEN** CHIRP opens the written file again in a new call, every memory must read back as written, and only a file that passes is copied to `build/<radio>/`

### Requirement: R10.2 A failed check fails the build
The program SHALL fail the build for a radio whose check fails.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_hytera.py, tests/test_ft5d.py

#### Scenario: Failing fake check
- **WHEN** a fake check fails
- **THEN** the build for that radio fails

### Requirement: R10.3 A verified file only
The program SHALL write the output of a radio to `build/<radio>/` only after its check has passed.

Tests: tests/test_build.py, tests/test_build_jayt.py

#### Scenario: Passing check
- **WHEN** the check passes
- **THEN** the file is in `build/<radio>/`

### Requirement: R10.4 The dmrconf adapter gives the message without colours
The program SHALL give the message of `dmrconf` without colours when it refuses a file.

Tests: tests/test_dmrconf.py

#### Scenario: Refusal
- **WHEN** `dmrconf verify` prints a message and fails
- **THEN** the error holds the message without colours

### Requirement: R10.5 A failed check gives a non-zero status
The program SHALL exit with a non-zero status when the check of a radio fails.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_chirp_image.py, tests/test_hytera.py, tests/test_ft5d.py

#### Scenario: Failing fake check
- **WHEN** a fake check fails
- **THEN** the exit status is 1

### Requirement: R10.6 A failed check names the radio and the message
The program SHALL name the radio and the message of the tool when a check fails.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_chirp_image.py, tests/test_hytera.py, tests/test_ft5d.py

#### Scenario: Failing fake check
- **WHEN** a fake check fails
- **THEN** the message names the radio and the message of the check

### Requirement: R10.7 A failed check leaves no output
The program SHALL NOT leave the output of a radio whose check fails.

Tests: tests/test_build.py, tests/test_build_jayt.py, tests/test_chirp_image.py, tests/test_hytera.py, tests/test_ft5d.py

#### Scenario: Failing fake check
- **WHEN** a fake check fails
- **THEN** the output of that radio is removed

### Requirement: R10.8 The dmrconf adapter gives the exit status
The program SHALL give the exit status of `dmrconf` when it refuses a file and says nothing.

Tests: tests/test_dmrconf.py

#### Scenario: Silent refusal
- **WHEN** `dmrconf verify` fails without a message
- **THEN** the error holds the exit status

### Requirement: R10.9 A missing dmrconf is reported
The program SHALL report `not installed` when `dmrconf` is missing.

Tests: tests/test_dmrconf.py

#### Scenario: Missing
- **WHEN** `dmrconf` is not installed
- **THEN** the error says so
