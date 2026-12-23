# Containers

There is normally nothing to do: Nextflow downloads the image for each step. Most
come from BioContainers; ELIGOS and Dorado use their authors' images.

## Images published by this repository

| Tool | Docker Hub | Apptainer (GHCR) |
|------|------------|------------------|
| Uncalled4 | `ebareke/uncalled4:4.1.0` | `ghcr.io/ebareke/uncalled4-apptainer:4.1.0` |
| tailfindr | `ebareke/tailfindr:1.4` | `ghcr.io/ebareke/tailfindr-apptainer:1.4` |
| ELIGOS | none; uses the author's `piroonj/eligos2:v2.1.0` | `ghcr.io/ebareke/eligos2-apptainer:v2.1.0` |
| nanoRMS (not used by the workflow) | `ebareke/nanorms:2.0` | `ghcr.io/ebareke/nanorms-apptainer:2.0` |

To use the Apptainer images on a cluster, see [[HPC]].

## How they are published

| Workflow | Runs | Publishes to |
|----------|------|--------------|
| Build & push containers | when `containers/` changes on `main`, on a `v*` tag, or by hand | Docker Hub |
| Apptainer images (HPC) | after the workflow above succeeds, or by hand | GHCR |

Both **overwrite the existing version tag**. For an image that never changes, pin a
digest in the module: `container 'docker.io/ebareke/tailfindr@sha256:<digest>'`.

In a fork, set the repository secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`, and
change the image names in the modules. Never commit the token.

## Build locally

```bash
PUSH=false ./containers/build_and_push.sh              # all images, no upload
PUSH=false ./containers/build_and_push.sh uncalled4    # one image
```

The script needs Bash 4 or later (macOS ships 3.2). To upload, export
`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` and leave out `PUSH=false`.

More: [docs/containers.md](https://github.com/ebareke/ultimadRNAseq/blob/main/docs/containers.md).
