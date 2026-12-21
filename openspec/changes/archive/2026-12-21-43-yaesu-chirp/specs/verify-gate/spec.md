## MODIFIED Requirements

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
