# GitLab mechanics

Commands and report shape for the `ci-finding-assessment` skill's Collect and Act phases, all through `glab`. Flag and subcommand names drift between `glab` versions — confirm with `glab api --help` / `glab issue create --help` before trusting the exact syntax below. Pass `-R <owner/repo>` to any `glab` command below when not run from inside the repo.

## Finding the MR's pipeline and jobs

1. Latest pipeline for the MR: `glab api projects/:id/merge_requests/<iid>/pipelines` — newest first; take the first entry's `id`.
2. Jobs in that pipeline: `glab api projects/:id/pipelines/<pipeline_id>/jobs`. Keep the jobs whose `name` matches a scanner stage: `sast`, `dependency_scanning`, `secret_detection`, `container_scanning`, `license_scanning`.
3. Each job's report artifact: `glab api projects/:id/jobs/<job_id>/artifacts/<path>`, where `<path>` is the filename below for that job's scanner.

## Report filenames by scanner

- SAST: `gl-sast-report.json`
- Dependency scanning: `gl-dependency-scanning-report.json`
- Secret detection: `gl-secret-detection-report.json`
- Container scanning: `gl-container-scanning-report.json`
- License scanning: `gl-license-scanning-report.json`

## Report shape

Each file follows GitLab's Security Report Schema: a top-level `vulnerabilities` array. Per entry: `id`, `category`, `name`, `message`, `description`, `severity`, `confidence`, `location` (`file`, `start_line`, and for dependency findings the `dependency` name/version), `identifiers` (array of `{type, name, value, url}` — the entry with `type: "cve"` is the CVE id), `solution`.

## Isolating findings this MR introduces

The MR pipeline's report lists every finding on that branch, pre-existing ones included. To keep only what this MR adds: pull the same report filename from the target branch's latest pipeline (its HEAD commit via `glab api projects/:id/repository/branches/<target>`, then that commit's pipeline and jobs, same steps as above), and diff the two `vulnerabilities` arrays by `id`. A finding present in the MR's report but absent from the target branch's report is new.

If the target branch has no matching pipeline or report — the scanner was just added, say — treat every finding in the MR's report as new and say so in the Collect summary.

## Filing an accepted-risk issue

Write the issue body to a file first (the vulnerability's own fields, then the Accepted-risk write-up) rather than passing long markdown inline, so formatting survives the shell:

```bash
glab issue create --title "Accepted risk: <component or location> (<CVE | rule id>)" --description "$(cat <file>)"
```

Before tagging it, check whether the repo already labels this kind of issue: `glab issue list --label security` (or browse recent issue labels). Match an existing convention; otherwise leave labels off rather than inventing one.
