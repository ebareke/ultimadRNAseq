# Changelog

All notable changes to `directRNA` will be documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.1.0] - 2026-12-22

First release whose three paths (reference, raw signal, de novo) have run end to
end with real tools on public data. **Upgrade from 1.0.0**: several of its steps
fail with real tools, and one fault could lose reads without an error.

**Known limits**

- m6A calls are **not confirmed**: the test data were too shallow to judge them.
- RNA004 data, tailfindr, CUDA basecalling and full runs on an HPC cluster are
  untested.

**Changed behaviour**

- `run_*` and `skip_*` flags accept only `true` or `false`.
- tailfindr runs only with `--run_tailfindr`.
- nanoRMS is no longer part of the workflow.
- Dorado's default model is `rna004_130bps_sup@v5.1.0`.
- The Quarto report is replaced by a dashboard with merged tables.

### Fixed: real-tool execution

Found by running every path on public data (ENA PRJEB44511); see
`docs/validation.md`.

- **Possible silent data loss:** if minimap2 was killed (for example, out of
  memory), the step could still succeed with a truncated BAM. Such steps now
  fail, and an out-of-memory kill is retried with more memory.
- **`--skip_x false` skipped the step anyway**, and `--run_x false` switched it
  on: Nextflow passes command-line values as text. Affected modifications,
  poly(A) and de novo mode. Values other than true/false are now rejected.
- tailfindr's R call had a syntax error and could never run. It is now fixed and
  opt-in (`--run_tailfindr`), because it rejects FAST5 without move tables.
- De novo mode could not finish: Salmon got a sorted BAM, and gffcompare's
  accuracy summary was left out of the results.
- ELIGOS and Uncalled4 aborted before starting, because their images have no
  `ps`. `bin/ps` now provides a fallback.
- Uncalled4 was called with two mutually exclusive output options.
- Nanocompore's first step always failed: the module created the output folder
  that Nanocompore insists on creating itself.
- ELIGOS' scratch folder (thousands of per-gene BAMs) was published with the
  results.
- ToulligQC crashed on every FASTQ exported from SRA/ENA.
- `-profile docker` could not pull any `biocontainers/*` image (they are on
  quay.io, not Docker Hub).
- f5c was called with `--pod5`, which it does not have. POD5 is now converted
  to BLOW5; `--pore` follows the sample's kit.
- m6anet and Nanocompore shared one eventalign table although they need
  different columns. Each now gets its own.
- Nanocompore was given the genome FASTA with transcriptome coordinates.
- Salmon was given a coordinate-sorted BAM; it now gets a query-grouped one.
- A full Dorado model name was read as a local path. Named models are now
  downloaded first, and a failed download stops the run.
- nanopolish and tailfindr were given POD5, which neither reads. nanopolish
  polya now gets the original FAST5 (with BLOW5 it reports every read as failed
  and still exits 0), and the step fails if no read's signal could be loaded.
- m6anet used its RNA002 model for RNA004 samples.
- A sample with both FASTQ and raw signal was counted twice under `--run_dorado`.
- StringTie produced nothing when no GTF was supplied.
- Gzipped references are unpacked once for the tools that cannot read gzip.

### Added

- Data dashboard and merged tables (`report/`), replacing a report that only
  counted files.
- `emulate_amd64` and `apple_metal` profiles; Dorado poly(A) table.
- CI job running the real tools in Docker, and dashboard unit tests.

### Removed

- nanoRMS from the workflow: its module flags were not real and its image
  cannot start.

### Documentation

- README and wiki rewritten to match the pipeline; new wiki pages *Outputs* and
  *Validation*. Errors corrected, also in `docs/`:
  - De novo mode needs `--skip_denovo false` as well as `--mode denovo`.
  - ELIGOS also runs from FASTQ; poly(A) tools do not need f5c.
  - The sample sheet's `kit` does not choose the Dorado model.
  - Prebuilt Apptainer images are used only if saved under Nextflow's file names.
  - `--conda.useMamba false` has no effect; the setting belongs in a config file.

### Fixed — documentation accuracy pass

Reviewed README, `docs/`, `wiki/` and the help text against what the code
actually does. Corrections:

- **RATTLE was wrongly documented as container-only** in `docs/usage.md`,
  `wiki/FAQ.md`, `wiki/Installation.md` and `wiki/Modules-and-Tools.md` — it is
  on Bioconda, `modules/local/rattle.nf` declares `bioconda::rattle=1.0`, and
  there is no `containers/rattle/`. This contradicted `docs/containers.md`,
  `wiki/Containers.md`, `docs/hpc.md` and `wiki/HPC.md`, which had it right,
  and would have told users de novo mode cannot run under `-profile standard`
  when it can.
- **Uncalled4 was missing from every container-only list** (README,
  `docs/usage.md`, `docs/hpc.md`, `wiki/HPC.md`, `wiki/FAQ.md`,
  `wiki/Installation.md`, `wiki/Modules-and-Tools.md`) despite shipping as a
  custom image in `containers/uncalled4/`. The authoritative list is now the
  six modules with no `conda` directive: Dorado (×2), ELIGOS, nanoRMS,
  tailfindr, Uncalled4.
- **The help text and manifest pointed at the wrong repository**
  (`ebareke/directRNA`); `nextflow run ebareke/directRNA` is not this project's
  path. Both now say `ebareke/ultimadRNAseq`, matching the clone URL used
  throughout the docs.
- **README overstated validation**: "validated with `nf-test` (6/6)" did not say
  those are stub tests, which execute no tool. It now distinguishes the stub
  layer from the reference path's real end-to-end run, and records that the
  signal path remains stub-verified only.
- **`docs/validation.md` cited a Nextflow version CI does not test**
  (26.04.3); it now states the actual matrix (24.10.5 and `latest-stable`).
  Its description of `tests/data/` was also stale — the fixtures are now
  reference-derived with a known ground truth — and `make_test_data.py` was
  undocumented.
- **Added the mamba ≥2 caveat** to `docs/usage.md` and `wiki/FAQ.md`: the
  `standard` profile sets `conda.useMamba = true`, and mamba ≥2 dropped the
  `--mkdir` flag that older Nextflow releases pass when creating environments.
- Annotated the superseded `containers/rattle/Dockerfile` reference in this
  file, the only dangling repo path the docs referenced.

### Fixed — pipeline would not compile on Nextflow >= 26

`main.nf` used an early `return` in the entry workflow body to short-circuit
`--help`. Nextflow 26 rejects that outright ("Return statement cannot be used in
a workflow body -- use `exit()` instead"), so *every* entry point failed with
`Script compilation failed` — not just `--help`. The guard is now an `if/else`,
which compiles on 24.x and 26.x alike (`exit()` does not exist in 24.x).

This was latent rather than new: the `return` is unchanged since before this
branch, and CI only caught it now because `latest-stable` has rolled from a 2x.x
release that accepted it to 26.10.8, which does not. Verified on both 24.10.4 and
26.10.8: `--help` plus the `test`, `test_denovo` and `test_signal` stub profiles
all pass on each.

### Fixed — first real (non-stub) execution of the `test` profile

Until now the `test` profile had only ever been exercised with `-stub-run`, which
runs no tool and provisions no environment. Running it for real surfaced a chain
of defects, each of which blocked the run:

- **Test fixtures did not match the reference.** The four `tests/data/*.fastq.gz`
  files held random sequence, so every read failed to align (`0 + 0 mapped` in
  every flagstat) and Salmon/NanoCount were handed empty alignments. Reads are
  now simulated from `tests/data/reference/transcripts.fa` with an ONT-like error
  profile and a WT/KO abundance difference, and the reference gained a canonical
  `GT..AG` intron in `tx1` so the splice-aware genome preset is actually tested.
  `tests/data/make_test_data.py` regenerates all fixtures deterministically.
  Result: 100% of reads map, 39/60 spliced, and both quantifiers recover the
  simulated 40/20 transcript split exactly.
- **`NANOPLOT` conda environment was under-pinned.** A fresh solve picked up
  `kaleido` 1.x (no `kaleido.scopes` → ImportError at startup) and `plotly` 6+
  (no `figure_factory.create_2d_density` → AttributeError on any dataset with
  variable read lengths). Both are now pinned.
- **`TOULLIGQC` 2.5.6 is incompatible with current pandas/plotly** (`sort array
  is read-only`, then `Bad property path: titlefont_size`). Bumped to 2.9.1, and
  the output directory is now `.` so the emitted paths match the declared output
  globs — 2.5.6/2.9.1 nest the report one level deeper than the module expected.
- **`SUMMARY_REPORT` could never render.** `report.qmd` has `{python}` cells, so
  Quarto uses its Jupyter engine, but the environment lacked `nbformat`,
  `nbclient`, `ipykernel` and `papermill`; and the template read parameters from
  a `params` dict, which is the Knitr/R mechanism — under Jupyter it was simply
  undefined (`NameError: name 'params' is not defined`). The template now takes
  its parameters from a `parameters`-tagged cell, as papermill expects.
- **Container tags pointed at images that do not exist**: `nanopolish
  0.14.0--ha9c7c1a_3` and `f5c 1.5--hd43b18c_0` are not real bioconda builds, and
  `pod5 0.3.10` was never published to bioconda at all (0.3.39+ only).
- **Dorado declared a bioconda recipe that does not exist** (`bioconda::dorado`),
  along with a Galaxy Singularity URL for it. Both Dorado processes are now
  container-only, like the other ONT/PyPI-distributed tools.
- **MultiQC report filename is now deterministic** (`--filename
  multiqc_report.html`). It was previously derived from `--title`, producing
  `directRNA-report_multiqc_report.html` in real runs while the stub — and the
  `nf-test` path assertion — used `multiqc_report.html`.

## [1.0.0] - 2026-06-17

First feature-complete release: every tool named in the SRS is implemented, both
workflow modes work, and the full pipeline is validated with `nf-test` (6/6) and
CI across the reference, signal and de novo paths. Docker + Apptainer images are
built and published by CI. Real-data scientific validation on HPC is the next
milestone (runbooks in `docs/`).

### Added — Uncalled4 + replicate-aware contrasts (resolve deferred items)
- **Uncalled4** (`UNCALLED4_ALIGN`, spec §5.2): signal-to-reference alignment as
  an alternative to f5c, opt-in via `--run_uncalled4`; custom image
  (`containers/uncalled4`, PyPI `uncalled4==4.1.0`), built by CI.
- **Replicate-aware comparative contrasts**: the MODIFICATIONS subworkflow now
  groups samples by `condition` (with `control=true` pooled as the background)
  instead of pairing samples one-by-one (was a Cartesian product):
  - Nanocompore — replicate collapse files passed as `--file_list1/2` per group
    (`NANOCOMPORE_SAMPCOMP` now stages `test/` + `control/` replicate lists).
  - ELIGOS / nanoRMS — per-condition replicate BAMs merged (`SAMTOOLS_MERGE`)
    then the merged condition BAMs paired. Contrast id = `<condition>_vs_control`.
- `test_signal` sets `run_uncalled4=true`; full path stub-runs green (40 tasks).
  nf-test 6/6.

### Added — NanoCount quantifier (resolves the SRS "Nexxons")
- `NANOCOUNT` (ONT EM transcript-abundance estimator) as a second quantifier
  alongside Salmon, opt-in via `--run_nanocount` (default off)
- `MINIMAP2_NANOCOUNT`: NanoCount-specific transcriptome alignment — secondary
  alignments kept (`-N 10`) and **query-ordered (not coord-sorted)**, since
  NanoCount groups by read and Salmon's coord-sorted BAM is unusable for it
- Wired into the `QUANTIFY` subworkflow; outputs per-sample
  `quantification/nanocount/<sample>.nanocount.tsv`; fed into the summary report
- `test` profile sets `run_nanocount=true`; module nf-test added. 6/6 tests pass.

### Added — Apptainer & HPC
- All 21 tool modules now select the Galaxy-depot **Singularity/Apptainer**
  image under `-profile apptainer`/`hpc` (engine `apptainer` is recognised, not
  just `singularity`) — no Docker→SIF conversion at run time for Bioconda tools.
- `RATTLE` switched to its **Bioconda biocontainer** (`rattle:1.0--h5ca1c30_0`);
  custom build removed.
- `.github/workflows/apptainer.yml`: builds SIFs for the non-Bioconda tools
  (tailfindr, nanoRMS, ELIGOS) **on GitHub**, smoke-tests each under Apptainer,
  publishes to **GHCR** (oras://), and verifies the Bioconda Apptainer path
  (pull+exec a Galaxy-depot image).
- `docs/hpc.md`: HPC/Apptainer guide (image resolution, GHCR pre-seeding,
  scratch/cache settings, GPU).

### Added — real-tool hardening & documentation
- **Transcriptome-coordinate eventalign**: f5c now event-aligns against the
  transcriptome AND the genome (`RESQUIGGLE` runs `F5C_EVENTALIGN_TXOME` +
  `F5C_EVENTALIGN_GENOME`); m6anet/Nanocompore now consume the transcriptome
  eventalign (transcript-coordinate calls). `ALIGN` emits `txome_bai`.
- **Container build/push automation**: `.github/workflows/containers.yml`
  (Docker Hub via `DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN` secrets) +
  `containers/build_and_push.sh` (token via env — never committed).
- **Signal + GPU run**: `signal` profile (`conf/signal.config`) enabling
  Dorado/f5c/modifications/poly(A) with a GPU resource request + Apptainer
  `--nv`; `assets/run_signal_gpu.slurm`, `assets/samplesheet_signal.csv`,
  `docs/signal_gpu_run.md`.
- **Documentation**: `docs/usage.md` (user guide), `docs/development.md`
  (developer guide), and a full GitHub `wiki/` (Home, Installation, Usage,
  Workflow-Modes, Modules-and-Tools, Real-Data-Runs, Containers, Development,
  FAQ, _Sidebar).

### Note
- Custom images (RATTLE/tailfindr/nanoRMS) still need to be **built & pushed**
  to a registry the cluster can reach (run the CI workflow or the script) — no
  container engine is available in the dev sandbox.

### Added — first real-data run (SG-NEx)
- `sgnex` profile (`conf/sgnex.config`): SG-NEx public direct-RNA benchmark,
  FASTQ entry, reference-guided; GENCODE v44 human references via URL;
  signal stages off
- `assets/samplesheet_sgnex.csv` (SG-NEx FASTQ URLs — verify keys per runbook)
- `assets/run_sgnex.slurm` SLURM head-job submission script
- `docs/sgnex_run.md` runbook (prereqs, sample-key verification, launch,
  outputs, correctness checks)
- `INPUT_CHECK.resolve_input` is now URL-aware — remote sample-sheet paths
  (http/https/s3/…) bypass local-path resolution and stage directly

### Changed — container hardening
- Replaced placeholder/`:latest` container tags with pinned, buildable images:
  - RATTLE → `ebareke/rattle:1.0` (`containers/rattle/Dockerfile`)
    — *superseded: RATTLE is on Bioconda, so it now uses the standard
    biocontainer and `containers/rattle/` no longer exists*
  - tailfindr → `ebareke/tailfindr:1.4` (`containers/tailfindr/Dockerfile`)
  - nanoRMS → `ebareke/nanorms:2.0` (`containers/nanorms/Dockerfile`)
  - ELIGOS → `piroonj/eligos2:v2.1.0` (pin to digest in production)
- Added `containers/` with buildable Dockerfiles (pinned upstream `*_REF`) and
  `docs/containers.md` (build/push, Apptainer, digest pinning). These tools are
  container-only (no Bioconda); the `standard`/conda profile cannot run them.
- Removed the gutted ex-SRS `test.txt`.

### Added
- Phase 0 scaffolding: nf-core-style repo layout
- Nextflow configuration with profiles: `standard`, `docker`, `apptainer`,
  `singularity`, `slurm`, `hpc`, `test`, `test_full`
- `main.nf` entry point with help/banner/param validation
- `workflows/drnaseq.nf` + `subworkflows/local/input_check.nf`: parse & validate
  the sample sheet, emit `[meta, entrypoint]` channel
- Sample sheet contract: `assets/samplesheet_test.csv` + `assets/schema_input.json`
  (sample, condition, replicate, kit RNA002/RNA004, fastq/pod5_dir/fast5_dir,
  control flag, organism)
- Resource defaults in `conf/base.config` via native `resourceLimits`
  with `process_low/medium/high/long/gpu` labels
- Tiny test FASTQs under `tests/data/`
- GitHub Actions CI smoke-test scaffold
- `docs/environment.md`: JDK/Nextflow bootstrap (no-sudo path)

### Added — Phase 1 (reference-guided MVP, stub-validated)
- QC subworkflow (`subworkflows/local/qc.nf`): NanoPlot + ToulligQC on FASTQ,
  pycoQC channel-gated on a `sequencing_summary.txt`
- Minimap2 alignment (`modules/local/minimap2_align.nf`) aliased as
  `MINIMAP2_GENOME` (`-ax splice -uf -k14`) and `MINIMAP2_TXOME` (`-ax map-ont`)
- `PREPARE_GENOME` + `ALIGN` subworkflows; empty-channel gating skips alignment
  when no reference is supplied
- Salmon alignment-based quantification (`--ont`) → per-sample `quant.sf`
- MultiQC aggregation (`modules/local/multiqc.nf`) + `assets/multiqc_config.yml`
- Optional `summary` column added to the sample sheet (enables pycoQC pre-Phase 2)
- Tiny reference fixtures under `tests/data/reference/`
- Full pipeline stub-runs green: INPUT_CHECK → QC → ALIGN → QUANTIFY → MULTIQC
  (21 tasks, 0 failures)

### Added — Phase 7 (validation, spec §12)
- **nf-test** harness: `nf-test.config`, `tests/nextflow.config`
- Pipeline/integration tests (`tests/nftest/pipeline.nf.test`) covering all
  three execution paths — reference, signal+modifications+poly(A), de novo —
  asserting `workflow.success` and the expected output tree (stub mode)
- Module unit tests (`nanoplot`, `minimap2_align`) asserting outputs + versions
- All 5 tests pass on Nextflow 26.04.3 / Temurin 17
- `INPUT_CHECK` now resolves relative sample-sheet paths against `projectDir`
  as a fallback (robust under nf-test's isolated launch dir and for sheets
  shipped with the pipeline)
- CI extended with an `nf-test` job (stub) alongside the smoke test
- `docs/validation.md`: strategy, how-to, benchmark dataset pointers (SG-NEx,
  nf-core test-data, ONT Open Data, IVT controls)

### Added — Phase 6 (UI & reporting, stub-validated)
- `SUMMARY_REPORT` module: Quarto (`assets/report/report.qmd`) → unified
  **HTML + PDF** report aggregating QC, alignment, quant, modifications,
  poly(A), de novo, software versions and run parameters (spec §8)
- Wired into the main workflow (gated by `--skip_report`, default off); a
  `run_summary.yml` of parameters/provenance is generated inline and passed in
- Report inputs staged with `stageAs: "inputs/?/*"` to avoid per-sample
  basename collisions
- Streamlit **GUI scaffold** (`gui/app.py`, `requirements.txt`, `README.md`) —
  standalone results browser over the `--outdir` (spec §7B), outside the DAG
- Stub-runs green across profiles: `test`=22, `test_signal`=34, `test_denovo`=38

### Packaging / known refinements (Phase 6)
- `SUMMARY_REPORT` uses the Quarto container; PDF rendering needs a LaTeX/Typst
  engine present (HTML always; PDF best-effort).

### Added — Phase 5 (de novo transcript discovery, stub-validated)
- `DENOVO` subworkflow (`subworkflows/local/denovo.nf`), mode='denovo'
- Reference-free: `RATTLE` (cluster/correct/polish) → de novo transcripts
- Genome-guided: `STRINGTIE2 -L` → novel-isoform GTF; `GFFREAD` extracts
  transcript FASTA; `GFFCOMPARE` characterises vs the provided annotation
- De novo abundance: `MINIMAP2_DENOVO` + `SALMON_DENOVO` align reads back to
  each sample's own assembly (per-sample reference carried in the tuple)
- `test_denovo` profile; stub-runs green (37 tasks)
- Refactor: genome alignment now runs in BOTH modes whenever a reference FASTA
  is supplied (StringTie2 and f5c need the genome BAM); Salmon stays
  reference-mode-only, DENOVO is denovo-mode-only. No regression: `test`=21,
  `test_signal`=33, DENOVO absent from both.

### Packaging / known refinements (Phase 5)
- `RATTLE` has no Bioconda recipe — container is a placeholder; build from the
  comprna/RATTLE repo before real runs.

### Added — Phase 4 (poly(A)/poly(U) tail analysis, stub-validated)
- `POLYA` subworkflow (`subworkflows/local/polya.nf`), gated by `--skip_polya`
- `NANOPOLISH_POLYA`: `nanopolish index` + `polya` (alignment-anchored), joins
  reads + signal + genome BAM + reference per sample → per-read `polya.tsv.gz`
- `TAILFINDR`: alignment-free poly(A)+poly(U) from raw signal → per-read CSV
- `test_signal` sets `skip_polya=false`; full path stub-runs green (33 tasks).
  Phase 1 `test` profile unchanged (21).

### Packaging / known refinements (Phase 4)
- nanopolish & tailfindr were built for **FAST5/SLOW5**; the pipeline uses POD5.
  Retain FAST5 or convert POD5→slow5 for real runs (f5c `poly-a` is the
  POD5-native alternative to nanopolish).
- `TAILFINDR` has no official image — container is a placeholder; build from the
  adnaniazi/tailfindr R package before real runs.

### Added — Phase 3 (RNA modification detection, stub-validated)
- `MODIFICATIONS` subworkflow (`subworkflows/local/modifications.nf`) covering
  both detector families, gated by `--skip_modifications` (default true)
- Single-sample: `M6ANET` (dataprep + inference) on f5c eventalign → per-site
  (`data.site_proba.csv.gz`) and per-read m6A probabilities
- Comparative (control-vs-test contrasts from the `control` flag, built by
  channel `.filter` + `.combine`):
  - `NANOCOMPORE_COLLAPSE` + `NANOCOMPORE_SAMPCOMP` (eventalign substrate)
  - `ELIGOS_PAIRDIFF` — `eligos2 pair_diff_mod` from genome BAMs + reference
    (whole-contig BED derived from FASTA via awk; basecalling-error signal)
  - `NANORMS` — comparative stoichiometry from BAM pairs
- Outputs under `results/modifications/{m6anet,nanocompore,eligos,nanorms}/`
- `test_signal` sets `skip_modifications=false`; full path stub-runs green
  (29 tasks). Phase 1 `test` profile unchanged (21).

### Packaging / known refinements (Phase 3)
- `ELIGOS_PAIRDIFF` uses `piroonj/eligos2` (no Bioconda); pin a digest.
- `NANORMS` has **no** official image — container is a placeholder; a custom
  image must be built from the nanoRMS repo before real runs.
- m6anet/Nanocompore expect transcriptome-coordinate eventalign; current f5c
  eventalign is genome-based. Refine before real-data runs.
- Comparative pairing is a Cartesian product of test × control; revisit to
  group replicates per condition for real studies.

### Added — Phase 2 (signal & basecalling, stub-validated)
- `SIGNAL` subworkflow (`subworkflows/local/signal.nf`):
  - `POD5_CONVERT` — auto-converts FAST5→POD5 at ingest (unify on POD5)
  - `DORADO_BASECALLER` — opt-in (`--run_dorado`), `process_gpu`, emits uBAM
    with move tables; model via `--dorado_model`
  - `DORADO_SUMMARY` — produces `sequencing_summary.txt` (activates pycoQC)
  - `SAMTOOLS_FASTQ` — uBAM→FASTQ that feeds QC/ALIGN/QUANT
- `RESQUIGGLE` subworkflow (`subworkflows/local/resquiggle.nf`):
  - `F5C_EVENTALIGN` — opt-in (`--run_f5c`), `f5c index` + `f5c eventalign`
    (`--rna`), joins reads+POD5+genome-BAM by sample; emits `eventalign.tsv.gz`
    (substrate for Phases 3–4)
- QC subworkflow refactored to take explicit `(fastq, summary)` channels so
  basecalled reads/summaries integrate transparently
- Reads feeding QC/align/quant = user FASTQ ∪ Dorado-basecalled FASTQ;
  summaries = user-supplied ∪ Dorado-produced
- `ALIGN` now also emits the genome BAI (needed by f5c)
- Signal test fixtures (`tests/data/signal/`) + `test_signal` profile +
  `samplesheet_signal_test.csv`; full signal path stub-runs green (22 tasks)

### Changed
- `resourceLimits` is now a **closure** in `conf/base.config`. A map literal
  evaluates params eagerly at config-parse (before `-profile` merge) and would
  ignore profile-level `max_cpus`/`max_memory` overrides; a closure defers to
  per-task evaluation. (Discovered via the test profile's `max_cpus=2`.)

### Notes
- Requires **Nextflow ≥24.04** and **Java 17–21**. Built against the strict
  config/script parser (Nextflow 25/26): no top-level statements, no config
  function/variable declarations — replaced `check_max()` with `resourceLimits`.
- Phase 0 + Phase 1 verified green on Nextflow 26.04.3 / Temurin 17.
- Verification is via `-stub-run` (no container engine on the dev box); real
  tool execution happens on HPC with Apptainer or `-profile docker`.
- Resolved: spec's **"Nexxons"** quantifier → **NanoCount** (to be added as a
  second quantifier alongside Salmon in a Phase 1.5 increment).
- Sample sheet schema confirmed/locked.
- Licensed **MIT**.
