process TOULLIGQC {
    tag   "$meta.id"
    label 'process_low'

    conda "bioconda::toulligqc=2.9.1"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/toulligqc:2.9.1--pyhdfd78af_0' :
        'biocontainers/toulligqc:2.9.1--pyhdfd78af_0' }"

    input:
    tuple val(meta), path(fastq)

    output:
    tuple val(meta), path("${meta.id}/*.html")                 , emit: html
    tuple val(meta), path("${meta.id}/*.data") , optional: true, emit: data
    tuple val(meta), path("${meta.id}/images/*"), optional: true, emit: images
    path  "versions.yml"                                       , emit: versions

    script:
    def args   = task.ext.args   ?: ''
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    # ToulligQC parses header words as key=value and crashes on any other word,
    # e.g. every SRA/ENA-exported FASTQ ("@run.1 name length=404"). Drop those
    # words in a temporary copy; reads and qualities are untouched.
    reads=$fastq
    first=\$(gzip -cdf $fastq | head -n 1 || true)   # head closes the pipe early
    if echo "\$first" | awk -F'[ ]' '{for(i=2;i<=NF;i++) if(split(\$i,a,"=")!=2) bad=1} END{exit !bad}'; then
        gzip -cdf $fastq \\
            | awk -F'[ ]' 'NR%4==1{h=\$1; for(i=2;i<=NF;i++) if(split(\$i,a,"=")==2) h=h" "\$i; print h; next} {print}' \\
            | gzip -1 -c > clean_headers.fastq.gz
        reads=clean_headers.fastq.gz
    fi

    toulligqc \\
        $args \\
        --report-name ${prefix} \\
        --fastq \$reads \\
        --output-directory .

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        toulligqc: \$(toulligqc --version 2>&1 | sed 's/^.*version //; s/ .*\$//')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    mkdir -p ${prefix}/images
    touch ${prefix}/report.html
    touch ${prefix}/report.data
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        toulligqc: 2.9.1
    END_VERSIONS
    """
}
