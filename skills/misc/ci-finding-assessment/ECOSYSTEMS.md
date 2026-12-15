# Ecosystem mechanics

Per-ecosystem commands for the `ci-finding-assessment` skill's Package Assess steps. Read the section matching the component's ecosystem; a repo can span several (a Python service with a Node frontend, plus the container image).

Each section answers the same four questions:

- **Trace:** who pulls the component in (direct or transitive), and does it ship (runtime) or not (dev-only)?
- **Delay:** does the repo hide fresh releases, and how do you exempt one package?
- **Floor:** how to force a minimum version without editing the parent.
- **Regenerate:** how to refresh the lockfile.

## Tool missing

When the package manager CLI is not installed, read the lockfile directly: find the component's entry, then search the other entries for what lists it as a dependency, walking up until you reach a direct dependency in the manifest. Say in the report that the trace came from the lockfile.

## Python (uv)

- **Trace:** `uv tree --invert --package <name>` for parents; `uv tree --no-dev` for runtime. The Dockerfile installs `--no-dev`, so a dev-only package never ships in the image.
- **Delay:** `exclude-newer = "7 days"` in `pyproject.toml` hides young releases from `uv lock`. Wait, or exempt that one package with `exclude-newer-package`, which bypasses the supply-chain delay.
- **Floor:** `[tool.uv] constraint-dependencies` in `pyproject.toml`, with a comment in the existing style (`# <parent> dep. <what it fixes> (CVE-...)`).
- **Regenerate:** `uv lock`.
- **Metadata (license, latest version):** `curl -s https://pypi.org/pypi/<name>/<version>/json | python3 -c "import sys,json; i=json.load(sys.stdin)['info']; print(i['version'], i.get('license_expression'))"`. The project-level `/pypi/<name>/json` (and `webfetch` on it) returns every release's wheel hashes, tens of KB for one field.

## JavaScript / TypeScript (pnpm, npm, yarn)

Identify the manager by its lockfile: `pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`.

- **Trace:**
  - pnpm: `pnpm why <name>`, `--prod` for runtime.
  - npm: `npm explain <name>`, `npm ls <name> --omit=dev` for runtime.
  - yarn: `yarn why <name>`.
  - A package under `devDependencies` only is dev-only; confirm against what the Dockerfile installs (`--prod`, `--omit=dev`, `--production`).
- **Delay:** look for a release-age setting (pnpm `minimumReleaseAge` with `minimumReleaseAgeExclude`; yarn berry `npmMinimalAgeGate`). The exclude list is the per-package exemption.
- **Floor:**
  - pnpm: `overrides` in `pnpm-workspace.yaml` (or `pnpm.overrides` in `package.json`), selector form `"<name>@<fixed": ">=<fixed>"`.
  - npm: `overrides` in `package.json`.
  - yarn: `resolutions` in `package.json`.
  - `package.json` takes no comments; put the CVE and parent in the commit message.
- **Regenerate:** `pnpm install --lockfile-only`, `npm install --package-lock-only`, or `yarn install`.

## Go

- **Trace:** `go mod why -m <module>`, `go mod graph`. `govulncheck ./...` reports whether the vulnerable function is called, which answers reachability directly.
- **Delay:** none by default; check the repo for a module proxy or cooldown policy.
- **Floor:** `go get <module>@<fixed>`; use `replace` in `go.mod` only for a fork or pin.
- **Regenerate:** `go mod tidy`.

## Rust (cargo)

- **Trace:** `cargo tree -i <crate>` for parents; `-e normal` drops dev and build dependencies.
- **Delay:** none by default.
- **Floor:** `cargo update -p <crate> --precise <fixed>` for a lockfile-only bump; raise the requirement in `Cargo.toml` when the parent's range blocks it.
- **Regenerate:** `cargo update -p <crate>` rewrites `Cargo.lock`.

## JVM (Maven, Gradle)

- **Trace:**
  - Maven: `mvn dependency:tree -Dincludes=<group>:<artifact>`.
  - Gradle: `gradle dependencyInsight --dependency <name> --configuration runtimeClasspath`.
  - Test and `provided` scopes are not runtime.
- **Delay:** none by default.
- **Floor:** Maven `<dependencyManagement>`; Gradle `constraints { }` block.
- **Regenerate:** Maven resolves on build; Gradle refreshes the lockfile with `--write-locks` when locking is on.

## OS package or tool binary

Nothing in the repo pins it. The Dockerfile base image (`wolfi-base:latest`) or a copied binary image (`ghcr.io/astral-sh/uv:latest`) supplies it.

- **Trace:** find the `FROM` or `COPY --from` line that brings it in.
- **Fix:** a rebuild pulls the latest image. If upstream has not shipped a fix, none exists to apply.

## Another ecosystem

Answer the four questions above from the ecosystem's own tooling: its dependency-tree command, its lockfile, its override or constraint mechanism, and any release-age setting in the repo. Name the commands you used in the report.
