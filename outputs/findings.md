# Hallazgos: congestión de calendario, fútbol uruguayo 2026

- 731 filas equipo-partido de los 16 clubes de Primera (300 partidos del Campeonato uruguayo, 81 apariciones en Copa AUF, 50 partidos CONMEBOL).

## Congestión por club

| team            |   partidos |   campeonato_uy |   copa_auf |   conmebol |   km_viaje_ida |   Microciclo completo (≥6 d) |   pct_completo |   Recuperar y jugar (≤3 d) |   racha_max_cortos |
|:----------------|-----------:|----------------:|-----------:|-----------:|---------------:|-----------------------------:|---------------:|---------------------------:|-------------------:|
| Juventud–LP     |         57 |              37 |          8 |         12 |          20694 |                           20 |           35.7 |                         12 |                 12 |
| Torque          |         57 |              37 |          7 |         13 |           7407 |                           13 |           23.2 |                         16 |                 17 |
| Nacional        |         53 |              37 |          8 |          8 |           9850 |                           23 |           44.2 |                          8 |                  9 |
| Boston River    |         50 |              37 |          6 |          7 |           7667 |                           19 |           38.8 |                          8 |                 16 |
| Peñarol         |         50 |              40 |          4 |          6 |           6565 |                           20 |           40.8 |                          8 |                  9 |
| Liverpool       |         48 |              40 |          6 |          2 |           5007 |                           27 |           57.4 |                          7 |                  4 |
| Danubio         |         44 |              37 |          7 |          0 |              0 |                           28 |           65.1 |                          6 |                  4 |
| Maldonado       |         43 |              37 |          6 |          0 |              0 |                           26 |           61.9 |                          2 |                  5 |
| Wanderers       |         43 |              38 |          5 |          0 |              0 |                           26 |           61.9 |                          5 |                  5 |
| Racing          |         42 |              38 |          3 |          1 |              0 |                           29 |           70.7 |                          7 |                  6 |
| Albion FC       |         41 |              37 |          4 |          0 |              0 |                           29 |           72.5 |                          4 |                  3 |
| Cerro Largo     |         41 |              37 |          4 |          0 |              0 |                           27 |           67.5 |                          1 |                  3 |
| Central Español |         41 |              37 |          4 |          0 |              0 |                           28 |           70   |                          4 |                  6 |
| Defensor        |         41 |              37 |          3 |          1 |              0 |                           29 |           72.5 |                          4 |                  2 |
| Cerro           |         40 |              37 |          3 |          0 |              0 |                           28 |           71.8 |                          3 |                  4 |
| Progreso        |         40 |              37 |          3 |          0 |              0 |                           30 |           76.9 |                          4 |                  4 |

## ¿Se paga en el resultado? (Campeonato uruguayo, diferencia de gol, efectos fijos por club)

n = 292 partidos. HC3. `short_h/short_a`: el local/visitante jugó con ≤3 días de descanso; `trip_h/trip_a`: venía de un partido internacional de visitante.

|         |   coef |   ci_low |   ci_high |     p |   n |
|:--------|-------:|---------:|----------:|------:|----:|
| const   |  0.26  |    0.071 |     0.449 | 0.007 | 292 |
| short_h |  0.171 |   -0.411 |     0.753 | 0.565 | 292 |
| short_a | -0.322 |   -1.003 |     0.359 | 0.353 | 292 |
| trip_h  | -0.025 |   -1.388 |     1.338 | 0.971 | 292 |
| trip_a  |  0.344 |   -0.51  |     1.198 | 0.43  | 292 |

Puntos por partido según el descanso previo (descriptivo, confundido por la fuerza de cada club):

| microcycle_before          |   partidos |   ppp |   dif_gol_media |
|:---------------------------|-----------:|------:|----------------:|
| Recuperar y jugar (≤3 d)   |         57 |  1.6  |            0.21 |
| Microciclo corto (4-5 d)   |        144 |  1.44 |            0.06 |
| Microciclo completo (≥6 d) |        384 |  1.3  |           -0.05 |

## Gestión de plantel (todas las competencias)

| team        |   jugadores_usados |   jugadores_1000min |   pct_min_top11 |   partidos_con_minutos |
|:------------|-------------------:|--------------------:|----------------:|-----------------------:|
| Juventud–LP |                 38 |                  20 |            61.1 |                     57 |
| Nacional    |                 44 |                  19 |            54.2 |                     53 |
| Peñarol     |                 46 |                  19 |            57.1 |                     50 |
| Torque      |                 33 |                  23 |            64.3 |                     57 |

Jugadores que repitieron 60+ minutos respecto del partido anterior, según el descanso:

| team        |   ('size', 'Microciclo completo (≥6 d)') |   ('size', 'Microciclo corto (4-5 d)') |   ('size', 'Recuperar y jugar (≤3 d)') |   ('mean', 'Microciclo completo (≥6 d)') |   ('mean', 'Microciclo corto (4-5 d)') |   ('mean', 'Recuperar y jugar (≤3 d)') |
|:------------|-----------------------------------------:|---------------------------------------:|---------------------------------------:|-----------------------------------------:|---------------------------------------:|---------------------------------------:|
| Juventud–LP |                                       20 |                                     24 |                                     12 |                                     7.1  |                                   4.92 |                                   3.92 |
| Nacional    |                                       23 |                                     21 |                                      8 |                                     6.57 |                                   4.71 |                                   2.25 |
| Peñarol     |                                       20 |                                     21 |                                      8 |                                     7.2  |                                   4.76 |                                   2.88 |
| Torque      |                                       13 |                                     27 |                                     16 |                                     7.92 |                                   5.85 |                                   1    |

## Jugadores con más carga de competición

| team        | player             | pos   |   partidos |   minutos |   partidos_60 |   dobles_completos_72h |   max_min_7d |   max_min_28d |
|:------------|:-------------------|:------|-----------:|----------:|--------------:|-----------------------:|-------------:|--------------:|
| Juventud–LP | Ramiro Peralta     | RM    |         51 |      3798 |            41 |                      3 |          194 |           528 |
| Juventud–LP | Sebastián Sosa     | GK    |         43 |      3779 |            42 |                      7 |          270 |           720 |
| Torque      | Eduardo Agüero     | DF    |         46 |      3750 |            42 |                      2 |          180 |           630 |
| Torque      | Salomón Rodríguez  | FW    |         45 |      3693 |            40 |                      1 |          189 |           612 |
| Torque      | Facundo Silvera    | DF    |         47 |      3627 |            40 |                      0 |          197 |           556 |
| Torque      | Esteban Obregón    | FW    |         44 |      3608 |            40 |                      1 |          180 |           612 |
| Torque      | Gary Kagelmacher   | DF    |         41 |      3550 |            40 |                      1 |          180 |           529 |
| Juventud–LP | Leonel Roldán      | CM    |         45 |      3479 |            37 |                      4 |          180 |           599 |
| Juventud–LP | Patricio Pernicone | CB    |         44 |      3476 |            38 |                      3 |          216 |           666 |
| Juventud–LP | Emmanuel Más       | LB    |         42 |      3467 |            37 |                      5 |          270 |           654 |
| Nacional    | Luciano Boggio     | MF    |         46 |      3461 |            39 |                      2 |          245 |           593 |
| Peñarol     | Washington Aguerre | GK    |         38 |      3419 |            38 |                      4 |          270 |           629 |
| Peñarol     | Matias Arezo       | FW    |         43 |      3344 |            39 |                      3 |          205 |           529 |
| Nacional    | Maxi Gómez         | FW    |         43 |      3257 |            34 |                      2 |          270 |           671 |
| Peñarol     | Roberto Fernández  | MF    |         39 |      2998 |            33 |                      2 |          180 |           603 |
| Peñarol     | Lucas Ferreira     | DF    |         37 |      2993 |            30 |                      1 |          180 |           540 |
| Peñarol     | Leandro Umpiérrez  | FW    |         42 |      2980 |            31 |                      3 |          225 |           641 |
| Nacional    | Lucas Rodríguez    | MF    |         41 |      2739 |            27 |                      0 |          204 |           564 |
| Nacional    | Sebastián Coates   | DF    |         32 |      2722 |            29 |                      0 |          180 |           540 |
| Nacional    | Emiliano Ancheta   | DF    |         36 |      2609 |            25 |                      0 |          180 |           473 |