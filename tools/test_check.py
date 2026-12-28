"""py tools/test_check.py : чи ловить check.py кожен вид помилки."""
import copy
import unittest

from check import check
from table import read


class Check(unittest.TestCase):
    def setUp(self):
        self.f, self.s = read("frames.csv"), read("signals.csv")
        self.new = {**self.s[0], "id": "0x5E4", "name": "NewSignal", "byte": "0", "length": "1", "mask": "0x80", "factor": "1", "offset": "0",
                    "values": "", "no_value": "", "example": "", "what": "x", "status": "reported", "car": "sedan Ph2", "proof": "log"}

    def bad(self, text, **change):
        errors = check(self.f, self.s + [{**self.new, **change}])
        self.assertTrue(any(text in e for e in errors), errors)

    def test_real_table_and_good_row(self):
        self.assertEqual(check(self.f, self.s), [])
        self.assertEqual(check(self.f, self.s + [self.new]), [])

    def test_errors(self):
        self.bad("така назва вже є", name=self.s[0]["name"])
        self.bad("уже зайнятий", mask="0x06")
        self.bad("за межі кадру", byte="1")
        self.bad("невідомий статус", status="sure")
        self.bad("мають іти підряд", mask="0x81")
        self.bad("більша за length", mask="0x100")
        self.bad("не читається", factor="abc")
        self.bad("цілим кадром", example="01 02")
        self.bad("не вміщуються", values="2=x/y")
        self.bad("потрібні car", car="")
        self.bad("немає у frames.csv", id="0x7AA")
        self.bad("іммобілайзера", id="0x500")

    def test_duplicate_frame(self):
        self.assertTrue(any("вже є" in e or "уже є" in e for e in check(self.f + [copy.copy(self.f[0])], self.s)))


if __name__ == "__main__":
    unittest.main()
