# channel-model Specification

## Purpose

Describe every channel of every source in one canonical model, and say how snapshot rows become channels and how receive-only channels are handled.

## Requirements

### Requirement: R2.1 One canonical channel model
The program SHALL describe every channel in one canonical model with name, RX and TX frequency in Hz, mode (FM, DMR, C4FM or D-STAR), FM tones (CTCSS or DCS, TX and RX), bandwidth, DMR color code, time slot, TX talkgroup, RX group list, power, tags and source.

Tests: tests/test_sources.py, tests/test_snapshot.py

#### Scenario: Every key of an own list is read
- **WHEN** an own list gives a channel with each key of the model
- **THEN** the channel holds every value in its own field

### Requirement: R2.2 Convert snapshot rows
The program SHALL convert a snapshot row into channels, and SHALL take the snapshot's TX frequency and TX tone as what the radio transmits.

Tests: tests/test_snapshot.py

#### Scenario: FM repeater row
- **WHEN** a snapshot row describes an FM repeater
- **THEN** the program gives one FM channel with the expected frequencies and tones

#### Scenario: DMR repeater row
- **WHEN** a snapshot row describes a DMR repeater
- **THEN** the program gives one DMR channel with its color code

#### Scenario: Several modes in one row
- **WHEN** a row names two modes
- **THEN** the program gives one channel per mode, with tones on the FM channel only

### Requirement: R2.3 DCS wins over CTCSS
The program SHALL take the DCS code as the tone of a side when a row gives both a CTCSS tone and a DCS code on that side.

Tests: tests/test_snapshot.py

#### Scenario: Both tones on one side
- **WHEN** a row gives a CTCSS tone and a DCS code for TX
- **THEN** the channel carries the DCS code

### Requirement: R2.4 Receive-only channels
The program SHALL check only the RX frequency of a receive-only channel against the bands of a radio.

Tests: tests/test_selection.py

#### Scenario: Receive-only outside the TX bands
- **WHEN** a receive-only channel lies outside every TX band but inside an RX band
- **THEN** the selection keeps the channel

### Requirement: R2.5 Receive-only output cannot transmit
The program SHALL write a receive-only channel so that the radio cannot transmit on it, and SHALL drop it with a reason when the renderer of the radio cannot write such a channel.

Tests: tests/test_render_channel_data.py, tests/test_selection.py

#### Scenario: qdmr and CHIRP write it
- **WHEN** a radio with the qdmr or CHIRP renderer selects a receive-only channel
- **THEN** the output cannot transmit on it

#### Scenario: Another renderer drops it
- **WHEN** a radio with another renderer selects a receive-only channel
- **THEN** the channel is dropped and the reason says that the renderer cannot write a channel that never transmits
