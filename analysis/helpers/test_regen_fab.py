import os
import tempfile
import unittest

from regen_fab import append_extra_bom

HEADER = '"Cant","Valor","Referencias","Huella"'
ROW = '"1","Jumper (shunt) 2,54 mm","para JP1",""'


class AppendExtraBomTest(unittest.TestCase):
    def check(self, nl):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bom.csv")
            with open(path, "wb") as f:
                f.write((HEADER + nl).encode())
            append_extra_bom(path)
            append_extra_bom(path)
            with open(path, "rb") as f:
                self.assertEqual(f.read(), (HEADER + nl + ROW + nl).encode())

    def test_lf_as_kicad_cli_writes(self):
        self.check("\n")

    def test_crlf_as_checked_out(self):
        self.check("\r\n")


if __name__ == "__main__":
    unittest.main()
