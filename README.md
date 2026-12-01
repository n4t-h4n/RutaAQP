# RutaAQP

Optimizador de rutas de reparto para pequeños negocios de Arequipa.
Proyecto del curso **Análisis y Diseño de Algoritmos** – Avance 2 (Actividad 10).

**Integrante:** Marcelo Silva Cabrera

## Qué hace

RutaAQP modela las calles como un grafo ponderado no dirigido y calcula:

- **Dijkstra** (estrategia voraz, cola de prioridad con `heapq`): distancias mínimas desde el almacén a cada zona y el camino calle por calle.
- **BFS**: qué zonas son alcanzables desde el almacén (detecta zonas aisladas).
- **Vecino más cercano** (heurística voraz apoyada en Dijkstra): orden de visita de las entregas del día, con regreso al almacén.

El mapa de `mapa_arequipa.py` es de prueba: 10 zonas de Arequipa con distancias referenciales en metros, no mediciones reales.

## Archivos

| Archivo | Contenido |
|---|---|
| `grafo.py` | Clase `Grafo`, `dijkstra`, `reconstruir_camino`, `bfs_alcanzables` |
| `rutas.py` | `ruta_vecino_mas_cercano` |
| `mapa_arequipa.py` | Mapa de prueba de 10 zonas |
| `main.py` | Demostración completa |
| `test_rutaaqp.py` | 6 pruebas automáticas con `unittest` |
| `pruebas_manuales.py` | Muestra entrada, esperado y obtenido de las pruebas 1 y 2 |

## Cómo ejecutarlo

Requiere Python 3 (sin librerías externas). Desde esta carpeta:

```bash
python main.py                       # demostración
python -m unittest -v test_rutaaqp   # las 6 pruebas
python pruebas_manuales.py 1         # prueba 1: grafo de 6 vértices
python pruebas_manuales.py 2         # prueba 2: mapa de Arequipa
```

## Pendiente

Mochila 0/1 y Held-Karp (programación dinámica), comparación ruta voraz vs. óptima, carga de datos desde CSV/JSON y visualización de la ruta.
