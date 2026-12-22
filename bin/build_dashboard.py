#!/usr/bin/env python3
"""Build the run dashboard (self-contained HTML) and merged result tables.

Standard library only. Every number is read from a pipeline output file; a
section whose inputs are absent says so. Wording is descriptive: the page states
what was measured and at which threshold, and draws no biological conclusions.
"""
import argparse, csv, glob, gzip, html, json, math, os, re, statistics as st
from collections import defaultdict

csv.field_size_limit(10**9)
E = html.escape


def opener(p):
    return gzip.open(p, "rt") if p.endswith(".gz") else open(p)


def rows(p, delim="\t"):
    with opener(p) as fh:
        yield from csv.DictReader(fh, delimiter=delim)


def num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def fmt(v, d=1):
    if v is None or v == "":
        return "n/a"
    if isinstance(v, str):
        return E(v)
    if isinstance(v, int) or float(v).is_integer() and abs(v) >= 100:
        return f"{int(v):,}"
    return f"{v:,.{d}f}"


# ---------------------------------------------------------------- parsers
def parse_nanostats(p):
    out = {}
    keys = {"Number of reads": "reads", "Total bases": "bases", "Median read length": "median_length",
            "Read length N50": "n50", "Mean read quality": "mean_q", "Median read quality": "median_q"}
    for line in open(p):
        if ":" in line:
            k, v = line.split(":", 1)
            if k.strip() in keys:
                out[keys[k.strip()]] = num(v.strip().replace(",", ""))
    return out


def parse_flagstat(p):
    t = open(p).read()
    g = lambda pat: (lambda m: int(m.group(1)) if m else None)(re.search(pat, t, re.M))
    prim = g(r"^(\d+) \+ \d+ primary$")
    mapped = g(r"^(\d+) \+ \d+ primary mapped")
    return {"primary": prim, "primary_mapped": mapped,
            "pct": 100 * mapped / prim if prim and mapped is not None else None}


def tx2gene(gtf):
    m = {}
    if not gtf:
        return m
    with opener(gtf) as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) < 9 or f[2] not in ("transcript", "exon"):
                continue
            t = re.search(r'transcript_id "([^"]+)"', f[8])
            g = re.search(r'gene_id "([^"]+)"', f[8])
            n = re.search(r'gene_name "([^"]+)"', f[8])
            if t and g and t.group(1) not in m:
                m[t.group(1)] = (g.group(1), n.group(1) if n else g.group(1))
    return m


def ranks(v):
    o = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 3:
        return None
    a, b = ranks(a), ranks(b)
    ma, mb = st.fmean(a), st.fmean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) if sa and sb else None


# ---------------------------------------------------------------- rendering
def table(head, body, cap=None):
    h = "".join(f"<th>{E(x)}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{c if isinstance(c, Raw) else fmt(c)}</td>" for c in r) + "</tr>" for r in body)
    c = f"<caption>{E(cap)}</caption>" if cap else ""
    return f'<div class="scroll"><table>{c}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


class Raw(str):
    pass


def bars(items, unit="", maxv=None):
    """items: (label, value, colour class). Direct labels, zero-based axis."""
    items = [i for i in items if i[1] is not None]
    if not items:
        return ""
    top = maxv or max(i[1] for i in items) or 1
    y, out = 0, []
    for lab, v, c in items:
        w = 380 * v / top
        out.append(f'<text x="118" y="{y+15}" class="lab" text-anchor="end">{E(lab)}</text>'
                   f'<rect x="126" y="{y+3}" width="{w:.1f}" height="16" rx="2" class="{c}"/>'
                   f'<text x="{132+w:.1f}" y="{y+15}" class="val">{fmt(v)}{unit}</text>')
        y += 25
    return f'<svg viewBox="0 0 600 {y}" role="img" aria-label="bar chart">{"".join(out)}</svg>'


def lines(series, xlab, xmax, bins=50):
    """Overlaid frequency polygons (share of reads per bin)."""
    pol, ymax = [], 0
    for lab, vals, c in series:
        h = [0] * bins
        for v in vals:
            if 0 <= v < xmax:
                h[int(v / xmax * bins)] += 1
        n = len(vals) or 1
        h = [100 * k / n for k in h]
        ymax = max(ymax, max(h))
        pol.append((lab, h, c))
    out = [f'<line x1="40" y1="200" x2="590" y2="200" class="axis"/>']
    for i in range(0, 6):
        x = 40 + 110 * i
        out.append(f'<text x="{x}" y="216" class="tick" text-anchor="middle">{xmax*i/5:g}</text>')
    out.append(f'<text x="315" y="234" class="tick" text-anchor="middle">{E(xlab)}</text>'
               f'<text x="36" y="14" class="tick" text-anchor="end">{ymax:.0f}%</text>'
               f'<text x="36" y="203" class="tick" text-anchor="end">0</text>')
    for i, (lab, h, c) in enumerate(pol):
        pts = " ".join(f"{40+550*(k+.5)/bins:.1f},{200-185*v/(ymax or 1):.1f}" for k, v in enumerate(h))
        dash = ' stroke-dasharray="5 4"' if i % 2 else ""
        out.append(f'<polyline points="{pts}" class="ln {c}"{dash}/>'
                   f'<line x1="440" x2="464" y1="{20+18*i}" y2="{20+18*i}" class="ln {c}"{dash}/>'
                   f'<text x="470" y="{24+18*i}" class="lab">{E(lab)}</text>')
    return f'<svg viewBox="0 0 600 240" role="img" aria-label="distribution">{"".join(out)}</svg>'


CSS = """:root{--bg:#fff;--fg:#1c2024;--mut:#5b6470;--line:#dfe3e8;--card:#f6f7f9;--c0:#2f6db5;--c1:#c2691c;--c2:#5b8a3c;--c3:#8660a8}
@media(prefers-color-scheme:dark){:root{--bg:#15181c;--fg:#e6e8eb;--mut:#9aa4b0;--line:#30363d;--card:#1d2126;--c0:#6ea6e6;--c1:#e5975a;--c2:#94c274;--c3:#b99ad6}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:28px 20px 60px}h1{font-size:25px;margin:0}h2{font-size:18px;margin:38px 0 6px;padding-top:14px;border-top:1px solid var(--line)}
h3{font-size:14px;margin:18px 0 4px}p{margin:6px 0;max-width:78ch}.mut{color:var(--mut);font-size:13px}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0}.kpi div{background:var(--card);border-radius:6px;padding:10px 12px}
.kpi b{display:block;font-size:21px;font-variant-numeric:tabular-nums}.kpi span{color:var(--mut);font-size:12.5px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:22px}.scroll{overflow-x:auto}
table{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums;margin:8px 0;min-width:60%}caption{text-align:left;color:var(--mut);padding:4px 0}
th,td{padding:5px 12px 5px 0;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}th:first-child,td:first-child{text-align:left}th{color:var(--mut);font-weight:600}
svg{width:100%;height:auto;max-width:620px}.lab,.val{font-size:12px;fill:var(--fg)}.tick{font-size:11px;fill:var(--mut)}.axis{stroke:var(--line)}
rect.c0{fill:var(--c0)}rect.c1{fill:var(--c1)}rect.c2{fill:var(--c2)}rect.c3{fill:var(--c3)}.ln{fill:none;stroke-width:2}.ln.c0{stroke:var(--c0)}.ln.c1{stroke:var(--c1)}.ln.c2{stroke:var(--c2)}.ln.c3{stroke:var(--c3)}
code{font-size:12.5px}.key{font-size:13px}.key i{display:inline-block;width:12px;height:12px;border-radius:2px;margin:0 5px -1px 10px}.key .c0{background:var(--c0)}.key .c1{background:var(--c1)}.key .c2{background:var(--c2)}.key .c3{background:var(--c3)}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--samples", required=True, help="TSV: sample condition replicate kit control organism")
    ap.add_argument("--versions")
    ap.add_argument("--run-summary")
    ap.add_argument("--gtf")
    ap.add_argument("--out", default="directRNA_report.html")
    ap.add_argument("--tables", default="tables")
    a = ap.parse_args()
    os.makedirs(a.tables, exist_ok=True)

    files = sorted(set(glob.glob(os.path.join(a.inputs, "**", "*"), recursive=True)))
    find = lambda suf: [f for f in files if f.endswith(suf) and os.path.isfile(f)]
    meta = sorted(rows(a.samples), key=lambda r: (r["condition"], r["sample"]))
    names = [m["sample"] for m in meta]
    conds = sorted({m["condition"] for m in meta})
    colour = {m["sample"]: f"c{conds.index(m['condition']) % 4}" for m in meta}

    def by_sample(suf):
        d = {}
        for f in find(suf):
            b = os.path.basename(f)
            for n in sorted(names, key=len, reverse=True):
                if b == n + suf:
                    d[n] = f
                    break
        return d

    def in_dir(fname, suffix=""):
        return {n: f for f in find("/" + fname) for n in names if os.path.basename(os.path.dirname(f)) == n + suffix}

    def write(name, head, body):
        with open(os.path.join(a.tables, name), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(head)
            w.writerows(body)

    H, kpi = [], []
    add = H.append

    # samples ---------------------------------------------------------------
    add("<h2>Samples</h2>" + table(["Sample", "Condition", "Replicate", "Kit", "Control group", "Organism"],
        [[Raw(E(m[k])) for k in ("sample", "condition", "replicate", "kit", "control", "organism")] for m in meta]))
    kpi.append((len(names), "samples"))

    # read QC ---------------------------------------------------------------
    qc = {n: parse_nanostats(f) for n, f in by_sample("_NanoStats.txt").items()}
    add("<h2>Read quality</h2>")
    if qc:
        cols = ["reads", "bases", "median_length", "n50", "mean_q", "median_q"]
        body = [[n] + [qc[n].get(c) for c in cols] for n in names if n in qc]
        write("read_qc.tsv", ["sample"] + cols, body)
        kpi.append((sum(q.get("reads") or 0 for q in qc.values()), "reads"))
        add('<p class="mut">Source: NanoPlot, all input reads. Lengths in nucleotides.</p>')
        add(table(["Sample", "Reads", "Bases", "Median length", "Length N50", "Mean Q", "Median Q"], body))
        add('<div class="grid"><div><h3>Reads per sample</h3>' + bars([(n, qc[n].get("reads"), colour[n]) for n in names if n in qc]) +
            "</div><div><h3>Read length N50 (nt)</h3>" + bars([(n, qc[n].get("n50"), colour[n]) for n in names if n in qc]) + "</div></div>")
    else:
        add("<p>No read QC output in this run.</p>")

    # alignment -------------------------------------------------------------
    g = {n: parse_flagstat(f) for n, f in by_sample(".genome.flagstat").items()}
    t = {n: parse_flagstat(f) for n, f in by_sample(".transcriptome.flagstat").items()}
    add("<h2>Alignment</h2>")
    if g or t:
        body = [[n, (g.get(n) or t.get(n))["primary"], g.get(n, {}).get("primary_mapped"), g.get(n, {}).get("pct"),
                 t.get(n, {}).get("primary_mapped"), t.get(n, {}).get("pct")] for n in names if n in g or n in t]
        write("alignment.tsv", ["sample", "reads", "genome_mapped", "genome_pct", "transcriptome_mapped", "transcriptome_pct"], body)
        add('<p class="mut">Source: samtools flagstat, primary alignments. Percentages are of all input reads.</p>')
        add(table(["Sample", "Reads", "Genome mapped", "Genome %", "Transcriptome mapped", "Transcriptome %"], body))
        add('<div class="grid"><div><h3>Mapped to genome (% of reads)</h3>' + bars([(n, g[n]["pct"], colour[n]) for n in names if n in g], "%", 100) +
            "</div><div><h3>Mapped to transcriptome (% of reads)</h3>" + bars([(n, t[n]["pct"], colour[n]) for n in names if n in t], "%", 100) + "</div></div>")
    else:
        add("<p>No alignment output in this run.</p>")

    # quantification --------------------------------------------------------
    sf = in_dir("quant.sf")
    add("<h2>Transcript quantification</h2>")
    if sf:
        qn = [n for n in names if n in sf]
        cnt, tpm = defaultdict(dict), defaultdict(dict)
        for n in qn:
            for r in rows(sf[n]):
                tx = r["Name"].split("|")[0]
                cnt[tx][n], tpm[tx][n] = float(r["NumReads"]), float(r["TPM"])
        t2g = tx2gene(a.gtf)
        gene = lambda x: t2g.get(x) or t2g.get(x.split(".")[0]) or ("", "")
        write("transcript_counts.tsv", ["transcript_id", "gene_id", "gene_name"] + qn,
              [[x, *gene(x)] + [round(cnt[x].get(n, 0), 3) for n in qn] for x in sorted(cnt)])
        write("transcript_tpm.tsv", ["transcript_id", "gene_id", "gene_name"] + qn,
              [[x, *gene(x)] + [round(tpm[x].get(n, 0), 4) for n in qn] for x in sorted(tpm)])
        if t2g:
            gc = defaultdict(lambda: [0.0] * len(qn))
            for x in cnt:
                gid = gene(x)
                if gid[0]:
                    for i, n in enumerate(qn):
                        gc[gid][i] += cnt[x].get(n, 0)
            write("gene_counts.tsv", ["gene_id", "gene_name"] + qn, [[*k] + [round(v, 3) for v in gc[k]] for k in sorted(gc)])
        det = {n: sum(1 for x in cnt if cnt[x].get(n, 0) >= 1) for n in qn}
        kpi.append((sum(1 for x in cnt if all(cnt[x].get(n, 0) >= 1 for n in qn)), "transcripts with ≥1 read in every sample"))
        add('<p class="mut">Source: Salmon, alignment mode. Merged matrices are in <code>tables/</code>.</p>')
        add(table(["Sample", "Reads assigned", "Transcripts ≥1 read", "Transcripts ≥10 reads"],
                  [[n, float(round(sum(c.get(n, 0) for c in cnt.values()))), det[n], sum(1 for x in cnt if cnt[x].get(n, 0) >= 10)] for n in qn]))
        keep = [x for x in cnt if sum(cnt[x].get(n, 0) for n in qn) >= 10]
        if len(qn) > 1 and len(keep) > 2:
            v = {n: [tpm[x].get(n, 0) for x in keep] for n in qn}
            m = [[n] + [spearman(v[n], v[k]) for k in qn] for n in qn]
            write("sample_correlation.tsv", ["sample"] + qn, m)
            add(table(["Spearman ρ of TPM"] + qn, [[r[0]] + [Raw(f"{x:.3f}" if x is not None else "n/a") for x in r[1:]] for r in m],
                      f"{len(keep):,} transcripts with ≥10 reads summed over samples"))
        top = sorted(cnt, key=lambda x: -st.fmean(tpm[x].get(n, 0) for n in qn))[:15]
        add(table(["Transcript", "Gene"] + [f"{n} TPM" for n in qn], [[x, gene(x)[1] or "–"] + [tpm[x].get(n, 0) for n in qn] for x in top],
                  "15 transcripts with the highest mean TPM"))
        nc = by_sample(".nanocount.tsv")
        if nc:
            b = []
            for n in qn:
                if n in nc:
                    o = {r["transcript_name"].split("|")[0]: num(r.get("tpm")) or 0 for r in rows(nc[n])}
                    k = [x for x in o if cnt.get(x, {}).get(n, 0) >= 10]
                    b.append([n, sum(v > 0 for v in o.values()), Raw(f"{spearman([o[x] for x in k], [tpm[x][n] for x in k]) or float('nan'):.3f}")])
            add(table(["Sample", "Transcripts with NanoCount estimate > 0", "Spearman ρ, NanoCount vs Salmon TPM"], b,
                      "ρ over transcripts with ≥10 Salmon reads"))
    else:
        add("<p>No quantification output in this run.</p>")

    # modifications ---------------------------------------------------------
    add("<h2>RNA modification calls</h2>")
    m6, any_mod = in_dir("data.site_proba.csv.gz"), False
    if m6:
        any_mod = True
        b, allsites = [], []
        for n in names:
            if n in m6:
                R = list(rows(m6[n], ","))
                p = [float(r["probability_modified"]) for r in R]
                b.append([n, len(p), sum(x >= .9 for x in p), 100 * sum(x >= .9 for x in p) / len(p) if p else None, st.median(p) if p else None])
                allsites += [[n, r["transcript_id"], r["transcript_position"], r["kmer"], r["n_reads"], r["probability_modified"], r["mod_ratio"]] for r in R]
        write("m6anet_sites.tsv", ["sample", "transcript_id", "position", "kmer", "n_reads", "probability_modified", "mod_ratio"], allsites)
        b = [[r[0], r[1], r[2], Raw(fmt(r[3], 2)), Raw(fmt(r[4], 4))] for r in b]
        add("<h3>m6anet (per sample)</h3><p class=\"mut\">DRACH sites meeting m6anet's minimum read count. Threshold shown: probability ≥ 0.9.</p>" +
            table(["Sample", "Sites tested", "Sites ≥ 0.9", "% ≥ 0.9", "Median probability"], b))
    for f in find("nanocompore_results.tsv"):
        any_mod = True
        cname = os.path.basename(os.path.dirname(f))
        R = list(rows(f))
        pcols = [c for c in (R[0] if R else {}) if c.endswith("_pvalue")]
        b = []
        for c in pcols:
            v = [num(r[c]) for r in R]
            v = [x for x in v if x is not None]
            b.append([c, len(v), sum(x < .05 for x in v), sum(x < .01 for x in v)])
        add(f"<h3>Nanocompore: {E(cname)}</h3><p class=\"mut\">Multiple-testing-adjusted p-values as reported by Nanocompore; {len({r['ref_id'] for r in R}):,} transcripts met its coverage filter.</p>" +
            table(["Test", "Positions tested", "p < 0.05", "p < 0.01"], b))
        key = next((c for c in pcols if "GMM" in c), pcols[0] if pcols else None)
        if key:
            s = sorted((r for r in R if num(r[key]) is not None), key=lambda r: num(r[key]))[:15]
            add(table(["Transcript", "Position", "k-mer", key], [[r["ref_id"], r["pos"], r["ref_kmer"], Raw(f"{num(r[key]):.2e}")] for r in s], f"15 positions with the lowest {key}"))
    for f in [x for x in find(".txt") if "baseExt" in os.path.basename(x) and "combine" in os.path.basename(x)] or [x for x in find(".txt") if "baseExt" in os.path.basename(x)]:
        any_mod = True
        n_all = n_sig = 0
        for r in rows(f):
            n_all += 1
            p, o = num(r.get("adjPval") or r.get("pval")), num(r.get("oddR"))
            n_sig += p is not None and p < .05 and (o is None or o >= 2.5)
        add(f"<h3>ELIGOS: {E(os.path.basename(os.path.dirname(f)))}</h3>" + table(["Table", "Positions reported", "adj. p < 0.05 and odds ratio ≥ 2.5"], [[os.path.basename(f), n_all, n_sig]]))
    if not any_mod:
        add("<p>Modification detection was not run, or produced no output.</p>")

    # poly(A) ---------------------------------------------------------------
    add("<h2>Poly(A) tail length</h2>")
    P = {}
    for tool, suf, col, flt in (("Dorado", ".dorado_polya.tsv.gz", "polya_length", lambda r: True),
                                ("nanopolish", ".polya.tsv.gz", "polya_length", lambda r: r.get("qc_tag") == "PASS")):
        for n, f in by_sample(suf).items():
            v = [x for r in rows(f) if flt(r) for x in [num(r[col])] if x is not None and x > 0]
            if v:
                P[(tool, n)] = v
    if P:
        b = []
        for (tool, n), v in sorted(P.items()):
            q = st.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
            b.append([n, tool, len(v), q[1], q[0], q[2]])
        write("polya_summary.tsv", ["sample", "tool", "reads", "median", "q1", "q3"], b)
        add('<p class="mut">Reads with an estimate above 0 nt; nanopolish restricted to <code>qc_tag = PASS</code>.</p>' +
            table(["Sample", "Tool", "Reads", "Median (nt)", "1st quartile", "3rd quartile"], b) + '<div class="grid">')
        for tool in sorted({k[0] for k in P}):
            add(f"<div><h3>{tool}: share of reads by tail length</h3>" + lines([(n, P[(tool, n)], colour[n]) for n in names if (tool, n) in P], "tail length (nt)", 200) + "</div>")
        add("</div>")
    else:
        add("<p>Poly(A) analysis was not run, or produced no output.</p>")

    # de novo ---------------------------------------------------------------
    ra, sg, gs = by_sample(".rattle_transcripts.fa"), by_sample(".stringtie.gtf"), by_sample(".gffcompare.stats")
    if ra or sg:
        def sens(n, lvl):
            m = re.search(rf"{lvl} level:\s+([\d.]+)\s+\|\s+([\d.]+)", open(gs[n]).read()) if n in gs else None
            return (float(m.group(1)), float(m.group(2))) if m else (None, None)
        b = []
        for n in names:
            nr = sum(l.startswith(">") for l in open(ra[n])) if n in ra else None
            ns = sum("\ttranscript\t" in l for l in open(sg[n])) if n in sg else None
            b.append([n, nr, ns, *sens(n, "Intron chain"), *sens(n, "Transcript"), *sens(n, "Locus")])
        write("denovo_summary.tsv", ["sample", "rattle_transcripts", "stringtie_transcripts", "intron_chain_sensitivity", "intron_chain_precision", "transcript_sensitivity", "transcript_precision", "locus_sensitivity", "locus_precision"], b)
        add("<h2>Transcript discovery</h2><p class=\"mut\">Sensitivity and precision: gffcompare, StringTie models against the supplied annotation. Intron-chain level compares splice structure only; transcript and locus level also require matching ends for single-exon models.</p>" +
            table(["Sample", "RATTLE transcripts", "StringTie transcripts", "Intron chain sens. %", "Intron chain prec. %", "Transcript sens. %", "Transcript prec. %", "Locus sens. %", "Locus prec. %"], b))

    # provenance ------------------------------------------------------------
    run = []
    if a.run_summary and os.path.exists(a.run_summary):
        run = [l.strip().split(": ", 1) for l in open(a.run_summary) if ": " in l]
    add("<h2>Run parameters</h2>" + table(["Parameter", "Value"], [[k, Raw(E(v))] for k, v in run]))
    ver, proc = {}, None
    if a.versions and os.path.exists(a.versions):
        for l in open(a.versions):
            if re.match(r'^\S.*:\s*$', l):
                proc = l.strip().rstrip(":").strip('"').split(":")[-1]
            elif ":" in l and proc:
                k, v = l.strip().split(":", 1)
                ver.setdefault((k, v.strip()), set()).add(proc)
    add("<h2>Software versions</h2>" + table(["Tool", "Version", "Used by"], [[k, Raw(E(v)), Raw(E(", ".join(sorted(p))))] for (k, v), p in sorted(ver.items())]))

    k = "".join(f"<div><b>{fmt(v)}</b><span>{E(l)}</span></div>" for v, l in kpi)
    title = "directRNA run summary"
    page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style></head>'
            f'<body><main><h1>{title}</h1><p class="mut">Nanopore direct RNA sequencing. Values are read from the pipeline output files.</p><p class="key">Condition: '
            + " ".join(f'<i class="c{i % 4}"></i>{E(c)}' for i, c in enumerate(conds)) + f'</p><div class="kpi">{k}</div>{"".join(H)}</main></body></html>')
    with open(a.out, "w") as fh:
        fh.write(page)


if __name__ == "__main__":
    main()
