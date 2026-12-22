/*
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    POLYA — poly(A)/poly(U) tail-length analysis (spec §5.6)

      nanopolish polya : alignment-anchored; reads + FAST5 + transcriptome BAM.
                         RNA002 samples supplied as fast5_dir only (no RNA004
                         model; its poly(A) mode cannot read BLOW5).
      tailfindr        : reads Guppy-basecalled FAST5 directly, so it runs only
                         for samples supplied through `fast5_dir`.
      Dorado `pt` tag  : tabulated in SIGNAL (DORADO_POLYA); any chemistry.
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
*/

include { NANOPOLISH_POLYA } from '../../modules/local/nanopolish_polya.nf'
include { TAILFINDR        } from '../../modules/local/tailfindr.nf'

workflow POLYA {
    take:
    ch_fastq        // [ meta, fastq ]
    ch_fast5        // [ meta, fast5_dir ]    (user FAST5: nanopolish, tailfindr)
    ch_bam          // [ meta, bam ]          (transcriptome)
    ch_bai          // [ meta, bai ]
    ch_fasta        // value: transcriptome FASTA

    main:
    ch_versions = Channel.empty()

    // -- nanopolish polya: join reads + signal + alignment by sample ---------
    ch_np_in = ch_fastq
        .filter { meta, fastq -> meta.kit == 'RNA002' }   // no RNA004 model in nanopolish
        .join(ch_fast5)
        .join(ch_bam)
        .join(ch_bai)
        // [ meta, fastq, fast5_dir, bam, bai ]
    NANOPOLISH_POLYA ( ch_np_in, ch_fasta )
    ch_versions = ch_versions.mix(NANOPOLISH_POLYA.out.versions.first())

    // -- tailfindr (opt-in): needs FAST5 that still hold Guppy move tables;
    //    MinKNOW live-basecalled files do not, and tailfindr rejects those -----------------------------------------
    TAILFINDR ( params.run_tailfindr.toBoolean() ? ch_fast5 : Channel.empty() )
    ch_versions = ch_versions.mix(TAILFINDR.out.versions.first())

    emit:
    nanopolish = NANOPOLISH_POLYA.out.polya
    tailfindr  = TAILFINDR.out.tails
    versions   = ch_versions
}
