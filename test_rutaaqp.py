import unittest
from grafo import Grafo, dijkstra, reconstruir_camino, bfs_alcanzables, INF
from rutas import ruta_vecino_mas_cercano
from mapa_arequipa import construir_mapa


def grafo_clasico():
    g = Grafo()
    for u, v, w in [("A", "B", 7), ("A", "C", 9), ("A", "F", 14), ("B", "C", 10),
                    ("B", "D", 15), ("C", "D", 11), ("C", "F", 2), ("D", "E", 6),
                    ("E", "F", 9)]:
        g.agregar_arista(u, v, w)
    return g


class PruebasDijkstra(unittest.TestCase):
    def test_1_grafo_clasico(self):
        """Grafo de 6 vertices; resultado calculado a mano."""
        dist, prev = dijkstra(grafo_clasico(), "A")
        self.assertEqual(dist, {"A": 0, "B": 7, "C": 9, "D": 20, "E": 20, "F": 11})
        self.assertEqual(reconstruir_camino(prev, "A", "E"), ["A", "C", "F", "E"])

    def test_2_mapa_arequipa(self):
        """Mapa de prueba de 10 zonas; el camino mas corto NO es la calle directa."""
        dist, prev = dijkstra(construir_mapa(), "AL")
        esperado = {"AL": 0, "PA": 400, "UM": 900, "SA": 1500, "YA": 1700,
                    "BU": 2600, "MI": 2700, "CA": 3500, "MM": 4000, "PC": 4700}
        self.assertEqual(dist, esperado)
        self.assertEqual(reconstruir_camino(prev, "AL", "PC"),
                         ["AL", "PA", "SA", "MI", "PC"])

    def test_3_vertice_no_alcanzable(self):
        dist, prev = dijkstra(construir_mapa(con_zona_aislada=True), "AL")
        self.assertEqual(dist["ZZ"], INF)
        self.assertEqual(reconstruir_camino(prev, "AL", "ZZ"), [])

    def test_4_peso_negativo_rechazado(self):
        with self.assertRaises(ValueError):
            Grafo().agregar_arista("A", "B", -5)


class PruebasBFSyRuta(unittest.TestCase):
    def test_5_bfs_detecta_zona_aislada(self):
        g = construir_mapa(con_zona_aislada=True)
        self.assertEqual(set(g.vertices()) - bfs_alcanzables(g, "AL"), {"ZZ"})

    def test_6_ruta_vecino_mas_cercano(self):
        orden, total, camino = ruta_vecino_mas_cercano(construir_mapa(), "AL", ["PA", "SA", "MI"])
        self.assertEqual(orden, ["PA", "SA", "MI"])
        self.assertEqual(total, 5400)   # 400 + 1100 + 1200 + 2700 de regreso
        self.assertEqual(camino[0], "AL")
        self.assertEqual(camino[-1], "AL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
