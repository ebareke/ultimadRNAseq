# Usage

```bash
nextflow run . -profile docker \
    --input samplesheet.csv \
    --fasta genome.fa.gz --gtf annotation.gtf.gz --transcript_fasta transcripts.fa.gz \
    --outdir results
```

References can be gzipped. Add `-resume` to continue an interrupted run.

## Sample sheet

One row per sample:

```csv
sample,condition,replicate,kit,fastq,pod5_dir,fast5_dir,control,organism
WT_rep1,WT,1,RNA004,reads/WT_rep1.fastq.gz,,,false,human
KO_rep1,KO,1,RNA004,,signal/KO_rep1/pod5,,true,human
```

| Column | Required | Notes |
|--------|----------|-------|
| `sample` | yes | unique, no spaces |
| `condition` | | groups replicates (default `none`) |
| `replicate` | | default `1` |
| `kit` | | `RNA002` or `RNA004` (default). Sets the f5c pore and m6anet model; nanopolish poly(A) runs only for `RNA002`. It does **not** choose the Dorado model: use `--dorado_model` |
| `fastq` | at least one of these three | basecalled reads, `.fastq.gz` |
| `pod5_dir` | | folder of POD5 files |
| `fast5_dir` | | folder of FAST5 files |
| `control` | | `true` = background group for Nanocompore and ELIGOS (default `false`) |
| `organism` | | free text |
| `summary` | | a `sequencing_summary.txt`; enables pycoQC without basecalling |

Paths can be local or remote (`https://`, `s3://`). If a sample has both FASTQ and
raw signal, `--run_dorado` basecalls the signal again and ignores the FASTQ.

## Options

`run_*` and `skip_*` flags take `true` or `false`; anything else is rejected.

| Option | Default | Effect |
|--------|---------|--------|
| `--mode` | `reference` | `reference` or `denovo` ([[Workflow-Modes]]) |
| `--fasta`, `--gtf`, `--transcript_fasta` | | reference files |
| `--run_nanocount` | false | add NanoCount next to Salmon |
| `--run_dorado` | false | basecall raw signal (GPU) |
| `--dorado_model` | `rna004_130bps_sup@v5.1.0` | model name, or a local model folder |
| `--run_f5c` | false | signal alignment; needed by m6anet and Nanocompore |
| `--run_uncalled4` | false | add Uncalled4 signal alignment; needs `--run_f5c` too |
| `--skip_modifications` | **true** | set `false` for m6anet, Nanocompore, ELIGOS |
| `--skip_polya` | **true** | set `false` for poly(A) tails |
| `--run_tailfindr` | false | add tailfindr; needs `--skip_polya false` |
| `--skip_denovo` | **true** | set `false` together with `--mode denovo` |
| `--skip_qc`, `--skip_alignment`, `--skip_quantification` | false | skip a core stage |
| `--skip_multiqc`, `--skip_report` | false | skip MultiQC or the dashboard |
| `--multiqc_title` | `directRNA report` | title of the MultiQC report |
| `--max_cpus`, `--max_memory`, `--max_time` | 16, 128.GB, 72.h | upper limit for each task |
| `--publish_dir_mode` | `copy` | how results are placed in `--outdir` |

What each stage needs as input: [[Workflow-Modes]].

## Profiles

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
| `test_signal`, `test_denovo` | wiring checks; use with `-stub-run` |
| `sgnex`, `signal` | ready-made runs ([[Real-Data-Runs]]) |

Combine them with commas: `-profile sgnex,hpc`.
