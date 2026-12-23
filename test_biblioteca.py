import json
import os
import tempfile
import unittest
from biblioteca import (
    Biblioteca,
    DVD,
    Libro,
    Material,
    MaterialNoDisponible,
    PrestamoNoEncontrado,
    RepositorioJSON,
    Usuario,
)


class TestPrestamos(unittest.TestCase):
    def test_no_se_presta_dos_veces(self):
        libro = Libro("L1", "El principito", "Saint-Exupéry")
        ana = Usuario("Ana")
        luis = Usuario("Luis")

        ana.tomar_prestado(libro)
        with self.assertRaises(MaterialNoDisponible):
            luis.tomar_prestado(libro)

    def test_usuario_no_puede_devolver_libro_ajeno(self):
        libro = Libro("L1", "El principito", "Saint-Exupéry")
        ana = Usuario("Ana")
        luis = Usuario("Luis")

        ana.tomar_prestado(libro)

        with self.assertRaises(PrestamoNoEncontrado):
            luis.devolver_material(libro)
        self.assertFalse(libro.disponible)
        self.assertIn(libro, ana.materiales)

    def test_devolver_libera_libro_y_lo_quita_del_usuario(self):
        libro = Libro("L1", "El principito", "Saint-Exupéry")
        ana = Usuario("Ana")

        ana.tomar_prestado(libro)
        ana.devolver_material(libro)

        self.assertTrue(libro.disponible)
        self.assertNotIn(libro, ana.materiales)

    def test_material_es_abstracto(self):
        with self.assertRaises(TypeError):
            Material("M1", "x")

    def test_dvd_puede_prestarse_y_devolverse(self):
        dvd = DVD("D1", "Interestelar", 169)
        ana = Usuario("Ana")

        ana.tomar_prestado(dvd)
        self.assertFalse(dvd.disponible)
        ana.devolver_material(dvd)
        self.assertTrue(dvd.disponible)

    def test_obtener_usuario_misma_instancia(self):
        biblioteca = Biblioteca()

        usuario1 = biblioteca.obtener_usuario("Ana")
        usuario2 = biblioteca.obtener_usuario(" ana ")

        self.assertIs(usuario1, usuario2)

    def test_cargar_archivo_inexistente_no_falla(self):
        biblioteca = Biblioteca()
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "no_existe.json")
            repo = RepositorioJSON(ruta)
            self.assertFalse(repo.cargar(biblioteca))

    def test_guardar_y_cargar_restaura_prestamos(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "prestamos.json")
            repo = RepositorioJSON(ruta)

            origen = Biblioteca()
            libro = Libro("L1", "El principito", "Antoine de Saint-Exupéry")
            dvd = DVD("D1", "Interestelar", 169)
            origen.agregar(libro)
            origen.agregar(dvd)
            origen.obtener_usuario("Ana").tomar_prestado(libro)
            repo.guardar(origen)

            destino = Biblioteca()
            libro2 = Libro("L1", "El principito", "Antoine de Saint-Exupéry")
            dvd2 = DVD("D1", "Interestelar", 169)
            destino.agregar(libro2)
            destino.agregar(dvd2)

            self.assertTrue(repo.cargar(destino))
            self.assertFalse(libro2.disponible)
            self.assertTrue(dvd2.disponible)
            self.assertIn(libro2, destino.obtener_usuario("ana").materiales)

    def test_dos_ejemplares_mismo_libro_persisten_por_id(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "prestamos.json")
            repo = RepositorioJSON(ruta)

            origen = Biblioteca()
            ejemplar1 = Libro("L1", "El principito", "Antoine de Saint-Exupéry")
            ejemplar2 = Libro("L2", "El principito", "Antoine de Saint-Exupéry")
            origen.agregar(ejemplar1)
            origen.agregar(ejemplar2)
            origen.obtener_usuario("Ana").tomar_prestado(ejemplar2)
            repo.guardar(origen)

            destino = Biblioteca()
            ejemplar1_b = Libro("L1", "El principito", "Antoine de Saint-Exupéry")
            ejemplar2_b = Libro("L2", "El principito", "Antoine de Saint-Exupéry")
            destino.agregar(ejemplar1_b)
            destino.agregar(ejemplar2_b)

            self.assertTrue(repo.cargar(destino))
            self.assertTrue(ejemplar1_b.disponible)
            self.assertFalse(ejemplar2_b.disponible)
            self.assertNotIn(ejemplar1_b, destino.obtener_usuario("ana").materiales)
            self.assertIn(ejemplar2_b, destino.obtener_usuario("ana").materiales)

    def test_cargar_ignora_id_duplicado_sin_romper(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "prestamos.json")
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump({"Ana": ["L1", "L1"]}, archivo)

            repo = RepositorioJSON(ruta)
            biblioteca = Biblioteca()
            libro = Libro("L1", "El principito", "Antoine de Saint-Exupéry")
            biblioteca.agregar(libro)

            self.assertTrue(repo.cargar(biblioteca))
            self.assertFalse(libro.disponible)
            self.assertEqual(biblioteca.obtener_usuario("Ana").materiales.count(libro), 1)

    def test_str_refleja_estado_prestado(self):
        libro = Libro("L1", "El principito", "Saint-Exupéry")
        ana = Usuario("Ana")

        self.assertIn("disponible", str(libro))
        ana.tomar_prestado(libro)
        self.assertIn("prestado", str(libro))


if __name__ == "__main__":
    unittest.main()
  
