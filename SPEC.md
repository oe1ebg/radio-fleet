# radio-fleet specification

## Goal

One build turns the upstream repeater lists and the owner's own channel lists into a checked CPS file for every radio the owner has. A readable report says what changed since the file that is in the radio now.

## Radios

| Radio | Output | Tool that checks or builds it |
|---|---|---|
| AnyTone D878UV II Plus, D168UV | qdmr YAML | `dmrconf verify` (qdmr 0.15) |
| Baofeng UV-5R mini, UV-9R Pro, Retevis RT95 | CHIRP CSV | CHIRP (manual import) |
| Yaesu FT5D | ADMS-14 CSV | ADMS (manual import) |
| Yaesu FT-3185, FTX-1 | radio file | `jayt` (owner's project, in development) or CHIRP (`chirp-image`), chosen in the profile |
| Hytera HP785, HM785 | `.rcdx` | the owner's Hytera tool (private) for now; later a jayt-like Hytera product |

## Requirements

The requirements are OpenSpec capabilities in [`openspec/specs/`](openspec/specs/). Each rule has an ID `R<n>.<m>`, with scenarios and a Tests line. Tests are data-free: synthetic channels and fake tool adapters, no network and no real radio data. The rules G1 and G2 below stay here, and no specification overrides them.

| ID | Requirement | Capability |
|---|---|---|
| R1 | Fetch and snapshot | [`fetch-snapshot`](openspec/specs/fetch-snapshot/spec.md) |
| R2 | Channel model | [`channel-model`](openspec/specs/channel-model/spec.md) |
| R3 | Own lists | [`own-lists`](openspec/specs/own-lists/spec.md) |
| R4 | Radio profiles | [`radio-profiles`](openspec/specs/radio-profiles/spec.md) |
| R5 | qdmr renderer | [`render-qdmr`](openspec/specs/render-qdmr/spec.md) |
| R6 | CHIRP renderer | [`render-chirp`](openspec/specs/render-chirp/spec.md) |
| R7 | Yaesu FT5D renderer | [`render-ft5d`](openspec/specs/render-ft5d/spec.md) |
| R8 | Yaesu FT-3185 / FTX-1 through jayt or CHIRP | [`render-jayt`](openspec/specs/render-jayt/spec.md) |
| R9 | Hytera through the Hytera tool | [`render-hytera`](openspec/specs/render-hytera/spec.md) |
| R10 | Verify gate | [`verify-gate`](openspec/specs/verify-gate/spec.md) |
| R11 | Change report | [`change-report`](openspec/specs/change-report/spec.md) |
| R12 | Publish and applied | [`publish-applied`](openspec/specs/publish-applied/spec.md) |
| R13 | Data root | [`data-root`](openspec/specs/data-root/spec.md) |
| R14 | DMR ID contacts | [`dmr-contacts`](openspec/specs/dmr-contacts/spec.md) |

## Rules

- **G1 No radio access.** radio-fleet never talks to a radio, and nothing in it opens a serial or USB port. Writing a file to a radio is the owner's manual step in qdmr, CHIRP, ADMS, jayt or the Hytera tool.
- **G2 Data policy.**
  - This repository is public. It has code, tests and synthetic example data (`examples/`), and nothing of the owner's real data: no real own lists, overrides, home locator, DMR ID or base file.
  - The owner's private data repository (R13) may commit:
    - own lists, talkgroups, overrides, DMR templates;
    - upstream snapshots (ÖVSV data is CC BY 4.0: keep the source columns);
    - the owner's contact list and the radioid.net snapshot (it holds callsigns and names of persons: never copy it to this repository; tests use synthetic IDs);
    - qdmr base files;
    - `fleet.yaml` and `applied.yaml`.
  - No repository ever commits:
    - Hytera base files or anything derived from them;
    - radio images;
    - build output;
    - secrets.
  - Tests use synthetic data only.

## Plan

The order of the work is in [`docs/PLAN.md`](docs/PLAN.md).

Working with the specifications (`just spec`, `just spec-validate`): [`openspec/config.yaml`](openspec/config.yaml).
