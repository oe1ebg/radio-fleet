# Build and import per radio family

`fleet build --radio R` writes the file of one radio to `build/R/`, but only when the file passes its check. You then open or import the file in the radio's own software and write it to the radio yourself. radio-fleet never talks to a radio.

Every build that passes also writes `build/R/selection.yaml` and rewrites `build/CHANGES.md`. A build that fails exits with 1, names the radio and the reason, and removes the earlier output of that radio.

## AnyTone: qdmr codeplug

Needs: `dmrconf` from qdmr 0.15 on the `PATH`.

1. Make a base codeplug. In qdmr, read the radio or start a new codeplug, set the radio IDs, settings, APRS and every object you want to keep by hand. Save it as YAML, for example `bases/qdmr/d878uv2plus.yaml` in the data root.
2. Find the radio key for dmrconf:

   ```sh
   dmrconf --list-radios
   ```

3. Set `base` and `dmrconf_radio` in the profile:

   ```yaml
   d878uv2plus:
     renderer: qdmr
     base: bases/qdmr/d878uv2plus.yaml
     dmrconf_radio: d878uv2
   ```

4. Build:

   ```sh
   fleet build --radio d878uv2plus
   ```

   ```text
   d878uv2plus: build/d878uv2plus/d878uv2plus.yaml
   ```

5. Open `build/d878uv2plus/d878uv2plus.yaml` in qdmr, review it, and write it to the radio.

The build keeps everything of the base and adds contacts, group lists, channels, zones and scan lists whose ids start with `gen_`. A rebuild first removes every `gen_` object, so do not give a hand-made object an id that starts with `gen_`. Zones get their channels in list A. Each generated channel refers to the first scan list that takes it, and a receive-only channel has `rxOnly: true`. A zone or scan-list rule can add hand-made channels of the base by name with `base_channel`; a name that no hand-made channel or more than one has fails the build. The base can use qdmr's own tags `!default` and `!selected`; the build keeps them.

The check is `dmrconf verify --radio <dmrconf_radio>`. If it fails, the build shows dmrconf's message:

```text
fleet build: d168uv: dmrconf verify failed:
Warning in cli/verify.cc@128: Warn: : The support for this radio is still under development. Some features may sill be missing or are not well tested.
ERROR in cli/verify.cc@131: Crit: In list 'channels', In element 4 ('23cm Call'), In object '23cm Call': Frequency 1297.5MHz is outside of allowed frequency ranges.
```

## Baofeng and Retevis: CHIRP CSV

Needs: nothing besides radio-fleet.

1. Set `renderer: chirp`, the default power level in `power` and the watts of each level in `power_levels`, such as `power: High` and `power_levels: {High: 5W, Low: 1W}`. Optionally set the tuning step in kHz, such as `step: 5` (default 12.5), and scan-list rules under `scan_lists` for CHIRP's scan.
2. Build:

   ```sh
   fleet build --radio uv5r-mini
   ```

   ```text
   uv5r-mini: build/uv5r-mini/uv5r-mini.csv
   ```

3. In CHIRP, download the image from the radio, import `build/uv5r-mini/uv5r-mini.csv` into it, review the memories, and upload the image to the radio.

The CSV has CHIRP's generic columns. Memories are numbered from 1 in the order of the selection. A bandwidth of 12.5 kHz or less gives `NFM`. A receive-only channel has the `Duplex` `off`, so the radio does not transmit on it. `TStep` is the channel's `step`, else the profile's `step` when the frequency and offset are on it, else the coarsest of 12.5, 6.25, 5 and 2.5 kHz they are on. `Skip` is `S` for a channel with `skip: true`, and, when the profile has `scan_lists`, for every channel that no scan list takes; `skip: false` keeps a channel in the scan. `Comment` is the channel's `note`, else the site of an upstream channel. The check counts the columns, the memory numbers, the memories against `channels` and each name against `name_length`.

The CHIRP renderer carries FM only. These fail the build:

- a channel without a power level: `CHIRP needs a power: give the profile a power level and its watts, such as power: High and power_levels: {High: 5W}`
- a frequency or offset that is on none of the tuning steps 12.5, 6.25, 5 or 2.5 kHz
- a frequency or offset that is not on the channel's own `step`

## Yaesu FT5D: ADMS-14 CSV

Needs: nothing besides radio-fleet. memory-channels-processor writes the file with its `yaesu-ft5d` output.

1. Set `renderer: ft5d`. Give zone rules for the banks.
2. Build:

   ```sh
   fleet build --radio ft5d
   ```

   ```text
   ft5d: build/ft5d/ft5d.csv
   ```

3. Import `build/ft5d/ft5d.csv` in ADMS-14, review it, and write it to the radio with ADMS.

The FT5D renderer carries FM and C4FM. An FM and a C4FM channel with the same name and frequencies become one memory. The zones become banks 1 to 24, in order; ADMS banks have no names. These fail the build:

- a DCS tone: memory-channels-processor's FT5D output carries no DCS
- an RX tone that differs from the TX tone
- more than 24 zones

## Yaesu FT-3185 and FTX-1: CHIRP

Needs: a separate CHIRP install whose driver opens the radio's file. For the FT-3185 the install is pinned to the fork's branch by its commit until the driver is upstream; for both radios the commit must have both drivers.

1. Name the install in `fleet.yaml`: the Python interpreter of the install (relative to the data root, or absolute) and the commit it was installed from:

   ```yaml
   tools:
     chirp: {path: tools/chirp-venv/bin/python, commit: 'abc1234'}
   ```

2. Set `renderer: chirp-image` and `base` to the radio file. An FTX-1 base is the SD card memory list file or the USB image. Give an absolute or git-ignored path, never a committed file. The other keys mean the same as for `renderer: jayt`.
3. Build:

   ```sh
   fleet build --radio ft3185
   ```

4. Write `build/ft3185/ft3185<suffix of the base>` to the radio yourself, with CHIRP. Download from and upload to the radio are your steps in CHIRP; radio-fleet only handles files.

The build runs the interpreter with a small script of radio-fleet (`python -I`) four times: it reads the features of the driver that opens the base, writes the memories into a copy of the base in a temporary directory, reads that copy back, and reads the base for its special memories. It replaces the ordinary memories with the selection from the first memory of the driver, and keeps the special memories and the settings. Every memory must read back as written, and the special memories must equal those of the base. Only then the file is copied to `build/<radio>/`. A difference fails the build with the memory, the field, the written value and the value read.

What the driver does not list is dropped with a reason that names CHIRP (mode, tone, DCS code, duplex, power label, name length or character, step, skip, frequency, or a memory beyond the driver's count). A channel without its own `step` gets a step that the driver lists and that its frequency and offset are on; when there is none, the channel is dropped. A driver that lists no steps drops no channel for its step. The FT-3185 power values (`LOW`, `LOW2`, `LOW3`, `HIGH`) match the driver's labels by name; a label without a match drops the channel. An FTX-1 channel with another TX frequency is written as a split. The FTX-1 rules are those of jayt: no power keys, no zones, FM and C4FM only.

## Yaesu FT-3185 and FTX-1: jayt

Needs: a jayt executable.

1. Name jayt in `fleet.yaml`, with the commit it was built from (7 to 40 hex digits):

   ```yaml
   tools:
     jayt: {path: tools/jayt, commit: 'abc1234'}
   ```

   `path` is relative to the data root, or absolute.

2. Set `renderer: jayt` and `base` to the radio file: the FT-3185 image, or the FTX-1 file. Give an absolute or git-ignored path, never a committed file.
3. Build:

   ```sh
   fleet build --radio ft3185
   ```

4. Write `build/ft3185/ft3185<suffix of the base>` to the radio yourself.

The build runs, in a temporary directory:

1. `jayt export BASE --format yaml -o DOCUMENT`
2. the edit: it replaces the `channels` list of the document and keeps every other key
3. `jayt import DOCUMENT -o OUTPUT --template BASE`
4. `jayt check OUTPUT`

It writes the radio file and the edited document `build/ft3185/ft3185.jayt.yaml`. If this jayt has no `import` or `check` command, or lacks an option, the build writes only the document, names the gap and exits with 1.

The `radio` key of the exported document names the radio; any radio other than the FT-3185 and the FTX-1 fails the build.

- FT-3185: it carries FM only, and writes the channel's power. The FT-3185 sends one CTCSS tone, squelches on the tone it sends, or uses one DCS code both ways; other tone pairs fail the build.
- FTX-1: it carries FM and C4FM; a channel of another mode is dropped with the reason. A channel holds one tone: a CTCSS tone it sends, or squelches on, or one DCS code; other tone pairs fail the build. A repeater channel is written as a split with its exact TX frequency, not as a shift direction, because the radio takes the shift from a menu setting radio-fleet does not write. The FTX-1 memory channel has no power: an FTX-1 profile with `power`, `power_levels` or `power_range` fails the build, and a channel's own power is not written. The FTX-1 has no zones: each zone is reported as dropped.
- FTX-1 base: every written channel starts as a copy of the base's first FM or C4FM channel, whose settings (DG-ID, filters, memory group, scan skip and the rest) fill the keys radio-fleet does not write. Store one such channel in the radio before you export the base; a base without one fails the build.

`fleet select` does not export the base, so it cannot know the radio: an FTX-1's zone and mode drops show in `build/R/selection.yaml` and `build/CHANGES.md`, not in `fleet select`.

## Hytera: the Hytera tool

Needs: the Hytera tool, a private command-line tool for `.rcdx` files. radio-fleet calls it only through the command lines in `tools.hytera`.

1. Give the export and import command lines as argument lists. They run in the data root. The placeholders stand for the files, and each command must name exactly its own:

   ```yaml
   tools:
     hytera:
       export: [tools/hytera-export, '{base}', '{document}']
       import: [tools/hytera-import, '{document}', '{output}', '{base}', '{factory}']
   ```

   | Placeholder | File |
   |---|---|
   | `{base}` | the radio's `.rcdx` base file, with its secrets |
   | `{factory}` | an unmodified CPS factory image; added records take its defaults |
   | `{document}` | the YAML document that the export writes and the import reads |
   | `{output}` | the `.rcdx` file that the import writes |

2. Set `renderer: hytera`, `base` and `factory` in the profile. Both files stay outside every repository, so give absolute paths or paths outside the data root's repository:

   ```yaml
   hp785:
     renderer: hytera
     base: ../hytera/hp785.rcdx
     factory: ../hytera/hp785-factory.rcdx
   ```

3. Build:

   ```sh
   fleet build --radio hp785
   ```

4. Write `build/hp785/hp785.rcdx` to the radio yourself, as the Hytera tool describes.

The build exports the base, edits the digital and analog channels, contacts, RX group lists and zones of the export, and runs the import. A record is found by its name: a base record with the name of a generated one is changed in place and keeps its other settings. The import decodes its result again and fails, naming the field, when a value differs. That is the check. The export and the edited document stay in a temporary directory; only the checked `.rcdx` goes to `build/hp785/`.

The Hytera renderer carries FM and DMR. A channel name longer than 16 characters, or a table beyond its capacity, fails the import.

CAUTION: the `.rcdx` file in `build/` holds the secrets of the base. `fleet publish` copies it to the `equipment` directory. Keep `build/` and that directory out of every repository.
