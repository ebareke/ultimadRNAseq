# HPC & Apptainer

> CI builds the Apptainer images and starts each one, but a full run on a cluster has
> not been tested yet. Try a small dataset first.

```bash
nextflow run . -profile hpc --input samplesheet.csv \
    --fasta genome.fa.gz --gtf annotation.gtf.gz --transcript_fasta transcripts.fa.gz \
    --outdir results
```

`hpc` means SLURM plus Apptainer. Nextflow submits each task as its own job. Example
submission scripts are `assets/run_sgnex.slurm` and `assets/run_signal_gpu.slurm`.
Edit the account and partition in them first.

## Cluster settings

```bash
export NXF_APPTAINER_CACHEDIR=/shared/scratch/$USER/apptainer_cache
export NXF_OPTS='-Xms1g -Xmx4g'
```

- Keep the image cache and the `work/` folder on shared scratch, not in `$HOME`.
- To choose the partition for all tasks, put `process.queue = '<name>'` in a file and
  pass it with `-c`. The `slurm` profile uses a partition called `normal`.

## Images

Nextflow downloads images as needed: ready-made ones from the Galaxy depot, and
Docker images that it converts for Dorado, ELIGOS, Uncalled4 and tailfindr.

If compute nodes are offline or conversion is slow, download the prebuilt images
into the cache. **The file names matter**: Nextflow looks for exactly these.

```bash
mkdir -p "$NXF_APPTAINER_CACHEDIR" && cd "$NXF_APPTAINER_CACHEDIR"
apptainer pull docker.io-ebareke-uncalled4-4.1.0.img  oras://ghcr.io/ebareke/uncalled4-apptainer:4.1.0
apptainer pull docker.io-ebareke-tailfindr-1.4.img    oras://ghcr.io/ebareke/tailfindr-apptainer:1.4
apptainer pull docker.io-piroonj-eligos2-v2.1.0.img   oras://ghcr.io/ebareke/eligos2-apptainer:v2.1.0
```

Version tags are overwritten when images are rebuilt, so download again to update.

## GPU (Dorado)

The `signal` profile requests a GPU. Edit `conf/signal.config` for your site:

```groovy
withLabel: process_gpu {
    clusterOptions = '--gres=gpu:1'
    queue          = 'gpu'        // your GPU partition
}
```

It also passes `--nv` to Apptainer so that Dorado can see the GPU. Only basecalling
goes to the GPU partition. See [[Real-Data-Runs]].

More: [docs/hpc.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/hpc.md).
