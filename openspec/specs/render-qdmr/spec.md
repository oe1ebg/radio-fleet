# render-qdmr Specification

## Purpose

Merge the selection into the qdmr YAML base of a radio so that a rebuild replaces only the generated objects, and give a file that `dmrconf verify` accepts.

## Requirements

### Requirement: R5.1 Merge the selection into the base
The program SHALL merge the selection into the qdmr YAML base of the radio and SHALL keep its settings, radio IDs, APRS and positioning settings and every hand-made object unchanged.

Tests: tests/test_qdmr.py

#### Scenario: Hand-made objects stay
- **WHEN** the base has hand-made channels, contacts and settings
- **THEN** the output holds them unchanged

#### Scenario: Not a codeplug
- **WHEN** the base is not a qdmr codeplug
- **THEN** the program refuses it and says what it expected

### Requirement: R5.2 Generated objects carry the gen_ prefix
The program SHALL give every generated contact, group list, channel, zone and scan list an id with the prefix `gen_`, so that a rebuild replaces exactly the generated objects.

Tests: tests/test_qdmr.py

#### Scenario: Rebuild
- **WHEN** the program renders onto its own output
- **THEN** the generated objects are replaced and the hand-made objects are unchanged

### Requirement: R5.3 Reuse a contact with the same number
The program SHALL reuse an existing contact with the same number instead of adding a second one.

Tests: tests/test_qdmr.py, tests/test_contacts.py

#### Scenario: Group call exists
- **WHEN** the base has a group-call contact with the number of a talkgroup
- **THEN** the program reuses it and adds no second contact

#### Scenario: Private call exists
- **WHEN** the base has a hand-made private-call contact with the number of a contact
- **THEN** the program reuses it

### Requirement: R5.4 Generate scan lists from the rules
The program SHALL generate scan lists from the scan-list rules of the profile, SHALL let a generated channel refer to the first scan list that holds it, and SHALL let hand-made channels of the base be members of generated zones and scan lists by name.

Tests: tests/test_qdmr.py, tests/test_selection.py

#### Scenario: Channel in two lists
- **WHEN** a channel is in two scan lists
- **THEN** it refers to the first one

#### Scenario: Ambiguous name
- **WHEN** the base has two hand-made channels with the name of a rule
- **THEN** the program refuses it and names the group

### Requirement: R5.5 Keep the tags of the base
The program SHALL read bases that use the qdmr tags `!default` and `!selected` and SHALL write them back.

Tests: tests/test_qdmr.py

#### Scenario: Tags round-trip
- **WHEN** the base uses `!default` and `!selected`
- **THEN** the output has them in the same places

### Requirement: R5.6 Rendering is repeatable
The program SHALL give the same file when it renders twice.

Tests: tests/test_qdmr.py

#### Scenario: Twice
- **WHEN** the program renders the same selection twice
- **THEN** both files are equal

### Requirement: R5.7 dmrconf verify accepts the output
The program SHALL give a file that `dmrconf verify --radio <radio>` accepts for a synthetic base. The test is skipped when `dmrconf` is not installed.

Tests: tests/test_build.py

#### Scenario: Synthetic base
- **WHEN** a synthetic base is built and `dmrconf` is installed
- **THEN** `dmrconf verify` passes
