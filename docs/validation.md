# Validation

This document describes how `directRNA` is validated (spec §12) and how to
reproduce the checks.

## Strategy

Validation has three layers, all driven by [nf-test](https://www.nf-test.com):

| Layer | What it proves | Where |
|-------|----------------|-------|
| **Module unit tests** | each process declares the right inputs/outputs and emits `versions.yml` | `tests/nftest/*.nf.test` (e.g. `nanoplot`, `minimap2_align`) |
| **Pipeline / integration tests** | the three execution paths wire up and complete, producing the expected output tree | `tests/nftest/pipeline.nf.test` |
| **End-to-end (real tools)** | tools start, accept their inputs and give plausible results | CI on the fixtures; public data by hand (see below) |

The unit and pipeline tests run in **stub mode** (`-stub`): they execute each
process's `stub:` block instead of the real tool, so they validate *wiring,
channel topology, contracts and output structure* without needing containers,
GPUs, or large data. This is what CI runs on every push.

End-to-end validation with the real tools is performed on an HPC/container
environment against benchmark datasets (below) — this is where numerical
correctness is established.

## Running the tests

```bash
# all tests
nf-test test

# just the pipeline (integration) tests
nf-test test tests/nftest/pipeline.nf.test

# a single module
nf-test test tests/nftest/nanoplot.nf.test
```

Requires Nextflow ≥24.04 and Java 17 (see [environment.md](environment.md)).

### Current status

| Test | Result |
|------|--------|
| `pipeline.nf.test` — reference-guided mode (incl. NanoCount) | ✅ pass |
| `pipeline.nf.test` — signal + modifications + poly(A) | ✅ pass |
| `pipeline.nf.test` — de novo mode | ✅ pass |
| `nanoplot.nf.test` | ✅ pass |
| `minimap2_align.nf.test` | ✅ pass |
| `nanocount.nf.test` | ✅ pass |

All 6 stub-level tests pass on the CI matrix — Nextflow **24.10.5** and
**`latest-stable`** — on Temurin 17. Beyond the stub layer, the reference path
has been run end-to-end with real tools (conda/bioconda) on the bundled
fixtures: all reads map, and Salmon and NanoCount both recover the fixtures'
designed transcript ratio.

## Real-data validation (December 2026)

Dataset: ENA **PRJEB44511** (Nanocompore study; *S. cerevisiae*, RNA002, wild type
vs *ime4* deletion), replicates 2 and 3 of each strain. Reference: Ensembl 112,
R64-1-1. Host: Apple M3, Docker; some images replaced by native arm64 builds of
the same tool versions.

| Run | Input | Outcome |
|-----|-------|---------|
| Full depth | FASTQ, 7,182,682 reads | 33/33 tasks |
| De novo | 20,000 reads from each of two samples | completed |
| Raw signal | 8 FAST5 files per sample, basecalled with Dorado 0.9.6 | 93/93 tasks; all 6,917 annotated genes tested by ELIGOS |

**Confirmed by a check outside the pipeline**

- Read counts equal ENA's published counts in all four samples.
- Genome-mapped reads of `IME4KO_rep2` (1,677,237) equal a separate minimap2 run.
- *IME4* has 0 reads in both deletion samples, 359 and 41 in wild type.
- Per-gene and per-transcript tables equal the sums of the Salmon output files.
- Poly(A): Dorado and nanopolish agree read by read (Pearson 0.84, 11,798 reads,
  medians 45 and 49 nt, `WT_rep3`).

**Partly confirmed**

- De novo: 78-84% of StringTie intron chains match the annotation. Whole-transcript
  precision is 2%, because 6,596 of 6,600 annotated coding transcripts have no UTR.

**Not confirmed**

- **m6A calls.** All tools run, but the signal subset is too small to judge them.
  m6anet (trained on human data) shows no loss in the deletion strain: of 326
  sites tested in all samples, 12 reach probability 0.5 in both wild-type
  replicates and 13 in both deletion replicates. Nanocompore could compare 26 transcripts; none of its 36 positions with
  p < 0.01 is a DRACH k-mer (1.7% of tested positions are). Validate on deeper
  data before relying on modification calls.
- RNA004 data, tailfindr and GPU (CUDA) basecalling were not run.
- RATTLE crashes on the very small bundled fixtures, so CI does not run de novo
  mode with real tools.

## Benchmark datasets (for real-tool end-to-end validation)

The bundled `tests/data/` fixtures are tiny **simulated** files for fast CI.
They are self-consistent — the reads are sampled from
`tests/data/reference/transcripts.fa`, which is the exon-concatenation of
`genome.fa` as described by `genes.gtf`, and `tx1` carries a canonical `GT..AG`
intron so the splice-aware preset is exercised — so alignment and
quantification have a known ground truth (a deliberate WT/KO ratio the
quantifiers should recover). Regenerate them deterministically with:

```bash
python3 tests/data/make_test_data.py        # fixed seed; byte-stable output
```

They are still **not biologically meaningful**: the sequence is random and the
error model is a crude approximation, so they prove plumbing and bookkeeping,
never scientific correctness. For that, use public ONT direct-RNA datasets:

- **SG-NEx** (Singapore Nanopore Expression) — direct-RNA cell-line data with
  replicates; the de-facto dRNA benchmark. <https://github.com/GoekeLab/sg-nex-data>
- **nf-core/test-datasets** (`nanoseq` branch) — small ONT test data.
- **ONT Open Data** — RNA002/RNA004 runs, incl. basecalling models.
- **IVT / curlcake controls** — unmodified in-vitro-transcribed references for
  validating RNA-modification calls (the `control` sample-sheet flag).

Recommended validation targets:

- Quantification: correlation of Salmon TPM vs. a reference quantification.
- m6A (m6anet): recovery of known DRACH sites / METTL3-KO depletion.
- Poly(A): agreement of nanopolish/tailfindr length distributions with
  published values for spike-in controls.
- De novo: gffcompare sensitivity/precision of RATTLE/StringTie2 vs. annotation.

## Adding tests

New modules should ship a `tests/nftest/<module>.nf.test` asserting
`process.success`, the expected output channels, and `versions.yml`. New
features should extend `pipeline.nf.test` with a focused assertion on the new
output path.
