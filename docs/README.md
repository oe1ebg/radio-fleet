# radio-fleet documentation

## Tutorial

- [Your first checked build](tutorial.md): from a fresh clone to a published and applied build, with the example data

## How-to guides

- [Set up your own data root](how-to/data-root.md)
- [Add an own channel list](how-to/own-list.md)
- [Define talkgroups and RX group lists](how-to/talkgroups.md)
- [Correct an upstream channel with an override](how-to/override.md)
- [Expand DMR repeaters with a template](how-to/dmr-template.md)
- [Add a radio profile](how-to/radio-profile.md)
- [Build and import per radio family](how-to/build-and-import.md): qdmr, CHIRP, ADMS-14, jayt, CHIRP for the FT-3185 and FTX-1, the Hytera tool
- [Review changes and mark a build applied](how-to/review-and-apply.md)

## Reference

- [`fleet` commands](reference/cli.md)
- [`fleet.yaml`](reference/fleet-yaml.md)
- [Data root](reference/data-root.md): layout, sources files, snapshots, `applied.yaml`, `build/`
- [`CHANGES.md`](reference/changes.md)
- [Exit codes and error messages](reference/errors.md)

## Explanation

- [How a build works](explanation.md)

## Project

- [Specification](../SPEC.md): the goal, the radios and the rules G1 and G2
- [Requirements as capabilities](../openspec/specs/): one capability for each of R1 to R14
- [Plan](PLAN.md)
- [Rules for contributors](../AGENTS.md)
