# Outputs

Open `report/directRNA_report.html` first. It is a single self-contained file.

```
<outdir>/
├── report/
│   ├── directRNA_report.html
│   └── tables/                         # merged tables, listed below
├── multiqc/multiqc_report.html
├── qc/{nanoplot,toulligqc,pycoqc}/<sample>/
├── alignment/{genome,transcriptome}/   # BAM, index, flagstat
├── quantification/
│   ├── salmon/<sample>/quant.sf
│   └── nanocount/<sample>.nanocount.tsv
├── signal/                             # raw-signal runs
│   ├── dorado/<sample>/                # unaligned BAM, sequencing summary
│   ├── fastq/                          # basecalled reads
│   ├── f5c/<sample>/{transcriptome,genome}/
│   └── uncalled4/<sample>/
├── modifications/
│   ├── m6anet/<sample>/
│   ├── nanocompore/<condition>_vs_control/
│   └── eligos/<condition>_vs_control/
├── polya/{dorado,nanopolish,tailfindr}/
├── denovo/                             # de novo mode
│   ├── rattle/<sample>/
│   ├── stringtie/<sample>/
│   ├── gffcompare/<sample>/
│   └── quantification/
├── minimap2_denovo/                    # reads aligned to the RATTLE transcripts
└── pipeline_info/                      # versions, timeline, report, trace, DAG
```

A folder appears only when its stage runs.

## Merged tables

| File in `report/tables/` | Content |
|--------------------------|---------|
| `read_qc.tsv` | read number, length and quality per sample |
| `alignment.tsv` | reads mapped to the genome and transcriptome |
| `transcript_counts.tsv`, `transcript_tpm.tsv` | Salmon estimates, one column per sample |
| `gene_counts.tsv` | transcript counts summed per gene |
| `sample_correlation.tsv` | agreement between samples |
| `m6anet_sites.tsv` | m6A site probabilities (not confirmed, see [[Validation]]) |
| `polya_summary.tsv` | tail length median and quartiles, per sample and tool |
| `denovo_summary.tsv` | assembled transcripts and gffcompare accuracy |

`pipeline_info/software_versions.yml` lists the exact tool versions of the run.

## Interactive browser

```bash
pip install -r gui/requirements.txt
streamlit run gui/app.py -- --results <outdir>
```

It shows quantification, modification, nanopolish, tailfindr and de novo results.
Dorado poly(A) results are in the dashboard only.
