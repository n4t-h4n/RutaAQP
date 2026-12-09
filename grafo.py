"""
RutaAQP - Examen final
Modulo grafo: grafo ponderado no dirigido (lista de adyacencia) y algoritmos
BFS, Dijkstra con cola de prioridad y Dijkstra con arreglo (variante O(V^2)).
"""
import heapq
from collections import deque

INF = float("inf")


class Grafo:
    """Grafo ponderado no dirigido representado con lista de adyacencia."""

    def __init__(self):
        # vertice -> lista de (vecino, distancia_en_metros)
        self.ady = {}

    def agregar_vertice(self, v):
        self.ady.setdefault(v, [])

    def agregar_arista(self, u, v, peso):
        if peso < 0:
            raise ValueError("Dijkstra requiere distancias no negativas")
        self.agregar_vertice(u)
        self.agregar_vertice(v)
        # no dirigido: la calle se puede recorrer en ambos sentidos
        self.ady[u].append((v, peso))
        self.ady[v].append((u, peso))

    def vertices(self):
        return list(self.ady)

    def num_aristas(self):
        # cada arista se guarda dos veces (u->v y v->u)
        return sum(len(vs) for vs in self.ady.values()) // 2


def bfs_alcanzables(grafo, origen):
    """BFS: devuelve el conjunto de vertices alcanzables desde 'origen'.
    Complejidad O(V + E)."""
    visitados = {origen}
    cola = deque([origen])
    while cola:
        u = cola.popleft()
        for v, _ in grafo.ady[u]:
            if v not in visitados:
                visitados.add(v)
                cola.append(v)
    return visitados


def dijkstra(grafo, origen):
    """Dijkstra con cola de prioridad (heapq).
    Devuelve (dist, prev):
      dist[v] = distancia minima de origen a v (INF si no es alcanzable)
      prev[v] = vertice anterior a v en el camino minimo (None si no hay)
    Complejidad O((V + E) log V)."""
    dist = {v: INF for v in grafo.ady}
    prev = {v: None for v in grafo.ady}
    dist[origen] = 0
    heap = [(0, origen)]          # (distancia acumulada, vertice)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:           # entrada desactualizada: ya hay algo mejor
            continue
        for v, w in grafo.ady[u]:
            nd = d + w            # decision voraz: se relaja con el menor d
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def dijkstra_arreglo(grafo, origen):
    """Dijkstra SIN cola de prioridad: en cada paso busca el vertice no
    visitado de menor distancia recorriendo todos (busqueda lineal).
    Misma salida que dijkstra(). Complejidad O(V^2 + E): no depende de E para
    elegir el minimo, por eso compite bien en grafos densos."""
    dist = {v: INF for v in grafo.ady}
    prev = {v: None for v in grafo.ady}
    dist[origen] = 0
    pendientes = set(grafo.ady)       # vertices aun no cerrados
    while pendientes:
        # eleccion voraz por busqueda lineal: O(V) en cada una de las V vueltas
        u = min(pendientes, key=dist.__getitem__)
        if dist[u] == INF:            # el resto no es alcanzable
            break
        pendientes.remove(u)
        for v, w in grafo.ady[u]:
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
    return dist, prev


def reconstruir_camino(prev, origen, destino):
    """Reconstruye la lista de vertices origen -> destino (o [] si no hay)."""
    camino = []
    v = destino
    while v is not None:
        camino.append(v)
        v = prev[v]
    camino.reverse()
    return camino if camino and camino[0] == origen else []
