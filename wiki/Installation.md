# Installation

## Requirements

| Component | Version | Notes |
|-----------|---------|-------|
| Nextflow | ≥ 24.04 | CI tests 24.10.5 and the latest stable release |
| Java | 17 or later | the current Nextflow accepts 17 to 26; older releases may stop earlier |
| Docker, Apptainer or Singularity | | recommended |
| conda | | possible instead (`-profile standard`), but Dorado, ELIGOS, Uncalled4 and tailfindr need containers |

The analysis tools are fetched for each step. Nothing else needs installing.

## Install Java and Nextflow without admin rights

```bash
curl -s https://get.sdkman.io | bash      # then open a new terminal
sdk install java                          # current long-term-support Temurin
curl -s https://get.nextflow.io | bash
mkdir -p ~/.local/bin && mv nextflow ~/.local/bin/
export PATH="$HOME/.local/bin:$PATH"      # add this line to your shell profile
nextflow -version
```

On a cluster, `module load` may already provide Java, Nextflow and Apptainer.

## Get the pipeline and test it

```bash
git clone https://github.com/ebareke/ultimadRNAseq.git
cd ultimadRNAseq
nextflow run . -profile test -stub-run --outdir results_stub   # wiring only
nextflow run . -profile test,docker --outdir results_test      # real tools, small data
```

Do not use `v1.0.0`: several of its steps fail with real tools. To work with a fixed
release, run `git checkout v1.1.0`.

## Apple Silicon and other arm64 machines

The images are built for amd64. Add `emulate_amd64`:

```bash
nextflow run . -profile test,docker,emulate_amd64 --outdir results_test
```

To basecall on the Apple GPU, install Dorado yourself, make sure `dorado` is on your
`PATH`, and use `-profile docker,emulate_amd64,apple_metal`.

Next: [[Usage]].
