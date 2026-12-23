# Roadmap

Phased delivery plan for `directRNA`. Each phase is independently demoable.

| Phase | Deliverable                                                              | Status   |
|-------|--------------------------------------------------------------------------|----------|
| **0** | Repo skeleton, Nextflow configs, CI scaffold, sample sheet schema        | 🟢 done (smoke test green) |
| **1** | MVP reference-guided: FASTQ → QC → Minimap2 → Salmon → HTML report       | 🟢 run on real data |
| **2** | Signal + basecalling: POD5/FAST5 ingest, Dorado, f5c (Uncalled4 later)   | 🟢 run on real data |
| **3** | RNA modifications: m6anet, Nanocompore, ELIGOS                           | 🟢 run on real data |
| **4** | Poly(A) tail: nanopolish polya, tailfindr                                | 🟢 run on real data |
| **5** | De novo: RATTLE + StringTie2 + gffcompare + de novo quant                | 🟢 run on real data |
| **6** | UI + reporting: HTML dashboard + tables + Streamlit GUI scaffold          | 🟢 run on real data |
| **7** | Validation: nf-test (unit + pipeline), benchmark pointers, CI, docs      | 🟢 done (6/6 tests pass) |

## Foundational decisions (locked)

- **Orchestrator**: Nextflow (DSL2)
- **Conventions**: nf-core (forking/extending `nf-core/nanoseq` patterns)
- **Primary deploy target**: HPC + SLURM + Apptainer; Docker secondary

> **Phases 1-5 have run with real tools on public data.** What that did and did
> not confirm is in [validation.md](validation.md). Open: m6A accuracy on deeper
> data, RNA004, CUDA basecalling and HPC runs.

## Post-roadmap hardening (done)

- **NanoCount** quantifier added alongside Salmon (`--run_nanocount`) — resolves
  the SRS "Nexxons".
- **Transcriptome-coordinate eventalign** for m6anet/Nanocompore (f5c runs
  against both transcriptome and genome).
- **Apptainer + HPC**: all modules use Galaxy-depot SIFs under `-profile
  apptainer`/`hpc`; SIFs for the custom tools are built, smoke-tested and
  published to GHCR by CI (`.github/workflows/apptainer.yml`).
- **RATTLE** switched to its Bioconda biocontainer; **tailfindr/nanoRMS/ELIGOS**
  ship as CI-built custom images.
- `sgnex` and `signal` real-data profiles + SLURM submission scripts + runbooks.

## Resolved decisions

- **Sample sheet schema** — LOCKED. Columns: sample, condition, replicate, kit,
  fastq/pod5_dir/fast5_dir, control, organism, summary.
- **"Nexxons"** → **NanoCount** (done; opt-in second quantifier).
- **De novo** — RATTLE (reference-free) + StringTie2 (genome-guided) + gffcompare.
- **GUI** — Streamlit results browser (`gui/`).
- **Dashboard**: `bin/build_dashboard.py`, one self-contained HTML file + TSVs.

## Remaining (real-data, on HPC)

- SG-NEx FASTQ run and signal + GPU run (runbooks in `docs/`).
- Numerical validation of outputs against published results.

(Previously-deferred items now done: **Uncalled4** signal-to-reference
alignment, and **replicate-aware** contrast grouping for the comparative
modification tools.)
