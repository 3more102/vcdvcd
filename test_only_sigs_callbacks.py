import contextlib
import io
import unittest

from vcdvcd import VCDVCD, StreamParserCallbacks, PrintDumpsStreamParserCallbacks


SOURCE = """$timescale 1 ns $end
$scope module top $end
$var wire 1 ! a $end
$var wire 1 ! alias_a $end
$var wire 4 # bus [3:0] $end
$upscope $end
$enddefinitions $end
#0
0!
b0000 #
#10
1!
b0011 #
"""


class Recorder(StreamParserCallbacks):
    def __init__(self):
        self.events = []

    def enddefinitions(self, vcd, signals, cur_sig_vals):
        self.events.append(("definitions", tuple(vcd.signals)))

    def time(self, vcd, time, cur_sig_vals):
        self.events.append(("time", time))

    def value(self, vcd, time, value, identifier_code, cur_sig_vals):
        self.events.append(("value", time, value, identifier_code))


class TestOnlySignalsCallbacks(unittest.TestCase):
    def test_header_only_never_dispatches_simulation_callbacks(self):
        for store_scopes in (False, True):
            with self.subTest(store_scopes=store_scopes):
                recorder = Recorder()
                vcd = VCDVCD(vcd_string=SOURCE, only_sigs=True,
                            store_scopes=store_scopes, callbacks=recorder)
                self.assertEqual(vcd.signals, ["top.a", "top.alias_a", "top.bus[3:0]"])
                self.assertEqual(recorder.events, [])
                self.assertEqual(vcd["top.a"].tv, [])

    def test_print_dumps_header_only_without_initialization(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            vcd = VCDVCD(vcd_string=SOURCE, only_sigs=True,
                         callbacks=PrintDumpsStreamParserCallbacks(deltas=False))
        self.assertEqual(len(vcd.signals), 3)
        self.assertEqual(output.getvalue(), "")

    def test_full_parse_preserves_end_time_callback(self):
        recorder = Recorder()
        vcd = VCDVCD(vcd_string=SOURCE, callbacks=recorder)
        self.assertEqual(recorder.events[0],
                         ("definitions", ("top.a", "top.alias_a", "top.bus[3:0]")))
        self.assertEqual(recorder.events[-1], ("time", 10))
        self.assertEqual([e for e in recorder.events if e[0]=="value"], [
            ("value",0,"0","!"),("value",0,"0000","#"),
            ("value",10,"1","!"),("value",10,"0011","#")])
        self.assertEqual(vcd["top.a"].tv, [(0,"0"),(10,"1")])
