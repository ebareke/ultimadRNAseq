# Citing directRNA

If you use **directRNA** (`ultimadRNAseq`) in your research, please cite the
workflow **and** the underlying tools that produced your results. The pipeline
records the exact versions it ran in `<outdir>/pipeline_info/software_versions.yml`.

## The workflow

> Bareke E., Bareke E., Bareke C. *directRNA: a reproducible Nextflow workflow
> for Oxford Nanopore direct RNA sequencing analysis*, v1.0.0 (2026).
> https://github.com/ebareke/ultimadRNAseq

```bibtex
@software{directRNA_2026,
  author  = {Bareke, Eric and Bareke, Ethan and Bareke, Conrad},
  title   = {directRNA: a reproducible Nextflow workflow for Oxford Nanopore
             direct RNA sequencing analysis},
  year    = {2026},
  version = {1.0.0},
  url     = {https://github.com/ebareke/ultimadRNAseq},
  license = {MIT}
}
```

## Framework

- **Nextflow** — Di Tommaso P, *et al.* Nextflow enables reproducible
  computational workflows. *Nat Biotechnol* 35, 316–319 (2017).
  doi:10.1038/nbt.3820
- **nf-core** (conventions) — Ewels PA, *et al.* The nf-core framework for
  community-curated bioinformatics pipelines. *Nat Biotechnol* 38, 276–278
  (2020). doi:10.1038/s41587-020-0439-x
- **Apptainer/Singularity** — Kurtzer GM, *et al.* Singularity: Scientific
  containers for mobility of compute. *PLoS ONE* 12, e0177459 (2017).
  doi:10.1371/journal.pone.0177459
- **BioContainers** — da Veiga Leprevost F, *et al.* *Bioinformatics* 33,
  2580–2582 (2017). doi:10.1093/bioinformatics/btx192

## Tools (cite those you actually ran)

### Signal & basecalling
- **Dorado** — Oxford Nanopore Technologies. https://github.com/nanoporetech/dorado
- **pod5** — Oxford Nanopore Technologies. https://github.com/nanoporetech/pod5-file-format
- **f5c** — Gamaarachchi H, *et al.* GPU accelerated adaptive banded event
  alignment for rapid comparative nanopore signal analysis. *BMC Bioinformatics*
  21, 343 (2020). doi:10.1186/s12859-020-03697-x
- **Uncalled4** — Kovaka S, *et al.* Uncalled4: fast and accurate nanopore signal
  alignment for DNA/RNA modification detection. https://github.com/skovaka/uncalled4

### Quality control
- **NanoPlot / NanoPack** — De Coster W, *et al.* *Bioinformatics* 34, 2666–2669
  (2018). doi:10.1093/bioinformatics/bty149
- **pycoQC** — Leger A & Leonardi T. *J Open Source Softw* 4(34), 1236 (2019).
  doi:10.21105/joss.01236
- **ToulligQC** — Genomic Paris Centre. https://github.com/GenomicParisCentre/toulligQC
- **MultiQC** — Ewels P, *et al.* *Bioinformatics* 32, 3047–3048 (2016).
  doi:10.1093/bioinformatics/btw354

### Alignment & quantification
- **Minimap2** — Li H. *Bioinformatics* 34, 3094–3100 (2018).
  doi:10.1093/bioinformatics/bty191
- **SAMtools** — Danecek P, *et al.* *GigaScience* 10, giab008 (2021).
  doi:10.1093/gigascience/giab008
- **Salmon** — Patro R, *et al.* *Nat Methods* 14, 417–419 (2017).
  doi:10.1038/nmeth.4197
- **NanoCount** — Gleeson J, *et al.* *Nucleic Acids Res* 50, e19 (2022).
  doi:10.1093/nar/gkab1129

### RNA modifications
- **m6anet** — Hendra C, *et al.* *Nat Methods* 19, 1590–1598 (2022).
  doi:10.1038/s41592-022-01666-1
- **Nanocompore** — Leger A, *et al.* *Nat Commun* 12, 7198 (2021).
  doi:10.1038/s41467-021-27393-3
- **ELIGOS** — Jenjaroenpun P, *et al.* *Nucleic Acids Res* 49, e7 (2021).
  doi:10.1093/nar/gkaa620
- **nanoRMS** — Begik O, *et al.* *Nat Biotechnol* 39, 1278–1291 (2021).
  doi:10.1038/s41587-021-00915-6

### Poly(A) tails
- **nanopolish polya** — Workman RE, *et al.* Nanopore native RNA sequencing of a
  human poly(A) transcriptome. *Nat Methods* 16, 1297–1305 (2019).
  doi:10.1038/s41592-019-0617-2
- **tailfindr** — Krause M, *et al.* *RNA* 25, 1229–1241 (2019).
  doi:10.1261/rna.071332.119

### De novo discovery
- **RATTLE** — de la Rubia I, *et al.* *Genome Biol* 23, 153 (2022).
  doi:10.1186/s13059-022-02715-w
- **StringTie2** — Kovaka S, *et al.* *Genome Biol* 20, 278 (2019).
  doi:10.1186/s13059-019-1910-1
- **GffRead / GffCompare** — Pertea G & Pertea M. *F1000Research* 9, 304 (2020).
  doi:10.12688/f1000research.23297.2

### Reporting
- **Quarto** — https://quarto.org

> DOIs and references are provided for convenience — please verify against the
> tool's current documentation before citing in a manuscript.
