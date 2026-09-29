# Secure CI/CD with GitHub Actions

This repository is a small CI example, not a deployable application. [`.github/workflows/security-scan.yml`](.github/workflows/security-scan.yml) runs five open-source scanners in parallel on every relevant push or pull request.

`app/main.py`, `requirements.txt`, and `Dockerfile` are fixtures. They contain insecure Python, old packages, and a rough Dockerfile so the scanners have something to report. Do not deploy that image.

## How to run it

The scan runs on GitHub, not on your machine.

1. Add the NVD API key once, or the dependency job stops before it scans:
   - Request a free key at [nvd.nist.gov/developers/request-an-api-key](https://nvd.nist.gov/developers/request-an-api-key).
   - In this repo open **Settings → Secrets and variables → Actions → New repository secret**.
   - Name: `NVD_API_KEY`.
2. Start a run in one of these ways:
   - Push a commit to `main` or `develop`.
   - Open or update a pull request into `main` or `develop`.
   - On GitHub open **Actions → Code Security Scan → Run workflow**, then choose the branch.
3. Open that run. Each job has a **Summary** with a finding count. Download the files from **Artifacts**.

A push to any other branch does not start this workflow. There is no local `npm start` or app server. You can still import the fixture locally:

```bash
python -c "from app.main import parse_expression; print(parse_expression('1+1'))"
```

`Dockerfile` is there for Hadolint. Building it installs the old packages in `requirements.txt`.

## What a green job means

The five jobs do not use the same pass/fail rule.

| Job | Version | Green means | Report |
| --- | --- | --- | --- |
| Semgrep | 1.178.0, rules `p/python`, Python 3.12 | The tool finished. Findings do not fail the job (`--no-error`). A crash does. | `semgrep-report` (JSON) |
| OWASP Dependency-Check | 13.0.0, Java 21 | The scan finished and wrote `dependency-check-report.html`. Known CVEs do not fail the job (`--failOnCVSS 11`). A missing NVD key, a failed NVD update, or a missing HTML report does. | `dependency-check-report` (HTML, JSON, log) |
| Hadolint | 2.12.0 | No Dockerfile problems, and at least one `Dockerfile` or `Containerfile` was found. | `hadolint-report` (text) |
| TruffleHog | 3.97.9 | No verified, unknown, or unverified secrets in the Git history. | `trufflehog-report` (JSON lines) |
| zizmor | 1.30.1, offline | No security findings in `.github/workflows`. Exit codes 11–14 mean findings. | `zizmor-report` (JSON) |

If a report file is missing, the upload step fails. A green check with no artifact is not a successful scan.

On the current fixtures, expect Semgrep to stay green and list findings in the summary, Hadolint to fail, and TruffleHog to pass. Dependency-Check fails until `NVD_API_KEY` is set; after that it should pass and list CVEs in the summary, because the CVSS threshold is 11. zizmor fails when the workflow itself has security findings, such as unpinned actions.

The NVD database is cached per UTC day, and only after a successful dependency scan.

## Make findings fail the build

Hadolint, TruffleHog, and zizmor already fail their jobs when they have something to report. To do the same for the other two, edit the workflow:

- Dependency-Check: change `--failOnCVSS 11` to `--failOnCVSS 7` (High and Critical).
- Semgrep: replace `--no-error` with `--error`.
