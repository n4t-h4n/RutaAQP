"""Demostracion del avance 2 de RutaAQP."""
from grafo import dijkstra, reconstruir_camino, bfs_alcanzables
from rutas import ruta_vecino_mas_cercano
from mapa_arequipa import construir_mapa, NOMBRES

g = construir_mapa()
origen = "AL"

print("=== RutaAQP - Avance 2 ===")
print("Origen: %s (%s)" % (origen, NOMBRES[origen]))
print()
print("--- Distancias minimas con Dijkstra ---")
dist, prev = dijkstra(g, origen)
for v in sorted(dist, key=lambda x: dist[x]):
    camino = " -> ".join(reconstruir_camino(prev, origen, v))
    print("%-3s %-16s %5d m   %s" % (v, NOMBRES[v], dist[v], camino))

print()
print("--- Ruta de reparto (vecino mas cercano) ---")
entregas = ["PA", "SA", "MI"]
orden, total, camino = ruta_vecino_mas_cercano(g, origen, entregas)
print("Entregas:", entregas)
print("Orden de visita:", " -> ".join([origen] + orden + [origen]))
print("Camino completo:", " -> ".join(camino))
print("Distancia total: %d m" % total)

print()
print("--- Verificacion de conectividad con BFS ---")
g2 = construir_mapa(con_zona_aislada=True)
alcanzables = bfs_alcanzables(g2, origen)
no_alc = sorted(set(g2.vertices()) - alcanzables)
print("Vertices alcanzables desde %s: %d de %d" % (origen, len(alcanzables), len(g2.vertices())))
print("No alcanzables:", no_alc if no_alc else "ninguno")
