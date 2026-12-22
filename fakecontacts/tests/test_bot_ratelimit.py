import unittest
from unittest import mock

from fakecontacts.bot import TokenBucket


class TokenBucketTest(unittest.TestCase):
    def test_burst_allows_capacity_then_blocks(self):
        bucket = TokenBucket(capacity=3, rate=1.0)
        self.assertEqual(bucket.take(), 0.0)
        self.assertEqual(bucket.take(), 0.0)
        self.assertEqual(bucket.take(), 0.0)
        wait = bucket.take()
        self.assertGreater(wait, 0.0)
        self.assertLessEqual(wait, 1.0)

    def test_refill_over_time(self):
        clock = 0.0
        with mock.patch("fakecontacts.bot.time.monotonic", lambda: clock):
            bucket = TokenBucket(capacity=3, rate=20.0)
            for _ in range(3):
                self.assertEqual(bucket.take(), 0.0)
            self.assertGreater(bucket.take(), 0.0)
            # The blocked take used no tokens. 0.2s refills 4 tokens,
            # capped at the capacity of 3.
            clock = 0.2
            for _ in range(3):
                self.assertEqual(bucket.take(), 0.0)

    def test_wait_time_estimate(self):
        bucket = TokenBucket(capacity=1, rate=10.0)
        self.assertEqual(bucket.take(), 0.0)
        wait = bucket.take()
        self.assertGreater(wait, 0.0)
        self.assertLessEqual(wait, 0.1)
        self.assertAlmostEqual(wait, 0.1, delta=0.02)


if __name__ == "__main__":
    unittest.main()
