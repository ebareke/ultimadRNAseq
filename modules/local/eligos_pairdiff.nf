process ELIGOS_PAIRDIFF {
    tag   "$meta.id"
    label 'process_medium'

    // ELIGOS2 has no Bioconda recipe — use the author's image. Pinned to a tag;
    // pin to an immutable digest (@sha256:...) on your target system. No conda fallback.
    container 'docker.io/piroonj/eligos2:v2.1.0'

    input:
    // meta.id = "<test>_vs_<control>"
    tuple val(meta), path(test_bam), path(test_bai), path(control_bam), path(control_bai)
    path  fasta
    path  gtf   // optional ([]): restricts testing to annotated genes

    output:
    tuple val(meta), path("${meta.id}/*.txt"), optional: true, emit: results
    tuple val(meta), path("${meta.id}"),                       emit: outdir
    path  "versions.yml",                                      emit: versions

    script:
    def args   = task.ext.args   ?: ''
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    # BED6 of annotated genes when a GTF is given, otherwise whole contigs
    if [ -n "$gtf" ]; then
        awk 'BEGIN{FS=OFS="\\t"} \$3=="gene"{split(\$9,a,"gene_id \\""); split(a[2],b,"\\""); print \$1,\$4-1,\$5,b[1],0,\$7}' $gtf > regions.bed
    else
        awk '/^>/{if(name)print name"\\t0\\t"len; name=substr(\$1,2); len=0; next}
             {len+=length(\$0)} END{if(name)print name"\\t0\\t"len}' $fasta > regions.bed
    fi

    # ELIGOS puts a relative scratch folder inside its output folder, which is published
    mkdir -p ${prefix}
    eligos2 pair_diff_mod \\
        -tbam $test_bam \\
        -cbam $control_bam \\
        -reg regions.bed \\
        -ref $fasta \\
        -t $task.cpus \\
        --sub_bam_dir "\$PWD/eligos_scratch" \\
        -o ${prefix} \\
        $args

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        eligos2: \$(eligos2 version 2>&1 | head -n1 || echo 'unknown')
    END_VERSIONS
    """

    stub:
    def prefix = task.ext.prefix ?: "${meta.id}"
    """
    mkdir -p ${prefix}
    echo -e "chrom\\tstart\\tend\\tstrand\\tpval\\toddR\\tESB" > ${prefix}/${prefix}_baseExt0_pair_diff_mod.txt
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        eligos2: 2.1.0
    END_VERSIONS
    """
}
