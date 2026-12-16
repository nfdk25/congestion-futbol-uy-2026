# Congestión de calendario en el fútbol uruguayo 2026

**¿Cuántas semanas "normales" de entrenamiento tuvo cada club de Primera, y cómo gestionaron la carga los que jugaron copa?**

Análisis de los 405 partidos oficiales (731 apariciones club-partido) de la temporada 2026 de los 16 clubes de Primera División: Campeonato uruguayo, Copa AUF Uruguay, Libertadores y Sudamericana. Incluye 3.373 registros de minutos por jugador, en todas las competencias, de los cuatro clubes con más exigencia.

> Contexto: mi tesis construye un modelo que estima la carga GPS de cada jugador **a partir de la sesión planificada**, antes de entrenar. Este proyecto mira el paso anterior: cuántos días de entrenamiento deja el calendario para planificar.

<p align="center">
  <img src="outputs/figures/fig6_torque_dos_equipos.png" width="620" alt="Torque: jugadores con 60+ minutos en cada cruce Campeonato uruguayo–Sudamericana separado por 3 días o menos. Casi no se repiten, salvo antes de la semifinal.">
</p>
<p align="center"><sub>Torque jugó con dos equipos: en los cruces a ≤3 días casi nadie repitió 60+ minutos, salvo la semana de la semifinal de la Sudamericana.</sub></p>

---

## Hallazgos principales

| | |
|---|---|
| **57 vs 40** | Torque y Juventud jugaron 57 partidos oficiales; Progreso y Cerro, 40. Son 17 partidos más (+42%). |
| **23% vs 77%** | Solo 13 de los 56 intervalos entre partidos de Torque dejaron 6 días o más (microciclo completo). En Progreso fueron 30 de 39. |
| **17 seguidos** | Torque encadenó 17 intervalos consecutivos sin un microciclo completo. |
| **1,0 vs 7,9** | En sus 16 intervalos de ≤3 días, Torque repitió en promedio 1,0 jugador de 60+ minutos (7,9 con microciclo completo). En los 6 cruces Campeonato uruguayo–Sudamericana a ≤3 días repitió 0, 2, 1, 0, 0 y 8 (la semifinal). Jugó con dos equipos y llegó a semifinales de la Sudamericana. |
| **Sin efecto detectable** | En el Campeonato uruguayo, jugar con ≤3 días de descanso no muestra un efecto significativo sobre la diferencia de gol, una vez controlada la fuerza de cada club (n = 292; IC 95% del efecto, −0,41 a +0,75 goles). El costo del calendario se ve en la gestión del plantel, no en la tabla. |
| **20.694 km** | Viaje acumulado de ida de Juventud en sus partidos CONMEBOL de visitante, con 3 sedes en altura: Quito, Medellín y Cusco. |

## Figuras

<p align="center">
  <img src="outputs/figures/fig1_temporada_por_club.png" width="49%" alt="Temporada 2026 por club: cada barra es un partido oficial, coloreada por los días desde el partido anterior.">
  <img src="outputs/figures/fig2_microciclos_por_club.png" width="49%" alt="Porcentaje de intervalos entre partidos por tipo de microciclo, por club.">
</p>
<p align="center">
  <img src="outputs/figures/fig3_rotacion_por_descanso.png" width="49%" alt="Jugadores que repiten 60+ minutos según los días de descanso: Torque 1,0 con 3 días o menos contra 7,9 con 6 o más.">
  <img src="outputs/figures/fig4_torque_minutos_por_partido.png" width="49%" alt="Torque: minutos de cada jugador en cada partido de la temporada, con Sudamericana y Copa AUF marcadas.">
</p>
<p align="center">
  <img src="outputs/figures/fig5_efecto_descanso_resultado.png" width="60%" alt="Efecto estimado de jugar con 3 días o menos de descanso sobre la diferencia de gol: intervalos que cruzan el cero.">
</p>

El carrusel completo para LinkedIn está en [`outputs/carrusel_congestion_futbol_uy_2026.pdf`](outputs/carrusel_congestion_futbol_uy_2026.pdf).

## Preguntas de negocio

1. **Planificación:** ¿qué porcentaje de las semanas permite días de carga alta (MD-4/MD-3) y cuántas son solo "recuperar y jugar"?
2. **Rendimiento:** ¿el descanso corto se paga en el resultado?
3. **Gestión del plantel:** ¿cómo distribuyen los minutos los clubes con doble competencia? ¿Quién acumula más carga de competición?

## Datos

| Archivo | Fuente | Contenido |
|---|---|---|
| `data/raw/liga_auf_2026.csv` | [FBref](https://fbref.com/en/comps/45/schedule/Liga-AUF-Uruguaya-Scores-and-Fixtures) | 300 partidos del Campeonato uruguayo con fecha, hora, sede y resultado |
| `data/raw/conmebol_2026.csv` | FBref (páginas de cada club) | 50 partidos de Libertadores/Sudamericana de clubes uruguayos |
| `data/raw/copa_auf_2026.csv` | [RSSSF](https://rsssf.org/tablesu/uru2026.html) | Copa AUF Uruguay (solo partidos con clubes de Primera) |
| `data/raw/player_minutes_2026.csv` | FBref (fichas de partido) | Minutos por jugador y partido (Campeonato uruguayo y CONMEBOL): Torque, Juventud, Peñarol y Nacional |
| `data/raw/copa_auf_minutes_tm_2026.csv` | [Transfermarkt](https://www.transfermarkt.com/copa-auf-uruguay/gesamtspielplan/pokalwettbewerb/URP1/saison_id/2025) | Minutos en Copa AUF (19 fichas): titulares, cambios y expulsiones |
| `data/raw/copa_auf_tm_matches.csv` | Transfermarkt + RSSSF | Fecha local de cada ficha (Transfermarkt muestra hora europea) |
| `data/raw/copa_auf_minutes_sofascore_2026.csv` | Sofascore | Minutos en Copa AUF de 4 partidos que no están en Transfermarkt y de 1 ficha corregida |

**Validación:**
- Los minutos de FBref coinciden exactamente con la tabla de temporada de FBref en los cuatro clubes (146 jugadores), una vez alineada la cobertura. Esa tabla no incluye las fases previas de Libertadores ni la definición del campeonato.
- Copa AUF: los resultados coinciden en RSSSF, Transfermarkt y Sofascore. Las fichas de Transfermarkt se contrastaron con Sofascore: titulares y cambios coinciden, con diferencias de 1-2 minutos en algunos cambios. Una ficha con error (Atenas–Peñarol: el mismo jugador figura saliendo dos veces) se reemplazó por Sofascore.
- Cada club-partido suma entre 867 y 990 minutos (menos de 990 = expulsiones) y ningún jugador aparece dos veces en un mismo partido.
- Los jugadores de Transfermarkt y Sofascore se emparejan con FBref por nombre dentro de cada club (`outputs/copa_auf_player_matching.csv`); los casos dudosos se resolvieron a mano y están listados en `src/copa_auf.py`.
- Las cifras clave se recalcularon con código independiente.

## Metodología

- **Calendario por club:** se unen las tres competencias y se calculan los días entre partidos consecutivos.
- **Tipo de microciclo** (convención explícita en `src/config.py`):
  - ≤3 días: *recuperar y jugar*, solo MD+1 y MD-1.
  - 4–5 días: *microciclo corto*, como máximo un estímulo.
  - ≥6 días: *microciclo completo*, con lugar para MD-4 y MD-3.
- **Efecto en el resultado:** una fila por partido del Campeonato uruguayo, con la diferencia de gol del local como respuesta. La fuerza de cada club entra con un efecto fijo (+1 local / −1 visitante), y se agregan indicadores de descanso ≤3 días y de viaje internacional previo. "Viaje" es un partido CONMEBOL de visitante fuera de Uruguay; los cruces entre uruguayos de la primera fase de la Sudamericana no cuentan, y si se cuentan el resultado prácticamente no cambia. Errores estándar HC3.
- **Carga por jugador:** minutos, partidos con 60+ minutos, máximo de minutos en 7 días, partidos completos con ≤72 h de diferencia y continuidad de la alineación (jugadores que repiten 60+ minutos entre partidos consecutivos).
- **Viajes:** distancia en línea recta desde Montevideo y altitud de cada sede CONMEBOL de visitante.

## Estructura

```
congestion-futbol-uy/
├── data/
│   ├── raw/                  # datos tal como se extrajeron
│   └── processed/            # tabla equipo-partido
├── outputs/                  # tablas de resultados y findings.md
├── src/
│   ├── config.py             # rutas, umbrales, sedes CONMEBOL
│   ├── build.py              # tabla equipo-partido + descanso + viajes
│   ├── congestion.py         # métricas por club
│   ├── performance.py        # modelo de diferencia de gol
│   ├── players.py            # carga y rotación por jugador
│   ├── copa_auf.py           # minutos de Copa AUF (Transfermarkt + Sofascore) y emparejamiento
│   ├── figures.py            # gráficos 300 DPI (post y versión para carrusel)
│   ├── carousel.py           # carrusel PDF 1080x1350 para LinkedIn
│   └── extract_fbref_browser.js  # extracción reproducible desde el navegador
├── main.py
└── requirements.txt
```

## Cómo correrlo

```bash
pip install -r requirements.txt
python main.py          # genera outputs/ y outputs/findings.md
python -m src.figures   # gráficos en outputs/figures/ (y outputs/figures/slides/)
python -m src.carousel  # carrusel en outputs/carrusel_congestion_futbol_uy_2026.pdf
```

Para volver a extraer los datos de FBref: abrí FBref en el navegador, pegá `src/extract_fbref_browser.js` en la consola y copiá los CSV descargados a `data/raw/`. FBref bloquea los scrapers por script, por eso la extracción se hace desde una sesión de navegador normal, respetando su límite de solicitudes.

## Limitaciones

- Los **minutos no son carga física**: no hay datos GPS públicos del fútbol uruguayo. Los minutos de partido son el mejor proxy abierto de carga de competición.
- Copa AUF: minutos de Transfermarkt y Sofascore. Entre fuentes hay diferencias de 1-2 minutos en algunos cambios, y los juveniles que solo jugaron la copa quedan con un id propio.
- "60+ minutos" se usa como proxy de titular que completa la mayor parte del partido.
- El efecto sobre el resultado es observacional y con poca muestra de partidos con descanso corto (28 por lado). "No significativo" no quiere decir "no existe".
- Los viajes dentro de Uruguay se toman como 0 km.
- Dos partidos de Copa AUF se definieron fuera de la cancha: Torque–Danubio (suspendido en el 90+3') y Maldonado–Wanderers (puntos a Wanderers). Igual cuentan como partidos jugados para el descanso.

## Autor

**Néstor Fabián Domínguez**: Data Analytics, Machine Learning y BI, con formación en Contabilidad y Auditoría. Tesis en predicción de carga de entrenamiento con GPS en fútbol.
