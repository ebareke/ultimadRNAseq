/*
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    PREPARE_GENOME — stage and validate reference files for reference-guided mode.

    Phase 1: validates presence and emits value channels for the genome FASTA,
    annotation GTF, and transcriptome FASTA. Future: derive transcriptome from
    genome+GTF via gffread when transcript_fasta is not supplied; build .mmi.
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
*/

include { GUNZIP as GUNZIP_FASTA } from '../../modules/local/gunzip.nf'
include { GUNZIP as GUNZIP_GTF   } from '../../modules/local/gunzip.nf'
include { GUNZIP as GUNZIP_TXOME } from '../../modules/local/gunzip.nf'

workflow PREPARE_GENOME {
    take:
    fasta             // path | null  : genome FASTA
    gtf               // path | null  : annotation
    transcript_fasta  // path | null  : transcriptome FASTA

    main:
    if (!fasta && !transcript_fasta) {
        error "Reference-guided mode needs at least --fasta (genome) or --transcript_fasta (transcriptome)."
    }

    ch_fasta = fasta
        ? Channel.value(file(fasta, checkIfExists: true))
        : Channel.empty()

    ch_gtf = gtf
        ? Channel.value(file(gtf, checkIfExists: true))
        : Channel.empty()

    ch_txome = transcript_fasta
        ? Channel.value(file(transcript_fasta, checkIfExists: true))
        : Channel.empty()

    // Several downstream tools cannot read gzip, so unpack once. A process fed by
    // a value channel emits a value channel, so reuse across samples still works.
    if (fasta?.toString()?.endsWith('.gz'))            ch_fasta = GUNZIP_FASTA ( ch_fasta ).file
    if (gtf?.toString()?.endsWith('.gz'))              ch_gtf   = GUNZIP_GTF   ( ch_gtf ).file
    if (transcript_fasta?.toString()?.endsWith('.gz')) ch_txome = GUNZIP_TXOME ( ch_txome ).file

    emit:
    fasta = ch_fasta
    gtf   = ch_gtf
    txome = ch_txome
}
