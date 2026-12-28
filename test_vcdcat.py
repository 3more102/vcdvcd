import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestVcdcatSelection(unittest.TestCase):
    VCD = r'''$timescale 1 ns $end
$scope module tb $end
$var wire 1 ! clk $end
$var wire 1 " \odd[ $end
$var wire 1 # \literal^foo$ $end
$upscope $end
$var wire 1 % foo $end
$enddefinitions $end
#0
0!
0"
0#
0%
#5
1!
1"
1#
1%
'''

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'signals.vcd'
        self.path.write_text(self.VCD, encoding='ascii')

    def run_cli(self, options=(), signals=()):
        return subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'vcdcat'), *options, str(self.path), *signals], capture_output=True, text=True)

    def test_literal_exact(self):
        result = self.run_cli(('-l', '-x'), (r'tb.\odd[',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [r'tb.\odd['])

    def test_literal_substring(self):
        result = self.run_cli(('-l',), ('[',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [r'tb.\odd['])

    def test_regex_list(self):
        result = self.run_cli(('-l', '-r'), ('^foo$',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['foo'])

    def test_regex_dump(self):
        result = self.run_cli(('-r',), ('^foo$',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('1 foo', result.stdout)
        self.assertNotIn('literal', result.stdout)

    def test_unmatched_dump(self):
        result = self.run_cli((), ('missing',))
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn('no signals match', result.stderr)

    def test_unmatched_deltas(self):
        result = self.run_cli(('-d',), ('missing',))
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn('no signals match', result.stderr)

    def test_all_list(self):
        result = self.run_cli(('-l',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['tb.clk', r'tb.\odd[', r'tb.\literal^foo$', 'foo'])

    def test_exact_control(self):
        result = self.run_cli(('-l', '-x'), ('tb.clk',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['tb.clk'])

    def test_substring_control(self):
        result = self.run_cli(('-l',), ('clk',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['tb.clk'])

    def test_unmatched_list(self):
        result = self.run_cli(('-l',), ('missing',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(result.stdout.strip())

    def test_delta_control(self):
        result = self.run_cli(('-d', '-x'), ('tb.clk',))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), ['0 0 tb.clk', '5 1 tb.clk'])


if __name__ == '__main__':
    unittest.main()
