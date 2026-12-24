import json
import os
import tempfile
import unittest

import reglas


class Reglas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.prj = self.tmp.name
        os.makedirs(os.path.join(self.prj, "fab", "gerber"))

    def pro(self, clases):
        with open(os.path.join(self.prj, "TPOMovil.kicad_pro"), "w", encoding="utf8") as f:
            json.dump({"net_settings": {"classes": clases}}, f)

    def test_tipo_de_placa(self):
        # el commit viejo de validación tiene F_Cu pero es de plancha
        open(os.path.join(self.prj, "fab", "gerber", "TPOMovil-F_Cu.gtl"), "w").close()
        self.assertFalse(reglas.es_doble_faz(self.prj))
        open(os.path.join(self.prj, "fab", "gerber", "TPOMovil-F_Mask.gts"), "w").close()
        self.assertTrue(reglas.es_doble_faz(self.prj))

    def test_anchos(self):
        self.pro([{"name": "Default", "track_width": 0.4}, {"name": "Power", "track_width": 0.8}])
        self.assertEqual(reglas.anchos_de_clase(self.prj), (0.8, 0.4))

    def test_anchos_sin_clase_power(self):
        self.pro([{"name": "Default", "track_width": 0.6}])
        self.assertEqual(reglas.anchos_de_clase(self.prj), (1.0, 0.6))

    def test_anillo_de_via(self):
        self.assertLess(reglas.anillo_min_via(True), reglas.anillo_min_via(False))

    def test_medidas_en_placa(self):
        for g, esperado in ((0, (2.2, 2.0)), (90, (2.0, 2.2)), (180, (2.2, 2.0)), (-90, (2.0, 2.2))):
            self.assertEqual(reglas.medidas_en_placa(2.2, 2.0, g), esperado)


if __name__ == "__main__":
    unittest.main()
