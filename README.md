# directRNA

[![CI](https://github.com/ebareke/ultimadRNAseq/actions/workflows/ci.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/ci.yml)
[![Build & push containers](https://github.com/ebareke/ultimadRNAseq/actions/workflows/containers.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/containers.yml)
[![Apptainer images (HPC)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/apptainer.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/apptainer.yml)
[![Release](https://github.com/ebareke/ultimadRNAseq/actions/workflows/release.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/release.yml)
[![Latest release](https://img.shields.io/github/v/release/ebareke/ultimadRNAseq?sort=semver)](https://github.com/ebareke/ultimadRNAseq/releases)
[![Nextflow](https://img.shields.io/badge/Nextflow-%E2%89%A524.04-23aa62?labelColor=000000&logo=nextflow)](https://www.nextflow.io)
[![License: MIT](https://img.shields.io/github/license/ebareke/ultimadRNAseq)](LICENSE)

Reproducible analysis of Oxford Nanopore **direct RNA sequencing (dRNA-seq)**
data, built on **Nextflow (DSL2)** with nf-core conventions. It takes raw signal
(POD5/FAST5) or basecalled reads (FASTQ) through quality control, alignment,
quantification, RNA modification calling, poly(A) tail measurement and transcript
discovery, and ends with an HTML dashboard and merged tables.

> **Use the `main` branch.** The `v1.0.0` release was checked mainly with stub
> tests, and several of its steps fail with real tools. The fixes are on `main`,
> listed under *Unreleased* in the [CHANGELOG](CHANGELOG.md).

## Status

All three paths (reference, raw signal, de novo) have run end to end with real
tools on public yeast data (ENA PRJEB44511, RNA002).

| | |
|---|---|
| Confirmed outside the pipeline | read counts, genome alignment, count tables, poly(A) lengths |
| Partly confirmed | de novo transcripts: splice structure mostly agrees with the annotation; transcript ends could not be judged |
| **Not confirmed** | **m6A calls**: the signal data were too shallow. Validate on deeper data before relying on them |
| Not tested | RNA004 data, tailfindr, CUDA basecalling, full runs on an HPC cluster |

Details and figures: [docs/validation.md](docs/validation.md).

## Quick start

You need **Nextflow ≥ 24.04**, **Java 17 or later**, and Docker or
Apptainer/Singularity.

```bash
git clone https://github.com/ebareke/ultimadRNAseq.git && cd ultimadRNAseq

# 1. check the wiring (no containers, no real tools)
nextflow run . -profile test -stub-run --outdir results_stub

# 2. run the real tools on the small bundled data
nextflow run . -profile test,docker --outdir results_test

# 3. your data, on a workstation
nextflow run . -profile docker \
    --input samplesheet.csv \
    --fasta genome.fa.gz --gtf annotation.gtf.gz --transcript_fasta transcripts.fa.gz \
    --outdir results

# ... or on a cluster (SLURM + Apptainer)
nextflow run . -profile hpc \
    --input samplesheet.csv \
    --fasta genome.fa.gz --gtf annotation.gtf.gz --transcript_fasta transcripts.fa.gz \
    --outdir results
```

On Apple Silicon and other arm64 machines, add `emulate_amd64` (for example
`-profile docker,emulate_amd64`): the images are built for amd64.

## Sample sheet

```csv
sample,condition,replicate,kit,fastq,pod5_dir,fast5_dir,control,organism
WT_rep1,WT,1,RNA004,reads/WT_rep1.fastq.gz,,,false,human
KO_rep1,KO,1,RNA004,,signal/KO_rep1/pod5,,true,human
```

Each sample needs at least one of `fastq`, `pod5_dir` or `fast5_dir`. Paths can be
local or remote (`https://`, `s3://`). Set `kit` correctly: it defaults to `RNA004`
and selects the f5c pore and m6anet model. `control=true` marks the background
group for modification calling. All columns:
[docs/usage.md](docs/usage.md#sample-sheet).

## What runs

| Stage | Tools | How to switch it on | Needs |
|-------|-------|---------------------|-------|
| Quality control | NanoPlot, ToulligQC | on by default | reads |
| | pycoQC | on by default | a sequencing summary (from Dorado or the sample sheet) |
| Alignment | Minimap2 | on by default | `--fasta` and/or `--transcript_fasta` |
| Quantification | Salmon | on by default | `--transcript_fasta` |
| | NanoCount | `--run_nanocount` | `--transcript_fasta` |
| Basecalling | Dorado | `--run_dorado` | POD5/FAST5, GPU |
| Signal alignment | f5c | `--run_f5c` | POD5/FAST5, a reference |
| | Uncalled4 | `--run_f5c --run_uncalled4` | POD5/FAST5, `--run_dorado`, `--transcript_fasta` |
| RNA modifications | m6anet | `--run_f5c --skip_modifications false` | POD5/FAST5, `--transcript_fasta` |
| | Nanocompore | same as m6anet | same, plus a control group |
| | ELIGOS | `--skip_modifications false` | `--fasta` and a control group; also works from FASTQ |
| Poly(A) tails | Dorado | `--run_dorado --skip_polya false` | POD5/FAST5 |
| | nanopolish | `--skip_polya false` | RNA002 samples given as `fast5_dir`, `--transcript_fasta` |
| | tailfindr | `--skip_polya false --run_tailfindr` | FAST5 with Guppy move tables |
| Transcript discovery | RATTLE | `--mode denovo --skip_denovo false` | reads |
| | StringTie2, gffread, gffcompare | same as RATTLE | `--fasta`; gffcompare also `--gtf` |
| Reporting | HTML dashboard, MultiQC | on by default | |

De novo mode needs **both** `--mode denovo` and `--skip_denovo false`.

Nanocompore and ELIGOS compare each test `condition` with the pooled
`control=true` samples, using all replicates.

## Results

```
<outdir>/
├── report/directRNA_report.html    # start here
├── report/tables/                  # merged tables (TSV)
├── multiqc/multiqc_report.html
├── qc/  alignment/  quantification/
├── signal/  modifications/  polya/  denovo/    # when those stages run
└── pipeline_info/                  # tool versions, timeline, trace, DAG
```

To browse results interactively:

```bash
pip install -r gui/requirements.txt
streamlit run gui/app.py -- --results <outdir>
```

## Profiles

Combine profiles with commas, for example `-profile test,docker` or
`-profile sgnex,hpc`.

| Profile | Purpose |
|---------|---------|
| `docker` | Docker |
| `apptainer`, `singularity` | Apptainer or Singularity |
| `standard` | conda; cannot run Dorado, ELIGOS, Uncalled4 or tailfindr |
| `emulate_amd64` | add to `docker` on arm64 machines |
| `apple_metal` | run a locally installed Dorado on the Apple GPU |
| `slurm` | SLURM only; add a container profile |
| `hpc` | SLURM + Apptainer |
| `test` | small bundled data, with real tools or `-stub-run` |
| `test_signal`, `test_denovo` | wiring checks of the other two paths; use with `-stub-run` |
| `sgnex` | SG-NEx public human data ([guide](docs/sgnex_run.md)) |
| `signal` | raw signal to modifications and poly(A) on a GPU ([guide](docs/signal_gpu_run.md)) |

Limit resources with `--max_cpus`, `--max_memory` and `--max_time`. Add `-resume`
to continue an interrupted run.

## Containers

Every tool has a pinned container image. Most come from BioContainers. Uncalled4
and tailfindr have no Bioconda package, so this repository builds their images and
publishes them to Docker Hub and, as Apptainer images, to GHCR. ELIGOS and Dorado
use their authors' images. See [docs/containers.md](docs/containers.md) and
[docs/hpc.md](docs/hpc.md).

## Testing

CI runs stub tests of all three paths on Nextflow 24.10.5 and the latest stable
release, unit tests, and a real-tools run of the reference path that checks
transcript counts against the known answer.

## Documentation

| Guide | |
|-------|--|
| [Usage](docs/usage.md) | sample sheet, options, profiles, outputs, troubleshooting |
| [Environment](docs/environment.md) | installing Java and Nextflow |
| [HPC & Apptainer](docs/hpc.md) | SLURM, Apptainer images, GPU |
| [Containers](docs/containers.md) | building and publishing the custom images |
| [SG-NEx run](docs/sgnex_run.md) | ready-made FASTQ run |
| [Signal + GPU run](docs/signal_gpu_run.md) | ready-made raw-signal run |
| [Validation](docs/validation.md) | what was tested, and what was not confirmed |
| [Development](docs/development.md) | code structure, adding modules |
| [Roadmap](docs/roadmap.md) | plans |

The [GitHub wiki](https://github.com/ebareke/ultimadRNAseq/wiki) covers the same
ground in shorter pages.

## Repository layout

```
ultimadRNAseq/
├── main.nf · nextflow.config · nf-test.config
├── workflows/ · subworkflows/local/ · modules/local/    # pipeline code
├── bin/                 # dashboard builder and helper scripts
├── conf/                # resources, per-tool options, presets
├── assets/              # example sample sheets, SLURM scripts
├── containers/          # Dockerfiles for the custom images
├── gui/                 # Streamlit results browser
├── tests/               # nf-test, unit tests, command-line checks, test data
├── docs/ · wiki/        # documentation
└── .github/workflows/   # CI, containers, Apptainer images, release
```

## Citation

Please cite the workflow and the tools it ran: see [CITATION.md](CITATION.md).
Each run records exact tool versions in
`<outdir>/pipeline_info/software_versions.yml`.

## License

MIT © 2026 Eric Bareke. See [LICENSE](LICENSE).
