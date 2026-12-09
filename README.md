# RutaAQP

Optimizador de rutas de reparto para pequeños negocios de Arequipa.
Proyecto final (examen final) del curso **Análisis y Diseño de Algoritmos** – Ingeniería de Software, Universidad La Salle.

**Integrante:** Marcelo Silva Cabrera  
**Docente:** Josue Miguel Flores Parra

## El problema

Un negocio sale del almacén con *k* entregas y debe volver al almacén recorriendo la menor distancia posible. Las calles se modelan como un **grafo ponderado**; elegir el orden de visita es el **problema del viajante (TSP)** sobre las distancias de camino mínimo.

## Algoritmos implementados (todos escritos a mano, sin librerías de grafos)

| Algoritmo | Estrategia | Complejidad | Archivo |
|---|---|---|---|
| Dijkstra con cola de prioridad (`heapq`) | Voraz (Greedy) | O((V+E) log V) | `grafo.py` |
| Dijkstra con arreglo (búsqueda lineal del mínimo) | Voraz (Greedy) | O(V² + E) | `grafo.py` |
| BFS (zonas alcanzables) | Recorrido de grafos | O(V+E) | `grafo.py` |
| Vecino más cercano | Voraz (Greedy), aproximado | O(k²) | `rutas.py` |
| **Held-Karp** | **Programación dinámica**, exacto | O(k²·2ᵏ) | `rutas.py` |
| Fuerza bruta (backtracking) | Enumeración, exacto | O(k!) | `rutas.py` |

Flujo: Dijkstra construye la matriz de distancias mínimas entre almacén y entregas (k+1 corridas) y sobre esa matriz los tres algoritmos de ruta se comparan en resultado y tiempo.

## Archivos

| Archivo | Contenido |
|---|---|
| `grafo.py` | Clase `Grafo` (lista de adyacencia), `bfs_alcanzables`, `dijkstra`, `dijkstra_arreglo`, `reconstruir_camino` |
| `rutas.py` | `matriz_distancias`, `vecino_mas_cercano`, `held_karp`, `fuerza_bruta`, `camino_completo` |
| `datos.py` | Carga de mapas JSON y generadores aleatorios reproducibles (por semilla) |
| `main.py` | Programa principal: resuelve una ruta y compara los algoritmos |
| `experimentos.py` | Pruebas experimentales (tiempos, calidad, escalabilidad) → `resultados/` |
| `test_rutaaqp.py` | 17 pruebas automáticas (`unittest`) |
| `pruebas_manuales.py` | Muestra entrada, esperado y obtenido de 3 pruebas |
| `mapa_arequipa.py`, `datos/arequipa.json` | Mapa de prueba de 10 zonas de Arequipa (distancias referenciales, no reales) |
| `resultados/` | CSV y gráficas generados por `experimentos.py`, y su salida de consola |
| `docs/` | Informe técnico en PDF |

## Cómo ejecutarlo

Requiere **Python 3.8 o superior**. Para el programa, las pruebas y la carga de datos no hacen falta librerías externas. Solo `experimentos.py` usa `matplotlib` para las gráficas (`pip install matplotlib`).

```bash
python main.py                                          # mapa de Arequipa, 9 entregas
python main.py --entregas-lista PA,SA,MI                # solo algunas entregas
python main.py --aleatorio --entregas 10 --semilla 1    # ciudad sintética de prueba
python main.py --datos mi_mapa.json                     # tu propio mapa (formato en datos/arequipa.json)

python -m unittest -v test_rutaaqp                      # 17 pruebas automáticas
python pruebas_manuales.py 3                            # 1, 2 o 3: entrada / esperado / obtenido

python experimentos.py                                  # experimentos completos (~1 a 2 minutos)
python experimentos.py --rapido                         # versión corta para verificar
```

`main.py` limita la fuerza bruta a k ≤ 10 y Held-Karp a k ≤ 18 (por tiempo y memoria).

### Formato del mapa JSON

```json
{
  "nombres": {"AL": "Almacen Cercado", "PA": "Plaza de Armas"},
  "almacen": "AL",
  "entregas": ["PA"],
  "calles": [["AL", "PA", 400]]
}
```
Cada calle es `[origen, destino, metros]` y se puede recorrer en ambos sentidos.

## Resultados (resumen)

Medidos en una ejecución real (`resultados/salida_experimentos.txt`; los tiempos varían entre corridas, la forma de las curvas no):

- **Dijkstra:** con heap es 6× más rápido que con arreglo en un grafo ralo de V=500 y 55× más rápido con V=8000; en grafos densos (E = V(V-1)/4) el heap sigue ganando, pero por poco (1.1× a 1.7×).
- **Rutas:** Held-Karp resuelve k=16 en ~0.85 s, mientras la fuerza bruta ya tarda ~4.3 s con k=10. El vecino más cercano tarda microsegundos, pero en 40 instancias por tamaño queda en promedio entre 2.4 % y 7.5 % por encima del óptimo (hasta 36.6 % en el peor caso observado).

## Historial

- **Avance 2:** Dijkstra, BFS y vecino más cercano con pruebas.
- **Examen final:** Held-Karp, fuerza bruta, Dijkstra con arreglo, carga de datos, generadores, experimentos y análisis de complejidad.
