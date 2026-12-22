process POD5_TO_BLOW5 {
    tag   "$meta.id"
    label 'process_medium'

    // f5c and nanopolish read FAST5 or SLOW5/BLOW5, never POD5.
    conda "bioconda::blue-crab=0.6.0 bioconda::pod5=0.3.44"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/blue-crab:0.6.0--pyh05cac1d_0' :
        'biocontainers/blue-crab:0.6.0--pyh05cac1d_0' }"

    input:
    tuple val(meta), path(pod5_dir)

    output:
    tuple val(meta), path("*.blow5"), emit: blow5
    path  "versions.yml",             emit: versions

    script:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    # blue-crab writes one BLOW5 per POD5 for directories, so pack the POD5s first
    n=\$(find -L $pod5_dir -name '*.pod5' | wc -l)
    [ "\$n" -gt 0 ] || { echo "No .pod5 files in $pod5_dir" >&2; exit 1; }
    if [ "\$n" -gt 1 ]; then
        pod5 merge \$(find -L $pod5_dir -name '*.pod5' | sort) --output merged.pod5
    else
        ln -s "\$(find -L $pod5_dir -name '*.pod5')" merged.pod5
    fi
    pod5_to_blow5.py -p $task.cpus merged.pod5 -o ${prefix}.blow5

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        blue-crab: \$(blue-crab --version 2>&1 | sed 's/^.* //')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    touch ${prefix}.blow5
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        blue-crab: 0.6.0
    END_VERSIONS
    """
}
