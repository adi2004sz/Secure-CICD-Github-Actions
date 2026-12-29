# Secure CI/CD with GitHub Actions

[![Self-test](https://github.com/adi2004sz/Secure-CICD-Github-Actions/actions/workflows/self-test.yml/badge.svg?branch=main)](https://github.com/adi2004sz/Secure-CICD-Github-Actions/actions/workflows/self-test.yml)

A reusable security scan for GitHub Actions and GitLab CI. It uses only free, open-source scanners and needs no API key by default.

| Job | Looks for | Fails when | Artifact |
| --- | --- | --- | --- |
| Semgrep 1.178.0 | Insecure code | Any finding, or no file matches the rules | `semgrep-report` |
| OSV-Scanner 2.8.1 | Vulnerable dependencies | Any known vulnerability, or no manifest found | `osv-report` |
| Hadolint 2.12.0 | Dockerfile mistakes | Any finding, or no Dockerfile found | `hadolint-report` |
| TruffleHog 3.97.9 | Secrets in the Git history | Any result, verified or not | `trufflehog-report` |
| zizmor 1.30.1 | Insecure GitHub workflows | Any finding | `zizmor-report` |
| Syft 1.58.0 | Nothing, it writes a CycloneDX SBOM | Only on an error | `sbom` |
| Dependency-Check 13.0.0 (optional) | Vulnerable dependencies, from NVD | CVSS 7 or higher, or no `NVD_API_KEY` | `dependency-check-report` |

A scanner that cannot do its job fails. It never passes silently.

## Use it in your repository

```yaml
name: Security
on: [push, pull_request]

permissions:
  contents: read

jobs:
  security:
    uses: adi2004sz/Secure-CICD-Github-Actions/.github/workflows/security-scan.yml@v2
    with:
      semgrep-config: p/python p/c
      run-hadolint: false
```

| Input | Default | |
| --- | --- | --- |
| `semgrep-config` | `p/python` | [Semgrep rulesets](https://semgrep.dev/explore), separated by spaces. `p/security-audit` adds stricter rules, such as `eval()` |
| `run-osv` | `true` | Set to `false` if the project has no dependency manifest |
| `run-hadolint` | `true` | Set to `false` if the project has no Dockerfile |
| `run-dependency-check` | `false` | Needs the `NVD_API_KEY` secret ([free key](https://nvd.nist.gov/developers/request-an-api-key)) |
| `generate-sbom` | `true` | |
| `fail-on-findings` | `true` | `false` only reports. Scanner errors still fail |

Semgrep, OSV-Scanner, Hadolint and zizmor also write SARIF into their artifacts. To see the results in the **Security** tab, copy the `code-scanning` job from [`self-test.yml`](.github/workflows/self-test.yml). It is a separate job, so the scan itself never needs write permissions.

### GitLab

After you import or mirror this project on GitLab:

```yaml
include:
  - project: "adi2004sz/Secure-CICD-Github-Actions"
    ref: v2
    file: "/.gitlab-ci.yml"

variables:
  SEMGREP_CONFIG: "p/python p/c"
  RUN_HADOLINT: "false"
```

`RUN_OSV` and `RUN_DEPENDENCY_CHECK` work the same way.

## How the scan is tested

`app/`, `requirements.txt` and `Dockerfile` are unsafe on purpose. **Do not deploy them.**

[`self-test.yml`](.github/workflows/self-test.yml) runs on every push and pull request to `main`, and once a week. A green badge means that:

- each scanner caught its fixture: `eval()` and `shell=True`, `gets()` in C, old `requests` and `PyYAML`, the `:latest` tag ([`check_reports.py`](tests/check_reports.py));
- this repository's own workflows and Git history are clean;
- a planted fake password is reported without its value ([`check_redaction.sh`](tests/check_redaction.sh)).

Dependency-Check is not part of the self-test, because it needs a key.

## Security choices

- Secrets stay out of the logs and artifacts. The TruffleHog report keeps only the detector, commit, file, line and time.
- Actions are pinned to a commit SHA, and Dependabot proposes updates. Scanner binaries are checked against a SHA-256 checksum; update those by hand. Semgrep is pinned to a version, but its dependencies are not hash-locked.
- The scan has read-only permissions, and `actions/checkout` does not leave git credentials on the runner.

## License

[MIT](LICENSE)
