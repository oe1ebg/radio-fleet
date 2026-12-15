# render-jayt Specification

## Purpose

Edit the channels of the radio document of the FT-3185 and the FTX-1 through the jayt CLI, and check the result with jayt.

## Requirements

### Requirement: R8.1 The jayt adapter has three calls
The program SHALL call the jayt CLI through one adapter with `export`, `import` and `check`.

Tests: tests/test_jayt.py, tests/test_build_jayt.py

#### Scenario: Arguments
- **WHEN** the adapter runs each call
- **THEN** it gives the expected arguments (`export FILE --format yaml -o DOC`, import with a template, `check FILE`)

### Requirement: R8.2 Edit the channel part
The program SHALL edit the channels of the radio document and keep all other keys of the document.

Tests: tests/test_build_jayt.py

#### Scenario: Fake jayt
- **WHEN** the build runs with a fake jayt
- **THEN** the channels are edited and the output is the checked file

#### Scenario: Other keys stay
- **WHEN** the exported document has keys outside the channels
- **THEN** the written document holds them unchanged

### Requirement: R8.3 FTX-1 takes no power key in the profile
The program SHALL refuse a power key in an FTX-1 profile. A channel's power level is not written and not recorded.

Tests: tests/test_build_jayt.py

#### Scenario: Profile with power
- **WHEN** an FTX-1 profile has a power
- **THEN** the build fails

#### Scenario: Channel with power
- **WHEN** an FTX-1 channel has the power level Max, High, Low or Min
- **THEN** the build succeeds and the output has no power for it

### Requirement: R8.4 FTX-1 carries FM and C4FM
The program SHALL write FM and C4FM channels for an FTX-1.

Tests: tests/test_build_jayt.py

#### Scenario: FM and C4FM
- **WHEN** an FTX-1 selection has an FM and a C4FM channel
- **THEN** the document holds both

### Requirement: R8.5 A missing jayt command stops after the document
The program SHALL stop after it writes the radio document when jayt lacks a command or an option that the build needs.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Import missing
- **WHEN** jayt has no import command
- **THEN** the document is kept and the build stops

### Requirement: R8.6 A tool refusal fails the build
The program SHALL fail the build with the name of the radio and the message of jayt when jayt refuses the file.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Check fails
- **WHEN** `jayt check` fails
- **THEN** the build fails and names the radio

### Requirement: R8.7 The path and the commit of jayt are in fleet.yaml
The program SHALL read the path and the commit of jayt from `fleet.yaml`.

Tests: tests/test_build_jayt.py

#### Scenario: Path and commit
- **WHEN** `fleet.yaml` gives a jayt path and a commit
- **THEN** the path is relative to the data root and the commit is checked

### Requirement: R8.8 The checked file is written after the check
The program SHALL write the checked file only after the check passes.

Tests: tests/test_build_jayt.py

#### Scenario: Check passes
- **WHEN** `jayt check` passes
- **THEN** the output is the checked file

### Requirement: R8.9 Import and check use the right arguments
The program SHALL call import with the template of the base and check with the file that import wrote.

Tests: tests/test_jayt.py, tests/test_build_jayt.py

#### Scenario: Fake jayt
- **WHEN** the build runs with a fake jayt
- **THEN** import and check are called with the expected arguments

### Requirement: R8.10 An FTX-1 zone is reported as dropped
The program SHALL report each zone of an FTX-1 selection as dropped.

Tests: tests/test_build_jayt.py

#### Scenario: Zones
- **WHEN** an FTX-1 selection has zones
- **THEN** each zone is reported as dropped

### Requirement: R8.11 A mode the FTX-1 cannot carry is dropped
The program SHALL drop a channel of another mode than FM and C4FM for an FTX-1 with the reason.

Tests: tests/test_build_jayt.py

#### Scenario: Other mode
- **WHEN** a DMR channel is selected for an FTX-1
- **THEN** it is dropped with a reason

### Requirement: R8.12 A gap is named
The program SHALL report the gap, naming the command or the option, when jayt lacks it.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Import missing
- **WHEN** jayt has no import command
- **THEN** the build names the gap

### Requirement: R8.13 A refused build leaves no output
The program SHALL remove the output of a build that jayt refuses.

Tests: tests/test_build_jayt.py

#### Scenario: Check fails
- **WHEN** `jayt check` fails
- **THEN** the build leaves no output
