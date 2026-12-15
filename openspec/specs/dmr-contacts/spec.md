# dmr-contacts Specification

## Purpose

Build the DMR ID contact lists of the radios from the radioid.net user dump and the owner's contact list, within the limits of each profile.

## Requirements

### Requirement: R14.1 Fetch the radioid.net user dump
The program SHALL download the user dump of radioid.net in `fleet fetch` when a profile asks for contacts. It does not download it with `--source`, which fetches only the named MCP sources, and not with `--offline`, which reads the existing snapshot (R14.3).

Tests: tests/test_contacts.py

#### Scenario: A profile asks
- **WHEN** a profile has `contacts` and `fleet fetch` runs without `--source` and without `--offline`
- **THEN** `fleet fetch` downloads the dump

#### Scenario: Named sources
- **WHEN** `fleet fetch --source NAME` runs
- **THEN** nothing of radioid.net is downloaded

#### Scenario: Offline
- **WHEN** `fleet fetch --offline` runs
- **THEN** the dump is not downloaded and the existing snapshot is read

### Requirement: R14.2 The contact snapshot
The program SHALL write `snapshots/radioid-users.csv` with the countries that profiles name and the IDs of the owner's contact list, sorted by DMR ID, with a fixed column order.

Tests: tests/test_contacts.py

#### Scenario: Filter
- **WHEN** a dump has several countries
- **THEN** the snapshot has the named countries and the owner's IDs in ID order

#### Scenario: Bad dump
- **WHEN** a dump lacks a column or has a bad ID
- **THEN** the program refuses it

### Requirement: R14.3 Byte-identical snapshots
The program SHALL give byte-identical contact snapshots for the same dump.

Tests: tests/test_contacts.py

#### Scenario: Twice
- **WHEN** two fetches use the same fake dump
- **THEN** the snapshots are byte-identical

### Requirement: R14.4 The owner's contact list
The program SHALL read the owner's contacts from `sources/contacts.yaml` as entries by DMR ID or by callsign with an optional name.

Tests: tests/test_contacts.py

#### Scenario: Entry without ID and callsign
- **WHEN** an entry gives neither
- **THEN** the program refuses it

### Requirement: R14.5 Unknown callsigns fail
The program SHALL fail with the callsign when an entry by callsign has no ID in the snapshot.

Tests: tests/test_contacts.py

#### Scenario: Unknown callsign
- **WHEN** a callsign is not in the snapshot
- **THEN** the command fails and names it

### Requirement: R14.6 Country IDs up to a limit
The program SHALL put the owner's contacts first and then the country IDs in ID order up to the `limit` of the profile.

Tests: tests/test_contacts.py

#### Scenario: Limit
- **WHEN** a profile has a country and a limit
- **THEN** the owner's contacts come first and the country IDs follow in ID order up to the limit

### Requirement: R14.7 The owner's list must fit the limit
The program SHALL fail with the name of the profile when the owner's contact list alone is longer than the limit.

Tests: tests/test_contacts.py

#### Scenario: Too long
- **WHEN** the owner's list has more entries than the limit
- **THEN** the command fails and names the profile

### Requirement: R14.8 Contact names
The program SHALL name a contact by its callsign, or by the name of its entry, cut to the name length of the radio.

Tests: tests/test_contacts.py

#### Scenario: Entry with a name
- **WHEN** an entry gives a name
- **THEN** the contact has that name

### Requirement: R14.9 Contacts are private calls
The program SHALL write contacts as private calls: in qdmr with the `gen_` prefix, and in the Hytera contacts table, reusing a hand-made or base contact with the same number.

Tests: tests/test_contacts.py

#### Scenario: qdmr
- **WHEN** the base has a private-call contact with the number
- **THEN** the program reuses it

#### Scenario: Hytera
- **WHEN** the base has a contact with the number
- **THEN** the program reuses it

### Requirement: R14.10 Only qdmr and Hytera take contacts
The program SHALL refuse a profile with `contacts` on any other renderer.

Tests: tests/test_contacts.py

#### Scenario: CHIRP profile
- **WHEN** a CHIRP profile has `contacts`
- **THEN** the program refuses it

### Requirement: R14.11 The callsign database is the owner's step
The program SHALL NOT write qdmr's callsign database to a radio: `dmrconf write-db` is the owner's manual step.

Tests: no test

#### Scenario: Build
- **WHEN** the build runs
- **THEN** no command writes to a radio

### Requirement: R14.12 No download without a profile that asks
The program SHALL NOT download the user dump when no profile asks for contacts.

Tests: tests/test_contacts.py

#### Scenario: No profile asks
- **WHEN** no profile has `contacts`
- **THEN** nothing is downloaded

### Requirement: R14.13 Offline needs no network
The program SHALL read the existing contact snapshot without a download when `fleet fetch --offline` is given.

Tests: tests/test_contacts.py

#### Scenario: Offline
- **WHEN** `--offline` is given
- **THEN** no download happens

### Requirement: R14.14 A callsign gets every ID of the snapshot
The program SHALL give a callsign of the owner's list every ID that the snapshot has for it.

Tests: tests/test_contacts.py

#### Scenario: Two IDs
- **WHEN** a callsign has two IDs in the snapshot
- **THEN** the radio gets two contacts

### Requirement: R14.15 An entry with an ID needs no snapshot row
The program SHALL accept an entry that gives its ID itself without a snapshot row.

Tests: tests/test_contacts.py

#### Scenario: ID entry
- **WHEN** an entry gives only an ID
- **THEN** it needs no snapshot row

### Requirement: R14.16 The report gives the dropped country IDs
The program SHALL report how many country IDs the limit dropped.

Tests: tests/test_contacts.py

#### Scenario: Limit
- **WHEN** a profile has a country and a limit that drops IDs
- **THEN** the report gives the number of drops

### Requirement: R14.17 Contacts with one name are told apart by number
The program SHALL tell contacts that get one name apart by their number.

Tests: tests/test_contacts.py

#### Scenario: Same callsign twice
- **WHEN** a callsign has two IDs
- **THEN** the two contacts have different names
