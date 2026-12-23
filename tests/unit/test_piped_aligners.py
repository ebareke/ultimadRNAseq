"""A killed aligner must fail the task, not leave a truncated BAM with exit 0."""
import pathlib, re, subprocess, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHELL = re.search(r"shell = \[(.*?)\]", (ROOT / "conf/base.config").read_text()).group(1)
SHELL = [x.strip().strip("'") for x in SHELL.split(",")]


def guard(module):
    """The `|| {...}` clause of the module, as bash sees it (Nextflow unescapes \\$)."""
    line = next(l for l in (ROOT / "modules/local" / module).read_text().splitlines() if "PIPESTATUS" in l)
    return line.replace("\\$", "$")


class PipedAligners(unittest.TestCase):
    def run_pipe(self, producer, consumer, module):
        return subprocess.run([*SHELL, "-c", f"{producer} | {consumer} {guard(module)}\n"], capture_output=True).returncode

    def test_exit_codes(self):
        killed = "bash -c 'echo complete line; kill -9 $$'"
        for m in ("minimap2_align.nf", "minimap2_nanocount.nf", "minimap2_denovo.nf"):
            with self.subTest(m):
                self.assertEqual(self.run_pipe(killed, "cat", m), 137)   # retried with more memory
                self.assertEqual(self.run_pipe("echo ok", "cat", m), 0)
                self.assertNotEqual(self.run_pipe("echo ok", "(cat; exit 3)", m), 0)

    def test_every_other_pipe_is_covered_by_pipefail(self):
        self.assertIn("pipefail", SHELL)


if __name__ == "__main__":
    unittest.main()
