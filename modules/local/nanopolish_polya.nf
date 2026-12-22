process NANOPOLISH_POLYA {
    tag   "$meta.id"
    label 'process_high'

    conda "bioconda::nanopolish=0.14.0"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/nanopolish:0.14.0--h5ca1c30_6' :
        'biocontainers/nanopolish:0.14.0--h5ca1c30_6' }"

    input:
    // RNA002 only: nanopolish ships no RNA004 pore model.
    tuple val(meta), path(fastq), path(blow5), path(bam), path(bai)
    path  fasta

    output:
    tuple val(meta), path("*.polya.tsv.gz"), emit: polya
    path  "versions.yml",                    emit: versions

    script:
    def args   = task.ext.args   ?: ''
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    nanopolish index --slow5 $blow5 $fastq

    nanopolish polya \\
        -t $task.cpus \\
        $args \\
        --reads $fastq \\
        --bam $bam \\
        --genome $fasta \\
        | gzip -c > ${prefix}.polya.tsv.gz

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        nanopolish: \$(nanopolish --version 2>&1 | head -n1 | sed 's/^nanopolish version //')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    echo -e "readname\\tcontig\\tposition\\tpolya_length\\tqc_tag" | gzip -c > ${prefix}.polya.tsv.gz
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        nanopolish: 0.14.0
    END_VERSIONS
    """
}
