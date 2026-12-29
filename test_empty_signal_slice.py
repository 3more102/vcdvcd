import unittest
from vcdvcd import VCDVCD, Signal


class TestEmptySignalSlice(unittest.TestCase):
    HEADER = """$timescale 1 ns $end
$scope module tb $end
$var wire 1 ! a $end
$var wire 1 " b $end
$upscope $end
$enddefinitions $end
"""
    def test_declared_unrecorded_signal_at_time_zero(self):
        for body in ('', '#0\n', '#0\n0!\n'):
            with self.subTest(body=body):
                parsed = VCDVCD(vcd_string=self.HEADER + body)
                signal = parsed['tb.b']
                self.assertEqual(signal.endtime, 0)
                self.assertEqual(signal.tv, [])
                self.assertEqual(signal[:], [])
                self.assertEqual(signal[0:5], [])
                self.assertEqual(signal[::-1], [])
                self.assertEqual(signal[0], None)

    def test_metadata_only_and_nonstored_zero_time(self):
        for options in ({'only_sigs': True}, {'store_tvs': False}):
            with self.subTest(options=options):
                parsed = VCDVCD(vcd_string=self.HEADER + '#0\n1!\n', **options)
                self.assertEqual(parsed['tb.a'][:], [])
                self.assertEqual(parsed['tb.a'][0], None)

    def test_direct_empty_signal_can_later_receive_values(self):
        signal = Signal('1', 'wire')
        self.assertEqual(signal[:], [])
        self.assertIsNone(signal.endtime)
        signal.tv.extend([(0, '0'), (4, '1')])
        self.assertEqual(signal[:], ['0', '0', '0', '0'])
        signal.tv.append((7, '0'))
        self.assertEqual(signal[:], ['0'] * 4 + ['1'] * 3)
        self.assertIsNone(signal.endtime)

    def test_positive_explicit_horizon_preserves_existing_semantics(self):
        parsed = VCDVCD(vcd_string=self.HEADER + '#0\n0!\n#2\n1!\n#5\n')
        self.assertEqual(parsed['tb.a'][:], ['0', '0', '1', '1', '1'])
        self.assertEqual(parsed['tb.b'][:], [None] * 5)
        self.assertEqual(parsed['tb.a'][::-2], ['1', '1', '0'])
        self.assertEqual(parsed['tb.a'][5], '1')

    def test_real_explicit_zero_does_not_infer_later_time(self):
        signal = Signal('1', 'wire')
        signal.endtime = 0
        signal.tv.extend([(0, '0'), (4, '1')])
        self.assertEqual(signal[:], [])
        self.assertEqual(signal.endtime, 0)


if __name__ == '__main__':
    unittest.main()
