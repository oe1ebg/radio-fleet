# Checks CI and the factory's gate run. Data-free: no network, no radio data.
ci:
    uv sync --locked
    uv run ruff check
    uv run ruff format --check
    uv run mypy
    uv run zizmor --offline .github/workflows
    uv run pytest -q
    just spec-validate

test:
    uv run pytest -q

# Tests that need dmrconf (qdmr 0.15); fails instead of skipping when dmrconf is missing.
test-dmrconf:
    FLEET_REQUIRE_DMRCONF=1 uv run pytest -q -m dmrconf

# The pinned OpenSpec CLI (dev tool, from package-lock.json) with the given arguments. Telemetry off.
spec *args:
    npm ci --ignore-scripts --no-audit --no-fund --silent
    OPENSPEC_TELEMETRY=0 DO_NOT_TRACK=1 ./node_modules/.bin/openspec {{args}}

# Validate all specifications and changes in strict mode, without a prompt.
spec-validate:
    just spec validate --all --strict --no-interactive
