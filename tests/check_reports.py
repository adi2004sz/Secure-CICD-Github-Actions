"""Check that the scanners caught the unsafe fixtures. Usage: check_reports.py <reports dir>"""
import json
import sys
from pathlib import Path

reports = Path(sys.argv[1])


def load(path):
    return json.loads((reports / path).read_text(encoding="utf-8"))


semgrep = {(r["path"], r["start"]["line"]) for r in load("semgrep-report/semgrep-report.json")["results"]}
osv = {p["package"]["name"].lower()
       for r in load("osv-report/osv-report.json")["results"]
       for p in r["packages"] if p.get("vulnerabilities")}
hadolint = (reports / "hadolint-report/hadolint-report.txt").read_text(encoding="utf-8")
sbom = {c["name"].lower() for c in load("sbom/sbom.cdx.json")["components"]}


def line_of(path, text):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return path, next(n for n, line in enumerate(lines, 1) if text in line)


checks = {
    "Semgrep finds eval() in Python": line_of("app/main.py", "return eval(") in semgrep,
    "Semgrep finds shell=True in Python": line_of("app/main.py", "shell=True") in semgrep,
    "Semgrep finds gets() in C": line_of("app/legacy.c", "gets(name)") in semgrep,
    "OSV-Scanner finds requests and PyYAML": {"requests", "pyyaml"} <= osv,
    "Hadolint finds the :latest tag": "DL3007" in hadolint,
    "The SBOM lists requests and PyYAML": {"requests", "pyyaml"} <= sbom,
    "zizmor finds nothing in our workflows": load("zizmor-report/zizmor-report.json") == [],
    "TruffleHog finds no secret in our history":
        not (reports / "trufflehog-report/trufflehog-report.json").read_text(encoding="utf-8").strip(),
}

for path, line in sorted(semgrep):
    print(f"semgrep: {path}:{line}")
for name, ok in checks.items():
    print("PASS" if ok else "FAIL", name)
sys.exit(not all(checks.values()))
