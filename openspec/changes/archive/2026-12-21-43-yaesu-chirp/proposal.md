## Why

The FT-3185 and the FTX-1 are built through jayt only. The owner also uses CHIRP for both radios and wants to choose the tool in the profile, with the same selection and the same change report.

## What Changes

- Add the renderer value `chirp-image`. `chirp` stays the generic CSV renderer, and `jayt` stays as it is.
- Add `tools.chirp` to `fleet.yaml`: the Python interpreter of a separate CHIRP install and the CHIRP commit it was installed from.
- Add one adapter (`chirp_tool.py`) with a protocol, a command-line implementation and an error type, and a small script (`chirp_script.py`) that runs in the CHIRP install and uses CHIRP's file API only.
- Add the renderer `render/chirp_image.py`: it replaces the memories of the base, drops a channel that the driver's features cannot carry, and reads the written file back.
- Document the renderer in `SPEC.md`, the how-to and the reference pages.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `render-jayt` (R8): new rules R8.14 to R8.23 for the chirp-image renderer.
- `verify-gate` (R10): R10.1 names the read-back of a chirp-image output; R10.5, R10.6 and R10.7 hold for it.

## Out of scope

- The first build with a real CHIRP install and real bases (issue 31) is a manual check of the owner, for the SD card file and the USB image of the FTX-1. It is not a test.
- Download from and upload to the radio stay the owner's steps in CHIRP (G1).
- The list of external tools in the agent rules file does not name CHIRP yet. That file is protected: the owner changes it.
