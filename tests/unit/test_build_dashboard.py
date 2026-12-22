"""Unit tests for bin/build_dashboard.py. Run: python3 -m unittest discover tests/unit"""
import csv, gzip, importlib.util, pathlib, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "bin" / "build_dashboard.py"
spec = importlib.util.spec_from_file_location("dash", SCRIPT)
dash = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dash)


def put(root, rel, text):
    p = pathlib.Path(root, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    (gzip.open(p, "wt") if rel.endswith(".gz") else open(p, "w")).write(text)


class Helpers(unittest.TestCase):
    def test_spearman(self):
        self.assertAlmostEqual(dash.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(dash.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(dash.spearman([1, 1, 2, 3], [1, 2, 3, 4]), 0.9486833, 6)  # ties averaged
        self.assertIsNone(dash.spearman([1, 1, 1], [1, 2, 3]))


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        r = self.t.name
        put(r, "samples.tsv", "sample\tcondition\treplicate\tkit\tcontrol\torganism\n"
                              "A\tWT\t1\tRNA002\tfalse\tyeast\nA_2\tKO\t1\tRNA002\ttrue\tye<ast\n")
        put(r, "ref.gtf", 'c\ts\ttranscript\t1\t9\t.\t+\t.\tgene_id "G1"; transcript_id "T1"; gene_name "N1";\n'
                          'c\ts\ttranscript\t1\t9\t.\t+\t.\tgene_id "G1"; transcript_id "T2"; gene_name "N1";\n')
        for i, (s, a, b) in enumerate((("A", 30, 5), ("A_2", 7, 1))):
            put(r, f"in/{i}/{s}/quant.sf", f"Name\tLength\tEffectiveLength\tTPM\tNumReads\nT1\t9\t9\t{a}\t{a}\nT2\t9\t9\t{b}\t{b}\n")
            put(r, f"in/f{i}/{s}.genome.flagstat", "90 + 0 in total (QC-passed reads + QC-failed reads)\n80 + 0 primary\n70 + 0 mapped (77% : N/A)\n60 + 0 primary mapped (75.00% : N/A)\n")
        put(r, "in/9/A.polya.tsv.gz", "readname\tpolya_length\tqc_tag\nr1\t50\tPASS\nr2\t500\tSUFFCLIP\nr3\t70\tPASS\n")
        head = "chrom\tstart_loc\toddR\tpval\tadjPval\n"
        put(r, "in/8/KO_vs_control/x_combine.txt", head + "I\t5\t3.0\t0.001\t0.01\nI\t9\t2.0\t0.001\t0.01\nI\t12\t9\t0.01\t0.2\n")
        put(r, "in/8/KO_vs_control/x_baseExt0.txt", head + "I\t5\t3.0\t0.001\t0.01\n")
        subprocess.run([sys.executable, str(SCRIPT), "--inputs", r + "/in", "--samples", r + "/samples.tsv",
                        "--gtf", r + "/ref.gtf", "--out", r + "/o.html", "--tables", r + "/tables"], check=True)
        self.page = open(r + "/o.html").read()

    def tearDown(self):
        self.t.cleanup()

    def tsv(self, n):
        return list(csv.DictReader(open(f"{self.t.name}/tables/{n}"), delimiter="\t"))

    def test_gene_counts_sum_transcripts(self):
        self.assertEqual(self.tsv("gene_counts.tsv"), [{"gene_id": "G1", "gene_name": "N1", "A": "35.0", "A_2": "8.0"}])

    def test_percentages_use_primary_reads_not_alignments(self):
        self.assertEqual(self.tsv("alignment.tsv")[0]["genome_pct"], "75.0")

    def test_sample_name_that_prefixes_another_is_not_confused(self):
        self.assertEqual({r["sample"] for r in self.tsv("alignment.tsv")}, {"A", "A_2"})

    def test_polya_uses_only_pass_reads(self):
        self.assertEqual(self.tsv("polya_summary.tsv")[0]["reads"], "2")
        self.assertEqual(float(self.tsv("polya_summary.tsv")[0]["median"]), 60)

    def test_missing_sections_are_stated_and_text_is_escaped(self):
        self.assertIn("No read QC output in this run.", self.page)
        self.assertNotIn("ye<ast", self.page)


    def test_eligos_uses_the_combined_table_and_both_thresholds(self):
        self.assertIn("<td>x_combine.txt</td><td>3</td><td>1</td>", self.page)
        self.assertNotIn("baseExt0", self.page)


if __name__ == "__main__":
    unittest.main()
