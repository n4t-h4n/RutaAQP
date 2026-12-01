"""Muestra entrada, resultado esperado y resultado obtenido de las 2 pruebas principales."""
import sys
from grafo import dijkstra, reconstruir_camino
from mapa_arequipa import construir_mapa
from test_rutaaqp import grafo_clasico


def mostrar(titulo, entrada, origen, esperado, g, destino, camino_esp):
    dist, prev = dijkstra(g, origen)
    ok = dist == esperado and reconstruir_camino(prev, origen, destino) == camino_esp
    print("=== %s ===" % titulo)
    print("Entrada (aristas):", entrada)
    print("Origen:", origen)
    print("Esperado :", esperado)
    print("Obtenido :", dist)
    print("Camino a %s -> esperado: %s | obtenido: %s" % (
        destino, camino_esp, reconstruir_camino(prev, origen, destino)))
    print("Resultado:", "CORRECTO" if ok else "INCORRECTO")
    print()
    return ok


which = sys.argv[1] if len(sys.argv) > 1 else "todas"
a = True
b = True
if which in ("1", "todas"):
  a = mostrar("PRUEBA 1: grafo de 6 vertices",
            "A-B 7, A-C 9, A-F 14, B-C 10, B-D 15, C-D 11, C-F 2, D-E 6, E-F 9", "A",
            {"A": 0, "B": 7, "C": 9, "D": 20, "E": 20, "F": 11}, grafo_clasico(), "E",
            ["A", "C", "F", "E"])
if which in ("2", "todas"):
  b = mostrar("PRUEBA 2: mapa de 10 zonas de Arequipa (m)",
            "15 calles de mapa_arequipa.py", "AL",
            {"AL": 0, "PA": 400, "UM": 900, "SA": 1500, "YA": 1700, "BU": 2600,
             "MI": 2700, "CA": 3500, "MM": 4000, "PC": 4700}, construir_mapa(), "PC",
            ["AL", "PA", "SA", "MI", "PC"])
sys.exit(0 if a and b else 1)
