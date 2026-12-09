import os
import unittest
from grafo import Grafo, dijkstra, dijkstra_arreglo, reconstruir_camino, bfs_alcanzables, INF
from rutas import (ruta_vecino_mas_cercano, matriz_distancias, costo_ruta,
                   vecino_mas_cercano, held_karp, fuerza_bruta, camino_completo)
from mapa_arequipa import construir_mapa
from datos import cargar_json, grafo_aleatorio, ciudad_aleatoria, instancia_ruta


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


def grafo_en_linea():
    """Calle recta: -4 --4-- 0(almacen) --3-- p --8-- r  (posiciones -4, 0, 3, 11).
    Caso adverso conocido para el vecino mas cercano."""
    g = Grafo()
    g.agregar_arista("q", "AL", 4)
    g.agregar_arista("AL", "p", 3)
    g.agregar_arista("p", "r", 8)
    return g


class PruebasExamenFinal(unittest.TestCase):
    # ---- Dijkstra con arreglo
    def test_7_dijkstra_arreglo_igual_que_heap(self):
        for semilla in range(10):
            g = grafo_aleatorio(60, 200, semilla)
            self.assertEqual(dijkstra(g, 0)[0], dijkstra_arreglo(g, 0)[0])

    def test_8_dijkstra_arreglo_grafo_clasico_y_aislado(self):
        dist, _ = dijkstra_arreglo(grafo_clasico(), "A")
        self.assertEqual(dist, {"A": 0, "B": 7, "C": 9, "D": 20, "E": 20, "F": 11})
        dist, _ = dijkstra_arreglo(construir_mapa(con_zona_aislada=True), "AL")
        self.assertEqual(dist["ZZ"], INF)

    # ---- Matriz de distancias
    def test_9_matriz_simetrica_y_diagonal_cero(self):
        g, a, e = instancia_ruta(6, 3)
        nodos, D, _ = matriz_distancias(g, a, e)
        for i in range(len(D)):
            self.assertEqual(D[i][i], 0)
            for j in range(len(D)):
                self.assertEqual(D[i][j], D[j][i])

    def test_10_entrega_inalcanzable_y_repetida(self):
        g = construir_mapa(con_zona_aislada=True)
        with self.assertRaises(ValueError):
            matriz_distancias(g, "AL", ["PA", "ZZ"])
        with self.assertRaises(ValueError):
            matriz_distancias(g, "AL", ["PA", "PA"])

    # ---- Algoritmos de ruta
    def test_11_caso_adverso_vecino_mas_cercano(self):
        """NN da 36 m, el optimo es 30 m (calculado a mano: 2 * (11 + 4))."""
        nodos, D, _ = matriz_distancias(grafo_en_linea(), "AL", ["p", "q", "r"])
        orden_nn, costo_nn = vecino_mas_cercano(D)
        self.assertEqual([nodos[i] for i in orden_nn], ["p", "q", "r"])
        self.assertEqual(costo_nn, 36)
        self.assertEqual(held_karp(D)[1], 30)
        self.assertEqual(fuerza_bruta(D)[1], 30)

    def test_12_held_karp_igual_a_fuerza_bruta(self):
        """Validacion cruzada en 40 instancias aleatorias (k = 1..8)."""
        for semilla in range(40):
            k = 1 + semilla % 8
            g, a, e = instancia_ruta(k, semilla)
            _, D, _ = matriz_distancias(g, a, e)
            self.assertEqual(held_karp(D)[1], fuerza_bruta(D)[1])

    def test_13_costo_del_orden_devuelto_es_consistente(self):
        """El orden que devuelve cada algoritmo, evaluado de nuevo, da el costo
        reportado, es una permutacion de las entregas y NN >= optimo."""
        for semilla in range(20):
            g, a, e = instancia_ruta(7, semilla)
            _, D, _ = matriz_distancias(g, a, e)
            for f in (vecino_mas_cercano, held_karp, fuerza_bruta):
                orden, costo = f(D)
                self.assertEqual(sorted(orden), list(range(1, 8)))
                self.assertEqual(costo_ruta(D, orden), costo)
            self.assertGreaterEqual(vecino_mas_cercano(D)[1], held_karp(D)[1])

    def test_14_casos_borde_sin_entregas_y_una_entrega(self):
        g = construir_mapa()
        _, D, _ = matriz_distancias(g, "AL", [])
        for f in (vecino_mas_cercano, held_karp, fuerza_bruta):
            self.assertEqual(f(D), ([], 0))
        _, D, _ = matriz_distancias(g, "AL", ["PA"])
        for f in (vecino_mas_cercano, held_karp, fuerza_bruta):
            self.assertEqual(f(D), ([1], 800))        # ida y vuelta: 2 * 400

    def test_15_camino_completo_empieza_y_termina_en_almacen(self):
        g, a, e = instancia_ruta(6, 5)
        nodos, D, prevs = matriz_distancias(g, a, e)
        orden, _ = held_karp(D)
        camino = camino_completo(nodos, prevs, orden)
        self.assertEqual(camino[0], a)
        self.assertEqual(camino[-1], a)
        # cada par consecutivo del camino es una calle real del grafo
        for u, v in zip(camino, camino[1:]):
            self.assertIn(v, [x for x, _ in g.ady[u]])

    # ---- Entrada de datos
    def test_16_cargar_json_arequipa(self):
        ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "arequipa.json")
        g, nombres, almacen, entregas = cargar_json(ruta)
        self.assertEqual(almacen, "AL")
        self.assertEqual(len(entregas), 9)
        self.assertEqual(g.num_aristas(), 15)
        _, D, _ = matriz_distancias(g, almacen, entregas)
        self.assertEqual(held_karp(D)[1], 16200)

    def test_17_generadores_son_reproducibles_y_conexos(self):
        a, b = grafo_aleatorio(50, 120, 7), grafo_aleatorio(50, 120, 7)
        self.assertEqual(a.ady, b.ady)
        self.assertEqual(a.num_aristas(), 120)
        self.assertEqual(len(bfs_alcanzables(a, 0)), 50)
        c = ciudad_aleatoria(80, 2)
        self.assertEqual(len(bfs_alcanzables(c, 0)), 80)


if __name__ == "__main__":
    unittest.main(verbosity=2)
