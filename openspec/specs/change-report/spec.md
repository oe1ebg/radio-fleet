# change-report Specification

## Purpose

Tell the owner what changed per radio since the build that is in the radio now: channels added, removed and changed, drops and overrides.

## Requirements

### Requirement: R11.1 One report for all radios
The program SHALL write `build/CHANGES.md` with a section for every radio of the fleet, with the channels added, removed and changed, the drops with their reasons and the overrides applied.

Tests: tests/test_changes.py

#### Scenario: Before and after
- **WHEN** a synthetic before and after pair is built
- **THEN** the report lists the expected additions, removals, changes and drops

### Requirement: R11.2 Compare with the last applied build
The program SHALL compare a build with the last applied build of the radio, and with nothing when the radio has no applied build.

Tests: tests/test_changes.py

#### Scenario: First build
- **WHEN** the radio was never applied
- **THEN** the report compares against nothing

#### Scenario: After applied
- **WHEN** the owner recorded a build as applied and the data did not change
- **THEN** a rebuild reports no change

### Requirement: R11.3 Channels are compared by name and field
The program SHALL compare channels by name and by every field that the radio holds.

Tests: tests/test_changes.py

#### Scenario: Field change
- **WHEN** a channel changes its tone
- **THEN** the report gives the field with its old and new value

### Requirement: R11.4 A radio that was not built says so
The program SHALL say in the report that a radio is not built when its build failed or never ran.

Tests: tests/test_changes.py

#### Scenario: Failed build
- **WHEN** a radio's build failed
- **THEN** its section says `Not built.`

### Requirement: R11.5 An unreadable record is reported
The program SHALL report an unreadable build record for its radio.

Tests: tests/test_changes.py

#### Scenario: Broken record
- **WHEN** one build record is unreadable
- **THEN** the report names it

### Requirement: R11.6 A report error does not hide the build
The program SHALL give the result of the build even when the report cannot be written.

Tests: tests/test_changes.py

#### Scenario: Read-only report
- **WHEN** `build/CHANGES.md` cannot be written
- **THEN** the build result is still shown

### Requirement: R11.7 The report holds no base path
The program SHALL NOT write the path of a base file to the report.

Tests: tests/test_changes.py

#### Scenario: Every renderer
- **WHEN** the report covers every renderer
- **THEN** no base path appears

### Requirement: R11.8 Channels of a repeated name are told apart
The program SHALL tell the channels of a repeated name apart by their mode and their order.

Tests: tests/test_changes.py

#### Scenario: Several modes
- **WHEN** a repeater has two modes under one name
- **THEN** the report tells them apart

### Requirement: R11.9 An unreadable record does not hide the others
The program SHALL go on with the other radios when a build record is unreadable.

Tests: tests/test_changes.py

#### Scenario: Broken record
- **WHEN** one build record is unreadable
- **THEN** the report still covers the other radios
