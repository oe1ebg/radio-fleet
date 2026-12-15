# render-ft5d Specification

## Purpose

Write the selection as an ADMS-14 import CSV for the FT5D, through the output format of memory-channels-processor, with banks from the zones.

## Requirements

### Requirement: R7.1 Write the ADMS-14 CSV through MCP
The program SHALL write the ADMS-14 import CSV through the `yaesu-ft5d` output of MCP, with the banks of the profile as bank filters.

Tests: tests/test_ft5d.py

#### Scenario: Synthetic selection
- **WHEN** a synthetic selection with zones
- **THEN** MCP gives a CSV with the expected banks

#### Scenario: MCP writes fewer memories
- **WHEN** MCP does not write a memory that was asked for
- **THEN** the render fails

### Requirement: R7.2 At most 24 banks
The program SHALL refuse a profile with more zones than the 24 banks of the radio.

Tests: tests/test_ft5d.py

#### Scenario: Too many zones
- **WHEN** a selection has 25 zones
- **THEN** the render is refused

### Requirement: R7.3 Refuse what the output cannot carry
The program SHALL fail the build, with the name of the radio, for a channel that the FT5D output cannot carry, such as a channel with DCS.

Tests: tests/test_ft5d.py

#### Scenario: DCS channel
- **WHEN** a channel has DCS
- **THEN** the build fails and names the radio

### Requirement: R7.4 The CSV is checked
The program SHALL check the CSV rows and columns after the render.

Tests: tests/test_ft5d.py

#### Scenario: Bad row
- **WHEN** a row has a value that the radio cannot take
- **THEN** the check refuses it

### Requirement: R7.5 A bad row fails the build
The program SHALL fail the build when a row cannot be taken by the radio.

Tests: tests/test_ft5d.py

#### Scenario: Bad row
- **WHEN** the check refuses a row
- **THEN** the build fails
