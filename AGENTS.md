# AGENTS.md

Rules for agents and people working in this repository.

## What this is

radio-fleet builds a checked CPS file for every radio of the owner from upstream repeater lists (through memory-channels-processor) and the owner's own lists. Scope and requirements: [`SPEC.md`](SPEC.md). Order of work: [`docs/PLAN.md`](docs/PLAN.md).

## Commands

```sh
uv sync            # once
just ci            # the checks CI and the factory's gate run (uv sync --locked, ruff, mypy strict, zizmor, pytest)
just test-dmrconf  # tests marked `dmrconf`; fails instead of skipping when dmrconf is missing
uv run fleet --help
```

Python 3.12, uv. Runtime dependencies: memory-channels-processor (git, pinned tag) and PyYAML. Add a dependency only when the step needs it, with `uv add`, and commit `uv.lock`.

## Rules

- **Trace work to the spec.** Every change serves a requirement (`R1`..`R14`, `G1`, `G2`) of `SPEC.md`. Name it in the commit body and the PR. Work that serves none is out of scope: stop and say so.
- **G1: never talk to a radio.** No code opens a serial port, a USB device or a radio tool's write command. External tools are called only to export, import, convert or check files.
- **G2: data policy.**
  - This repository is public. The owner's real data (own lists, overrides, `fleet.yaml`, qdmr bases, home locator, DMR ID) lives in their private data repository (R13), never here. Example data in `examples/` is synthetic.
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
- **Commits:** Conventional Commits (`feat(render): ...`). Small PRs, one plan step each. Never merge, never force-push. Merging is the owner's step.
- **Dependabot exception:** the owner's standing authorization lets Dependabot's minor and patch updates (GitHub Actions, uv) merge through the merge queue of `main` by themselves, when `ci-result` passes (`.github/workflows/dependabot-automerge.yml`). It covers these updates only. Major updates and all other pull requests wait for the owner.

## Layout

A data root (R13) has `fleet.yaml`, `sources/`, `snapshots/`, `bases/`, `applied.yaml` and `build/`. The CLI takes it from `--data`, else `FLEET_DATA`, else the current directory. Tests that read example data use `examples/`.

```
examples/                synthetic data root: fleet.yaml, sources/, snapshots/, bases/
src/radio_fleet/         package; render/ holds one module per output
tests/                   data-free tests
.archon/                 factory.json: the factory descriptor (see docs/PLAN.md)
```
