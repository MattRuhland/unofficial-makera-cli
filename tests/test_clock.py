import unittest

from makera_cli import MakeraError
from makera_cli.protocol import parse_time, sync_clock


class FakeSession:
    """Answers ``time`` from a clock the test controls, and applies ``time <seconds>``."""

    def __init__(self, clock, takes=True):
        self.clock, self.takes, self.sent, self.pending = clock, takes, [], []

    def command(self, text):
        self.sent.append(text)
        if text == "time":
            self.pending.append("time = %d" % self.clock)
        elif text.startswith("time ") and self.takes:
            self.clock = int(text.split()[1])

    def lines(self, quiet=0.8, timeout=5.0):
        out, self.pending = self.pending, []
        return out


class ParseTime(unittest.TestCase):
    def test_reply(self):
        self.assertEqual(parse_time(["ok", "time = 90539"]), 90539)

    def test_no_reply(self):
        self.assertIsNone(parse_time(["ok", "timeout"]))


class SyncClock(unittest.TestCase):
    NOW = 1796708792

    def test_unset_clock_is_set(self):
        sess = FakeSession(90539)
        self.assertEqual(sync_clock(sess, now=lambda: self.NOW), (90539, self.NOW))
        self.assertEqual(sess.sent, ["time", "time %d" % self.NOW, "time"])

    def test_close_clock_is_left_alone(self):
        sess = FakeSession(self.NOW - 4)
        self.assertEqual(sync_clock(sess, now=lambda: self.NOW), (self.NOW - 4, None))
        self.assertEqual(sess.sent, ["time"])

    def test_clock_that_does_not_take_raises(self):
        with self.assertRaises(MakeraError):
            sync_clock(FakeSession(90539, takes=False), now=lambda: self.NOW)

    def test_no_answer_raises(self):
        sess = FakeSession(0)
        sess.command = lambda text: None
        with self.assertRaises(MakeraError):
            sync_clock(sess, now=lambda: self.NOW)


if __name__ == "__main__":
    unittest.main()
