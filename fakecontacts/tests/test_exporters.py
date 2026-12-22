import unittest

from fakecontacts.exporters import render_vcf
from fakecontacts.models import Contact


class VcfUtf8FoldingTest(unittest.TestCase):
    def test_utf8_lines_fold_by_bytes_and_round_trip(self):
        first = "Александр" * 3
        last = "Константинопольский" * 2
        contact = Contact(
            first=first,
            last=last,
            nsn="9101234567",
            e164="+989101234567",
            pretty="+98 910 123 4567",
            country="ir",
            theme="real",
            gender="any",
        )

        vcf = render_vcf([contact], {})
        encoded = vcf.encode("utf-8")
        self.assertEqual(encoded.decode("utf-8"), vcf)

        lines = vcf.split("\r\n")
        for line in lines:
            self.assertLessEqual(len(line.encode("utf-8")), 75)
        self.assertTrue(any(line.startswith(" ") for line in lines))

        unfolded = vcf.replace("\r\n ", "")
        self.assertIn(f"FN:{first} {last}", unfolded)
        self.assertIn(f"N:{last};{first};;;", unfolded)


if __name__ == "__main__":
    unittest.main()
