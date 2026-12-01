"""
RutaAQP - Avance 2
Planificacion de ruta de reparto con la heuristica del vecino mas cercano
(estrategia voraz) apoyada en Dijkstra.
"""
from grafo import dijkstra, reconstruir_camino, INF


def ruta_vecino_mas_cercano(grafo, almacen, entregas):
    """Devuelve (orden, distancia_total, camino_completo).
    Desde la posicion actual va siempre a la entrega pendiente mas cercana
    y al final regresa al almacen."""
    pendientes = set(entregas)
    actual = almacen
    orden = []
    total = 0
    camino_completo = [almacen]
    while pendientes:
        dist, prev = dijkstra(grafo, actual)
        # eleccion voraz: la entrega pendiente con menor distancia
        siguiente = min(pendientes, key=lambda p: (dist[p], p))
        if dist[siguiente] == INF:
            raise ValueError("La entrega %s no es alcanzable" % siguiente)
        tramo = reconstruir_camino(prev, actual, siguiente)
        camino_completo += tramo[1:]
        total += dist[siguiente]
        orden.append(siguiente)
        pendientes.remove(siguiente)
        actual = siguiente
    # regreso al almacen
    dist, prev = dijkstra(grafo, actual)
    total += dist[almacen]
    camino_completo += reconstruir_camino(prev, actual, almacen)[1:]
    return orden, total, camino_completo
