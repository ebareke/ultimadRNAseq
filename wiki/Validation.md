# Validation

## Real data (December 2026)

Dataset: ENA **PRJEB44511**, *S. cerevisiae*, RNA002, wild type and *ime4* deletion,
two replicates each.

| Run | Input |
|-----|-------|
| Full depth | FASTQ, 7,182,682 reads |
| Raw signal | 8 FAST5 files per sample, basecalled with Dorado 0.9.6 |
| De novo | 20,000 reads from each of two samples |

All three runs completed.

**Confirmed outside the pipeline**

- Read counts equal those published by ENA.
- The genome-mapped reads of one sample equal a separate minimap2 run (1,677,237).
- *IME4* has 0 reads in both deletion samples, and 359 and 41 in wild type.
- Merged tables equal the sums of the Salmon output.
- Poly(A) lengths from Dorado and nanopolish agree read by read (Pearson 0.84,
  11,798 reads, one sample).

**Partly confirmed**

- De novo: 78–84% of StringTie intron chains match the annotation. Transcript ends
  could not be judged, because almost no annotated transcript includes its UTRs.

**Not confirmed: m6A calls**

IME4 is the yeast m6A methyltransferase, so its deletion should remove m6A. m6anet
found 12 sites in wild type and 13 in the deletion (probability ≥ 0.5 in both
replicates). Nanocompore could compare only 26 transcripts, and none of its 36
positions with p < 0.01 lies in the expected DRACH motif. The signal data were too
shallow. Validate on deeper data before relying on modification calls.

**Not tested**

RNA004 data, tailfindr, CUDA basecalling, and full runs on an HPC cluster.

## Automated tests

| Test | Real tools? |
|------|-------------|
| Smoke test and nf-test, all three paths, Nextflow 24.10.5 and latest stable | no (stub) |
| Command-line flags do what they say | no (stub) |
| Python unit tests | not applicable |
| Reference path on simulated reads; counts must match the known answer | **yes** (Docker) |

De novo mode is not in the real-tools test, because RATTLE crashes on such small data.

Full report: [docs/validation.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/validation.md).
