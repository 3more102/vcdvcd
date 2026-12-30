"""VCD tables keep hexadecimal columns aligned with their declared bit width."""
import contextlib
import io
import unittest

from vcdvcd import VCDVCD
from vcdvcd.vcdvcd import PrintDumpsStreamParserCallbacks


class TestDumpColumnWidth(unittest.TestCase):
    def render(self, sizes, repeated=False):
        declarations = "".join("$var wire {} {} s{} $end\n".format(
            size, chr(33 + i), i) for i, size in enumerate(sizes))
        values = "".join("b{} {}\n".format("1" * size, chr(33 + i))
                         for i, size in enumerate(sizes))
        source = declarations + "$enddefinitions $end\n#0\n" + values + "#1\n"
        refs = ["s{}".format(i) for i in range(len(sizes))]
        if repeated:
            refs = refs + refs
        callback = PrintDumpsStreamParserCallbacks(deltas=False)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            VCDVCD(vcd_string=source, signals=refs, callbacks=callback)
        lines = output.getvalue().splitlines()
        separator_index = next(i for i,l in enumerate(lines) if l.startswith("="))
        header = lines[separator_index - 1]
        row = lines[-1]
        return header, lines[separator_index], row

    def test_non_nibble_width(self):
        header, sep, row = self.render([1, 5, 9, 13, 17])
        self.assertEqual(len(sep), len(header.rstrip()))
        self.assertEqual(len(row), len(header.rstrip()))

    def test_nibble_control(self):
        header, sep, row = self.render([4, 8, 12, 16])
        self.assertEqual(len(sep), len(header.rstrip()))
        self.assertEqual(len(row), len(header.rstrip()))

    def test_repeated_columns_width(self):
        header, sep, row = self.render([8, 12, 16], repeated=True)
        self.assertEqual(len(sep), len(header.rstrip()))
        self.assertEqual(len(row), len(header.rstrip()))


if __name__ == "__main__":
    unittest.main()
