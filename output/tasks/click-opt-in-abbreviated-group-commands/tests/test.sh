#!/bin/bash
# Harbor verifier. Written by task-factory from recipes/click.toml.
set -uo pipefail
mkdir -p /logs/verifier
cd /app || exit 2
BASE=57292a92a56908efe3fd1e5bfaaea4a658181aa8

# 1. Put the test folders and every file the hidden tests touch back to the base commit, then apply the tests.
git checkout -q "$BASE" -- tests && git clean -fdxq -- tests || { echo "[verifier] could not reset tests to the base commit; no reward"; exit 2; }
for f in tests/test_command_abbreviations.py tests/test_command_abbreviations_additional.py tests/test_command_abbreviations_regressions.py; do
    git checkout -q "$BASE" -- "$f" 2>/dev/null || rm -rf -- "$f"
done
if ! git apply --whitespace=nowarn /tests/tests.diff; then
    echo "[verifier] the tests patch does not apply"
    exit 3
fi

# 2. Run the whole suite once; every test is graded from the JUnit report.
rm -f .tf/junit.xml
python -m pytest -q -p no:cacheprovider --junitxml=.tf/junit.xml
echo "[verifier] test command exit code: $?"

# 3. Reward: 0.0 if any pass-to-pass test fails, else the share of fail-to-pass tests that pass.
python3 - '[".tf/junit.xml"]' <<'PY'
import glob, json, sys, xml.etree.ElementTree as ET
SEVERITY = {"passed": 0, "skipped": 1, "failed": 2, "error": 3}
reports = [p for pattern in json.loads(sys.argv[1]) for p in glob.glob(pattern)]
results = {}
for path in reports:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        continue
    for case in root.iter():
        if case.tag.rsplit("}", 1)[-1] != "testcase":
            continue
        tags = {c.tag.rsplit("}", 1)[-1] for c in case}
        outcome = ("error" if "error" in tags else "failed" if "failure" in tags
                   else "skipped" if "skipped" in tags else "passed")
        cls, name = (case.get("classname") or "").strip(), (case.get("name") or "").strip()
        tid = f"{cls}::{name}" if cls else name
        if tid not in results or SEVERITY[outcome] > SEVERITY[results[tid]]:
            results[tid] = outcome
if not results:
    print("[verifier] no test report: environment failure, no reward written")
    sys.exit(4)
f2p = json.load(open("/tests/fail_to_pass.json"))
p2p = json.load(open("/tests/pass_to_pass.json"))
passing = {t for t, o in results.items() if o == "passed"}
broken = [t for t in p2p if t not in passing]
f2p_passing = [t for t in f2p if t in passing]
reward = 0.0 if broken else len(f2p_passing) / len(f2p)
with open("/logs/verifier/reward.txt", "w") as out:
    out.write(f"{round(reward, 4)}\n")
with open("/logs/verifier/grading.json", "w") as out:
    json.dump({"reward": reward, "fail_to_pass_passing": len(f2p_passing), "fail_to_pass": len(f2p),
               "pass_to_pass_broken": broken, "pass_to_pass": len(p2p),
               "fail_to_pass_not_passing": [t for t in f2p if t not in passing]}, out, indent=2)
print(f"[verifier] fail-to-pass {len(f2p_passing)}/{len(f2p)}; pass-to-pass broken {len(broken)}/{len(p2p)}; reward {reward}")
PY
