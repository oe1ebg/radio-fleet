# own-lists Specification

## Purpose

Read the owner's own channel lists, talkgroups, overrides and DMR templates, and apply them to the upstream channels.

## Requirements

### Requirement: R3.1 Own lists are YAML files
The program SHALL read the owner's lists from YAML files in `sources/own/` of the data root, one list per file, each with a name, tags and channels in the channel model.

Tests: tests/test_sources.py

#### Scenario: A list is read
- **WHEN** `sources/own/` holds a file with a list of channels
- **THEN** the channels get the tags of the list

#### Scenario: An invalid list
- **WHEN** a list has an invalid key
- **THEN** the program refuses it and names the place of the key

### Requirement: R3.2 Talkgroups are numbers in a network or without one
The program SHALL read the talkgroups from `sources/talkgroups.yaml`, where each talkgroup is a number, either under a named network in `networks:` or in the top-level `talkgroups:` map, which has no network.

Tests: tests/test_contacts.py

#### Scenario: A talkgroup with a network loads
- **WHEN** the file defines a talkgroup under a network
- **THEN** the program loads it with that network

#### Scenario: A talkgroup without a network loads
- **WHEN** the file defines a talkgroup in the top-level `talkgroups:` map
- **THEN** the program loads it with no network

### Requirement: R3.3 A DMR template uses one network
The program SHALL refuse a DMR template that uses talkgroups of more than one network.

Tests: tests/test_contacts.py

#### Scenario: Mixed template
- **WHEN** a template names talkgroups of two networks
- **THEN** the program refuses it

### Requirement: R3.4 No built-in talkgroups
The program SHALL NOT have talkgroups of its own: every talkgroup comes from the data root.

Tests: no test

#### Scenario: Empty file
- **WHEN** `sources/talkgroups.yaml` does not exist
- **THEN** the program has no talkgroups

### Requirement: R3.5 An override needs a reason
The program SHALL refuse an override that has no `reason`.

Tests: tests/test_sources.py

#### Scenario: No reason
- **WHEN** an override has no reason
- **THEN** the program refuses it and names its place

### Requirement: R3.6 An override changes upstream channels by callsign
The program SHALL apply an override to the upstream channels of its callsign, narrowed to one band, one mode or named radios when it says so.

Tests: tests/test_sources.py, tests/test_select_cli.py

#### Scenario: Override by callsign and mode
- **WHEN** an override names a callsign and a mode
- **THEN** only the channels of that callsign and mode change

#### Scenario: Override narrowed to a band
- **WHEN** an override names one band
- **THEN** only the channel of that band changes

### Requirement: R3.7 An override sets or clears fields
The program SHALL let an override set any field of the channel model except the source, and clear the fields that can be empty (not name, RX frequency, TX frequency, mode or receive-only).

Tests: tests/test_sources.py

#### Scenario: Set and clear
- **WHEN** an override sets a time slot and clears the tone
- **THEN** the channel has the time slot and no tone

#### Scenario: Clear a required field
- **WHEN** an override clears the name
- **THEN** the program refuses it and names the field

### Requirement: R3.8 An override that matches nothing is reported
The program SHALL report an override that matches no upstream channel.

Tests: tests/test_selection.py, tests/test_select_cli.py

#### Scenario: Stale override
- **WHEN** an override names a callsign that the sources do not have
- **THEN** the output reports the override as unmatched

### Requirement: R3.9 A DMR template expands a repeater
The program SHALL expand an upstream DMR repeater into the channels of a DMR template, each with a time slot, a talkgroup and an RX group list.

Tests: tests/test_sources.py

#### Scenario: Template expansion
- **WHEN** a DMR repeater and a template with two entries
- **THEN** the program gives two channels, one for each entry

#### Scenario: Already expanded
- **WHEN** a DMR channel already has a talkgroup
- **THEN** the program does not expand it

### Requirement: R3.10 A profile names its templates
The program SHALL give each DMR repeater the default template of the radio profile, or the template that the profile names for the callsign or the callsign prefix.

Tests: tests/test_selection.py

#### Scenario: Template for one callsign
- **WHEN** a profile names another template for a callsign
- **THEN** that repeater gets the other template and the rest get the default

### Requirement: R3.11 A talkgroup name is defined once
The program SHALL refuse a talkgroup name that is defined twice, in two networks or in a network and in the top-level map.

Tests: tests/test_contacts.py

#### Scenario: Name in two networks
- **WHEN** two networks define the same talkgroup name
- **THEN** the program refuses the file and names the talkgroup and the network

#### Scenario: Name in a network and in the top-level map
- **WHEN** a network and the top-level map define the same talkgroup name
- **THEN** the program refuses the file and names the talkgroup

### Requirement: R3.12 An applied override is reported
The program SHALL report each override that it applied, with its reason.

Tests: tests/test_select_cli.py

#### Scenario: Override is reported
- **WHEN** `fleet select` applies an override
- **THEN** the output lists the override with its reason
