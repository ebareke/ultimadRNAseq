# Modules & tools

Module files are in `modules/local/`. Tools marked BioContainers can also run with
conda.

| Stage | Tool | Version | Module | Image |
|-------|------|---------|--------|-------|
| Signal conversion | pod5 (FAST5 → POD5) | 0.3.49 | `pod5_convert.nf` | BioContainers |
| | slow5tools (FAST5 → BLOW5) | 1.5.0 | `fast5_to_blow5.nf` | BioContainers |
| | blue-crab (POD5 → BLOW5) | 0.6.0 | `pod5_to_blow5.nf` | BioContainers |
| Basecalling | Dorado | pinned by build | `dorado_basecaller.nf`, `dorado_summary.nf` | `ontresearch/dorado` |
| | samtools (BAM → FASTQ) | 1.20 | `samtools_fastq.nf` | BioContainers |
| Signal alignment | f5c | 1.5 | `f5c_eventalign.nf` | BioContainers |
| | Uncalled4 | 4.1.0 | `uncalled4_align.nf` | `ebareke/uncalled4` |
| Quality control | NanoPlot | 1.42.0 | `nanoplot.nf` | BioContainers |
| | ToulligQC | 2.9.1 | `toulligqc.nf` | BioContainers |
| | pycoQC | 2.5.2 | `pycoqc.nf` | BioContainers |
| Alignment | Minimap2, samtools | 2.28, 1.20 | `minimap2_align.nf`, `minimap2_nanocount.nf`, `minimap2_denovo.nf` | BioContainers |
| Quantification | Salmon | 1.10.3 | `salmon_quant.nf`, `salmon_denovo.nf` | BioContainers |
| | NanoCount | 1.0.0.post6 | `nanocount.nf` | BioContainers |
| RNA modifications | m6anet | 2.1.0 | `m6anet.nf` | BioContainers |
| | Nanocompore | 1.0.4 | `nanocompore_collapse.nf`, `nanocompore_sampcomp.nf` | BioContainers |
| | ELIGOS2 | 2.1.0 | `eligos_pairdiff.nf` (after `samtools_merge.nf`) | `piroonj/eligos2` |
| Poly(A) tails | Dorado `pt` tag | | `dorado_polya.nf` | BioContainers (samtools) |
| | nanopolish | 0.14.0 | `nanopolish_polya.nf` | BioContainers |
| | tailfindr | 1.4 | `tailfindr.nf` | `ebareke/tailfindr` |
| Transcript discovery | RATTLE | 1.0 | `rattle.nf` | BioContainers |
| | StringTie2 | 2.2.3 | `stringtie2.nf` | BioContainers |
| | gffread | 0.12.7 | `gffread.nf` | BioContainers |
| | gffcompare | 0.12.6 | `gffcompare.nf` | BioContainers |
| Reporting | MultiQC | 1.25.1 | `multiqc.nf` | BioContainers |
| | dashboard (`bin/build_dashboard.py`) | | `summary_report.nf` | BioContainers (MultiQC) |

`gunzip.nf` unpacks gzipped references.

## Notes

- **f5c** can run three times per sample: for m6anet, for Nanocompore (which needs
  different columns) and against the genome.
- **ELIGOS** works from the genome alignment. m6anet and Nanocompore work from the
  signal aligned to the transcriptome.
- **nanoRMS** (`nanorms.nf`) is still in the repository but is not part of the
  workflow: its image cannot run the tool.
- **RNA002** data need Dorado 0.9.6 or earlier and an RNA002 model.
