#!/usr/bin/env python3
"""
Regenerate the tiny simulated dRNA-seq fixtures under tests/data/.

The fixtures are intentionally synthetic but *internally consistent*: the
reads are sampled from tests/data/reference/transcripts.fa, which is itself
the exon-concatenation of tests/data/reference/genome.fa as described by
tests/data/reference/genes.gtf. That consistency is what makes the smoke
test meaningful — reads actually map, Salmon/NanoCount see real alignments,
and the splice-aware genome preset has a canonical GT..AG intron to find.

Deterministic: fixed RNG seed, so re-running reproduces byte-identical FASTQ.

Usage:
    python3 tests/data/make_test_data.py [--outdir tests/data]
"""

from __future__ import annotations

import argparse
import gzip
import os
import random

# --- reference layout (1-based, inclusive — matches genes.gtf) ---------------
CHROM = "chr_test"
GENOME_LEN = 2000
# g1/tx1: two exons separated by a canonical (GT..AG) intron
TX1_EXONS = [(101, 350), (451, 600)]
TX1_INTRON = (351, 450)
# g2/tx2: single exon
TX2_EXONS = [(1001, 1700)]

# --- simulated error profile (ONT direct-RNA is ~90-93% identity) -----------
P_SUB = 0.04
P_INS = 0.02
P_DEL = 0.04

# per-sample transcript read counts; WT and KO differ so quantification has
# something to measure (tx1 down / tx2 up in the knockout).
SAMPLE_COUNTS = {
    "wt_rep1": {"tx1": 40, "tx2": 20},
    "wt_rep2": {"tx1": 36, "tx2": 23},
    "ko_rep1": {"tx1": 15, "tx2": 45},
    "ko_rep2": {"tx1": 18, "tx2": 41},
}

BASES = "ACGT"


def read_fasta(path: str) -> dict[str, str]:
    seqs: dict[str, str] = {}
    name = None
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line.startswith(">"):
                name = line[1:].split()[0]
                seqs[name] = ""
            elif name is not None:
                seqs[name] += line
    return seqs


def write_fasta(path: str, seqs: dict[str, str], width: int = 70) -> None:
    with open(path, "w") as fh:
        for name, seq in seqs.items():
            fh.write(f">{name}\n")
            for i in range(0, len(seq), width):
                fh.write(seq[i : i + width] + "\n")


def build_genome(rng: random.Random) -> str:
    """Random genome with canonical splice sites at the tx1 intron borders."""
    seq = list(rng.choice(BASES) for _ in range(GENOME_LEN))
    istart, iend = TX1_INTRON
    seq[istart - 1], seq[istart] = "G", "T"      # donor  GT
    seq[iend - 2], seq[iend - 1] = "A", "G"      # acceptor AG
    return "".join(seq)


def splice(genome: str, exons: list[tuple[int, int]]) -> str:
    return "".join(genome[s - 1 : e] for s, e in exons)


def write_gtf(path: str) -> None:
    rows = []
    for gene, tx, exons in (("g1", "tx1", TX1_EXONS), ("g2", "tx2", TX2_EXONS)):
        start, end = exons[0][0], exons[-1][1]
        attrs = f'gene_id "{gene}"; transcript_id "{tx}";'
        rows.append(f"{CHROM}\ttest\ttranscript\t{start}\t{end}\t.\t+\t.\t{attrs}")
        for n, (s, e) in enumerate(exons, start=1):
            rows.append(
                f"{CHROM}\ttest\texon\t{s}\t{e}\t.\t+\t.\t{attrs} exon_number \"{n}\";"
            )
    with open(path, "w") as fh:
        fh.write("\n".join(rows) + "\n")


def mutate(seq: str, rng: random.Random) -> str:
    out = []
    for base in seq:
        r = rng.random()
        if r < P_DEL:
            continue
        if r < P_DEL + P_INS:
            out.append(rng.choice(BASES))
            out.append(base)
            continue
        if r < P_DEL + P_INS + P_SUB:
            out.append(rng.choice([b for b in BASES if b != base]))
            continue
        out.append(base)
    return "".join(out)


def simulate_read(tx_seq: str, rng: random.Random) -> str:
    """dRNA reads are sequenced 3'->5', so 5' truncation is the common artefact."""
    if rng.random() < 0.45:
        start = 0
    else:
        start = rng.randrange(0, int(len(tx_seq) * 0.6))
    return mutate(tx_seq[start:], rng)


def qual_string(n: int, rng: random.Random) -> str:
    # phred 10-30, i.e. ASCII '+'..'?'
    return "".join(chr(33 + rng.randint(10, 30)) for _ in range(n))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--outdir", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--seed", type=int, default=20260609)
    ap.add_argument(
        "--keep-reference",
        action="store_true",
        help="simulate reads from the existing reference instead of rebuilding it",
    )
    args = ap.parse_args()

    refdir = os.path.join(args.outdir, "reference")
    os.makedirs(refdir, exist_ok=True)
    rng = random.Random(args.seed)

    if args.keep_reference:
        genome = read_fasta(os.path.join(refdir, "genome.fa"))[CHROM]
        txs = read_fasta(os.path.join(refdir, "transcripts.fa"))
    else:
        genome = build_genome(rng)
        txs = {
            "tx1": splice(genome, TX1_EXONS),
            "tx2": splice(genome, TX2_EXONS),
        }
        write_fasta(os.path.join(refdir, "genome.fa"), {CHROM: genome})
        write_fasta(os.path.join(refdir, "transcripts.fa"), txs)
        write_gtf(os.path.join(refdir, "genes.gtf"))

    for sample, counts in SAMPLE_COUNTS.items():
        path = os.path.join(args.outdir, f"{sample}.fastq.gz")
        records = []
        for tx, n in counts.items():
            for i in range(n):
                seq = simulate_read(txs[tx], rng)
                records.append((f"{sample}_{tx}_read{i}", seq))
        rng.shuffle(records)
        # mtime=0 keeps the gzip output byte-stable across runs
        with gzip.GzipFile(path, "wb", mtime=0) as fh:
            for i, (name, seq) in enumerate(records, 1):
                # one sample carries SRA-style headers, which some tools reject
                if sample == "ko_rep2":
                    name = f"KO_rep2.{i} {name} length={len(seq)}"
                fh.write(
                    f"@{name}\n{seq}\n+\n{qual_string(len(seq), rng)}\n".encode()
                )
        print(f"{path}: {len(records)} reads")


if __name__ == "__main__":
    main()
