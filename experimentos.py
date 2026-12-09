"""
RutaAQP - Examen final
Pruebas experimentales. Ejecuta los algoritmos con distintos tamanos de entrada,
mide tiempos reales y guarda los resultados en resultados/*.csv y *.png.

  python experimentos.py            # corrida completa (~1-2 minutos)
  python experimentos.py --rapido   # tamanos pequenos, para verificar que funciona

Experimentos:
  E1  Dijkstra con heap vs Dijkstra con arreglo, en grafos ralos y densos.
  E2  Tiempo de Greedy vs Held-Karp vs Fuerza bruta al crecer k (entregas).
  E3  Calidad del vecino mas cercano frente al optimo (muchas instancias).
  E4  Escalabilidad del vecino mas cercano para k grande.
Todas las cifras salen de ejecuciones reales; las instancias se generan con
semillas fijas, asi que los datos son reproducibles (los tiempos dependen del
equipo).
"""
import argparse
import csv
import math
import os
import platform
import statistics
import sys
import time

from datos import grafo_aleatorio, instancia_ruta
from grafo import dijkstra, dijkstra_arreglo
from rutas import matriz_distancias, vecino_mas_cercano, held_karp, fuerza_bruta

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "resultados")


def medir(f, *args, repeticiones=1):
    """Devuelve (resultado, mejor tiempo en ms). Se toma el MINIMO de las
    repeticiones: es la medida menos afectada por otros procesos del equipo."""
    mejor, res = float("inf"), None
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        res = f(*args)
        mejor = min(mejor, time.perf_counter() - t0)
    return res, mejor * 1000


def guardar_csv(nombre, encabezado, filas):
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(encabezado)
        w.writerows(filas)
    return ruta


def pendiente_loglog(xs, ys):
    """Pendiente de la recta log(y) = a*log(x) + b (minimos cuadrados).
    Si t ~ n^p, la pendiente estimada es p: sirve para comparar con la teoria."""
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = statistics.mean(lx), statistics.mean(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


# ------------------------------------------------------------------- E1
def e1_dijkstra(rapido):
    ralo = [250, 500, 1000, 2000] if rapido else [500, 1000, 2000, 4000, 8000]
    denso = [50, 100, 200] if rapido else [100, 200, 400, 800]
    reps = 3 if rapido else 5
    filas = []
    print("\n=== E1: Dijkstra con heap vs con arreglo ===")
    print("%-6s %6s %8s %12s %12s %10s" % ("tipo", "V", "E", "heap ms", "arreglo ms", "arr/heap"))
    for tipo, tamanos in (("ralo", ralo), ("denso", denso)):
        for V in tamanos:
            E = 3 * V if tipo == "ralo" else V * (V - 1) // 4      # 50% de las aristas posibles
            g = grafo_aleatorio(V, E, semilla=V)
            (d1, _), t_heap = medir(dijkstra, g, 0, repeticiones=reps)
            (d2, _), t_arr = medir(dijkstra_arreglo, g, 0, repeticiones=reps)
            assert d1 == d2, "Los dos Dijkstra deben dar las mismas distancias"
            filas.append([tipo, V, E, round(t_heap, 3), round(t_arr, 3), round(t_arr / t_heap, 2)])
            print("%-6s %6d %8d %12.3f %12.3f %10.2f" % (tipo, V, E, t_heap, t_arr, t_arr / t_heap))
    guardar_csv("e1_dijkstra.csv", ["tipo", "V", "E", "heap_ms", "arreglo_ms", "arreglo_sobre_heap"], filas)
    return filas


# ------------------------------------------------------------------- E2
def e2_tiempos_rutas(rapido):
    ks = list(range(4, 13 if rapido else 17))
    max_bruta = 8 if rapido else 10
    filas = []
    print("\n=== E2: tiempo de los algoritmos de ruta segun k ===")
    print("%3s %12s %12s %14s %10s %10s" % ("k", "greedy ms", "held-karp ms", "fuerza bruta ms", "greedy m", "optimo m"))
    for k in ks:
        g, a, e = instancia_ruta(k, semilla=100 + k)
        _, D, _ = matriz_distancias(g, a, e)
        (_, c_nn), t_nn = medir(vecino_mas_cercano, D, repeticiones=20)
        (_, c_hk), t_hk = medir(held_karp, D, repeticiones=3 if k <= 14 else 1)
        if k <= max_bruta:
            (_, c_fb), t_fb = medir(fuerza_bruta, D, repeticiones=1)
            assert c_fb == c_hk, "Held-Karp debe igualar a la fuerza bruta"
        else:
            t_fb = ""
        assert c_nn >= c_hk
        filas.append([k, round(t_nn, 4), round(t_hk, 3), round(t_fb, 3) if t_fb != "" else "", c_nn, c_hk])
        print("%3d %12.4f %12.3f %14s %10d %10d" % (k, t_nn, t_hk, "%.3f" % t_fb if t_fb != "" else "-", c_nn, c_hk))
    guardar_csv("e2_tiempos_rutas.csv",
                ["k", "greedy_ms", "heldkarp_ms", "fuerzabruta_ms", "costo_greedy_m", "costo_optimo_m"], filas)
    return filas


# ------------------------------------------------------------------- E3
def e3_calidad(rapido):
    ks = [5, 8, 10] if rapido else [5, 8, 10, 12, 14]
    n_inst = 10 if rapido else 40
    filas, detalle = [], []
    print("\n=== E3: calidad del vecino mas cercano (%d instancias por k) ===" % n_inst)
    print("%3s %10s %10s %10s %14s" % ("k", "gap medio", "gap max", "gap mediana", "% optimo exacto"))
    for k in ks:
        gaps = []
        for semilla in range(1, n_inst + 1):
            g, a, e = instancia_ruta(k, semilla)
            _, D, _ = matriz_distancias(g, a, e)
            c_nn = vecino_mas_cercano(D)[1]
            c_hk = held_karp(D)[1]
            gaps.append(100.0 * (c_nn - c_hk) / c_hk)
            detalle.append([k, semilla, c_nn, c_hk, round(gaps[-1], 3)])
        exactas = 100.0 * sum(1 for x in gaps if x == 0) / len(gaps)
        filas.append([k, n_inst, round(statistics.mean(gaps), 2), round(statistics.median(gaps), 2),
                      round(max(gaps), 2), round(exactas, 1)])
        print("%3d %9.2f%% %9.2f%% %9.2f%% %13.1f%%" % (k, filas[-1][2], filas[-1][4], filas[-1][3], exactas))
    guardar_csv("e3_calidad_resumen.csv",
                ["k", "instancias", "gap_medio_pct", "gap_mediana_pct", "gap_max_pct", "pct_optimo"], filas)
    guardar_csv("e3_calidad_detalle.csv", ["k", "semilla", "costo_greedy_m", "costo_optimo_m", "gap_pct"], detalle)
    return filas


# ------------------------------------------------------------------- E4
def e4_escalabilidad(rapido):
    V = 300 if rapido else 1000
    ks = [25, 50, 100] if rapido else [25, 50, 100, 200, 400, 800]
    filas = []
    print("\n=== E4: vecino mas cercano con k grande (ciudad de %d vertices) ===" % V)
    print("%5s %16s %16s" % ("k", "matriz D (ms)", "seleccion NN (ms)"))
    for k in ks:
        g, a, e = instancia_ruta(k, semilla=7, V=V)
        (_, D, _), t_mat = medir(matriz_distancias, g, a, e)
        _, t_nn = medir(vecino_mas_cercano, D, repeticiones=3)
        filas.append([k, V, round(t_mat, 2), round(t_nn, 3)])
        print("%5d %16.2f %16.3f" % (k, t_mat, t_nn))
    guardar_csv("e4_escalabilidad_nn.csv", ["k", "V", "matriz_ms", "seleccion_nn_ms"], filas)
    return filas


# ---------------------------------------------------------------- graficas
def graficar(e1, e2, e3, e4):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})

    # E1: dos paneles (ralo / denso)
    fig, ejes = plt.subplots(1, 2, figsize=(9, 3.4))
    for ax, tipo in zip(ejes, ("ralo", "denso")):
        f = [r for r in e1 if r[0] == tipo]
        ax.plot([r[1] for r in f], [r[3] for r in f], "o-", color="black", label="Dijkstra con heap")
        ax.plot([r[1] for r in f], [r[4] for r in f], "s--", color="gray", label="Dijkstra con arreglo")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_title("Grafo %s (E = %s)" % (tipo, "3V" if tipo == "ralo" else "V(V-1)/4"))
        ax.set_xlabel("V (vertices)"); ax.set_ylabel("tiempo (ms)"); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "grafica_e1_dijkstra.png"), dpi=170); plt.close(fig)

    # E2: tiempos de rutas (escala log en y)
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ks = [r[0] for r in e2]
    ax.plot(ks, [r[1] for r in e2], "^-", color="gray", label="Vecino mas cercano (Greedy)")
    ax.plot(ks, [r[2] for r in e2], "o-", color="black", label="Held-Karp (Prog. Dinamica)")
    fb = [r for r in e2 if r[3] != ""]
    ax.plot([r[0] for r in fb], [r[3] for r in fb], "s--", color="black", mfc="white", label="Fuerza bruta")
    ax.set_yscale("log"); ax.set_xlabel("k (numero de entregas)"); ax.set_ylabel("tiempo (ms, escala log)")
    ax.set_title("Tiempo de ejecucion segun el numero de entregas"); ax.legend(loc="lower right")
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "grafica_e2_tiempos.png"), dpi=170); plt.close(fig)

    # E3: gap del vecino mas cercano
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    ax.bar([str(r[0]) for r in e3], [r[2] for r in e3], color="lightgray", edgecolor="black", label="gap medio")
    ax.plot([str(r[0]) for r in e3], [r[4] for r in e3], "ko--", label="gap maximo")
    ax.set_xlabel("k (numero de entregas)"); ax.set_ylabel("exceso sobre el optimo (%)")
    ax.set_title("Vecino mas cercano: distancia extra respecto al optimo"); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "grafica_e3_calidad.png"), dpi=170); plt.close(fig)

    # E4: matriz vs seleccion
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.plot([r[0] for r in e4], [r[2] for r in e4], "o-", color="black", label="construir matriz D (k+1 Dijkstra)")
    ax.plot([r[0] for r in e4], [r[3] for r in e4], "s--", color="gray", label="seleccion del vecino mas cercano")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("k (entregas)"); ax.set_ylabel("tiempo (ms)")
    ax.set_title("Donde se va el tiempo cuando k crece"); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(SALIDA, "grafica_e4_escalabilidad.png"), dpi=170); plt.close(fig)


def analisis_pendientes(e1, e2, e4):
    """Compara teoria vs experimento mediante la pendiente log-log."""
    print("\n=== Pendientes log-log (exponente p en t ~ n^p) ===")
    res = []
    for tipo in ("ralo", "denso"):
        f = [r for r in e1 if r[0] == tipo]
        for nombre, col in (("Dijkstra heap", 3), ("Dijkstra arreglo", 4)):
            p = pendiente_loglog([r[1] for r in f], [r[col] for r in f])
            res.append(["E1 %s (%s) en V" % (nombre, tipo), round(p, 2)])
    k_hk = [r for r in e2 if r[0] >= 8]
    # Held-Karp es exponencial: se estima la razon media t(k+1)/t(k)
    razones = [k_hk[i + 1][2] / k_hk[i][2] for i in range(len(k_hk) - 1)]
    res.append(["E2 Held-Karp razon t(k+1)/t(k), k>=8 (teoria ~2.1-2.4)", round(statistics.mean(razones), 2)])
    fb = [r for r in e2 if r[3] != "" and r[0] >= 6]
    rz = [fb[i + 1][3] / fb[i][3] for i in range(len(fb) - 1)]
    res.append(["E2 Fuerza bruta razon t(k+1)/t(k) (teoria ~k+1)", round(statistics.mean(rz), 2)])
    res.append(["E4 matriz D en k (teoria 1)", round(pendiente_loglog([r[0] for r in e4], [r[2] for r in e4]), 2)])
    res.append(["E4 seleccion NN en k (teoria 2)", round(pendiente_loglog([r[0] for r in e4[1:]], [r[3] for r in e4[1:]]), 2)])
    for n, v in res:
        print("%-62s %s" % (n, v))
    guardar_csv("pendientes.csv", ["medida", "valor"], res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true")
    a = ap.parse_args()
    os.makedirs(SALIDA, exist_ok=True)
    with open(os.path.join(SALIDA, "entorno.txt"), "w", encoding="utf-8") as f:
        f.write("Python %s\nSistema: %s %s\nProcesador: %s\nModo: %s\n" % (
            sys.version.split()[0], platform.system(), platform.release(), platform.processor(),
            "rapido" if a.rapido else "completo"))
    e1 = e1_dijkstra(a.rapido)
    e2 = e2_tiempos_rutas(a.rapido)
    e3 = e3_calidad(a.rapido)
    e4 = e4_escalabilidad(a.rapido)
    analisis_pendientes(e1, e2, e4)
    graficar(e1, e2, e3, e4)
    print("\nListo: CSV y graficas en", SALIDA)


if __name__ == "__main__":
    main()
