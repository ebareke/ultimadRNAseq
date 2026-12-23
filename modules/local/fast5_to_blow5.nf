process FAST5_TO_BLOW5 {
    tag   "$meta.id"
    label 'process_medium'

    // FAST5 -> BLOW5 directly: no detour through POD5.
    conda "bioconda::slow5tools=1.5.0"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/slow5tools:1.5.0--hc820af4_0' :
        'biocontainers/slow5tools:1.5.0--hc820af4_0' }"

    input:
    tuple val(meta), path(fast5_dir)

    output:
    tuple val(meta), path("*.blow5"), emit: blow5
    path  "versions.yml",             emit: versions

    script:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    slow5tools f2s $fast5_dir -d parts -p $task.cpus
    slow5tools merge parts -o ${prefix}.blow5 -t $task.cpus

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        slow5tools: \$(slow5tools --version 2>&1 | sed 's/^slow5tools //')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    touch ${prefix}.blow5
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        slow5tools: 1.5.0
    END_VERSIONS
    """
}
