#!/usr/bin/env bash
# Runs the real TruffleHog steps from security-scan.yml on a repository with a fake password,
# and checks that the password is found but never written to the report, the summary or the log.
set -euo pipefail

workflow="$PWD/.github/workflows/security-scan.yml"
step() { yq ".jobs.trufflehog.steps[] | select(.name == \"$1\") | .run" "$workflow"; }

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export RUNNER_TEMP="$work" GITHUB_STEP_SUMMARY="$work/summary.md" FAIL_ON_FINDINGS=true
step "Install TruffleHog" > "$work/install.sh"
step "Run TruffleHog Secret Scan" > "$work/scan.sh"
bash "$work/install.sh"

password=$(openssl rand -hex 12)
email="author@example.org"
git init -q "$work/repo"
cd "$work/repo"
echo "URL = \"postgres://admin:${password}@db.example.org:5432/prod\"" > config.py
git add config.py
git -c user.name=test -c user.email="$email" commit -qm "Add config"

if bash "$work/scan.sh" > "$work/log.txt" 2>&1; then
  echo "FAIL the scan passed although a secret was committed"
  exit 1
fi
if ! grep -q '"file":"config.py"' trufflehog-report.json; then
  echo "FAIL the report does not point to config.py"
  exit 1
fi
if grep -qF -e "$password" -e "$email" trufflehog-report.json "$work/summary.md" "$work/log.txt"; then
  echo "FAIL the password or the author's email leaked"
  exit 1
fi
echo "PASS the secret is reported without its value"
