## Why

The requirements R1 to R14 were one list in `SPEC.md`. A list like this cannot show which rule has a test, and a rule cannot change without a rewrite of the list. Issue 42 turns each requirement into an OpenSpec capability, with rules that have stable IDs, scenarios and a Tests line.

## What Changes

- Add 14 capabilities under `openspec/specs/`, one for each old requirement. Each rule is a requirement `R<n>.<m>` with SHALL or SHALL NOT, at least one WHEN/THEN scenario and one Tests line.
- Add `design.md` to the capabilities that have a decision with a reason in `SPEC.md`.
- Cut `SPEC.md` to the goal, the radio table, a table of links to the capabilities, and the rules G1 and G2.
- Add the pinned OpenSpec CLI (`@fission-ai/openspec` 2.4.1, development only) with `package.json` and `package-lock.json`, the recipes `just spec` and `just spec-validate`, and the agent skills in `.agents/skills`, linked from `.claude/skills`.
- Add `tests/test_openspec.py`, a data-free test of the rules of this repository for the capabilities.
- The program and its tests do not change. The specifications describe what the code does now. Where `SPEC.md` and the code differ, the code wins and the difference is in the list of conflicts below.

## Capabilities

### New Capabilities

- `fetch-snapshot`: R1
- `channel-model`: R2
- `own-lists`: R3
- `radio-profiles`: R4
- `render-qdmr`: R5
- `render-chirp`: R6
- `render-ft5d`: R7
- `render-jayt`: R8
- `render-hytera`: R9
- `verify-gate`: R10
- `change-report`: R11
- `publish-applied`: R12
- `data-root`: R13
- `dmr-contacts`: R14

### Modified Capabilities

None.

## Impact

- New: `openspec/`, `package.json`, `package-lock.json`, `.agents/skills/`, `.claude/skills/openspec-*`, `tests/test_openspec.py`.
- Changed: `SPEC.md`, `README.md`, `docs/README.md`, `Justfile`, `.gitignore`.
- `just ci` needs Node and npm and runs `just spec-validate`.
- Out of scope: any change to the code, to the tests that exist, to `AGENTS.md`, to `.github/` and to `.archon/`. The owner applies those edits (see Owner steps).

## Mapping of the old requirements

Each rule bullet and each Accept sentence of `SPEC.md` before this change, with its capability and requirement IDs. "Added" means that the requirement states code behavior that `SPEC.md` did not have.

| Old text | Capability | Requirement |
|---|---|---|
| R1 rule 1: read the sources through MCP, pinned | fetch-snapshot | R1.1 |
| R1 rule 2: one snapshot per source, sorted, fixed columns | fetch-snapshot | R1.2 |
| R1 rule 3: use MCP's CSV output (reason in design.md) | fetch-snapshot | R1.6 |
| R1 Accept: byte-identical snapshots | fetch-snapshot | R1.3 |
| R1 Accept: `--offline` without network | fetch-snapshot | R1.4, R1.7, R1.8 (see conflicts) |
| R1 added: a failed fetch keeps the snapshot, the others go on, the status is 1 | fetch-snapshot | R1.5, R1.9, R1.10 |
| R2 rule 1: the canonical model | channel-model | R2.1 |
| R2 rule 2: the reader and the TX fields | channel-model | R2.2, R2.3, R2.6 |
| R2 rule 3: receive-only channels | channel-model | R2.4, R2.5, R2.7 |
| R2 Accept: FM and DMR rows convert | channel-model | R2.2 |
| R2 Accept: receive-only kept, output cannot transmit | channel-model | R2.4, R2.5, R2.7 |
| R3 rule 1: own lists as YAML files; talkgroups defined once | own-lists | R3.1, R3.2, R3.11 |
| R3 rule 2: talkgroup networks, unique names, templates, no built-in talkgroups | own-lists | R3.2, R3.3, R3.4, R3.11 |
| R3 rule 3: overrides | own-lists | R3.5, R3.6, R3.7, R3.8, R3.12 |
| R3 rule 4: DMR templates and the profile's templates | own-lists | R3.9, R3.10 |
| R3 Accept: override without reason refused | own-lists | R3.5 |
| R3 Accept: override applied and reported | own-lists | R3.6, R3.12 |
| R3 Accept: override narrowed to a band | own-lists | R3.6 |
| R3 Accept: override that matches nothing | own-lists | R3.8 |
| R3 Accept: DMR expansion and the other template | own-lists | R3.9, R3.10 |
| R3 Accept: talkgroup with a network; name in two networks | own-lists | R3.2, R3.11 |
| R4 rule: radios named in `fleet.yaml`, renderer, base, own lists | radio-profiles | R4.1 |
| R4 rule: capability | radio-profiles | R4.2, R4.15 |
| R4 rule: region and exclusions | radio-profiles | R4.3 |
| R4 rule: zone and scan-list rules | radio-profiles | R4.5, R4.17 |
| R4 rule: power as a level or watts | radio-profiles | R4.6, R4.7, R4.9, R4.10, R4.13, R4.14, R4.19 (see conflicts) |
| R4 rule: stepped power range | radio-profiles | R4.8 (see conflicts) |
| R4 rule: data root with watts builds unchanged | radio-profiles | R4.11 |
| R4 rule: naming | radio-profiles | R4.12, R4.18 |
| R4 rule: selection drops with a reason | radio-profiles | R4.4, R4.16 |
| R4 Accept: synthetic fleet selection | radio-profiles | R4.4, R4.16 |
| R4 Accept: no zone or scan-list limits | radio-profiles | R4.15 |
| R4 Accept: power High in every renderer | radio-profiles | R4.6, R4.13 |
| R4 Accept: nearest level, tie, range, report line | radio-profiles | R4.7, R4.8, R4.9 |
| R4 Accept: no map fails with the profile's name | radio-profiles | R4.10 |
| R4 Accept: excluded callsign | radio-profiles | R4.3 |
| R5 rule 1: merge into the base | render-qdmr | R5.1, R5.8 |
| R5 rule 2: `gen_` prefix (reason in design.md) | render-qdmr | R5.2 |
| R5 rule 3: reuse a contact with the same number | render-qdmr | R5.3 |
| R5 rule 4: scan lists from the rules | render-qdmr | R5.4, R5.9, R5.10 |
| R5 rule 5: qdmr tags | render-qdmr | R5.5, R5.11 |
| R5 Accept: rendering twice; hand-made objects unchanged | render-qdmr | R5.6, R5.8 |
| R5 Accept: `dmrconf verify` passes | render-qdmr | R5.7 |
| R6 rule 1: CHIRP columns | render-chirp | R6.1 |
| R6 rule 2: memory count and name length | render-chirp | R6.2 |
| R6 rule 3: TStep, Skip, Comment | render-chirp | R6.3, R6.4, R6.5, R6.8, R6.9, R6.10 |
| R6 Accept: repeater, simplex, CTCSS, DCS rows | render-chirp | R6.1 |
| R6 Accept: memory limit drops | render-chirp | R6.2 |
| R6 Accept: step and skip | render-chirp | R6.3, R6.4, R6.8 |
| R6 added: refusals, one memory for a repeated channel | render-chirp | R6.6, R6.7, R6.11 |
| R7 rule: ADMS-14 CSV through MCP, banks (reason in design.md) | render-ft5d | R7.1 |
| R7 Accept: CSV with the expected banks | render-ft5d | R7.1 |
| R7 added: at most 24 banks, refusals, CSV check | render-ft5d | R7.2, R7.3, R7.4, R7.5 |
| R8 rule 1: adapter with export, import, check | render-jayt | R8.1, R8.9 |
| R8 rule 2: edit the channel part; keep the other keys | render-jayt | R8.2, R8.8 (see conflicts) |
| R8 rule 3: FTX-1 has no power and no zones | render-jayt | R8.3, R8.4, R8.10, R8.11 (see conflicts) |
| R8 rule 4: path and commit in `fleet.yaml` | render-jayt | R8.7 |
| R8 rule 5: a missing command is a gap | render-jayt | R8.5, R8.12 |
| R8 Accept: fake jayt | render-jayt | R8.2 |
| R8 added: a refusal fails the build | render-jayt | R8.6, R8.13 |
| R9 rule 1: the tool is configured, not named | render-hytera | R9.1, R9.11 |
| R9 rule 2: export, import, post-check | render-hytera | R9.2, R9.12 |
| R9 rule 3: tables that the renderer edits | render-hytera | R9.3, R9.13 |
| R9 rule 4: unique names (reason in design.md); contact names | render-hytera | R9.4, R9.5, R9.9, R9.14, R9.15 |
| R9 rule 5: base files outside the repository, no secret | render-hytera | R9.6, R9.10 |
| R9 rule 6: a later tool replaces the command lines | render-hytera | R9.1 (see conflicts) |
| R9 Accept: fake tool, base path, unique names, cut contact name | render-hytera | R9.2, R9.3, R9.4, R9.5, R9.10, R9.12, R9.13 |
| R9 added: tool failures, bad exports | render-hytera | R9.7, R9.8, R9.16, R9.17 |
| R10 rule 1: each output's check | verify-gate | R10.1 |
| R10 rule 2: a failed check fails the build | verify-gate | R10.2, R10.5, R10.6, R10.7 |
| R10 Accept: failing fake check | verify-gate | R10.2, R10.5, R10.6, R10.7 |
| R10 added: write after the check; dmrconf messages | verify-gate | R10.3, R10.4, R10.8, R10.9 |
| R11 rule 1: the report's content | change-report | R11.1, R11.3, R11.8 |
| R11 rule 2: compare with the last applied build | change-report | R11.2 |
| R11 Accept: before and after | change-report | R11.1 |
| R11 added: not built, broken records, write errors, no base path | change-report | R11.4, R11.5, R11.6, R11.7, R11.9 |
| R12 rule 1: publish | publish-applied | R12.1, R12.2, R12.3, R12.5, R12.6 |
| R12 rule 2: applied | publish-applied | R12.4, R12.7, R12.8 |
| R12 Accept: publish refuses a target; applied records the digest | publish-applied | R12.2, R12.4 |
| R13 rule 1: one data root | data-root | R13.1 |
| R13 rule 2: `--data`, `FLEET_DATA`, current directory; single-path options | data-root | R13.2, R13.3 |
| R13 rule 3: paths relative to the data root | data-root | R13.4 |
| R13 rule 4: private data root; synthetic examples | data-root | R13.6, R13.8 |
| R13 rule 5: a named file must exist | data-root | R13.5, R13.7 |
| R13 Accept: another directory gives the same output | data-root | R13.2 |
| R13 Accept: `FLEET_DATA`; `--data` wins | data-root | R13.2 |
| R13 Accept: missing own list fails with its name | data-root | R13.5 |
| R14 rule 1: the radioid.net dump and its snapshot | dmr-contacts | R14.1, R14.2, R14.3, R14.12, R14.13 |
| R14 rule 2: the owner's contact list | dmr-contacts | R14.4, R14.5, R14.14, R14.15 |
| R14 rule 3: contacts and limit of a profile | dmr-contacts | R14.6, R14.7, R14.16 |
| R14 rule 4: contact name | dmr-contacts | R14.8, R14.17 |
| R14 rule 5: private calls; only qdmr and Hytera | dmr-contacts | R14.9, R14.10 |
| R14 rule 6: the callsign database is the owner's step | dmr-contacts | R14.11 |
| R14 Accept: byte-identical, offline | dmr-contacts | R14.3, R14.13 |
| R14 Accept: owner's contacts first, then country IDs | dmr-contacts | R14.6, R14.16 |
| R14 Accept: two IDs; unknown callsign | dmr-contacts | R14.5, R14.14 |
| R14 Accept: list longer than the limit | dmr-contacts | R14.7 |
| R14 Accept: qdmr and Hytera write and reuse | dmr-contacts | R14.9 |
| R14 Accept: CHIRP refuses contacts | dmr-contacts | R14.10 |

## Conflicts

Where `SPEC.md`, the docs or a test disagree with the code, the requirement follows the code and the code is not changed.

| Requirement | Old text | Behavior of the code |
|---|---|---|
| R3.2, R3.11 | A talkgroup is a number, or a number with a `network`. | A talkgroup is a number. Its network is the group key under `networks:`. A talkgroup in the top-level `talkgroups:` map has no network. A name is defined once across both forms. |
| R3.4 | (not in the old text) | A missing `talkgroups.yaml`, `overrides.yaml`, `dmr_templates.yaml` or `contacts.yaml` reads as empty and is not an error. |
| R3.7 | An override can set or clear any R2 field. | An override cannot clear the name, the frequencies, the mode or the receive-only flag, and cannot set the source. |
| R4.2 | A limit that is not given means no limit. | The channel limit and the name length are required. Zone and scan-list limits are optional. |
| R1.8 | `--offline` builds from the snapshot. | Only `fleet fetch` has `--offline`. `fleet build --offline` is a usage error. `fleet select` and `fleet build` always read snapshots only. |
| R4.6, R4.10, R4.13, R4.14 | A level maps through `power_levels`, and a level without a value fails. | The qdmr, jayt and Hytera renderers have default values for levels that the profile leaves out, so High resolves without `power_levels`. A profile `power` can be a fixed value of the radio, such as `LOW2`. A channel that sets its own power with such a profile fails the selection and the build (R4.19). |
| R4.8 | A stepped range of watts with `power_range`. | `fleet.yaml` refuses `power_range` for every renderer. Only the rounding rule exists and is tested on its own. |
| R5.8 | Keep its settings and every hand-made object. | The base is read and written again with a YAML library, so comments of the base are not kept. |
| R5.7 | `dmrconf verify -R <radio>` | The program calls `dmrconf verify --radio <radio>`. |
| R6.3, R6.8 | `TStep` comes from the profile. | When the step does not divide the frequency and the offset, the program uses the coarsest of 12.5, 6.25, 5 and 2.5 kHz that fits. With the default 12.5 kHz the result is always finer, for example 6.25 kHz for PMR 1. |
| R6.2 | The memory limit drops channels with a reason. | The selection drops them. A name that is too long is cut, not dropped. |
| R7.2, R7.3 | Banks from the profile. | More than 24 zones, a DCS channel, a different RX tone or a repeated name fails the whole build. |
| R8.1 | `jayt import --format ... --template BASE` | The adapter calls import without `--format`. |
| R8.2 | The renderer edits only the channel part of the document. | The renderer writes the whole document again and keeps its other keys. It builds the FT-3185 slots from scratch. |
| R8.3 | An FTX-1 profile or channel takes no power key. | `fleet.yaml` loads the profile keys and the build refuses them. A channel's level Max, High, Low or Min is set to none and the build succeeds. Mid has no jayt default, so it fails the build. |
| R9.2 | A lossless YAML document. | The renderer reads the document as YAML 1.1 and drops comments. |
| R9.1 | A later tool replaces the command lines without a change to the code. | `fleet.yaml` must name exactly the placeholders of the adapter, so a tool with other files needs a code change. |
| R9.5 | When another contact has the cut name, it ends in its number. | The number is added only when the program cut the name. A name that another number has, uncut, is refused (R9.9). |
| R11.3 | Compared by name and field. | A repeated name is told apart by mode and order. |
| R12.1, R12.4 | Publish copies `build/<radio>/`. Applied records the digest. | Publish also copies the build record. Applied also stores the date and the channels. |
| R14.1, R14.13 | `fleet fetch` also downloads the dump. | With `--source` the program does not download it. With `--offline` it reads the existing snapshot. |
| R9.6, R9.10 | No secret and no base path on the terminal. | Only secrets stay off the terminal and out of logs. The base path stays out of committed files and the report. The terminal shows `no file <path>` for a missing file (R13.5). |
| R14.5 | An unknown ID is an error unless the entry gives the ID. | An entry with an ID never fails. Only an entry with a callsign only fails. |
| R14.8 | A contact's name is its callsign. | The name of the entry replaces it, and a repeated name ends in the number. |

## Owner steps

These edits are not applied yet. They are in protected files, so this change leaves them out. Apply them on the pull request branch, or in a separate pull request. Apply the Dependabot edit before or together with the merge of this change: the present workflow could merge an npm security update by itself.

### AGENTS.md

Add this section after "Rules":

```markdown
## Specifications (OpenSpec)

The requirements are in `openspec/specs/`: one capability for each of R1 to R14, each rule with an ID `R<n>.<m>`, scenarios and a Tests line. `SPEC.md` has the goal, the radios and the rules G1 and G2. A specification never overrides G1 or G2.

The cycle of a change that adds or changes behavior:

1. Read the capabilities that the change touches.
2. Write the change with `just spec new change <issue-number>-<slug>`. Add a delta specification for each capability, a proposal and tasks.
3. Implement the tasks. Each commit names the IDs that it serves.
4. Run `just spec-validate` and `just ci`.
5. Archive the change with `just spec archive <issue-number>-<slug> --yes`, in the same pull request.

A change without new behavior (a fix of a defect, a refactor, a dependency update, documentation) needs no OpenSpec change.
```

Replace the rule "Trace work to the spec" with:

```markdown
- **Trace work to the spec.** Every change serves a requirement of `openspec/specs/` (an ID such as `R5.2`, or a capability `R1`..`R14`) or one of the rules `G1`, `G2` of `SPEC.md`. Name it in the commit body and the PR. Work that serves none is out of scope: stop and say so.
```

In "Commands" add:

```markdown
just spec <args>   # the pinned OpenSpec CLI (needs Node and npm; telemetry off)
just spec-validate # validate all specifications and changes in strict mode
```

In "Layout" add these lines:

```
openspec/                specifications (specs/) and archived changes (changes/archive/)
.agents/skills/          OpenSpec agent skills, linked from .claude/skills/
package.json             pins the OpenSpec CLI (development only)
```

Parts of G1 and G2 that only `SPEC.md` has now. Add them to the G1 and G2 rules, so that no rule is lost when `SPEC.md` is cut further:

- G1: writing a file to a radio is the owner's manual step in qdmr, CHIRP, ADMS, jayt or the Hytera tool.
- G2: the data repository of the owner may commit own lists, talkgroups, overrides, DMR templates, upstream snapshots (CC BY 4.0: keep the source columns), the owner's contact list, the radioid.net snapshot, qdmr base files, `fleet.yaml` and `applied.yaml`. The radioid.net snapshot holds callsigns and names of persons and is never copied to this repository.

### .github/workflows/ci.yml

Add this job after `dmrconf`. It uses the Node of the runner image and the checkout action that the workflow already pins:

```yaml
  spec:
    name: spec
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - run: npm ci --ignore-scripts --no-audit --no-fund
      - run: ./node_modules/.bin/openspec validate --all --strict --no-interactive
        env:
          OPENSPEC_TELEMETRY: "0"
          DO_NOT_TRACK: "1"
```

Change the `needs` of `ci-result` to:

```yaml
    needs: [test, zizmor, dmrconf, spec]
```

### .github/dependabot.yml

Add the weekly npm entry, with no auto-merge group:

```yaml
  - package-ecosystem: npm
    directory: /
    schedule:
      interval: weekly
    groups:
      npm-minor-patch:
        update-types: [minor, patch]
```

### .github/workflows/dependabot-automerge.yml

Allow auto-merge for GitHub Actions and uv only. Replace the `if` of the step "Enable auto-merge (minor, patch)" with:

```yaml
        if: >-
          (steps.meta.outputs.package-ecosystem == 'github_actions' ||
           steps.meta.outputs.package-ecosystem == 'uv') &&
          (steps.meta.outputs.update-type == 'version-update:semver-minor' ||
           steps.meta.outputs.update-type == 'version-update:semver-patch')
```

An npm update then waits for the owner. Apply this edit before or together with the merge of this change.

### .archon/factory.json

- Add `node` and `npm` to `required_tools`.
- Change `requirement_pattern` to `[RG][0-9]+(\\.[0-9]+)?`. It matches `R5.1` in full, and `R5`, `G1` and `G2`.
- The key that tells the factory to read the IDs from `openspec/specs/` instead of `SPEC.md` depends on the OpenSpec support of the factory. Set it when the factory has it. Until then the factory reads the IDs from `SPEC.md`, which keeps the old IDs and the text of G1 and G2.
