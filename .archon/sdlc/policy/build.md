# Build queue policy

radio-fleet's additions to the SDLC pack's default build policy. The queue reads the
default first and this file after it.

- **Validation.** `just ci` is the full validation, as CI runs it. A round that changes
  a renderer that calls dmrconf also runs `just test-dmrconf` when dmrconf is installed.
- **Rules a change never breaks.** `AGENTS.md` holds them: trace the change to a
  requirement and name it in the commit body and the pull request; G1, no code talks to
  a radio; G2, no real data, radio file or secret in the repository; external tools only
  behind their adapter; no private repository, local path or private list named in code,
  commits, pull requests or docs. A stop that asks to relax one of these asks a
  maintainer.
- **Commits.** Conventional Commits that name the requirement, such as
  `feat(render): ... (R8)`. Never force-push a branch a maintainer has reviewed.
- **Done is a ready pull request.** The queue never merges: merging is the owner's step.
