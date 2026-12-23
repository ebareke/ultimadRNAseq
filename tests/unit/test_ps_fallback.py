"""bin/ps must return `pid ppid` pairs, as Nextflow's task metrics expect."""
import os, pathlib, subprocess, sys, unittest

PS = pathlib.Path(__file__).resolve().parents[2] / "bin" / "ps"


@unittest.skipUnless(sys.platform == "linux", "reads /proc")
class PsFallback(unittest.TestCase):
    def test_lists_this_process_with_its_parent(self):
        out = subprocess.run([str(PS), "-e", "-o", "pid=", "-o", "ppid="], capture_output=True, text=True, check=True).stdout
        self.assertIn(f"{os.getpid()} {os.getppid()}", out.splitlines())


if __name__ == "__main__":
    unittest.main()
