## Decision: the FTX-1 profile takes no power keys and no zones

The memory channel of the FTX-1 carries FM or C4FM and has no transmit power field. The radio has no zones.

Reason: a power or a zone that cannot be written would be lost without a sign. The build refuses a power key and reports each zone as dropped.

## Decision: CHIRP runs as a subprocess in its own install

radio-fleet does not depend on CHIRP and does not import it. The adapter runs the interpreter of a separate CHIRP install with a small script of this package. The script uses CHIRP's file API (register the drivers, open a radio from a file, read and set memories, save the file) and exchanges JSON with the adapter. The interpreter runs with `-I`, so that no file in the current directory or in PYTHONPATH can shadow a module of CHIRP or Python.

Reason: CHIRP is a large application with its own dependencies and its own Python. A subprocess keeps both apart, needs no new dependency, and gives a test seam: tests run the real script against a small synthetic stand-in package named `chirp`.

## Decision: one CHIRP install, pinned by a commit

`tools.chirp` names one interpreter and one commit for all radios. The FT-3185 driver is pinned to the fork's branch by that commit until the driver is upstream. The FTX-1 driver must be in the same commit when both radios use CHIRP.

Reason: the driver decides what a memory can hold. A commit makes a build repeatable and names the driver in every error message.

## Decision: the driver's features decide what is dropped

A mode, tone, power label, name, character, step, skip or frequency that the driver does not list gives a drop with a reason that names CHIRP. This repository holds no table of radio limits for this renderer. jayt keeps its own rule and still fails the build for a tone it cannot carry.

Reason: the driver is the authority on its radio. A drop is visible in the build record and in the change report; a failed build would block every other channel.

## Decision: the FTX-1 transmit frequency is a split

An FTX-1 channel with another TX frequency is written as duplex `split` with the TX frequency, never as a shift.

Reason: a shift follows the shift that the radio's menu sets, so the radio could transmit on another frequency than the profile says.

## Decision: both FTX-1 bases

An FTX-1 base can be the SD card memory list file or the USB image. The same code path takes either: CHIRP detects the format from the file.

## Decision: a read-back is the check

CHIRP has no check command. The check opens the written file again in a new call and compares every memory with what was written, then compares the special memories with the base. Only a file that passes leaves the temporary directory.

Reason: it proves that the file is one the driver can read, and that no memory changed on the way.
