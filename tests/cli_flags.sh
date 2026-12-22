#!/usr/bin/env bash
# Flags given on the command line arrive as strings. Check that `false` means
# false and that anything else than true/false is refused. (nf-test passes typed
# values, so it cannot see this.)
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d); cd "$work"
run() { nextflow -q run "$repo" -profile test -stub-run "$@" > run.log 2>&1; }

run --mode denovo --skip_denovo false --outdir on    || { cat run.log; exit 1; }
[ -d on/denovo/rattle ]   || { echo "FAIL: --skip_denovo false skipped de novo assembly"; exit 1; }
run --mode denovo --skip_denovo true --outdir off    || { cat run.log; exit 1; }
[ ! -d off/denovo ]       || { echo "FAIL: --skip_denovo true was ignored"; exit 1; }
run --run_nanocount false --outdir nonc              || { cat run.log; exit 1; }
[ ! -d nonc/quantification/nanocount ] || { echo "FAIL: --run_nanocount false ran NanoCount"; exit 1; }
if run --skip_qc flase --outdir typo; then echo "FAIL: --skip_qc flase was accepted"; exit 1; fi
grep -q 'must be true or false' run.log || { cat run.log; exit 1; }
echo "OK: command-line flags behave as written"
