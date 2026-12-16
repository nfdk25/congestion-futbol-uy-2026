"""Métricas de congestión de calendario por club."""
import pandas as pd

from .config import MICROCYCLE_LABELS, OUTPUTS


def club_summary(tm: pd.DataFrame) -> pd.DataFrame:
    """Una fila por club: partidos, viajes y distribución de microciclos entre partidos."""
    g = tm.groupby("team")
    s = pd.DataFrame({
        "partidos": g.size(),
        "liga": g["comp"].apply(lambda c: (c == "Liga AUF").sum()),
        "copa_auf": g["comp"].apply(lambda c: (c == "Copa AUF").sum()),
        "conmebol": g["international"].sum(),
        "km_viaje_ida": g["km_trip"].sum().round(),
        "viajes_altura_1000m": g["altitude_m"].apply(lambda a: (a >= 1000).sum()),
        "descanso_mediano_d": g["rest_days"].median(),
        "max_partidos_28d": g["matches_last28"].max(),
    })
    mc = (tm.dropna(subset=["microcycle_before"])
            .groupby(["team", "microcycle_before"], observed=False).size().unstack(fill_value=0))
    mc = mc[MICROCYCLE_LABELS]
    s = s.join(mc)
    s["pct_completo"] = (s[MICROCYCLE_LABELS[2]] / mc.sum(axis=1) * 100).round(1)
    s["pct_recuperar_jugar"] = (s[MICROCYCLE_LABELS[0]] / mc.sum(axis=1) * 100).round(1)
    s["racha_max_cortos"] = tm.groupby("team").apply(_longest_short_streak, include_groups=False)
    return s.sort_values("partidos", ascending=False)


def _longest_short_streak(d: pd.DataFrame, max_rest: int = 5) -> int:
    """Mayor cantidad de intervalos consecutivos sin microciclo completo (<=5 días)."""
    best = cur = 0
    for r in d["rest_days"].dropna():
        cur = cur + 1 if r <= max_rest else 0
        best = max(best, cur)
    return best


def monthly_load(tm: pd.DataFrame) -> pd.DataFrame:
    """Partidos por club y mes (para el heatmap de la temporada)."""
    m = tm.assign(mes=tm["date"].dt.to_period("M")).groupby(["team", "mes"]).size().unstack(fill_value=0)
    return m


def peak_windows(tm: pd.DataFrame, team: str, days: int = 28) -> pd.DataFrame:
    """Ventanas de mayor densidad para un club: partidos en `days` días terminando en cada fecha."""
    d = tm[tm["team"] == team][["date", "comp", "opponent", "home_away", "matches_last28", "rest_days"]]
    return d.sort_values("matches_last28", ascending=False).head(10)


def run(tm: pd.DataFrame) -> dict:
    OUTPUTS.mkdir(exist_ok=True)
    s = club_summary(tm)
    s.to_csv(OUTPUTS / "club_congestion_summary.csv")
    m = monthly_load(tm)
    m.to_csv(OUTPUTS / "matches_by_month.csv")
    return {"summary": s, "monthly": m}
