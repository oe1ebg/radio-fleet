# render-jayt Specification

## Purpose

Edit the channels of the radio document of the FT-3185 and the FTX-1 through the jayt CLI, and check the result with jayt.

## Requirements

### Requirement: R8.1 The jayt adapter has three calls
The program SHALL call the jayt CLI through one adapter with `export`, `import` and `check`, and SHALL read the path and the commit of jayt from `fleet.yaml`.

Tests: tests/test_jayt.py, tests/test_build_jayt.py

#### Scenario: Arguments
- **WHEN** the adapter runs each call
- **THEN** it gives the expected arguments (`export FILE --format yaml -o DOC`, import with a template, `check FILE`)

#### Scenario: Path and commit
- **WHEN** `fleet.yaml` gives a jayt path and a commit
- **THEN** the path is relative to the data root and the commit is checked

### Requirement: R8.2 Edit the channel part
The program SHALL edit the channels of the radio document, call import and check with the right arguments, and SHALL write the checked file only after the check passes.

Tests: tests/test_build_jayt.py

#### Scenario: Fake jayt
- **WHEN** the build runs with a fake jayt
- **THEN** the channels are edited, import and check are called and the output is the checked file

### Requirement: R8.3 FTX-1 has no power and no zones
The program SHALL refuse a power key for an FTX-1 profile or channel, and SHALL report each zone of an FTX-1 profile as dropped.

Tests: tests/test_build_jayt.py

#### Scenario: Profile with power
- **WHEN** an FTX-1 profile has a power
- **THEN** the build fails

#### Scenario: Zones
- **WHEN** an FTX-1 selection has zones
- **THEN** each zone is reported as dropped

### Requirement: R8.4 FTX-1 carries FM and C4FM
The program SHALL write FM and C4FM channels for an FTX-1, and SHALL drop a channel of another mode with the reason.

Tests: tests/test_build_jayt.py

#### Scenario: Other mode
- **WHEN** a DMR channel is selected for an FTX-1
- **THEN** it is dropped with a reason

### Requirement: R8.5 A missing jayt command is reported
The program SHALL stop after it writes the radio document, and SHALL report the gap, when jayt lacks a command or an option that the build needs.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Import missing
- **WHEN** jayt has no import command
- **THEN** the document is kept and the build names the gap

### Requirement: R8.6 A tool refusal fails the build
The program SHALL fail the build with the name of the radio and the message of jayt when jayt refuses the file, and SHALL remove the output.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Check fails
- **WHEN** `jayt check` fails
- **THEN** the build fails, names the radio and leaves no output
