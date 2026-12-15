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

### Requirement: R6.2 Respect the memory count
The program SHALL drop a channel beyond the memory count of the radio with a reason. The selection drops it. A name longer than the name length is cut by the selection, not dropped (R4.18).

Tests: tests/test_chirp.py, tests/test_selection.py

#### Scenario: Memory limit
- **WHEN** the selection has more channels than the radio has memories
- **THEN** the extra channels are dropped with a reason

### Requirement: R6.3 TStep comes from the channel or the profile
The program SHALL take the `TStep` from the step of the channel, or else from the step of the profile (default 12.5 kHz) when the frequency and the offset are on it.

Tests: tests/test_chirp.py, tests/test_build.py

#### Scenario: Profile step
- **WHEN** a profile step of 5 kHz and a channel on that step
- **THEN** the rows carry that step

#### Scenario: Channel off its own step
- **WHEN** a channel gives a step that its frequency or offset is not on
- **THEN** the render fails and names the channel

### Requirement: R6.4 Skip comes from the channel or the scan rules
The program SHALL set `Skip` from the `skip` of the channel, or else from the scan-list rules of the profile when it has them.

Tests: tests/test_chirp.py, tests/test_build.py

#### Scenario: Skipped channel
- **WHEN** a channel that no scan list takes and scan rules exist
- **THEN** the row has `Skip` set unless the channel says otherwise

### Requirement: R6.5 Comment is a note or a site
The program SHALL write the note of the channel, or else its site, as `Comment`.

Tests: tests/test_chirp.py

#### Scenario: Note and site
- **WHEN** a channel has a site and a note
- **THEN** the comment is the note

### Requirement: R6.6 Refuse what CHIRP cannot carry
The program SHALL refuse a channel that CHIRP cannot carry.

Tests: tests/test_chirp.py

#### Scenario: Bad channel
- **WHEN** a channel is not FM
- **THEN** the render fails with a message

### Requirement: R6.7 One memory for a repeated channel
The program SHALL write a channel that appears twice in the selection once.

Tests: tests/test_chirp.py

#### Scenario: Listed twice
- **WHEN** a channel is listed twice
- **THEN** the CSV has one memory for it

### Requirement: R6.8 An off-grid channel gets the coarsest step that fits
The program SHALL use the coarsest of 12.5, 6.25, 5 and 2.5 kHz on which the frequency and the offset lie when the channel gives no step and the profile step does not fit. With the default step of 12.5 kHz the result is always finer, for example 6.25 kHz for a PMR channel.

Tests: tests/test_chirp.py, tests/test_build.py

#### Scenario: Off-grid channel
- **WHEN** a channel without a step is off the profile step of 12.5 kHz but on 6.25 kHz
- **THEN** the row carries 6.25 kHz

#### Scenario: On no step
- **WHEN** a channel is on none of the four steps
- **THEN** the render fails and names the channel

### Requirement: R6.9 Skip is not set without a reason
The program SHALL NOT set `Skip` when the channel does not say so and the profile has no scan-list rules.

Tests: tests/test_chirp.py

#### Scenario: No scan rules
- **WHEN** the profile has no scan-list rules and the channel has no `skip`
- **THEN** the row has no `Skip`

### Requirement: R6.10 The source id is not a comment
The program SHALL NOT write the source id of a channel as `Comment`.

Tests: tests/test_chirp.py

#### Scenario: Neither note nor site
- **WHEN** a channel has neither a note nor a site
- **THEN** the comment does not hold the source id

### Requirement: R6.11 A bad row fails the build
The program SHALL fail the build with the name of the radio when its own CSV check finds a bad row.

Tests: tests/test_chirp.py

#### Scenario: Bad row
- **WHEN** the CSV check finds a row the radio cannot take
- **THEN** the build fails and names the radio
