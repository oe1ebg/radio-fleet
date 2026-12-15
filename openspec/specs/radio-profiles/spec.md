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
The program SHALL read the capability of a radio as bands with RX and TX limits, modes, the channel limit, the name length and optional limits of zones and scan lists. The channel limit and the name length are required.

Tests: tests/test_selection.py

#### Scenario: A capability loads
- **WHEN** a profile gives bands, modes, the channel limit and the name length
- **THEN** the program reads them as the capability of the radio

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
The program SHALL drop every channel that the radio cannot carry.

Tests: tests/test_selection.py

#### Scenario: Synthetic fleet
- **WHEN** a synthetic fleet is selected
- **THEN** each radio gets the expected channels, zones and scan lists

#### Scenario: TX outside the range
- **WHEN** a channel transmits outside the TX bands
- **THEN** it is dropped

### Requirement: R4.5 Zone and scan-list rules are filters
The program SHALL place a channel in a zone or scan list when it meets every key of the rule.

Tests: tests/test_selection.py

#### Scenario: Rule with a band
- **WHEN** a rule names a band
- **THEN** only channels of that band join

### Requirement: R4.6 Power is a level or watts
The program SHALL accept a power from a channel, an override, a DMR template entry or the profile default as a level (Max, High, Mid, Low or Min) or as watts.

Tests: tests/test_power.py, tests/test_render_channel_data.py

#### Scenario: A level
- **WHEN** a channel has the power High
- **THEN** every renderer writes the value that the profile maps to High, or its default for High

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
The program SHALL fail with the name of the profile when a level or watts have no value, neither in the `power_levels` of the profile nor as a default of the renderer.

Tests: tests/test_power.py, tests/test_selection.py, tests/test_build.py

#### Scenario: Level without a value
- **WHEN** a channel asks for Mid, the profile has no value for it and the renderer has no default for it
- **THEN** `fleet select` and `fleet build` fail and name the profile and the channel

### Requirement: R4.11 Watts per channel build unchanged
The program SHALL pass watts through to a renderer that writes watts when the profile has no `power_levels`, so that a data root from before the levels builds without a change.

Tests: tests/test_chirp.py, tests/test_selection.py, tests/test_power.py

#### Scenario: Old data root
- **WHEN** a CHIRP profile has no `power_levels` and a channel has watts
- **THEN** the CHIRP row carries the watts unchanged

### Requirement: R4.12 Naming of upstream channels
The program SHALL name an upstream channel by the pattern of the profile, whose default is the callsign.

Tests: tests/test_selection.py

#### Scenario: Band in the name
- **WHEN** the pattern is `{callsign} {band}`
- **THEN** the 2 m and the 70 cm channel of one callsign get different names

### Requirement: R4.13 A level takes the profile value or the renderer default
The program SHALL map a level to its value in the `power_levels` of the profile, or to the default value of the renderer when the profile leaves the level out and the renderer has a default.

Tests: tests/test_power.py, tests/test_selection.py

#### Scenario: Profile value
- **WHEN** `power_levels` maps High to a value
- **THEN** the renderer writes that value for High

#### Scenario: Renderer default
- **WHEN** a qdmr, jayt or Hytera profile has no `power_levels` and a channel has the power High
- **THEN** the renderer writes its own default for High

### Requirement: R4.14 A profile power can be the radio's own value
The program SHALL write a `power` of a profile that is neither a level nor watts but a value that the renderer knows, such as `LOW2`, for every channel that sets no power of its own. Such a profile takes no `power_levels`.

Tests: tests/test_power.py, tests/test_selection.py

#### Scenario: A fixed value
- **WHEN** a jayt profile gives `power: LOW2`
- **THEN** every channel of the radio that sets no power gets `LOW2`

#### Scenario: A fixed value with levels
- **WHEN** a profile gives such a `power` and `power_levels`
- **THEN** the program refuses the profile and names the place

### Requirement: R4.15 A missing zone or scan-list limit is no limit
The program SHALL treat a zone or scan-list limit that is not given as no limit.

Tests: tests/test_selection.py

#### Scenario: Without zone limits
- **WHEN** a profile gives no zone or scan-list limit
- **THEN** the selection keeps all its zones and scan lists

### Requirement: R4.16 Each drop has a reason
The program SHALL record the reason of each channel that the selection drops.

Tests: tests/test_selection.py

#### Scenario: Reason of a drop
- **WHEN** a channel transmits outside the TX bands
- **THEN** the list of drops names the channel and a reason that names the frequency

### Requirement: R4.17 An unknown base channel in a rule fails the build
The program SHALL fail the build when a zone or scan-list rule names a base channel that the base does not have exactly once.

Tests: tests/test_selection.py, tests/test_qdmr.py

#### Scenario: Unknown base channel
- **WHEN** a rule names a hand-made channel that the base lacks
- **THEN** the build fails and names the channel

### Requirement: R4.18 Channel names are cut to the name length
The program SHALL cut the name of an upstream channel to the name length of the radio.

Tests: tests/test_selection.py

#### Scenario: Long name
- **WHEN** the pattern gives a name longer than the name length
- **THEN** the name is cut to the name length

### Requirement: R4.19 A channel power conflicts with a fixed profile power
The program SHALL refuse the selection and the build, and name the profile, when a channel, an override or a template entry sets a power for a radio whose profile has a fixed `power`.

Tests: tests/test_selection.py

#### Scenario: Channel power with a fixed profile power
- **WHEN** a profile gives `power: LOW2` and a channel sets its own power
- **THEN** `fleet select` and `fleet build` fail and name the profile
