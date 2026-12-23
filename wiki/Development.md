# Development

## Layout

```
main.nf                 entry point, parameter checks
nextflow.config         parameters and profiles
workflows/drnaseq.nf    main workflow
subworkflows/local/     input_check, signal, qc, prepare_genome, align, resquiggle,
                        modifications, polya, quantify, denovo
modules/local/          one tool per file
bin/                    build_dashboard.py, pod5_to_blow5.py, ps (fallback)
conf/                   base (resources), modules (per-tool options), presets
assets/                 example sample sheets, MultiQC config, SLURM scripts
containers/             Dockerfiles and build_and_push.sh
tests/                  nftest/, unit/, cli_flags.sh, data/
gui/                    Streamlit results browser
```

## Rules

- Every process has a `process_*` label, a container, a `stub:` block and a
  `versions.yml`. Add `conda` when a package exists.
- Read `run_*` and `skip_*` parameters through `.toBoolean()`. From the command line
  they arrive as text, and the text `false` counts as true.
- Task scripts run with `pipefail`. In a pipe such as `minimap2 | samtools`, return
  the exit code of the first command, so that an out-of-memory kill is retried.
- No statements at the top level of scripts, and no variables or functions in config
  files: recent Nextflow versions reject them.
- A stage with a missing input should receive an empty channel and run no tasks.

## Add a module

1. Write `modules/local/<tool>.nf`.
2. Call it from a subworkflow and pass on its versions.
3. Add a `withName` block to `conf/modules.config`.
4. Add `tests/nftest/<tool>.nf.test`.
5. **Run it once with the real tool.** Stub tests cannot detect a wrong option or a
   broken image.

## Tests

```bash
nf-test test                                                 # all paths, stub
python3 -m unittest discover tests/unit                      # Python and shell helpers
bash tests/cli_flags.sh                                      # command-line flags
nextflow run . -profile test,docker --outdir results_test    # real tools
```

CI runs all four on pushes and pull requests to `main` and `dev`.

## Release

Set `manifest.version` in `nextflow.config`, update `CHANGELOG.md` and `CITATION.md`,
then push a `v*` tag. The tag also rebuilds and publishes the images.

## Publish this wiki

Edit the pages in the repository's `wiki/` folder, then run
`./wiki/publish_wiki.sh`. It overwrites changes made to the same pages on GitHub.

More: [docs/development.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/development.md).
