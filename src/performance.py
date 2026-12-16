"""¿El descanso corto se paga en el resultado? Análisis sobre los partidos del Campeonato uruguayo 2026.

Diseño: una fila por partido del Campeonato uruguayo (perspectiva del local). Variable respuesta: diferencia de gol.
Controles: fuerza de cada club con un efecto fijo +1 para el local y -1 para el visitante
(modelo tipo Bradley-Terry lineal), y la ventaja de localía queda en el intercepto.
Variables de interés: descanso <=3 días del local y del visitante, y si el club venía
de un partido internacional como visitante (viaje).
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from .config import OUTPUTS


def league_match_table(tm: pd.DataFrame) -> pd.DataFrame:
    lg = tm[tm["comp"] == "Liga AUF"].copy()
    lg["short"] = (lg["rest_days"] <= 3).astype(int)
    lg["after_trip"] = ((lg["prev_km_trip"].fillna(0) > 0)).astype(int)
    key = ["date", "kickoff", "home_team", "away_team"]
    cols = ["short", "after_trip", "rest_days"]
    # emparejar la fila del local con la del visitante del mismo partido
    h = (lg[lg["home_away"] == "H"]
         .rename(columns={"team": "home_team", "opponent": "away_team"})[key + ["gf", "ga"] + cols])
    a = (lg[lg["home_away"] == "A"]
         .rename(columns={"team": "away_team", "opponent": "home_team"})[key + cols])
    m = h.merge(a, on=key, suffixes=("_h", "_a"), validate="one_to_one")
    assert len(m) == len(h), "No se pudieron emparejar todos los partidos"
    m = m.dropna(subset=["rest_days_h", "rest_days_a"])          # descarta las primeras fechas sin partido previo
    m["gd"] = m["gf"] - m["ga"]
    return m


def fit_goal_diff(m: pd.DataFrame):
    teams = sorted(set(m["home_team"]) | set(m["away_team"]))
    X = pd.DataFrame(0.0, index=m.index, columns=teams)
    for i, r in m.iterrows():
        X.at[i, r["home_team"]] += 1
        X.at[i, r["away_team"]] -= 1
    X = X.drop(columns=teams[0])                                   # categoría de referencia
    X["short_h"] = m["short_h"]
    X["short_a"] = m["short_a"]
    X["trip_h"] = m["after_trip_h"]
    X["trip_a"] = m["after_trip_a"]
    X = sm.add_constant(X)
    return sm.OLS(m["gd"].astype(float), X).fit(cov_type="HC3")


def points_by_rest(tm: pd.DataFrame) -> pd.DataFrame:
    """Puntos por partido en el Campeonato uruguayo según el descanso previo (descriptivo, todos los clubes)."""
    lg = tm[(tm["comp"] == "Liga AUF") & tm["rest_days"].notna()].assign(gd=lambda d: d["gf"] - d["ga"])
    return (lg.groupby("microcycle_before", observed=True)
              .agg(partidos=("points", "size"), ppp=("points", "mean"), dif_gol_media=("gd", "mean"))
              .round(2))


def run(tm: pd.DataFrame) -> dict:
    m = league_match_table(tm)
    res = fit_goal_diff(m)
    coefs = res.params[["const", "short_h", "short_a", "trip_h", "trip_a"]]
    ci = res.conf_int().loc[coefs.index]
    out = pd.DataFrame({"coef": coefs.round(3), "ci_low": ci[0].round(3), "ci_high": ci[1].round(3),
                        "p": res.pvalues[coefs.index].round(3)})
    out["n"] = int(res.nobs)
    OUTPUTS.mkdir(exist_ok=True)
    out.to_csv(OUTPUTS / "rest_effect_goal_diff.csv")
    pbr = points_by_rest(tm)
    pbr.to_csv(OUTPUTS / "league_points_by_rest.csv")
    return {"model": out, "n": int(res.nobs), "points_by_rest": pbr, "matches": m}
