"""
RutaAQP - Examen final
Planificacion de la ruta de reparto: dado un almacen y k entregas, encontrar el
orden de visita (ruta cerrada que vuelve al almacen) de menor distancia.

Es el problema del viajante (TSP) sobre las distancias de camino minimo entre
los puntos de interes. Se implementan tres formas de resolverlo:

  * vecino_mas_cercano -> Greedy (voraz)              O(k^2)        aproximado
  * held_karp          -> Programacion Dinamica       O(k^2 * 2^k)  exacto
  * fuerza_bruta       -> Enumeracion de permutaciones O(k!)        exacto

Todas trabajan sobre la misma matriz de distancias D, construida con Dijkstra.
Convencion: el indice 0 de D es el almacen; los indices 1..k son las entregas.
"""
from grafo import dijkstra, reconstruir_camino, INF


# ---------------------------------------------------------------- matriz D ---
def matriz_distancias(grafo, almacen, entregas):
    """Construye D con k+1 corridas de Dijkstra (una por punto de interes).
    Devuelve (nodos, D, prevs):
      nodos[i]  = nombre del vertice con indice i (nodos[0] = almacen)
      D[i][j]   = distancia minima de nodos[i] a nodos[j]
      prevs[i]  = arreglo 'prev' de Dijkstra desde nodos[i] (para dibujar caminos)
    Complejidad O(k * (V + E) log V)."""
    nodos = [almacen] + list(entregas)
    if len(set(nodos)) != len(nodos):
        raise ValueError("Las entregas deben ser distintas entre si y del almacen")
    D = []
    prevs = []
    for u in nodos:
        dist, prev = dijkstra(grafo, u)
        fila = [dist[v] for v in nodos]
        if INF in fila:
            malo = nodos[fila.index(INF)]
            raise ValueError("El punto %s no es alcanzable desde %s" % (malo, u))
        D.append(fila)
        prevs.append(prev)
    return nodos, D, prevs


def costo_ruta(D, orden):
    """Costo del ciclo almacen -> orden[0] -> ... -> orden[-1] -> almacen.
    'orden' usa indices 1..k de D."""
    total, actual = 0, 0
    for i in orden:
        total += D[actual][i]
        actual = i
    return total + D[actual][0]


# ------------------------------------------------- 1) Greedy: vecino mas cercano
def vecino_mas_cercano(D):
    """Desde la posicion actual va siempre a la entrega pendiente mas cercana.
    Devuelve (orden, costo). Complejidad O(k^2): k pasos y en cada uno se
    recorren hasta k candidatas. No garantiza el optimo."""
    k = len(D) - 1
    pendientes = set(range(1, k + 1))
    actual, orden = 0, []
    while pendientes:
        # decision voraz: minimo local; empate -> menor indice (resultado estable)
        siguiente = min(pendientes, key=lambda j: (D[actual][j], j))
        orden.append(siguiente)
        pendientes.remove(siguiente)
        actual = siguiente
    return orden, costo_ruta(D, orden)


# ---------------------------------------------- 2) Programacion Dinamica: Held-Karp
def held_karp(D):
    """Solucion EXACTA del TSP por programacion dinamica (Held-Karp).

    Subproblema: dp[S][j] = costo minimo de salir del almacen, visitar
    exactamente las entregas del conjunto S y terminar en la entrega j (j en S).
    S se codifica como mascara de bits: el bit (i-1) esta encendido si la
    entrega i pertenece a S.
    Recurrencia:  dp[S][j] = min sobre i en S, i != j, de dp[S sin j][i] + D[i][j]
    Caso base:    dp[{j}][j] = D[0][j]
    Respuesta:    min sobre j de dp[todas][j] + D[j][0]
    Complejidad: 2^k * k estados y k transiciones cada uno -> O(k^2 * 2^k).
    Memoria: O(k * 2^k)."""
    k = len(D) - 1
    if k == 0:
        return [], 0
    N = 1 << k
    dp = [[INF] * k for _ in range(N)]
    padre = [[-1] * k for _ in range(N)]     # para reconstruir el orden
    for j in range(k):
        dp[1 << j][j] = D[0][j + 1]
    for S in range(1, N):
        for j in range(k):
            actual = dp[S][j]
            if actual == INF:                # j no esta en S (o S inalcanzable)
                continue
            for t in range(k):               # intentar extender la ruta hacia t
                if S >> t & 1:
                    continue
                nuevo = S | (1 << t)
                c = actual + D[j + 1][t + 1]
                if c < dp[nuevo][t]:
                    dp[nuevo][t] = c
                    padre[nuevo][t] = j
    todas = N - 1
    mejor, fin = INF, -1
    for j in range(k):
        c = dp[todas][j] + D[j + 1][0]
        if c < mejor:
            mejor, fin = c, j
    # reconstruccion: se retrocede por 'padre' desde (todas, fin)
    orden, S, j = [], todas, fin
    while j != -1:
        orden.append(j + 1)
        anterior = padre[S][j]
        S ^= 1 << j
        j = anterior
    orden.reverse()
    return orden, mejor


# --------------------------------------------------------- 3) Fuerza bruta
def fuerza_bruta(D):
    """Prueba TODAS las k! ordenes posibles y se queda con la de menor costo
    (backtracking sin poda). Sirve de referencia para validar Held-Karp.
    Complejidad O(k!)."""
    k = len(D) - 1
    if k == 0:
        return [], 0
    mejor = [INF, None]
    usado = [False] * (k + 1)
    orden = []

    def explorar(actual, costo):
        if len(orden) == k:
            total = costo + D[actual][0]
            if total < mejor[0]:
                mejor[0], mejor[1] = total, orden[:]
            return
        for j in range(1, k + 1):
            if not usado[j]:
                usado[j] = True
                orden.append(j)
                explorar(j, costo + D[actual][j])
                orden.pop()
                usado[j] = False

    explorar(0, 0)
    return mejor[1], mejor[0]


# ---------------------------------------- recorrido calle por calle (para mostrar)
def camino_completo(nodos, prevs, orden):
    """Expande el orden de entregas al camino vertice por vertice usando los
    'prev' de Dijkstra. Devuelve la lista de vertices del recorrido completo."""
    paradas = [0] + list(orden) + [0]
    camino = [nodos[0]]
    for a, b in zip(paradas, paradas[1:]):
        tramo = reconstruir_camino(prevs[a], nodos[a], nodos[b])
        camino += tramo[1:]
    return camino


# ------------------------------------------------ compatibilidad con Avance 2
def ruta_vecino_mas_cercano(grafo, almacen, entregas):
    """Interfaz del Avance 2: devuelve (orden, distancia_total, camino_completo).
    Ahora se apoya en matriz_distancias + vecino_mas_cercano."""
    nodos, D, prevs = matriz_distancias(grafo, almacen, entregas)
    orden, total = vecino_mas_cercano(D)
    return [nodos[i] for i in orden], total, camino_completo(nodos, prevs, orden)
