# radio-profiles Specification

## Purpose

Describe each radio in `fleet.yaml` (renderer, capability, region, rules, power, naming) and select the channels that each radio can carry, with the reason for every drop.

## Requirements

### Requirement: R4.1 Every radio has a profile
The program SHALL read `fleet.yaml` of the data root, which names every radio with its renderer, its base file, its capability, its region, its own lists, its zone and scan-list rules and its power.

Tests: tests/test_select_cli.py, tests/test_selection.py

#### Scenario: The example fleet loads
- **WHEN** the example data root is loaded
- **THEN** it names every radio of the table in SPEC.md

#### Scenario: Invalid fleet file
- **WHEN** `fleet.yaml` has an invalid value
- **THEN** the program refuses it and names its place

### Requirement: R4.2 The capability has bands and limits
The program SHALL read the capability of a radio as bands with RX and TX limits, modes, the channel limit, the name length and optional limits of zones and scan lists, and SHALL treat a zone or scan-list limit that is not given as no limit.

Tests: tests/test_selection.py

#### Scenario: Without zone limits
- **WHEN** a profile gives no zone or scan-list limit
- **THEN** the selection keeps all its zones and scan lists

### Requirement: R4.3 A region picks the upstream channels
The program SHALL give a radio the upstream channels of its region, which is a locator with a maximum distance or a list of callsign prefixes, optionally different for a mode, minus the callsigns that it excludes.

Tests: tests/test_selection.py

#### Scenario: Distance
- **WHEN** a channel lies beyond the maximum distance
- **THEN** the selection drops it and the reason gives the distance

#### Scenario: Excluded callsign
- **WHEN** a profile excludes a callsign with a reason
- **THEN** the selection drops its channels with `excluded:` and the reason

#### Scenario: No position
- **WHEN** a channel has no position and the region is a locator
- **THEN** the selection drops it and says that it has no position

### Requirement: R4.4 Selection drops what a radio cannot carry
The program SHALL drop every channel that the radio cannot carry and SHALL record the reason of each drop.

Tests: tests/test_selection.py

#### Scenario: Synthetic fleet
- **WHEN** a synthetic fleet is selected
- **THEN** each radio gets the expected channels, zones and scan lists, and the list of drops names the reasons

#### Scenario: TX outside the range
- **WHEN** a channel transmits outside the TX bands
- **THEN** it is dropped with a reason that names the frequency

### Requirement: R4.5 Zone and scan-list rules are filters
The program SHALL place a channel in a zone or scan list when it meets every key of the rule, and SHALL fail the build when a rule names a base channel that the base does not have exactly once.

Tests: tests/test_selection.py, tests/test_qdmr.py

#### Scenario: Rule with a band
- **WHEN** a rule names a band
- **THEN** only channels of that band join

#### Scenario: Unknown base channel
- **WHEN** a rule names a hand-made channel that the base lacks
- **THEN** the build fails and names the channel

### Requirement: R4.6 Power is a level or watts
The program SHALL accept a power from a channel, an override, a DMR template entry or the profile default as a level (Max, High, Mid, Low or Min) or as watts, and SHALL map a level through the `power_levels` of the profile.

Tests: tests/test_power.py, tests/test_render_channel_data.py

#### Scenario: A level
- **WHEN** a channel has the power High
- **THEN** every renderer writes the value that the profile maps to High

### Requirement: R4.7 Watts give the nearest level
The program SHALL map watts to the nearest level that has watts in the profile, a tie going to the lower value, below the lowest giving the lowest and above the highest giving the highest.

Tests: tests/test_power.py, tests/test_selection.py

#### Scenario: Nearest
- **WHEN** the levels are 1 W and 5 W and a channel asks for 4 W
- **THEN** it gets the 5 W level

#### Scenario: Tie
- **WHEN** a channel asks for a value halfway between two levels
- **THEN** it gets the lower level

#### Scenario: Outside
- **WHEN** a channel asks for more than the highest level
- **THEN** it gets the highest level

### Requirement: R4.8 A stepped range is refused for now
The program SHALL refuse a profile with `power_range`, naming the key, because no renderer writes a stepped range yet.

Tests: tests/test_selection.py, tests/test_power.py

#### Scenario: Profile with a range
- **WHEN** a profile gives `power_range`
- **THEN** the program refuses it with a message that the renderer writes no stepped power range yet

### Requirement: R4.9 A different power is reported
The program SHALL report each channel whose resulting power differs from the requested watts.

Tests: tests/test_selection.py

#### Scenario: Rounded watts
- **WHEN** a channel asks for 25 W and the nearest level is 5 W
- **THEN** `fleet select` reports the request and the result

### Requirement: R4.10 A power without a map is an error
The program SHALL fail with the name of the profile when a level or watts have no value in the profile.

Tests: tests/test_power.py, tests/test_selection.py, tests/test_build.py

#### Scenario: Level without a value
- **WHEN** a channel asks for Mid and the profile has no value for it
- **THEN** `fleet select` and `fleet build` fail and name the profile and the channel

### Requirement: R4.11 Watts per channel build unchanged
The program SHALL pass watts through to a renderer that writes watts when the profile has no `power_levels`, so that a data root from before the levels builds without a change.

Tests: tests/test_chirp.py, tests/test_selection.py, tests/test_power.py

#### Scenario: Old data root
- **WHEN** a CHIRP profile has no `power_levels` and a channel has watts
- **THEN** the CHIRP row carries the watts unchanged

### Requirement: R4.12 Naming of upstream channels
The program SHALL name an upstream channel by the pattern of the profile, whose default is the callsign, and SHALL cut the name to the name length of the radio.

Tests: tests/test_selection.py

#### Scenario: Band in the name
- **WHEN** the pattern is `{callsign} {band}`
- **THEN** the 2 m and the 70 cm channel of one callsign get different names
