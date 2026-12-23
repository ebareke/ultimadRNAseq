# Real-data runs

Two presets ship with the pipeline. Neither has been run in full yet; the runs that
have been done are described in [[Validation]].

## SG-NEx (FASTQ, human)

Quality control, alignment and quantification of public SG-NEx data. No GPU.

1. Check the FASTQ addresses in `assets/samplesheet_sgnex.csv`.
2. Edit the account and partition in `assets/run_sgnex.slurm`.
3. Submit:

```bash
sbatch assets/run_sgnex.slurm        # -profile sgnex,hpc
```

The preset downloads the GENCODE v44 human references. Guide:
[docs/sgnex_run.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/sgnex_run.md).

## Raw signal on a GPU

Basecalling, signal alignment, modifications and poly(A) tails.

1. Put your POD5 or FAST5 folders in `assets/samplesheet_signal.csv`, and mark the
   background samples with `control=true`.
2. Set the GPU partition in `conf/signal.config`.
3. Edit the account and partition in `assets/run_signal_gpu.slurm`.
4. Submit:

```bash
sbatch assets/run_signal_gpu.slurm   # -profile signal,hpc
```

- **Not human?** The preset uses GENCODE v44 human references. Change `fasta`, `gtf`
  and `transcript_fasta` in `conf/signal.config`.
- **RNA002 data?** Set `kit` to `RNA002` in the sample sheet, set `dorado_model` to an
  RNA002 model, and use Dorado 0.9.6 or earlier.
- Dorado splits joined molecules into new reads that cannot be traced back to the
  signal file. f5c and nanopolish skip those.

Guide:
[docs/signal_gpu_run.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/signal_gpu_run.md).
