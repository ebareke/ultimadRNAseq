process SUMMARY_REPORT {
    label 'process_low'

    // bin/build_dashboard.py uses the Python standard library only; the MultiQC
    // image is reused because the pipeline already pulls it.
    conda "conda-forge::python=3.11"
    container "${ (workflow.containerEngine == 'singularity' || workflow.containerEngine == 'apptainer') && !task.ext.singularity_pull_docker_container ?
        'https://depot.galaxyproject.org/singularity/multiqc:1.25.1--pyhdfd78af_0' :
        'biocontainers/multiqc:1.25.1--pyhdfd78af_0' }"

    input:
    // numbered subdirs avoid basename collisions
    path report_files, stageAs: "inputs/?/*"
    path samples
    path versions
    path run_summary
    path gtf            // optional ([]): transcript-to-gene mapping

    output:
    path "directRNA_report.html", emit: html
    path "tables",                emit: tables
    path "versions.yml",          emit: versions

    script:
    def gtf_arg = gtf ? "--gtf $gtf" : ''
    """
    mkdir -p inputs
    build_dashboard.py \\
        --inputs inputs \\
        --samples $samples \\
        --versions $versions \\
        --run-summary $run_summary \\
        $gtf_arg \\
        --out directRNA_report.html \\
        --tables tables

    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        python: \$(python3 --version | sed 's/^Python //')
    END_VERSIONS
    """

    stub:
    """
    echo "<html><body><h1>directRNA report (stub)</h1></body></html>" > directRNA_report.html
    mkdir -p tables
    cat <<-END_VERSIONS > versions.yml
    "${task.process}":
        python: 3.11
    END_VERSIONS
    """
}
