# render-hytera Specification

## Purpose

Edit the channels, contacts, RX group lists and zones of a Hytera codeplug through the owner's Hytera tool, which is configured in the data root and never named here.

## Requirements

### Requirement: R9.1 The Hytera tool is configured
The program SHALL call the Hytera tool only through the command lines of `tools.hytera` in the data-root `fleet.yaml`.

Tests: tests/test_hytera.py

#### Scenario: Placeholders
- **WHEN** the adapter runs a command line
- **THEN** it fills the placeholders with absolute paths and runs in the data root

### Requirement: R9.2 Export, edit, import
The program SHALL export the base to a YAML document, edit it and import it to rebuild the file with the secrets of the base and the defaults of the factory file.

Tests: tests/test_hytera.py

#### Scenario: Build
- **WHEN** the build runs with a fake tool
- **THEN** it exports, edits and imports

### Requirement: R9.3 Edit digital and analog channels, contacts, groups and zones
The program SHALL edit the digital and analog channels, the contacts, the RX group lists and the zones of the document.

Tests: tests/test_hytera.py

#### Scenario: Edited tables
- **WHEN** the render runs
- **THEN** the channel, contact, group and zone tables hold the selection

### Requirement: R9.4 Channel names are unique per mode
The program SHALL end the name of the second channel of one mode with the same name in ` 2`, the third in ` 3` and so on, cut to the name length.

Tests: tests/test_hytera.py

#### Scenario: Two DMR repeaters of one callsign
- **WHEN** two DMR channels have one name
- **THEN** the second ends in ` 2`

#### Scenario: Cut to make room
- **WHEN** a name is at the name length
- **THEN** it is cut so that the number fits

### Requirement: R9.5 Contact names are cut to the name length
The program SHALL cut the name of a new contact to the name length.

Tests: tests/test_hytera.py, tests/test_contacts.py

#### Scenario: Long talkgroup name
- **WHEN** a talkgroup name is longer than the name length
- **THEN** the contact has the cut name

### Requirement: R9.9 A name taken by another number is refused
The program SHALL refuse a name that a base contact has with another number.

Tests: tests/test_contacts.py

#### Scenario: Same name, other number
- **WHEN** a base contact has the name of a new contact and another number
- **THEN** the render is refused with a message that the name is not that private call

### Requirement: R9.6 No secret is written
The program SHALL NOT write a secret of a base file to a committed file, to a `build/` log or to the terminal.

Tests: tests/test_hytera.py

#### Scenario: Build output
- **WHEN** a build runs and fails
- **THEN** no message, log or file of the build holds a secret

### Requirement: R9.7 A tool failure is reported
The program SHALL fail with the message of the tool when it fails.

Tests: tests/test_hytera.py

#### Scenario: Tool fails
- **WHEN** the tool exits with an error
- **THEN** the build fails with the message of the tool

### Requirement: R9.8 Refuse an export that is not a codeplug
The program SHALL refuse an export that is not a codeplug document.

Tests: tests/test_hytera.py

#### Scenario: Bad export
- **WHEN** the export has no channel tables
- **THEN** the render is refused

### Requirement: R9.10 The base path is not written to a committed file
The program SHALL NOT write the path of a base file to a committed file or to the change report. The terminal may show it in `no file <path>` when a named file is missing (R13.5).

Tests: tests/test_hytera.py, tests/test_changes.py

#### Scenario: Report
- **WHEN** the change report is written
- **THEN** it holds no base path

### Requirement: R9.11 The tool is not named in the repository
The program SHALL NOT name the Hytera tool or its scripts in the repository.

Tests: tests/test_hytera.py

#### Scenario: The example fleet
- **WHEN** the example `fleet.yaml` is read
- **THEN** it names no Hytera file

### Requirement: R9.12 Only a checked file is kept
The program SHALL keep only a file that the post-check of the import passed.

Tests: tests/test_hytera.py

#### Scenario: Failing post-check
- **WHEN** the import's post-check fails
- **THEN** the build fails, names the radio and removes its output

### Requirement: R9.13 Other tables stay unchanged
The program SHALL leave every table of the document unchanged that it does not edit.

Tests: tests/test_hytera.py

#### Scenario: Other tables
- **WHEN** the render runs
- **THEN** everything else is equal to the export

### Requirement: R9.14 A cut contact name that is taken ends in the number
The program SHALL end a contact name that it had to cut in the number of the contact when another contact has the cut name.

Tests: tests/test_hytera.py, tests/test_contacts.py

#### Scenario: Cut name is taken
- **WHEN** another contact has the cut name
- **THEN** the new contact ends in its number

### Requirement: R9.15 A contact with another number is not reused
The program SHALL NOT reuse a base contact that has the name of a new contact with another number.

Tests: tests/test_contacts.py

#### Scenario: Same name, other number
- **WHEN** a base contact has the name of a new contact and another number
- **THEN** the render does not reuse that contact

### Requirement: R9.16 A missing tool is reported
The program SHALL say that it cannot run the tool when the tool is missing.

Tests: tests/test_hytera.py

#### Scenario: Missing tool
- **WHEN** the tool is not installed
- **THEN** the message says that it cannot run it

### Requirement: R9.17 Refuse a channel the file cannot take
The program SHALL refuse a channel that the file cannot take.

Tests: tests/test_hytera.py

#### Scenario: Bad channel
- **WHEN** a channel has a value that the file cannot take
- **THEN** the render is refused
