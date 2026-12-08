---
name: ci-finding-assessment
description: "Assess a package vulnerability, exposed secret, or code weakness flagged by CI in plain language and recommend fix or accept; fixes only after you decide."
disable-model-invocation: true
---

The user gave you a finding from a CI scan: a CVE id, a secret-detection hit, a code-weakness finding, a scanner job link, or a pasted report. Write for a developer who is not a security specialist, someone who could repeat your explanation to a teammate.

This skill has two phases. **Assess** is read-only: edit no files, rotate no credentials, leave lockfiles as they are. **Fix** starts only after the user chooses it.

0. **Classify the finding**, then jump to its Assess section below:
   - **Package** — a CVE tied to a dependency (Trivy, Snyk, Dependabot, Grype, npm audit, govulncheck).
   - **Secret** — a credential, key, or token found committed to the repo (Gitleaks, TruffleHog, GitGuardian, detect-secrets).
   - **Code** — an insecure pattern in our own source (Semgrep, CodeQL, Bandit, ESLint security rules, Trivy misconfig).

   The Report format, Fix phase, and Accepted-risk write-up at the end apply to all three.

## Assess — Package

Commands, config keys, and lockfile names differ per language. [`ECOSYSTEMS.md`](ECOSYSTEMS.md) holds them: at steps 2 and 4, read the section for the component's ecosystem (Python, JavaScript, Go, Rust, JVM, OS package).

1. **Pin the finding.** Establish the CVE, the vulnerable component and version, the fixed version, and which scanner raised it (the scanner jobs are the templates included at the top of `.gitlab-ci.yml`). Read the advisory itself (GitHub Advisory, OSV, NVD, the vendor); CVE details from memory are unreliable. Done when every one of the four is sourced from the report or advisory, or marked unknown.

2. **Trace the component.** Name the ecosystem (from the lockfile or the advisory), then find how the component reaches us: direct or transitive, and runtime or dev-only. A dev-only package ships only if the Dockerfile installs dev dependencies. Done when you can name the parent chain and whether it ships, from tool output or the lockfile; if the tool is missing, say the trace came from the lockfile.

3. **Judge exposure.** Decide whether the vulnerable code is *reachable*: does our source use the affected feature, and can untrusted input (a request) get to it? Done when you can say "reachable by X" or "not reachable because Y", backed by code you read.

4. **Scout the fix.** Work out what fixing would take, without doing it:
   - Is a fixed release out, and is it a patch, a minor, or a breaking major?
   - Is that release younger than the repo's release-age delay? A delay hides it from the resolver; the way through is waiting, or exempting that one package, which bypasses the supply-chain delay.
   - OS package or tool binary: a rebuild pulls the latest base image; if upstream has not shipped a fix, none exists to apply.
   - Rollback: is there an older release outside the affected range? Check the advisory's affected versions, and whether our code or a parent package's version constraint needs the version we have. Done when you can name the newest unaffected older version, or say why none is usable.

5. **Report, then stop** (see Report format below). Recommend accept only when neither an upgrade nor a rollback can land: no fixed release, a breaking major we cannot take now, or a fix blocked upstream, and no usable older release.

## Assess — Secret

1. **Pin the finding.** The secret's type (API key, password, token, private key), the file and line, the commit that introduced it, and which scanner raised it. Done when every one is sourced from the report, or marked unknown.

2. **Trace exposure.** How long has it been in git history (`git log -p -- <file>`, `git blame`), and is the repo's history visible beyond the current branch (pushed, mirrored, a public repo, a fork)? Treat the secret as live and compromised unless the provider confirms it was already revoked — never test it against the live service to check.

3. **Judge exposure.** What does the credential grant access to (a database, a cloud account, a third-party API, a signing key), and who could reach it from the exposure (anyone with repo read access, or the public)? Done when you can state the blast radius in one sentence.

4. **Scout the fix.** The fix is always rotate-and-remove: a new credential at the provider, the old one revoked, and the exposed value replaced in code with a reference to an env var or secrets manager. Separately, note whether the value should also be purged from git history — that needs a history rewrite (`git filter-repo` or BFG) and a force-push, which is destructive, affects every clone, and needs the user's own call and team coordination; name it as a follow-up decision, do not fold it into "the fix."

5. **Report, then stop** (see Report format below). Recommend accept only when the finding is a false positive: a placeholder, an already-revoked value, or a fixture that was never a real credential — state which.

## Assess — Code

1. **Pin the finding.** The rule id or CWE category, the file and line, and which scanner raised it. Read the rule's own description; a terse scanner message is often incomplete on its own.

2. **Trace reachability.** Read the flagged code and its callers: can untrusted input (a request, a file upload, a query param) reach the vulnerable line, or is it fed only trusted, internal values? Done when you can say "reachable by X" or "not reachable because Y", backed by code you read.

3. **Judge exposure.** What could an attacker achieve through this path (data exposure, injection, path traversal, RCE)? Done when you can state the impact in one sentence.

4. **Scout the fix.** Identify the secure pattern that replaces the flagged code (e.g. a parameterized query instead of string-built SQL, output encoding instead of raw interpolation, a safe deserializer) and its size — usually a local, same-file change. Note whether the pattern already exists elsewhere in the codebase to match.

5. **Report, then stop** (see Report format below). Recommend accept only when the finding is a false positive, or the input is validated or sanitized upstream in a way the scanner cannot see — name the exact mitigation and where it lives.

## Report format

- **What is wrong:** one or two sentences in everyday words. Define any unavoidable term inline.
- **Does it affect us:** a verdict (yes, no, not reachable) and the one-line reason from the Assess section's exposure step.
- **Fix, if we take it:** the exact change and its size from the Assess section's fix step.
- **Recommendation:** fix or accept, and why.

Then wait for the user's decision. When recommending accept, show the full assessment first, then the accepted-risk write-up directly beneath it, so the user can read the reasoning and judge the recommendation. When recommending fix, stop after the assessment — do not start the fix unprompted.

## Fix

Runs only when the user picks it.

- **Package:** add a version floor through the ecosystem's constraint mechanism (see `ECOSYSTEMS.md`), with a comment in the existing style where the file takes comments (`# <parent> dep. <what it fixes> (CVE-...)`), regenerate the lockfile, then run `make verify`. Done when the lockfile resolves to the fixed version and `make verify` is green. The scanner confirms on the next pipeline; say that confirmation is pending. For an OS package or tool binary, there is nothing to edit; tell the user a rebuild is the fix.
- **Secret:** confirm with the user that the credential has been rotated at the provider and the old value revoked before touching code. Then remove the exposed value from the current file, replacing it with a read from an env var or the project's secrets manager. Leave history scrubbing to the user's explicit go-ahead; it is a separate, destructive step.
- **Code:** apply the secure pattern from step 4, matching existing style. Run the test suite and, if available, the same scanner locally to confirm the finding clears.

## Accepted-risk write-up

Concise, in this shape, for the user to copy and paste. Produce it when recommending accept, or when the user chooses accept after a fix recommendation.

```markdown
## Accepted risk: <component or location> (<CVE | rule id | finding id>)

- **Issue:** <one sentence: the weakness and what an attacker could do with it>
- **Finding:** <id>, <advisory or rule link>, severity <score>, raised by <scanner>
- **Location:** <package+version, or file:line, or credential type+file>; <direct/transitive and runtime/dev-only, for a package finding>
- **Why we are not fixing it:** <no fixed release | breaking major | blocked upstream | false positive | already mitigated>
- **Why we cannot roll back or remove it now:** <reason — omit this line if it does not apply>
- **Our exposure:** <reachable or not, who could trigger it, mitigations already in place>
- **Future action:** <concrete trigger, e.g. "bump to >=X.Y.Z once released">
```
