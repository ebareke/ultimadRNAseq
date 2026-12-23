# FAQ

**Which version should I use?**
1.1.0 or later. Several steps of `v1.0.0` fail with real tools. To fix the version of a
run: `nextflow run ebareke/ultimadRNAseq -r v1.1.0 ...`

**De novo mode ran, but there is no `denovo/` folder.**
Add `--skip_denovo false`. De novo mode needs that as well as `--mode denovo`.

**There are no modification or poly(A) results.**
Both are off by default: use `--skip_modifications false` and `--skip_polya false`.
Most of these tools also need raw signal, and the comparisons need a control group.
See the table in [[Workflow-Modes]].

**Can I trust the m6A calls?**
Not without checking them yourself. See [[Validation]].

**Do I need a GPU?**
Only for Dorado basecalling. On a Mac, the `apple_metal` profile uses the Apple GPU.

**Docker images do not start on Apple Silicon.**
They are built for amd64. Use `-profile docker,emulate_amd64`.

**`must be true or false`**
`run_*` and `skip_*` flags accept only those two values. Check for a typing error.

**A tool fails with `-profile standard`.**
Dorado, ELIGOS, Uncalled4 and tailfindr have no conda package. Use `docker` or
`apptainer`.

**`mamba create: The following argument was not expected: --mkdir`**
Some Nextflow versions do not work with mamba 2. Put `conda.useMamba = false` in a
file and add `-c <file>` to use plain conda.

**A task ran out of memory.**
Nextflow retries it with more memory, up to `--max_memory`. Raise that limit if the
machine allows.

**The Dorado model could not be downloaded.**
Download it yourself and pass its folder: `--dorado_model /path/to/model`.

**tailfindr rejects my FAST5 files.**
It needs files basecalled by Guppy with move tables. Files basecalled live by MinKNOW
do not have them. Use the Dorado or nanopolish results instead.

**Where are the tool versions?**
In `<outdir>/pipeline_info/software_versions.yml`.

**How do I continue a failed run?**
Run the same command again with `-resume`.
