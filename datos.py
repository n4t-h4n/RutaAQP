"""
RutaAQP - Examen final
Entrada de datos: carga desde JSON y generadores aleatorios reproducibles
(misma semilla = mismos datos), usados por main.py, las pruebas y los
experimentos.
"""
import heapq
import json
import random

from grafo import Grafo


def cargar_json(ruta):
    """Lee un archivo JSON con el formato de datos/arequipa.json.
    Devuelve (grafo, nombres, almacen, entregas)."""
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    g = Grafo()
    for u, v, w in d["calles"]:
        g.agregar_arista(u, v, w)
    for v in d.get("vertices_extra", []):
        g.agregar_vertice(v)
    nombres = d.get("nombres", {})
    almacen = d["almacen"]
    entregas = d["entregas"]
    for v in [almacen] + entregas:
        if v not in g.ady:
            raise ValueError("El punto %s no existe en el mapa" % v)
    return g, nombres, almacen, entregas


def grafo_aleatorio(V, E, semilla=0):
    """Grafo conexo con V vertices (0..V-1) y E aristas, pesos 100..3000.
    Primero un arbol (garantiza conexidad) y luego aristas al azar sin repetir.
    Se usa para medir Dijkstra en grafos ralos (E ~ 3V) y densos (E ~ V^2/4)."""
    maximo = V * (V - 1) // 2
    if not (V - 1 <= E <= maximo):
        raise ValueError("E debe estar entre V-1 y V(V-1)/2")
    rng = random.Random(semilla)
    aristas = set()
    for i in range(1, V):
        aristas.add((rng.randrange(i), i))
    while len(aristas) < E:
        a, b = rng.randrange(V), rng.randrange(V)
        if a != b:
            aristas.add((min(a, b), max(a, b)))
    g = Grafo()
    for v in range(V):
        g.agregar_vertice(v)
    for a, b in sorted(aristas):
        g.agregar_arista(a, b, rng.randint(100, 3000))
    return g


def ciudad_aleatoria(V, semilla=0):
    """'Ciudad' sintetica: V cruces al azar en un cuadrado de 10 km x 10 km.
    Cada cruce se conecta con el cruce anterior mas cercano (conexidad) y con
    sus 2 vecinos mas cercanos; el peso es la distancia euclidiana en metros.
    Se parece mas a un mapa de calles que un grafo con pesos al azar, por eso
    se usa para las pruebas de rutas. Devuelve el grafo (vertices 0..V-1)."""
    rng = random.Random(semilla)
    pts = [(rng.uniform(0, 10000), rng.uniform(0, 10000)) for _ in range(V)]

    def d2(i, j):
        return (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2

    aristas = set()
    for i in range(1, V):
        j = min(range(i), key=lambda j: d2(i, j))
        aristas.add((j, i))
    for i in range(V):
        cercanos = heapq.nsmallest(3, (j for j in range(V) if j != i),
                                   key=lambda j: d2(i, j))[:2]
        for j in cercanos:
            aristas.add((min(i, j), max(i, j)))
    g = Grafo()
    for v in range(V):
        g.agregar_vertice(v)
    for a, b in sorted(aristas):
        g.agregar_arista(a, b, max(1, round(d2(a, b) ** 0.5)))
    return g


def instancia_ruta(k, semilla, V=None):
    """Instancia lista para probar: (grafo, almacen, entregas) con k entregas.
    El almacen es el vertice 0 y las entregas se eligen al azar."""
    V = V or max(40, 6 * k)
    g = ciudad_aleatoria(V, semilla)
    rng = random.Random(semilla * 7919 + k)
    entregas = rng.sample(range(1, V), k)
    return g, 0, entregas
