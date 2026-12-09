"""
RutaAQP - Examen final
Programa principal: resuelve una ruta de reparto con los tres algoritmos y
compara resultado y tiempo.

Uso:
  python main.py                                   # mapa de Arequipa (datos/arequipa.json)
  python main.py --datos mi_mapa.json              # tu propio mapa en JSON
  python main.py --aleatorio --entregas 10 --semilla 1   # ciudad sintetica
  python main.py --entregas-lista PA,SA,MI         # solo esas entregas del mapa cargado
"""
import argparse
import time

from datos import cargar_json, instancia_ruta
from grafo import bfs_alcanzables
from rutas import (matriz_distancias, vecino_mas_cercano, held_karp,
                   fuerza_bruta, camino_completo)

MAX_FUERZA_BRUTA = 10     # 10! = 3.6 millones de ordenes: ya tarda segundos
MAX_HELD_KARP = 18        # 2^18 * 18 estados: memoria y tiempo aun razonables


def cronometrar(f, *args):
    t0 = time.perf_counter()
    r = f(*args)
    return r, (time.perf_counter() - t0) * 1000


def main():
    ap = argparse.ArgumentParser(description="RutaAQP: ruta de reparto optima")
    ap.add_argument("--datos", default="datos/arequipa.json", help="archivo JSON del mapa")
    ap.add_argument("--aleatorio", action="store_true", help="usar una ciudad sintetica")
    ap.add_argument("--entregas", type=int, default=8, help="cantidad de entregas (modo aleatorio)")
    ap.add_argument("--semilla", type=int, default=1, help="semilla (modo aleatorio)")
    ap.add_argument("--entregas-lista", help="entregas separadas por coma (modo JSON)")
    a = ap.parse_args()

    if a.aleatorio:
        grafo, almacen, entregas = instancia_ruta(a.entregas, a.semilla)
        nombres = {}
        origen = "ciudad sintetica, semilla %d" % a.semilla
    else:
        grafo, nombres, almacen, entregas = cargar_json(a.datos)
        if a.entregas_lista:
            entregas = a.entregas_lista.split(",")
        origen = a.datos
    nombre = lambda v: nombres.get(v, str(v))

    print("=== RutaAQP: ruta de reparto ===")
    print("Mapa: %s  (%d vertices, %d calles)" % (origen, len(grafo.vertices()), grafo.num_aristas()))
    print("Almacen: %s | Entregas (%d): %s" % (nombre(almacen), len(entregas),
                                               ", ".join(nombre(e) for e in entregas)))

    # 1) validacion con BFS: todo punto debe poder alcanzarse desde el almacen
    alcanzables = bfs_alcanzables(grafo, almacen)
    aislados = [e for e in entregas if e not in alcanzables]
    if aislados:
        print("ERROR: no son alcanzables desde el almacen:", aislados)
        return

    # 2) matriz de distancias minimas (Dijkstra desde cada punto de interes)
    (nodos, D, prevs), t_mat = cronometrar(matriz_distancias, grafo, almacen, entregas)
    print("\nMatriz de distancias (k+1 corridas de Dijkstra): %.2f ms" % t_mat)

    # 3) los algoritmos de ordenamiento de la ruta
    k = len(entregas)
    resultados = []
    (orden, costo), t = cronometrar(vecino_mas_cercano, D)
    resultados.append(("Vecino mas cercano (Greedy)", orden, costo, t))
    if k <= MAX_HELD_KARP:
        (orden, costo), t = cronometrar(held_karp, D)
        resultados.append(("Held-Karp (Prog. Dinamica)", orden, costo, t))
    else:
        print("Held-Karp omitido: k=%d > %d" % (k, MAX_HELD_KARP))
    if k <= MAX_FUERZA_BRUTA:
        (orden, costo), t = cronometrar(fuerza_bruta, D)
        resultados.append(("Fuerza bruta (k!)", orden, costo, t))
    else:
        print("Fuerza bruta omitida: k=%d > %d" % (k, MAX_FUERZA_BRUTA))

    optimo = min(r[2] for r in resultados if "Greedy" not in r[0]) if len(resultados) > 1 else None
    print("\n%-30s %12s %10s %12s" % ("Algoritmo", "Distancia m", "vs optimo", "Tiempo ms"))
    for nom, orden, costo, t in resultados:
        gap = "%+.1f%%" % (100.0 * (costo - optimo) / optimo) if optimo else "-"
        print("%-30s %12d %10s %12.3f" % (nom, costo, gap, t))

    print()
    for nom, orden, costo, t in resultados:
        print("%s:" % nom)
        print("  orden:", " -> ".join([nombre(almacen)] + [nombre(nodos[i]) for i in orden] + [nombre(almacen)]))
    mejor = min(resultados, key=lambda r: (r[2], "Greedy" in r[0]))   # en empate se muestra la exacta
    print("\nRecorrido calle por calle de la mejor ruta (%s, %d m):" % (mejor[0], mejor[2]))
    print("  " + " -> ".join(str(v) for v in camino_completo(nodos, prevs, mejor[1])))


if __name__ == "__main__":
    main()
