# Workflow modes

## Reference-guided (default)

```
reads ─→ QC
      ├→ Minimap2, genome (splice-aware)
      └→ Minimap2, transcriptome ─→ Salmon ─→ counts and TPM
```

- Genome alignment uses `-ax splice -uf -k14`, for direct RNA.
- Transcriptome alignment uses `-ax map-ont -N 10` and feeds Salmon.
- `--run_nanocount` adds NanoCount, with its own alignment.
- Give at least one of `--fasta` or `--transcript_fasta`. Salmon needs the latter.

## De novo

```bash
nextflow run . -profile docker --mode denovo --skip_denovo false \
    --input samplesheet.csv --fasta genome.fa.gz --gtf annotation.gtf.gz \
    --outdir results
```

**Both options are needed.** With `--mode denovo` alone, no transcript discovery runs.

```
reads ─→ RATTLE (no reference) ─→ transcripts ─→ Minimap2 + Salmon ─→ abundance
      └→ genome alignment ─→ StringTie2 ─→ gffread, gffcompare
```

- RATTLE needs only reads. It crashes on the tiny bundled data, so use real samples.
- StringTie2 and gffread need `--fasta`; gffcompare also needs `--gtf`.
- Abundance is estimated against each sample's own RATTLE transcripts.

## Raw signal

```
FAST5 → POD5 ─→ Dorado ─→ reads (then as above), poly(A) table, sequencing summary
FAST5 or POD5 → BLOW5 ─→ f5c ─→ m6anet, Nanocompore
```

## What each stage needs

| Stage | Options | Input |
|-------|---------|-------|
| Dorado basecalling | `--run_dorado` | POD5 or FAST5, GPU |
| f5c | `--run_f5c` | POD5 or FAST5, and a reference |
| Uncalled4 | `--run_f5c --run_uncalled4` | POD5 or FAST5, `--run_dorado` (for move tables), `--transcript_fasta` |
| m6anet | `--run_f5c --skip_modifications false` | POD5 or FAST5, `--transcript_fasta` |
| Nanocompore | same as m6anet | same, and at least one `control=true` and one `control=false` sample |
| ELIGOS | `--skip_modifications false` | `--fasta`, and the same two groups. **Also runs from FASTQ** |
| Dorado poly(A) | `--run_dorado --skip_polya false` | POD5 or FAST5 |
| nanopolish poly(A) | `--skip_polya false` | `kit=RNA002` samples given as `fast5_dir`, `--transcript_fasta` |
| tailfindr | `--skip_polya false --run_tailfindr` | `fast5_dir` with Guppy move tables |

A stage without its input runs no tasks; the rest of the pipeline continues.

## Comparisons between groups

Nanocompore and ELIGOS compare groups, not single samples. All `control=true`
samples form one background group. Each other `condition` is compared with it, using
all its replicates.
