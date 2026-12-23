# directRNA

[![CI](https://github.com/ebareke/ultimadRNAseq/actions/workflows/ci.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/ci.yml)
[![Build & push containers](https://github.com/ebareke/ultimadRNAseq/actions/workflows/containers.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/containers.yml)
[![Apptainer images (HPC)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/apptainer.yml/badge.svg)](https://github.com/ebareke/ultimadRNAseq/actions/workflows/apptainer.yml)

A reproducible **Nextflow (DSL2)** pipeline for **Oxford Nanopore direct RNA
sequencing**. It takes raw signal or basecalled reads through quality control,
alignment, quantification, RNA modification calling, poly(A) tail measurement and
transcript discovery, and ends with an HTML dashboard and merged tables.

> **Use the `main` branch.** Several steps of the `v1.0.0` release fail with real
> tools. The fixes are on `main`.

> **m6A calls are not confirmed.** The pipeline has run end to end on public yeast
> data, but those data were too shallow to judge modification calls. See
> [[Validation]].

## Quick start

```bash
git clone https://github.com/ebareke/ultimadRNAseq.git && cd ultimadRNAseq
nextflow run . -profile test -stub-run --outdir results_stub   # wiring check
nextflow run . -profile test,docker --outdir results_test      # real tools, small data
```

On Apple Silicon use `-profile test,docker,emulate_amd64` for the second command.

## Pages

| Page | |
|------|--|
| [[Installation]] | Nextflow, Java, containers |
| [[Usage]] | sample sheet, options, profiles |
| [[Workflow-Modes]] | reference-guided and de novo; what each stage needs |
| [[Outputs]] | result folders, dashboard, tables |
| [[Modules-and-Tools]] | every tool, its version and image |
| [[Validation]] | what was tested, and what was not confirmed |
| [[Real-Data-Runs]] | SG-NEx, and raw signal on a GPU |
| [[HPC]] | SLURM, Apptainer, GPU |
| [[Containers]] | the custom images |
| [[Development]] | code structure, adding a module, tests |
| [[FAQ]] | common questions and errors |
