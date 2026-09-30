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
| Semgrep | 1.178.0, rules `p/python`, Python 3.12 | No findings (`--error`). | `semgrep-report` (JSON) |
| OWASP Dependency-Check | 13.0.0, Java 21 | The scan finished, wrote HTML, and found nothing at CVSS 7 or higher. A missing NVD key or a missing report fails the job. | `dependency-check-report` (HTML, JSON, log) |
| Hadolint | 2.12.0 | No Dockerfile problems, and at least one `Dockerfile` or `Containerfile` was found. | `hadolint-report` (text) |
| TruffleHog | 3.97.9 | No verified, unknown, or unverified secrets in the Git history. | `trufflehog-report` (JSON lines) |
| zizmor | 1.30.1, offline | No security findings in `.github/workflows`. | `zizmor-report` (JSON) |

Downloaded scanner binaries are checked against a SHA-256 checksum before they run. GitHub Actions are pinned to a commit SHA, and `actions/checkout` does not leave git credentials on the runner. Semgrep is installed from PyPI at a pinned version; its dependency tree is not hash-locked.

If a report file is missing, the upload step fails. A green check with no artifact is not a successful scan.

On the current fixtures, Semgrep and Hadolint fail because the sample code and Dockerfile are intentionally unsafe. TruffleHog passes. Dependency-Check fails until `NVD_API_KEY` is set, and after that it fails again while `requests` 2.19.1 and `PyYAML` 5.3.1 still have high CVEs. zizmor should pass.

The NVD database is cached per UTC day, and only after a successful dependency scan. `main` cannot be deleted or force-pushed. A second reviewer is not required, because this is a single-owner repository. A collaborator who can push a branch can still change a pull-request workflow and read Actions secrets, so do not add untrusted collaborators.
