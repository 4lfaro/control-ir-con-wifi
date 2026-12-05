import csv
import json
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PCB_DIR = ROOT_DIR / "pcb"
CARCASA_DIR = ROOT_DIR / "carcasa"
CODIGO_DIR = ROOT_DIR / "codigo"


class TestHardwareArtifacts(unittest.TestCase):
    """Pruebas mínimas de integridad para los entregables de hardware y documentación."""

    def test_kicad_source_files_exist_and_valid(self):
        expected_files = [
            PCB_DIR / "wifi_ir_carvera.kicad_pro",
            PCB_DIR / "wifi_ir_carvera.kicad_sch",
            PCB_DIR / "wifi_ir_carvera.kicad_pcb",
            PCB_DIR / "wifi_ir_carvera.net",
        ]
        for path in expected_files:
            with self.subTest(file=path.name):
                self.assertTrue(path.is_file(), f"Falta el archivo KiCad: {path}")
                self.assertGreater(path.stat().st_size, 0, f"Archivo vacío: {path}")

        pro_data = json.loads((PCB_DIR / "wifi_ir_carvera.kicad_pro").read_text(encoding="utf-8"))
        self.assertEqual(pro_data["meta"]["filename"], "wifi_ir_carvera.kicad_pro")

    def test_manufacturing_gerbers_and_pos_csv(self):
        gerbers_dir = PCB_DIR / "manufacturing" / "gerbers"
        self.assertTrue(gerbers_dir.is_dir(), "Falta el directorio de Gerbers")
        gerber_files = list(gerbers_dir.glob("*"))
        self.assertGreaterEqual(len(gerber_files), 10, "Faltan archivos de fabricación Gerber/DRL")

        pos_csv = PCB_DIR / "manufacturing" / "pos_all.csv"
        self.assertTrue(pos_csv.is_file(), "Falta pos_all.csv")
        with pos_csv.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

        refs = {row["Ref"] for row in rows}
        required_refs = {"C1", "C2", "C3", "D1", "Q1", "R1", "R2", "J_ESP_TOP", "J_ESP_BOT"}
        self.assertTrue(
            required_refs.issubset(refs),
            f"Faltan referencias en pos_all.csv: {required_refs - refs}",
        )

    def test_enclosure_stl_files_exist(self):
        for stl_name in ("carcasa.stl", "tapa.stl"):
            path = CARCASA_DIR / stl_name
            with self.subTest(file=stl_name):
                self.assertTrue(path.is_file(), f"Falta modelo 3D: {path}")
                self.assertGreater(path.stat().st_size, 0, f"STL vacío: {path}")

    def test_documentation_and_previews_exist(self):
        expected_docs = [
            ROOT_DIR / "README.md",
            ROOT_DIR / "CHANGELOG.md",
            ROOT_DIR / "LICENSE",
            ROOT_DIR / "resumen.md",
            PCB_DIR / "wifi_ir_carvera_connections.md",
            PCB_DIR / "previews" / "wifi_ir_carvera_schematic.pdf",
            PCB_DIR / "previews" / "wifi_ir_carvera_3d_top.png",
        ]
        for path in expected_docs:
            with self.subTest(file=str(path.relative_to(ROOT_DIR))):
                self.assertTrue(path.is_file(), f"Falta documento o vista previa: {path}")
                self.assertGreater(path.stat().st_size, 0, f"Archivo vacío: {path}")

    def test_no_untracked_secret_files_committed(self):
        forbidden = [
            ROOT_DIR / ".env",
            ROOT_DIR / "secrets.yaml",
            CODIGO_DIR / ".env",
            CODIGO_DIR / "secrets.yaml",
        ]
        for path in forbidden:
            with self.subTest(file=str(path.relative_to(ROOT_DIR))):
                self.assertFalse(path.exists(), f"Archivo sensible no debe existir en el repo: {path}")

    def test_firmware_esphome_and_components_exist(self):
        expected_code = [
            CODIGO_DIR / "ac-hisense.yaml",
            CODIGO_DIR / "secrets.yaml.example",
            CODIGO_DIR / "components" / "whirlpool" / "__init__.py",
            CODIGO_DIR / "components" / "whirlpool" / "climate.py",
            CODIGO_DIR / "components" / "whirlpool" / "whirlpool.cpp",
            CODIGO_DIR / "components" / "whirlpool" / "whirlpool.h",
        ]
        for path in expected_code:
            with self.subTest(file=str(path.relative_to(ROOT_DIR))):
                self.assertTrue(path.is_file(), f"Falta archivo de firmware: {path}")
                self.assertGreater(path.stat().st_size, 0, f"Archivo vacío: {path}")

        yaml_text = (CODIGO_DIR / "ac-hisense.yaml").read_text(encoding="utf-8")
        self.assertIn("pin: GPIO5", yaml_text)
        self.assertIn("enviar_hisense", yaml_text)
        self.assertIn("enviar_tcl", yaml_text)


if __name__ == "__main__":
    unittest.main()
