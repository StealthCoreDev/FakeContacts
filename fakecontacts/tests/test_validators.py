import unittest

from fakecontacts.bot import Bot
from fakecontacts.validators import (
    parse_count,
    validate_country,
    validate_gender,
    validate_operator,
    validate_range,
)
from fakecontacts.web import _options_from_payload


class WebPayloadCountTest(unittest.TestCase):
    def test_non_numeric_count(self):
        with self.assertRaisesRegex(ValueError, "count must be a number"):
            _options_from_payload({"count": "abc"})

    def test_zero_count(self):
        with self.assertRaisesRegex(ValueError, "count must be 1"):
            _options_from_payload({"count": 0})

    def test_count_above_custom_maximum(self):
        self.assertEqual(parse_count("100", 100), 100)
        with self.assertRaisesRegex(ValueError, "count must be 1..100"):
            parse_count("10000", 100)

    def test_web_maximum_boundary(self):
        self.assertEqual(parse_count("10000", 10000), 10000)
        with self.assertRaisesRegex(ValueError, "count must be 1..10,000"):
            parse_count("10001", 10000)


class RangeTest(unittest.TestCase):
    def test_single_number_range_is_valid(self):
        self.assertEqual(validate_range("ir", "all", "1000000", "1000000"),
                         ("1000000", "1000000"))

    def test_reversed_range_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "start must be <= end"):
            validate_range("ir", "all", "2000000", "1000000")

    def test_range_larger_than_limit_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "Range too large"):
            validate_range("ir", "all", "0000000", "0100000")


class FieldValidationTest(unittest.TestCase):
    def test_invalid_country(self):
        with self.assertRaisesRegex(ValueError, "Unknown country"):
            validate_country("xx")

    def test_invalid_gender(self):
        with self.assertRaisesRegex(ValueError, "gender must be m / f / any"):
            validate_gender("x")

    def test_invalid_operator(self):
        with self.assertRaisesRegex(ValueError, "Unknown operator"):
            validate_operator("ir", "bad")


class BotGenOrderTest(unittest.TestCase):
    def setUp(self):
        self.bot = Bot("token")
        self.sent = []
        self.delivered = []
        self.bot.send = lambda chat, text, markup=None: self.sent.append(text)
        self.bot.deliver = lambda chat, state: self.delivered.append(state)

    def test_errors_follow_v52_order(self):
        cases = [
            ("/gen xx abc", "Unknown country"),
            ("/gen ir abc", "Count must be a number."),
            ("/gen ir 5 bad", "Unknown theme"),
            ("/gen ir 5 anime bad", "Unknown format"),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.sent.clear()
                self.bot._handle_gen(1, text)
                self.assertEqual(len(self.sent), 1)
                self.assertIn(expected, self.sent[0])
        self.assertEqual(self.delivered, [])

    def test_valid_command_reaches_deliver(self):
        self.bot._handle_gen(1, "/gen ir 5 anime vcf")
        self.assertEqual(self.sent, [])
        self.assertEqual(self.delivered,
                         [{"country": "ir", "count": 5,
                           "theme": "anime", "format": "vcf"}])


if __name__ == "__main__":
    unittest.main()
