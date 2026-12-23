process DORADO_POLYA {
    tag   "$meta.id"
    label 'process_low'

    // Tabulates Dorado's per-read poly(A) estimate (`pt:i` tag). Works for every
    // chemistry Dorado supports; nanopolish has no RNA004 model.
    conda "bioconda::samtools=1.20"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/samtools:1.20--h50ea8bc_0' :
        'biocontainers/samtools:1.20--h50ea8bc_0' }"

    input:
    tuple val(meta), path(ubam)

    output:
    tuple val(meta), path("*.dorado_polya.tsv.gz"), emit: polya
    path  "versions.yml",                           emit: versions

    script:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    samtools view $ubam \\
        | awk 'BEGIN{OFS="\\t"; print "read_id","polya_length"}
               {for(i=12;i<=NF;i++) if(\$i ~ /^pt:i:/){print \$1, substr(\$i,6); break}}' \\
        | gzip -c > ${prefix}.dorado_polya.tsv.gz

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        samtools: \$(samtools --version | head -n1 | sed 's/^samtools //')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    printf 'read_id\\tpolya_length\\n' | gzip -c > ${prefix}.dorado_polya.tsv.gz
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        samtools: 1.20
    END_VERSIONS
    """
}
