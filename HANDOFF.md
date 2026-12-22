<!-- commit: e7e3750 -->
# Handoff — ultimadRNAseq (`directRNA`)

> **Update, December 2026.** The signal, de novo and container routes described
> below as never executed have now run on real data. See `CHANGELOG.md`
> (Unreleased) for what was broken and `docs/validation.md` for what is and is
> not confirmed. Where this file disagrees with those, they are right.

> Written for the next agent/session. Everything described here is **already merged
> to `main`** (`e7e3750`); there is no in-flight branch. `baer/blissful-allen-kmr948`
> was merged via PR #1 and can be deleted.

## Goal

Audit the ONT direct-RNA Nextflow pipeline, **actually execute it** (not just
stub it), and fix whatever blocked or degraded the run. Then: keep the
documentation honest about what is and isn't verified.

## Status

**Done and verified:**

- `-profile test,standard` (conda/bioconda) runs **end to end, exit 0** — QC →
  Minimap2 → Salmon + NanoCount → MultiQC → Quarto report.
- Stub profiles `test`, `test_denovo`, `test_signal` pass on **both** Nextflow
  24.10.4 and 26.10.8 (8/8 combinations, including `--help`).
- CI on `main` green 4/4 (`Smoke test` + `nf-test` × 24.10.5 + `latest-stable`).

**Deliberately not done — this is the main open risk:**

- The **signal path has never actually executed**: Dorado, f5c, pod5,
  modifications (m6anet/Nanocompore/ELIGOS/nanoRMS) and poly(A)
  (nanopolish/tailfindr) are **stub-verified only**. No GPU, no raw signal data
  and no Docker daemon were available.
- The **container route was never exercised** at all — every real run went
  through conda. Corrected image tags were validated by checking the build
  string against bioconda, not by pulling.

## Open / next

1. **Run `test_signal` and `test_denovo` for real** on a box with a GPU and a
   Docker/Apptainer daemon. This is the single highest-value remaining check.
2. **Expect more under-pinned conda environments.** Two of the eight bugs found
   were bare `tool=X.Y` specs resolving against today's conda-forge and pulling
   an incompatible transitive dep. Only the processes `-profile test` touches
   were proven. **m6anet, nanocompore, pycoQC and RATTLE carry the same risk and
   have never been solved against a live channel.**
3. **CI installs nf-test via `curl -fsSL https://get.nf-test.com | bash`**, which
   returned HTTP 403 once on `main` (job failed, passed on re-run). Fetching a
   pinned nf-test release from GitHub would remove a single point of failure that
   can redden `main` for reasons unrelated to any change.
4. **`latest-stable` in the CI matrix drifts.** That is exactly how the
   Nextflow-26 breakage reached a contributor's PR instead of `main`: `main`'s
   CI had not run since June 2026, so the repo was broken for ~6 months with a
   green badge. Consider pinning an upper version, or running CI on a schedule.
5. The `wiki/` directory is a **mirror**. The live GitHub wiki still shows the
   pre-fix text until someone runs `wiki/publish_wiki.sh`.

## Key decisions (and why)

- **`if/else` instead of `exit()` in `main.nf`.** Nextflow 26 rejects `return` in
  a workflow body and its error message suggests `exit()` — but `exit()` does not
  exist in 24.x, and the manifest declares `>=24.04.0`. `if/else` is the only
  form that compiles on both.
- **Bumped ToulligQC 2.5.6 → 2.9.1 rather than pinning its deps.** Pinning
  `pandas<2` fixed one crash and immediately exposed a second (plotly
  `titlefont_size`). Chasing that chain was worse than taking the version that
  works against a current channel.
- **Pinned NanoPlot's deps rather than bumping NanoPlot.** Opposite call to the
  above, deliberately: 1.42.0 works fine once `python-kaleido=0.2.1` and
  `plotly=5.24.1` are pinned, and the version stays aligned with the
  biocontainer the container route uses.
- **Regenerated fixtures instead of just making them bigger.** The old reads
  were random sequence unrelated to the reference — `0 + 0 mapped` everywhere.
  Reads are now sampled from the transcriptome so there is a *known ground
  truth* a reviewer can check, and `tx1` got a canonical `GT..AG` intron so the
  splice-aware preset is genuinely exercised.
- **Did not rewrite CHANGELOG history** for the stale `containers/rattle/`
  reference; annotated it as superseded instead.
- **`.claude/`, `.remember/`, `.forge/`, `.superstack/` are gitignored**, not
  committed: per-session state keyed by session UUID, and the hook log embeds
  conversation text.

## Gotchas

- **Stub-green means nothing about execution.** The repo shipped v1.0.0 with
  "validated with nf-test (6/6)" while the test profile could not run a single
  real tool. `-stub-run` executes the `stub:` block, so it validates wiring and
  output *contracts* only. Treat any "validated" claim with suspicion unless it
  names a real run.
- **conda-forge `quarto` needs its activation scripts.** `quarto` resolves
  `deno` via `etc/conda/activate.d/deno.sh`. Putting `…/bin` on `PATH` and
  invoking `quarto` directly fails with *"bin/tools/x86_64/deno: No such file or
  directory"*. Nextflow activates the env properly, so this only bites manual
  debugging — don't mistake it for a broken package.
- **Quarto's Jupyter engine ignores a YAML `params:` block.** That is the
  Knitr/R mechanism. Under Jupyter, papermill injects `-P` values as plain
  variables into a cell tagged `parameters`, and it adds its *own* cell also
  labelled `parameters` — so do **not** give that cell `#| label: parameters` as
  well, or Quarto dies on "Cell label names must be unique".
- **mamba ≥2 removed `create --mkdir`**, which Nextflow 24.10 still passes →
  every conda env creation fails under `-profile standard`. Worked around in
  this session with a `PATH` shim; documented in `docs/usage.md` and
  `wiki/FAQ.md`. Not a repo bug.
- **Parallel conda solves OOM** in a 15 GB container (exit 137). Pre-create the
  heavy envs serially (`conda create --solver=libmamba`) before the run.
- **`--skip_modifications false` is a String, not a Boolean** (checked on
  24.10.5 and 26.10.8), and a non-empty String is truthy. Read every flag as
  `params.x.toBoolean()`; `tests/cli_flags.sh` guards this. An earlier version of
  this note said Nextflow coerces it. It does not.
- **A biocontainer tag is `<version>--<build>`** and the build must match a real
  bioconda build string. Three were wrong (`nanopolish 0.14.0--ha9c7c1a_3`,
  `f5c 1.5--hd43b18c_0`, `pod5 0.3.10` — the last was never on bioconda at all).
  Verify with `conda search -c bioconda --override-channels '<pkg>=<ver>'`.
- **`bioconda::dorado` does not exist.** Dorado is ONT-distributed only; both
  Dorado modules are container-only now.
- **RATTLE *is* on bioconda** — four doc pages claimed otherwise. Don't
  "re-fix" it back.

## Map

| What | Where |
|------|-------|
| Entry workflow, `--help` guard (the Nextflow-26 fix) | `main.nf:81` |
| Resource ceilings — closure, *not* a map literal (see its comment) | `conf/base.config:17` |
| MultiQC deterministic filename | `conf/modules.config:238` |
| NanoPlot transitive pins | `modules/local/nanoplot.nf:11` |
| ToulligQC version + `--output-directory .` | `modules/local/toulligqc.nf:5,27` |
| Quarto env incl. papermill | `modules/local/summary_report.nf:11` |
| Report params cell (no `label:`, only `tags:`) | `assets/report/report.qmd:21` |
| Fixture generator (seed, intron, WT/KO ratios) | `tests/data/make_test_data.py:30,41` |
| Sample-sheet parsing / path resolution | `subworkflows/local/input_check.nf` |
| Container-only modules (no `conda` directive) | `dorado_basecaller`, `dorado_summary`, `eligos_pairdiff`, `nanorms`, `tailfindr`, `uncalled4_align` |

## Verify

No Nextflow, conda or Docker is preinstalled in a fresh cloud container. Bootstrap:

```bash
# Nextflow (get.nextflow.io is not reachable; fetch the dist from GitHub releases)
curl -sSL -o nextflow https://github.com/nextflow-io/nextflow/releases/download/v24.10.4/nextflow-24.10.4-dist
chmod +x nextflow

# conda (for -profile standard); bioconda + conda-forge are reachable
curl -sSL -o miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash miniforge.sh -b -p "$PWD/conda"
```

Then:

```bash
# wiring only — no tools, no engine. Must exit 0 on 24.10.x AND 26.x.
nextflow run . -profile test        -stub-run --outdir /tmp/o1
nextflow run . -profile test_denovo -stub-run --outdir /tmp/o2
nextflow run . -profile test_signal -stub-run --outdir /tmp/o3

# the real one: executes actual tools via conda
export NXF_CONDA_CACHEDIR=/some/persistent/dir     # env creation is the slow part
nextflow run . -profile test,standard --outdir /tmp/real
```

**Green looks like:** exit 0, and

```bash
grep -h "primary mapped" /tmp/real/alignment/genome/*.flagstat   # ~100%, NOT "0 + 0"
cat /tmp/real/quantification/salmon/WT_rep1/quant.sf             # tx1 40, tx2 20
ls /tmp/real/multiqc/multiqc_report.html /tmp/real/report/directRNA_report.html
```

The 40/20 split is the fixtures' designed ground truth — if the quantifiers
don't recover it, something regressed in alignment or quantification even if the
run "succeeded". A flagstat of `0 + 0 mapped` with exit 0 is the exact failure
mode this branch was created to kill.
