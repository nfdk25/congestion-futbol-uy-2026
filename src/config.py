"""Configuración del proyecto: rutas, umbrales y geografía de las sedes CONMEBOL."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"

SEASON = 2026

# Clasificación del intervalo entre partidos (días calendario entre una fecha y la siguiente).
# Convención del proyecto, basada en la estructura MD+1 ... MD-1 del microciclo:
#   <=3 días : "Recuperar y jugar"   -> MD+1 (recuperación) y MD-1 (activación). Sin día de carga.
#   4-5 días : "Microciclo corto"    -> cabe como máximo un estímulo (MD-3/MD-2), pegado a la recuperación.
#   >=6 días : "Microciclo completo" -> hay lugar para días de carga (MD-4 / MD-3) y descanso.
MICROCYCLE_BINS = [0, 3, 5, 1000]
MICROCYCLE_LABELS = ["Recuperar y jugar (≤3 d)", "Microciclo corto (4-5 d)", "Microciclo completo (≥6 d)"]

# Umbral de "minutos plenos" para un jugador en un partido (proxy de titular que completa la mayor parte).
FULL_MINUTES = 60

# Clubes con minutos por jugador descargados (los más exigidos por calendario + los dos grandes).
PLAYER_CLUBS = ["Torque", "Juventud–LP", "Peñarol", "Nacional"]

# Sede de referencia (Montevideo) y sedes de visitante en copas CONMEBOL 2026.
# lat, lon (grados) y altitud aproximada del estadio (m s. n. m.).
MONTEVIDEO = (-34.90, -56.16, 43)
AWAY_VENUES = {
    "Ind. Medellín": ("Medellín", 6.25, -75.56, 1495),
    "Santa Fe": ("Bogotá", 4.61, -74.08, 2640),
    "Millonarios": ("Bogotá", 4.61, -74.08, 2640),
    "Platense": ("Buenos Aires", -34.54, -58.48, 25),
    "Dep. Riestra": ("Buenos Aires", -34.66, -58.44, 25),
    "Tigre": ("Buenos Aires", -34.45, -58.56, 10),
    "Corinthians": ("São Paulo", -23.55, -46.47, 760),
    "São Paulo": ("São Paulo", -23.60, -46.72, 760),
    "Grêmio": ("Porto Alegre", -29.97, -51.19, 10),
    "Palestino": ("Santiago", -33.53, -70.66, 570),
    "O'Higgins": ("Rancagua", -34.17, -70.74, 500),
    "Coquimbo Unido": ("Coquimbo", -29.95, -71.34, 30),
    "Cienciano": ("Cusco", -13.53, -71.97, 3399),
    "Universitario": ("Lima", -12.06, -76.94, 150),
    "Atlético Mineiro": ("Belo Horizonte", -19.92, -43.94, 852),
    "Univ Católica": ("Quito", -0.18, -78.47, 2850),
    "Guaraní": ("Asunción", -25.29, -57.60, 90),
    "Puerto Cabello": ("Puerto Cabello", 10.47, -68.01, 5),
    "Deportes Tolima": ("Ibagué", 4.44, -75.23, 1285),
}

# Paleta. El tipo de microciclo es ordinal (menos a más descanso): rampa secuencial de un solo tono,
# oscuro = descanso corto. Validada con el validador CVD (ΔE adyacente 22,5 protan, 23,2 normal).
COLORS = {
    "Recuperar y jugar (≤3 d)": "#7A2416",
    "Microciclo corto (4-5 d)": "#D0623A",
    "Microciclo completo (≥6 d)": "#F0B48C",
}
HIGHLIGHT = "#257de0"      # Torque / serie destacada
MUTED = "#B9BEC4"          # resto de los clubes
TEXT = "#191919"
TEXT_2 = "#5F6368"
GRID = "#E6E8EB"
SUD_BAND = "#257de0"       # marca de partidos Sudamericana
