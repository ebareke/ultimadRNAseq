process GUNZIP {
    tag   "$archive"
    label 'process_low'

    // f5c, nanopolish, StringTie, gffread, Nanocompore and ELIGOS need plain-text
    // references (faidx cannot index ordinary gzip), so .gz inputs are unpacked once.
    conda "conda-forge::coreutils=9.5 conda-forge::gzip=1.13"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/samtools:1.20--h50ea8bc_0' :
        'biocontainers/samtools:1.20--h50ea8bc_0' }"

    input:
    path archive

    output:
    path "${archive.baseName}", emit: file

    script:
    """
    gzip -cd $archive > ${archive.baseName}
    """

    stub:
    """
    touch ${archive.baseName}
    """
}
