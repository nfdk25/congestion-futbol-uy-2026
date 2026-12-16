"""Pipeline completo: python main.py

1. Construye la tabla equipo-partido 2026 (Campeonato uruguayo + CONMEBOL + Copa AUF).
2. Mide la congestión de calendario de los 16 clubes de Primera.
3. Estima si el descanso corto se paga en el resultado (Campeonato uruguayo).
4. Mide la carga de competición por jugador en Torque, Juventud, Peñarol y Nacional.
5. Escribe los hallazgos en outputs/findings.md.
"""
import pandas as pd

from src import congestion, performance, players
from src.build import build_team_matches
from src.config import MICROCYCLE_LABELS, OUTPUTS

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)


def main() -> None:
    tm = build_team_matches()
    cg = congestion.run(tm)
    pf = performance.run(tm)
    pl = players.run(tm)

    s = cg["summary"]
    full, short = MICROCYCLE_LABELS[2], MICROCYCLE_LABELS[0]
    mdl = pf["model"]
    lines = [
        "# Hallazgos: congestión de calendario, fútbol uruguayo 2026\n",
        f"- {len(tm)} filas equipo-partido de los 16 clubes de Primera "
        f"({(tm.comp == 'Liga AUF').sum() // 2} partidos del Campeonato uruguayo, {(tm.comp == 'Copa AUF').sum()} apariciones en Copa AUF, "
        f"{tm.international.sum()} partidos CONMEBOL).",
        "\n## Congestión por club\n",
        s.rename(columns={"liga": "campeonato_uy"})[["partidos", "campeonato_uy", "copa_auf", "conmebol", "km_viaje_ida", full, "pct_completo", short,
           "racha_max_cortos"]].to_markdown(),
        "\n## ¿Se paga en el resultado? (Campeonato uruguayo, diferencia de gol, efectos fijos por club)\n",
        f"n = {pf['n']} partidos. HC3. `short_h/short_a`: el local/visitante jugó con ≤3 días de descanso; "
        "`trip_h/trip_a`: venía de un partido internacional de visitante.\n",
        mdl.to_markdown(),
        "\nPuntos por partido según el descanso previo (descriptivo, confundido por la fuerza de cada club):\n",
        pf["points_by_rest"].to_markdown(),
        "\n## Gestión de plantel (todas las competencias)\n",
        pl["squad"].to_markdown(),
        "\nJugadores que repitieron 60+ minutos respecto del partido anterior, según el descanso:\n",
        pl["continuity_summary"].to_markdown(),
        "\n## Jugadores con más carga de competición\n",
    ]
    top = (pl["players"].sort_values("minutos", ascending=False)
           .groupby("team").head(5)
           [["team", "player", "pos", "partidos", "minutos", "partidos_60", "dobles_completos_72h",
             "max_min_7d", "max_min_28d"]])
    lines.append(top.to_markdown(index=False))
    (OUTPUTS / "findings.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
