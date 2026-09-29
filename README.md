# Secure CI/CD cu GitHub Actions

Flux de lucru care scanează codul la fiecare push și pull request, cu unelte open-source. Scopul este să prindă din timp cod nesigur, dependențe cu CVE-uri cunoscute, Dockerfiles scrise prost și secrete ajunse din greșeală în Git.

## Ce rulează

| Unealtă | Rol | Raport |
| --- | --- | --- |
| [Semgrep](https://github.com/semgrep/semgrep) | SAST: pattern-uri de cod nesigur | `semgrep-report` (JSON) |
| [OWASP Dependency-Check](https://github.com/dependency-check/DependencyCheck) 13.0.0 | SCA: CVE-uri în dependențe | `dependency-check-report` (HTML) |
| [Hadolint](https://github.com/hadolint/hadolint) 2.12.0 | Linter pentru Dockerfile | `hadolint-report` (text) |
| [TruffleHog](https://github.com/trufflesecurity/trufflehog) 3.97.9 | Secrete în fișiere și în istoricul Git | `trufflehog-report` (JSON) |

Workflow-ul este în [`.github/workflows/security-scan.yml`](.github/workflows/security-scan.yml). Cele patru joburi pornesc în paralel, ca o scanare lentă (Dependency-Check descarcă date NVD) să nu țină pe loc celelalte.

## Când pornește

- push pe `main` sau `develop`
- pull request către `main` sau `develop`
- rulare manuală (`workflow_dispatch`) din tabul Actions

Rezultatele se descarcă din run-ul GitHub Actions, secțiunea **Artifacts**. Un finding nu oprește celelalte joburi: Dependency-Check folosește `--failOnCVSS 11` (peste orice scor CVSS real) și `continue-on-error`, Semgrep rulează cu `--no-error`, Hadolint are `continue-on-error`.

`app/main.py`, `requirements.txt` și `Dockerfile` sunt exemple intenționat imperfecte, ca rapoartele să nu iasă goale. Nu conțin secrete. TruffleHog, pe un istoric curat, produce un JSON gol. Nu commita token-uri de test: push protection de la GitHub blochează pattern-urile cunoscute.

## Cheie NVD

Dependency-Check 9+ ia vulnerabilitățile din API-ul NVD. Fără cheie, actualizarea bazei este puternic limitată și scanarea poate eșua sau dura foarte mult.

1. Cere o cheie gratuită: [nvd.nist.gov/developers/request-an-api-key](https://nvd.nist.gov/developers/request-an-api-key)
2. În repo: **Settings → Secrets and variables → Actions → New repository secret**
3. Nume: `NVD_API_KEY`

Workflow-ul trimite `--nvdApiKey` doar dacă secretul există. Datele NVD sunt păstrate în cache între rulări.

## Cum transformi scanarea într-un gate

Ca build-ul să pice la probleme, schimbă în workflow:

- Dependency-Check: `--failOnCVSS 7` (High și Critical) și scoate `continue-on-error` de pe pasul de scanare
- Semgrep: înlocuiește `--no-error` cu `--error`
- Hadolint: scoate `continue-on-error`
- TruffleHog: adaugă `--fail` la comandă
