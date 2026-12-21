# render-jayt Specification

## Purpose

Build the FT-3185 and the FTX-1 file through the jayt CLI (edit the channels of the radio document and check the result with jayt) or through CHIRP (replace the memories of the base and read the file back).

## Requirements

### Requirement: R8.1 The jayt adapter has three calls
The program SHALL call the jayt CLI through one adapter with `export`, `import` and `check`.

Tests: tests/test_jayt.py, tests/test_build_jayt.py

#### Scenario: Arguments
- **WHEN** the adapter runs each call
- **THEN** it gives the expected arguments (`export FILE --format yaml -o DOC`, import with a template, `check FILE`)

### Requirement: R8.2 Edit the channel part
The program SHALL edit the channels of the radio document and keep all other keys of the document.

Tests: tests/test_build_jayt.py

#### Scenario: Fake jayt
- **WHEN** the build runs with a fake jayt
- **THEN** the channels are edited and the output is the checked file

#### Scenario: Other keys stay
- **WHEN** the exported document has keys outside the channels
- **THEN** the written document holds them unchanged

### Requirement: R8.3 FTX-1 takes no power key in the profile
The program SHALL refuse a power key in an FTX-1 profile. A channel's power level is not written and not recorded.

Tests: tests/test_build_jayt.py

#### Scenario: Profile with power
- **WHEN** an FTX-1 profile has a power
- **THEN** the build fails

#### Scenario: Channel with power
- **WHEN** an FTX-1 channel has the power level Max, High, Low or Min
- **THEN** the build succeeds and the output has no power for it

### Requirement: R8.4 FTX-1 carries FM and C4FM
The program SHALL write FM and C4FM channels for an FTX-1.

Tests: tests/test_build_jayt.py

#### Scenario: FM and C4FM
- **WHEN** an FTX-1 selection has an FM and a C4FM channel
- **THEN** the document holds both

### Requirement: R8.5 A missing jayt command stops after the document
The program SHALL stop after it writes the radio document when jayt lacks a command or an option that the build needs.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Import missing
- **WHEN** jayt has no import command
- **THEN** the document is kept and the build stops

### Requirement: R8.6 A tool refusal fails the build
The program SHALL fail the build with the name of the radio and the message of jayt when jayt refuses the file.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Check fails
- **WHEN** `jayt check` fails
- **THEN** the build fails and names the radio

### Requirement: R8.7 The path and the commit of jayt are in fleet.yaml
The program SHALL read the path and the commit of jayt from `fleet.yaml`.

Tests: tests/test_build_jayt.py

#### Scenario: Path and commit
- **WHEN** `fleet.yaml` gives a jayt path and a commit
- **THEN** the path is relative to the data root and the commit is checked

### Requirement: R8.8 The checked file is written after the check
The program SHALL write the checked file only after the check passes.

Tests: tests/test_build_jayt.py

#### Scenario: Check passes
- **WHEN** `jayt check` passes
- **THEN** the output is the checked file

### Requirement: R8.9 Import and check use the right arguments
The program SHALL call import with the template of the base and check with the file that import wrote.

Tests: tests/test_jayt.py, tests/test_build_jayt.py

#### Scenario: Fake jayt
- **WHEN** the build runs with a fake jayt
- **THEN** import and check are called with the expected arguments

### Requirement: R8.10 An FTX-1 zone is reported as dropped
The program SHALL report each zone of an FTX-1 selection as dropped.

Tests: tests/test_build_jayt.py

#### Scenario: Zones
- **WHEN** an FTX-1 selection has zones
- **THEN** each zone is reported as dropped

### Requirement: R8.11 A mode the FTX-1 cannot carry is dropped
The program SHALL drop a channel of another mode than FM and C4FM for an FTX-1 with the reason.

Tests: tests/test_build_jayt.py

#### Scenario: Other mode
- **WHEN** a DMR channel is selected for an FTX-1
- **THEN** it is dropped with a reason

### Requirement: R8.12 A gap is named
The program SHALL report the gap, naming the command or the option, when jayt lacks it.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Import missing
- **WHEN** jayt has no import command
- **THEN** the build names the gap

### Requirement: R8.13 A refused build leaves no output
The program SHALL remove the output of a build that jayt refuses.

Tests: tests/test_build_jayt.py

#### Scenario: Check fails
- **WHEN** `jayt check` fails
- **THEN** the build leaves no output

### Requirement: R8.14 A profile selects CHIRP with chirp-image
The program SHALL build an FT-3185 or FTX-1 through CHIRP when its profile has `renderer: chirp-image` and a `base`, with the same other keys, power values and refusals as `renderer: jayt`.

Tests: tests/test_chirp_image.py

#### Scenario: Renderer value
- **WHEN** a profile has `renderer: chirp-image`
- **THEN** it loads, `chirp` and `jayt` keep their meaning, and an unknown renderer is refused with a list that includes `chirp-image`

#### Scenario: Refused keys
- **WHEN** a chirp-image profile has `scan_lists`, `step`, `contacts`, `factory` or `dmrconf_radio`
- **THEN** the fleet file is refused

#### Scenario: No base
- **WHEN** a chirp-image radio has no `base`
- **THEN** the build fails, names the radio and says that a base is needed

### Requirement: R8.15 The CHIRP install is in fleet.yaml
The program SHALL read the CHIRP install from `tools.chirp`: `path`, the Python interpreter of the separate CHIRP install, and `commit`, the CHIRP commit it was installed from.

Tests: tests/test_chirp_image.py

#### Scenario: Path and commit
- **WHEN** `tools.chirp` has a relative path and a commit of 7 to 40 lowercase hex digits
- **THEN** the path is read relative to the data root without a PATH lookup and without resolving a symbolic link

#### Scenario: Bad commit
- **WHEN** `tools.chirp.commit` is not a commit
- **THEN** the fleet file is refused and the message names `tools.chirp.commit`

#### Scenario: No tool
- **WHEN** a chirp-image radio is built and `tools.chirp` is missing
- **THEN** the build fails, names the radio and names the missing key

### Requirement: R8.16 CHIRP is called through one adapter
The program SHALL call CHIRP only through one adapter that runs the configured interpreter with `-I` and a script of this package, which uses CHIRP's file API and exchanges JSON.

Tests: tests/test_chirp_tool.py, tests/test_chirp_image.py

#### Scenario: Real script, stand-in package
- **WHEN** the adapter writes memories into a copy of a base and reads them back with a synthetic stand-in package named `chirp`
- **THEN** the memories read back as written, the base is unchanged, and text that the driver prints does not corrupt the data

#### Scenario: A failed call
- **WHEN** the interpreter is missing, CHIRP cannot be imported, no driver opens the file, the exit status is not zero or the output is not the expected data
- **THEN** the adapter gives its error with the tool name `chirp`, the commit and the message

### Requirement: R8.17 The CHIRP path handles files only
The program SHALL handle files only in the CHIRP path.

Tests: tests/test_chirp_tool.py

#### Scenario: Command lines
- **WHEN** the adapter runs its calls
- **THEN** no command line has `--serial`, `--download-mmap` or `--upload-mmap`, and none names a serial port

#### Scenario: Stand-in driver
- **WHEN** the script runs features, write and read against a stand-in driver whose `sync_in` and `sync_out` fail
- **THEN** all three calls pass and the script's source names neither function

### Requirement: R8.18 The memories of the base are replaced
The program SHALL replace the memory channels of the base with the selection, in order from the first memory of the driver's bounds, and keep the special memories and settings of the base.

Tests: tests/test_chirp_image.py

#### Scenario: Replace
- **WHEN** a chirp-image radio is built
- **THEN** the ordinary memories are the carried channels in order without gaps, every other ordinary memory is empty, and the output is `build/<radio>/<radio>` with the suffix of the base

#### Scenario: Two FTX-1 bases
- **WHEN** the base of an FTX-1 has the suffix of the SD card file or of the USB image
- **THEN** the same code path builds either

#### Scenario: Other model
- **WHEN** the driver's model of the base is not an FT-3185 or FTX-1, or the driver has sub-devices
- **THEN** the build fails and names the radio and the model

### Requirement: R8.19 A channel gives the memory fields
The program SHALL set the name, frequency, duplex and offset, mode, tones, power, step and skip of a memory from the channel.

Tests: tests/test_chirp_image.py

#### Scenario: Mode and split
- **WHEN** a channel is FM with a bandwidth of 12.5 kHz or less, C4FM, or an FTX-1 channel with another TX frequency
- **THEN** the mode is `NFM`, `C4FM` (else `DN`) or the duplex is `split` with the TX frequency, and never a shift

#### Scenario: Tones
- **WHEN** a channel has no tone, a TX tone, equal CTCSS or equal DCS both ways, or another combination
- **THEN** the tone mode is empty, `Tone`, `TSQL`, `DTCS` or `Cross` with the matching cross mode

#### Scenario: Power, step and skip
- **WHEN** an FT-3185 channel has the power HIGH, a step or `skip: true`
- **THEN** the power is the driver's matching label, the step is the channel's own or the coarsest listed one of 12.5, 6.25, 5 and 2.5 kHz on which the frequency and the offset lie, else the coarsest other listed step on which they lie, and the skip is `S`

### Requirement: R8.20 The driver's features decide the drops
The program SHALL drop a channel that the driver's features cannot carry, with a reason that names CHIRP and what is not carried, decided from the features that the driver reports.

Tests: tests/test_chirp_image.py

#### Scenario: Not listed
- **WHEN** a mode, tone, power label, name, character, step, skip or frequency is not listed by the driver, or the channel is beyond the driver's memories
- **THEN** the channel is not in the output and not in the channel record, and the drop with its reason is in the build record and in `build/CHANGES.md`

#### Scenario: No step fits
- **WHEN** the driver lists tuning steps, a channel sets no step, and its frequency and offset lie on none of the listed steps
- **THEN** the channel is dropped with a reason that names CHIRP, the tuning step and the frequency

#### Scenario: No steps listed
- **WHEN** the driver has or lists no tuning steps
- **THEN** no channel is dropped for its step, and the step is left as the driver has it

#### Scenario: Refused by the driver
- **WHEN** the driver refuses a memory that the features allow
- **THEN** the build fails and names the radio, the channel and the driver's message

#### Scenario: Unused memory not cleared
- **WHEN** the driver refuses to clear a memory that no channel uses
- **THEN** the build fails and names the radio, the number of the unused memory and the driver's message

### Requirement: R8.21 The FTX-1 rules hold with CHIRP
The program SHALL apply the FTX-1 rules of R8.3, R8.4, R8.10 and R8.11 to a chirp-image build with the same reason texts.

Tests: tests/test_chirp_image.py

#### Scenario: Power key
- **WHEN** an FTX-1 profile has `power`, `power_levels` or `power_range`
- **THEN** the build fails and names the keys and the profile

#### Scenario: Zones and modes
- **WHEN** the selection of an FTX-1 has zones or a channel of another mode than FM and C4FM
- **THEN** each is dropped with the reason text of jayt

### Requirement: R8.22 Both tools give the same result
The program SHALL give the same build record and change report for one selection with jayt and with chirp-image, where both tools carry it.

Tests: tests/test_chirp_image.py

#### Scenario: Equal record
- **WHEN** one synthetic selection is built with the fake jayt and with the fake CHIRP
- **THEN** the build records are equal, and after the jayt build is recorded as applied the CHIRP build reports no added, removed or changed channel

### Requirement: R8.23 The jayt renderer is unchanged
The program SHALL give the same jayt document, adapter calls, output, drops and error messages as before for a data root that uses jayt.

Tests: tests/test_build_jayt.py, tests/test_jayt.py

#### Scenario: Tone
- **WHEN** a tone cannot be carried by the radio in a jayt build
- **THEN** the build still fails
