"""playground/frames.py: the exact laws of the twin journey, checked against numbers worked by hand and against the independent computation of analysis/q0033/predict.py."""
import importlib.util
import os
import sys
import unittest
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "playground"))
import frames  # noqa: E402


class Laws(unittest.TestCase):
    def test_the_lorentz_factors_of_the_two_velocities_are_exact(self):
        self.assertEqual(frames.gamma(F(3, 5)), F(5, 4))
        self.assertEqual(frames.gamma(F(5, 13)), F(13, 12))

    def test_a_velocity_with_an_irrational_factor_is_refused(self):
        with self.assertRaises(ValueError):
            frames.gamma(F(1, 2))
        with self.assertRaises(ValueError):
            frames.gamma(F(1))

    def test_the_composition_of_3_5_and_5_13_is_4_5_and_stays_below_one(self):
        self.assertEqual(frames.compose(F(3, 5), F(5, 13)), F(4, 5))
        self.assertLess(frames.compose(F(99, 100), F(99, 100)), 1)

    def test_the_interval_does_not_change_with_the_frame_and_the_time_does(self):
        a, b = (F(0), F(0)), (F(10), F(6))
        a1, b1 = frames.boost(*a, F(3, 5)), frames.boost(*b, F(3, 5))
        self.assertEqual(frames.interval2(a, b), frames.interval2(a1, b1))
        self.assertEqual(b1, (F(8), F(0)))                  # in the frame of the ship the turn is at t = 8, x = 0
        self.assertNotEqual(b[0], b1[0])

    def test_the_proper_times_of_the_journey(self):
        t = (F(0), F(0)), (F(10), F(6)), (F(20), F(0))
        out, back = frames.proper_time(t[0], t[1]), frames.proper_time(t[1], t[2])
        self.assertEqual((out, back, out + back, t[2][0] - t[0][0]), (8, 8, 16, 20))

    def test_the_ledger_counts_one_law_per_call(self):
        sys.path.insert(0, os.path.join(ROOT, "analysis", "lib"))
        import hostwork
        led = hostwork.HostLedger()
        frames.compose(F(3, 5), F(5, 13), led)
        frames.gamma(F(3, 5), led)
        self.assertEqual(led.counts["law"], 2)

    def test_the_coordinates_equal_the_independent_computation_of_the_prediction(self):
        spec = importlib.util.spec_from_file_location("p33", os.path.join(ROOT, "analysis", "q0033", "predict.py"))
        p = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(p)
        for name, (t, x) in p.coords().items():
            ev, fr = name.split("@")
            v = {"S": F(0), "S1": F(3, 5), "S2": F(-3, 5)}[fr]
            self.assertEqual(frames.boost(*p.EVENTS[ev], v) if v else p.EVENTS[ev], (t, x), name)

    @unittest.skipUnless(sys.version_info >= (3, 11), "tomllib is in the standard library from Python 3.11")
    def test_the_vocabulary_loads_and_holds_the_velocities_used(self):
        v = frames.load()
        self.assertEqual(v["frames"]["S1"], F(3, 5))
        self.assertEqual(v["frames"]["S2"], F(-3, 5))
        self.assertEqual(frames.compose(v["frames"]["S1"], v["frames"]["S3"]), F(4, 5))


if __name__ == "__main__":
    unittest.main()
