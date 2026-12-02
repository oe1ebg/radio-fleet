# Triage policy

radio-fleet's additions to the SDLC pack's default triage policy. Triage reads the
default first and this file after it.

- **Scope.** The direction document is [`SPEC.md`](../../../SPEC.md): an item is in scope
  when it serves one of its requirements (`R1`..`R14`, `G1`, `G2`). The working rules
  are in [`AGENTS.md`](../../../AGENTS.md). An item that serves no requirement waits for a
  maintainer, with the passage of `SPEC.md` it falls outside of.
- **The owner's steps are not runs.** Building a real radio, writing a radio, and any
  work on the owner's private data root happen outside this repository. An item that
  needs them waits for a maintainer; a run never asks for real data or a radio file.
- **G2 decides what a run may read.** An item whose acceptance needs real data, a radio
  image, a `.rcdx` file, the radioid.net snapshot or a private tool's files is not
  ready: planning restates it with synthetic data, or it waits for a maintainer.
