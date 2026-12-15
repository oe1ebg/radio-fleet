# publish-applied Specification

## Purpose

Copy a checked build to the owner's equipment folder without overwriting anything, and record which build is in the radio.

## Requirements

### Requirement: R12.1 Publish copies the build
The program SHALL copy `build/<radio>/` to `<equipment>/<folder>/generated/<date>/` with `fleet publish`, where `<folder>` is the `equipment_dir` of the profile or else the id of the radio.

Tests: tests/test_publish.py

#### Scenario: Default folder
- **WHEN** the profile has no `equipment_dir`
- **THEN** the files go to the folder of the radio id

#### Scenario: Own folder
- **WHEN** the profile has an `equipment_dir`
- **THEN** the files go to that folder

### Requirement: R12.2 Publish never overwrites
The program SHALL refuse to publish when the target exists, SHALL leave it unchanged, and SHALL leave no target when a copy fails.

Tests: tests/test_publish.py

#### Scenario: Target exists
- **WHEN** the dated target exists
- **THEN** publish refuses and the target is unchanged

#### Scenario: Failed copy
- **WHEN** a copy fails halfway
- **THEN** no target is left and a later publish succeeds

### Requirement: R12.3 Publish needs a complete build
The program SHALL refuse to publish an unknown radio, a radio without a complete build, or a missing equipment directory.

Tests: tests/test_publish.py

#### Scenario: No build
- **WHEN** the radio has no complete build
- **THEN** publish refuses

### Requirement: R12.4 Applied records the digest
The program SHALL record the digest of the build in `applied.yaml` with `fleet applied <radio>`, keep the entries of the other radios, and print the git tag command `applied/<radio>/<date>` without running git.

Tests: tests/test_publish.py

#### Scenario: Record
- **WHEN** `fleet applied` runs for a built radio
- **THEN** `applied.yaml` holds its digest and the output prints the tag command

#### Scenario: Other radios
- **WHEN** `applied.yaml` has another radio
- **THEN** its entry stays
