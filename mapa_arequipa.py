"""Mapa de prueba (simplificado y referencial) de zonas de Arequipa.
Las distancias son datos de prueba en metros, no mediciones reales."""
from grafo import Grafo

NOMBRES = {
    "AL": "Almacen Cercado", "PA": "Plaza de Armas", "UM": "Umacollo",
    "YA": "Yanahuara", "CA": "Cayma", "SA": "Selva Alegre",
    "MI": "Miraflores", "MM": "Mariano Melgar", "PC": "Paucarpata",
    "BU": "Bustamante", "ZZ": "Zona sin conexion",
}

CALLES = [
    ("AL", "PA", 400), ("AL", "UM", 900), ("PA", "YA", 1500), ("PA", "SA", 1100),
    ("PA", "MI", 2400), ("PA", "UM", 1300), ("UM", "YA", 800), ("YA", "CA", 1800),
    ("UM", "BU", 1700), ("SA", "MI", 1200), ("SA", "MM", 2800), ("MI", "MM", 1300),
    ("MI", "PC", 2000), ("BU", "PC", 2800), ("MM", "PC", 1600),
]


def construir_mapa(con_zona_aislada=False):
    g = Grafo()
    for u, v, w in CALLES:
        g.agregar_arista(u, v, w)
    if con_zona_aislada:
        g.agregar_vertice("ZZ")
    return g
