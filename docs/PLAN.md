# Plan

Work comes in as GitHub issues and is delivered through the SDLC pack that ships with Archon (0.18.0 or later), with the project settings in `.archon/packs/sdlc.yaml` and the project policy in `.archon/sdlc/policy/`:

1. A maintainer (`.archon/sdlc/policy/maintainers.json`) labels an issue `archon-triage`.
2. Intake triages it against SPEC.md and labels its route: deliver, plan, investigate, or a question for the maintainer.
3. The build queue takes a routed issue to a reviewed pull request with green CI, one round per run, and asks the maintainer when the issue does not decide something.
4. Merging is the owner's step: the owner merges the ready pull request on GitHub.

An issue states the problem, why it matters, the outcome, the invariants and the acceptance, and names the requirement it serves. Work on the owner's private data and on real radios is not an issue for the pack. The steps below were delivered before the pack, one pull request each.

The trigger bindings, the signing identity of the runs and the concurrency are set on the owner's machine, not in this repository.

| Step | Requirements | Content |
|---|---|---|
| 1 | R1, R2 | `radio_fleet.model`, MCP fetch to `snapshots/`, snapshot reader; `fleet fetch`. |
| 2 | R3, R4 | Own lists, talkgroups, overrides, DMR templates; `fleet.yaml` schema and selection; `fleet select --radio R` prints the selection and the drops. Example `fleet.yaml` with every radio of SPEC.md. |
| 2b | R13, G2 | Data root: `--data` and `FLEET_DATA`; a named file that is missing is an error. Move `fleet.yaml`, `sources/` and `snapshots/` to `examples/` with synthetic data only. Tests that read example data use `examples/`. Update the layout in README.md and AGENTS.md. |
| 3 | R5, R10 | qdmr renderer and `dmrconf verify` gate; `fleet build --radio R`. |
| 4 | R6, R7 | CHIRP and FT5D renderers. |
| 5 | R8 | jayt adapter and Yaesu renderer (FT-3185 first). |
| 6 | R9 | Hytera tool adapter and Hytera renderer. |
| 7 | R11, R12 | `CHANGES.md`, `fleet publish`, `fleet applied`. |
| 8a | R4, R5 | Zones and scan lists: a limit that is not given means no limit (today it means 0); scan-list rules and generated qdmr scan lists with limits and drops (#21); generated channels refer to their scan list; hand-made base channels join generated zones and scan lists by name; the qdmr base reader keeps `!default` and `!selected`. |
| 8b | R2, R3, R4 | Channel data: receive-only channels; power levels mapped per radio; overrides narrowed by band, mode and radio that set or clear any field, and a report of overrides that match nothing; several DMR templates per radio; region per mode and excluded callsigns; upstream names that tell the bands of one callsign apart. |
| 8c | R6, R12 | CHIRP `TStep`, `Skip` and `Comment`; `equipment_dir` per radio for `fleet publish`; CLI fixes: `--data` also before the command, `publish` and `applied` without `--snapshots`, a qdmr power error names the profile or own list instead of the base. |
| 9 | R3, R14 | DMR contacts (#20): talkgroups with a network and the example BrandMeister and IPSC2 talkgroups; radioid.net download and snapshot in `fleet fetch`; `sources/contacts.yaml`; profile `contacts` with countries and limit; private-call contacts in the qdmr and Hytera renderers; the drops in the build report. |

Steps 8a to 8c close the gaps that the first real builds of the CHIRP and qdmr radios showed. Run them one after the other: all three change selection or the renderers. The jayt renderer writes FT-3185 (FM) and FTX-1 (FM and C4FM) documents (issue #30).

After step 2b, the owner creates the private data repository (R13) and seeds the own lists from the current configs there (local, with real data, not in a workflow run). Real qdmr bases go to that repository, not to `bases/` here; step 3 tests use synthetic bases. After each renderer step, the owner builds the real radio once with `--data` and checks `CHANGES.md` against today's hand-made config.
