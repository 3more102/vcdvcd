import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from vcdvcd import VCDVCD


class MetadataEOF(unittest.TestCase):
    def test_unterminated_metadata_returns_explicit_error(self):
        for kind,content in (("timescale","$timescale\n 1 ns\n"),("comment","$comment\n body\n")):
            for mode in ("string","file"):
                with self.subTest(kind=kind,mode=mode), tempfile.TemporaryDirectory() as d:
                    p=Path(d)/"sample.vcd"
                    p.write_text(content)
                    code="from vcdvcd import VCDVCD; VCDVCD(" + (f"vcd_string={content!r}" if mode=="string" else f"vcd_path={str(p)!r}") + ")"
                    result=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,timeout=1.5)
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn(f"EOFError: Unterminated ${kind} block",result.stderr)

    def test_terminated_metadata_and_simulation_are_unchanged(self):
        for comment in ("$comment finished $end\n","$comment\n\n finished\n$end\n"):
            for timescale in ("$timescale 1 ns $end\n","$timescale\n\n1 ns\n$end\n"):
                content=comment+timescale+"$scope module top $end\n$var wire 1 ! a $end\n$upscope $end\n$enddefinitions $end\n#0\n0!\n#5\n1!\n"
                result=VCDVCD(vcd_string=content)
                self.assertEqual(result["top.a"].tv,[(0,"0"),(5,"1")])
                self.assertEqual(result.get_timescale()["unit"],"ns")
                self.assertEqual(result.get_endtime(),5)
