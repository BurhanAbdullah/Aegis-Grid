#!/usr/bin/env bash
# One-command verification for the v6 research artefact.
# Every stage prints PASS / FAIL / SKIPPED / NOT RUN / BLOCKED with its reason.
# Dependent stages do not run when the pinned environment is invalid.
#
#   ./scripts/verify_all.sh            # environment, compile, tests, mutation, integrity
#   ./scripts/verify_all.sh --smoke    # + reduced smoke runs of every experiment runner
set -u
cd "$(dirname "$0")/.."

PYTHON="${PYTHON:-python3}"
SMOKE=0
[ "${1:-}" = "--smoke" ] && SMOKE=1
declare -a NAMES STATUS REASON BACKUPS
rc=0

record() {
  NAMES+=("$1")
  STATUS+=("$2")
  REASON+=("$3")
  [ "$2" = "FAIL" ] && rc=1
}

run() {
  local n="$1"; shift
  local log
  log=$(mktemp)
  if "$@" >"$log" 2>&1; then
    record "$n" PASS "$(tail -1 "$log" | cut -c1-120)"
  else
    record "$n" FAIL "$(tail -5 "$log" | tr '\n' ' ' | cut -c1-220)"
  fi
  rm -f "$log"
}

restore_mutations() {
  local f
  for f in "${BACKUPS[@]:-}"; do
    [ -n "$f" ] && [ -f "$f.verify_bak" ] && mv -f "$f.verify_bak" "$f"
  done
}
trap restore_mutations EXIT INT TERM

# 1. Environment gate. Do not run tests with a different or incomplete runtime.
if ! command -v "$PYTHON" >/dev/null 2>&1; then
  record "environment (pinned versions)" FAIL "interpreter '$PYTHON' not found"
  echo "Environment validation failed; dependent stages were not run." >&2
  printf '\\n%-48s %-8s %s\\n' STAGE STATUS DETAIL
  for i in "${!NAMES[@]}"; do
    printf '%-48s %-8s %s\\n' "${NAMES[$i]}" "${STATUS[$i]}" "${REASON[$i]}"
  done
  exit 1
else
  env_log=$(mktemp)
  if "$PYTHON" - "$PYTHON" <<'PY' >"$env_log" 2>&1
import importlib.metadata as md
import pathlib
import ssl
import sys

requirements = pathlib.Path("requirements.txt")
if not requirements.is_file():
    raise SystemExit("requirements.txt is missing")

expected = {}
for raw in requirements.read_text().splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "==" not in line:
        continue
    name, version = (part.strip() for part in line.split("==", 1))
    expected[name] = version

missing, mismatched = [], []
for name, wanted in expected.items():
    try:
        actual = md.version(name)
    except md.PackageNotFoundError:
        missing.append(name)
        continue
    if actual != wanted:
        mismatched.append(f"{name}: expected {wanted}, found {actual}")

print(f"Python: {sys.version.split()[0]}")
print(f"OpenSSL: {ssl.OPENSSL_VERSION}")
if sys.version_info < (3, 13):
    mismatched.append(f"Python: expected >=3.13, found {sys.version.split()[0]}")
if not ssl.OPENSSL_VERSION.startswith("OpenSSL 3.5"):
    mismatched.append(f"Python ssl OpenSSL: expected 3.5.x, found {ssl.OPENSSL_VERSION}")
if missing:
    print("Missing packages: " + ", ".join(missing))
if mismatched:
    print("Version mismatches: " + "; ".join(mismatched))
if missing or mismatched:
    raise SystemExit(1)
print(f"All {len(expected)} pinned distributions match requirements.txt")
PY
  then
    record "environment (pinned versions)" PASS "$(tail -1 "$env_log" | cut -c1-120)"
  else
    detail=$(tr '\n' ' ' < "$env_log" | cut -c1-220)
    record "environment (pinned versions)" FAIL "$detail"
    rm -f "$env_log"
    echo "Environment validation failed; dependent stages were not run." >&2
    printf '\n%-48s %-8s %s\n' STAGE STATUS DETAIL
    for i in "${!NAMES[@]}"; do
      printf '%-48s %-8s %s\n' "${NAMES[$i]}" "${STATUS[$i]}" "${REASON[$i]}"
    done
    exit 1
  fi
  rm -f "$env_log"
fi

# 2. Byte-compile.
run "compile aegis_pq baselines experiments" "$PYTHON" -m compileall -q aegis_pq baselines experiments

# 3. Unit, integration and security tests.
run "pytest (unit, integration, security)" "$PYTHON" -m pytest -q -p no:cacheprovider

# 4. Mutation smoke. Restore source files even if a mutation command is interrupted.
mut() {
  local n="$1" f="$2" old="$3" new="$4" sel="$5"
  cp "$f" "$f.verify_bak"
  BACKUPS+=("$f")
  if ! "$PYTHON" - "$f" "$old" "$new" <<'PY'
import sys
path, old, new = sys.argv[1:]
source = open(path, encoding="utf-8").read()
if old not in source:
    raise SystemExit(f"mutation anchor not found: {old!r}")
open(path, "w", encoding="utf-8").write(source.replace(old, new, 1))
PY
  then
    record "mutation: $n" FAIL "could not apply mutation; original restored"
    mv -f "$f.verify_bak" "$f"
    return
  fi

  local log
  log=$(mktemp)
  if "$PYTHON" -m pytest -q -p no:cacheprovider -x $sel >"$log" 2>&1; then
    record "mutation: $n" FAIL "tests still pass with check disabled"
  elif grep -Eq '(^FAILED | failed[, ]|AssertionError|assert )' "$log"; then
    record "mutation: $n" PASS "targeted tests detected disabled check"
  else
    record "mutation: $n" FAIL "$(tail -3 "$log" | tr '\n' ' ' | cut -c1-180)"
  fi
  rm -f "$log"
  mv -f "$f.verify_bak" "$f"
}

mut "replay window" aegis_pq/channel.py "win.check(seq)" "pass" tests/security
mut "deadline check" aegis_pq/channel.py "raise Reject(Reason.DEADLINE)" "pass" tests/security
mut "AONT canary" aegis_pq/aont.py 'if x[-16:] != CANARY or' 'if False and' tests/unit/test_aont.py
mut "shaper late drop" aegis_pq/shaping.py "while self._q and self._q[0][0] < now_ms:" "while False:" tests/unit/test_shaping.py

# 5. Committed result provenance.
if "$PYTHON" - <<'PY'
import glob, os
bad = []
runs = glob.glob("results/raw/EXP-0[0-9][0-9]/run_*")
for directory in runs:
    for filename in ("config.json", "environment.json", "status.json"):
        if not os.path.isfile(os.path.join(directory, filename)):
            bad.append(f"{directory}/{filename}")
if bad:
    raise SystemExit("Missing provenance files: " + ", ".join(bad[:20]))
print(f"{len(runs)} run directories complete")
PY
then
  record "result provenance files" PASS "config/environment/status present"
else
  record "result provenance files" FAIL "one or more run directories lack provenance"
fi

# 6. Manuscript values and figures trace to committed results.
if [ -f scripts/check_manuscript_numbers.py ]; then
  run "manuscript numbers vs results" "$PYTHON" scripts/check_manuscript_numbers.py
else
  record "manuscript numbers vs results" "NOT RUN" "scripts/check_manuscript_numbers.py not present"
fi
run "figures vs results" "$PYTHON" scripts/check_figures.py

# 7. Reduced experiment smoke runs; outputs are isolated from committed results.
if [ "$SMOKE" = 1 ]; then
  smoke_root=$(mktemp -d)
  export AEGIS_RESULTS_DIR="$smoke_root/results"
  run "smoke EXP-003" "$PYTHON" experiments/runners/exp003_reliability.py experiments/configs/smoke/EXP-003.json
  run "smoke EXP-007" "$PYTHON" experiments/runners/exp007_cap_detection.py experiments/configs/smoke/EXP-007.json
  run "smoke EXP-009" "$PYTHON" experiments/runners/exp009_protocol_baselines.py experiments/configs/smoke/EXP-009.json
  run "smoke EXP-002" "$PYTHON" experiments/runners/exp002_crypto_bench.py experiments/configs/smoke/EXP-002.json
  run "smoke EXP-004" "$PYTHON" experiments/runners/exp004_partial_capture.py experiments/configs/smoke/EXP-004.json
  run "smoke EXP-005" "$PYTHON" experiments/runners/exp005_traffic_capture.py experiments/configs/smoke/EXP-005.json
  run "smoke EXP-006 (on smoke EXP-005)" "$PYTHON" experiments/runners/exp006_traffic_attacker.py experiments/configs/smoke/EXP-006.json
  run "smoke EXP-008" "$PYTHON" experiments/runners/exp008_cyberphysical_agc.py experiments/configs/smoke/EXP-008.json
  run "smoke EXP-013" "$PYTHON" experiments/runners/exp013_tls_chain_matched.py experiments/configs/smoke/EXP-013.json
else
  record "experiment smoke runs" SKIPPED "pass --smoke to run (writes to a temporary directory)"
fi

# 8. Hardware results are intentionally not inferred from VM timings.
record "embedded / RTU hardware benchmarks" BLOCKED "no embedded hardware available; timings are x86-64 VM measurements"

printf '\n%-48s %-8s %s\n' STAGE STATUS DETAIL
for i in "${!NAMES[@]}"; do
  printf '%-48s %-8s %s\n' "${NAMES[$i]}" "${STATUS[$i]}" "${REASON[$i]}"
done
exit "$rc"
