# AGENTS.md

Rules for agents and people working in this repository.

## What this is

radio-fleet builds a checked CPS file for every radio of the owner from upstream repeater lists (through memory-channels-processor) and the owner's own lists. Scope and requirements: [`SPEC.md`](SPEC.md). Order of work: [`docs/PLAN.md`](docs/PLAN.md).

## Commands

```sh
uv sync            # once
just ci            # the checks CI and the factory's gate run (uv sync --locked, ruff, mypy strict, zizmor, pytest, OpenSpec validation)
just test-dmrconf  # tests marked `dmrconf`; fails instead of skipping when dmrconf is missing
just spec <args>   # the pinned OpenSpec CLI (needs Node and npm; telemetry off)
just spec-validate # validate all specifications and changes in strict mode
uv run fleet --help
```

Python 3.12, uv. Runtime dependencies: memory-channels-processor (git, pinned tag) and PyYAML. Add a dependency only when the step needs it, with `uv add`, and commit `uv.lock`.

## Rules

- **Trace work to the spec.** Every change serves a requirement of `openspec/specs/` (an ID such as `R5.2`, or a capability `R1`..`R14`) or one of the rules `G1`, `G2` of `SPEC.md`. Name it in the commit body and the PR. Work that serves none is out of scope: stop and say so.
- **G1: never talk to a radio.** No code opens a serial port, a USB device or a radio tool's write command. External tools are called only to export, import, convert or check files. Writing a file to a radio is the owner's manual step in qdmr, CHIRP, ADMS, jayt or the Hytera tool.
- **G2: data policy.**
  - This repository is public. The owner's real data (own lists, overrides, `fleet.yaml`, qdmr bases, home locator, DMR ID) lives in their private data repository (R13), never here. Example data in `examples/` is synthetic.
  - The owner's data repository may commit own lists, talkgroups, overrides, DMR templates, upstream snapshots (CC BY 4.0: keep the source columns), the owner's contact list, the radioid.net snapshot, qdmr base files, `fleet.yaml` and `applied.yaml`. The radioid.net snapshot holds callsigns and names of persons and is never copied to this repository.
  - Never commit:
    - Hytera `.rcdx` files or anything decoded from them;
    - radio images (`.img`, `.rdt`, `.FT3185`, `.FTX-1`, `.ft5d`);
    - build output;
    - secrets;
    - real codeplug exports;
    - the radioid.net snapshot or any real DMR ID list.
  - Tests use synthetic data only. Never print keys, passwords, serial numbers or MAC addresses.
- **External tools behind adapters.** qdmr/dmrconf, jayt and the owner's private Hytera tool are external CLIs. Each one is called through one adapter class with a fake for tests. Do not copy code from those repositories. A missing feature in a tool is reported, not patched here.
- **Public repository.** Never name the owner's private repositories (jayt is the exception) and never write a local path, in code, commits, PRs or docs. A private tool is named by its role, for example "the Hytera tool"; its paths and command lines live in the data-root `fleet.yaml`.
- **Tests are data-free and offline.** No test needs network, a real radio file or an installed radio tool. A test that needs `dmrconf` skips when it is missing.
- **Factory runs.** Work arrives as issues and runs through the factory's rcf workflows (`.archon/factory.json`, `product` profile). Building or writing a real radio, and work on the owner's private data root, are the owner's steps, never a run. An item whose acceptance needs real data, a radio image, a `.rcdx` file, the radioid.net snapshot or a private tool's files is restated with synthetic data, or waits for the owner. Runs never merge.
- **Commits:** Conventional Commits (`feat(render): ...`). Small PRs, one plan step each. Never merge, never force-push. Merging is the owner's step. Exception (owner decision 2026-12-17): when the owner approves the merge of a named PR directly in the dialog of the coordinating session, that session may put the PR in the merge queue, with green required checks and never with admin rights.
- **Dependabot exception:** the owner's standing authorization lets Dependabot's minor and patch updates (GitHub Actions, uv) merge through the merge queue of `main` by themselves, when `ci-result` passes (`.github/workflows/dependabot-automerge.yml`). It covers these updates only. Major updates and all other pull requests wait for the owner.

## Specifications (OpenSpec)

The requirements are in `openspec/specs/`: one capability for each of R1 to R14, each rule with an ID `R<n>.<m>`, scenarios and a Tests line. `SPEC.md` has the goal, the radios and the rules G1 and G2. A specification never overrides G1 or G2.

The cycle of a change that adds or changes behavior:

1. Read the capabilities that the change touches.
2. Write the change with `just spec new change <issue-number>-<slug>`. Add a delta specification for each capability, a proposal and tasks.
3. Implement the tasks. Each commit names the IDs that it serves.
4. Run `just spec-validate` and `just ci`.
5. Archive the change with `just spec archive <issue-number>-<slug> --yes`, in the same pull request.

A change without new behavior (a fix of a defect, a refactor, a dependency update, documentation) needs no OpenSpec change.

## Layout

A data root (R13) has `fleet.yaml`, `sources/`, `snapshots/`, `bases/`, `applied.yaml` and `build/`. The CLI takes it from `--data`, else `FLEET_DATA`, else the current directory. Tests that read example data use `examples/`.

```
examples/                synthetic data root: fleet.yaml, sources/, snapshots/, bases/
src/radio_fleet/         package; render/ holds one module per output
tests/                   data-free tests
openspec/                specifications (specs/) and archived changes (changes/archive/)
.agents/skills/          OpenSpec agent skills, linked from .claude/skills/
package.json             pins the OpenSpec CLI (development only)
.archon/                 factory.json: the factory descriptor (see docs/PLAN.md)
```
