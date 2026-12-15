# render-chirp Specification

## Purpose

Write the selection as a CHIRP generic CSV for radios that CHIRP imports, within the memory count and name length of the radio.

## Requirements

### Requirement: R6.1 Write the CHIRP CSV
The program SHALL write the CHIRP CSV with the columns of CHIRP's generic CSV, giving the expected rows for repeater, simplex, CTCSS and DCS channels.

Tests: tests/test_chirp.py

#### Scenario: Channel kinds
- **WHEN** the selection has a repeater, a simplex, a CTCSS and a DCS channel
- **THEN** each gives the expected row

#### Scenario: Different tones
- **WHEN** a channel has different TX and RX tones
- **THEN** the row has a cross mode

### Requirement: R6.2 Respect the memory count and the name length
The program SHALL keep to the memory count and the name length of the radio, and SHALL drop a channel beyond the memory count with a reason.

Tests: tests/test_chirp.py, tests/test_selection.py

#### Scenario: Memory limit
- **WHEN** the selection has more channels than the radio has memories
- **THEN** the extra channels are dropped with a reason

### Requirement: R6.3 TStep comes from the profile
The program SHALL take the `TStep` from the profile (default 12.5 kHz) or the channel, and SHALL use a coarser step that CHIRP knows when the profile step does not divide the frequency and the offset.

Tests: tests/test_chirp.py, tests/test_build.py

#### Scenario: Profile step
- **WHEN** a profile step of 5 kHz
- **THEN** the rows carry that step

#### Scenario: Off-grid channel
- **WHEN** a channel is off the profile step
- **THEN** the row carries the next step that fits

### Requirement: R6.4 Skip comes from the scan rules
The program SHALL set `Skip` from the scan-list rules of the profile or from the channel, and SHALL set it only when the profile has scan rules or the channel says so.

Tests: tests/test_chirp.py, tests/test_build.py

#### Scenario: Skipped channel
- **WHEN** a channel that no scan list takes and scan rules exist
- **THEN** the row has `Skip` set unless the channel says otherwise

### Requirement: R6.5 Comment is a note or a site
The program SHALL write the note of the channel, or else its site, as `Comment`, and SHALL NOT write its source id.

Tests: tests/test_chirp.py

#### Scenario: Note and site
- **WHEN** a channel has a site and a note
- **THEN** the comment is the note

#### Scenario: Neither
- **WHEN** a channel has neither
- **THEN** the comment does not hold the source id

### Requirement: R6.6 Refuse what CHIRP cannot carry
The program SHALL refuse a channel that CHIRP cannot carry, and SHALL fail the build with the name of the radio when its own CSV check finds a bad row.

Tests: tests/test_chirp.py

#### Scenario: Bad channel
- **WHEN** a channel is not FM
- **THEN** the render fails with a message

#### Scenario: Bad row
- **WHEN** the CSV check finds a row the radio cannot take
- **THEN** the build fails and names the radio

### Requirement: R6.7 One memory for a repeated channel
The program SHALL write a channel that appears twice in the selection once.

Tests: tests/test_chirp.py

#### Scenario: Listed twice
- **WHEN** a channel is listed twice
- **THEN** the CSV has one memory for it
