"""Carga de competición por jugador (minutos) para los clubes más exigidos.

Cobertura: todas las competencias oficiales. Campeonato uruguayo + Libertadores/Sudamericana desde FBref;
Copa AUF desde Transfermarkt y Sofascore (ver src/copa_auf.py).
"""
import pandas as pd

from . import copa_auf
from .config import FULL_MINUTES, MICROCYCLE_LABELS, OUTPUTS, RAW


def load_minutes() -> pd.DataFrame:
    fb = pd.read_csv(RAW / "player_minutes_2026.csv", sep="|")
    fb["date"] = pd.to_datetime(fb["date"])
    cup, mapping = copa_auf.build(fb)
    OUTPUTS.mkdir(exist_ok=True)
    mapping.to_csv(OUTPUTS / "copa_auf_player_matching.csv", index=False)
    pm = pd.concat([fb, cup], ignore_index=True)
    pm["minutes"] = pd.to_numeric(pm["minutes"], errors="coerce").fillna(0).astype(int)
    return pm


def attach_context(pm: pd.DataFrame, tm: pd.DataFrame) -> pd.DataFrame:
    ctx = tm[["team", "date", "comp", "rest_days", "microcycle_before", "match_n"]]
    out = pm.merge(ctx, on=["team", "date"], how="left", suffixes=("", "_tm"), validate="many_to_one")
    if out["match_n"].isna().any():
        bad = out[out["match_n"].isna()][["team", "date"]].drop_duplicates()
        raise ValueError(f"Partidos con minutos que no están en el calendario:\n{bad}")
    return out


def player_table(pmx: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (team, pid), d in pmx.groupby(["team", "player_id"]):
        d = d.sort_values("date")
        played = d[d["minutes"] > 0]
        s = played.set_index("date")["minutes"]
        acute = s.rolling("7D").sum()
        # Nota: no se calcula ACWR. Con minutos de partido como única carga, cualquier semana con dos
        # partidos da un cociente ~2 y la métrica solo replica el calendario.
        # partidos de >=60' con <=3 días desde el partido anterior del club en el que también jugó >=60'
        full = d[d["minutes"] >= FULL_MINUTES]
        back2back = 0
        nums = set(full["match_n"].astype(int))
        for _, r in full.iterrows():
            if r["rest_days"] <= 3 and int(r["match_n"]) - 1 in nums:
                back2back += 1
        rows.append(dict(
            team=team, player_id=pid, player=d["player"].iloc[-1], pos=d["pos"].mode().iat[0] if len(d) else "",
            partidos=len(played), minutos=int(played["minutes"].sum()),
            partidos_60=int((d["minutes"] >= FULL_MINUTES).sum()),
            min_tras_descanso_corto=int(played.loc[played["rest_days"] <= 3, "minutes"].sum()),
            dobles_completos_72h=back2back,
            max_min_7d=int(acute.max()) if len(acute) else 0,
            max_min_28d=int(s.rolling("28D").sum().max()) if len(s) else 0,
        ))
    return pd.DataFrame(rows).sort_values(["team", "minutos"], ascending=[True, False])


def continuity(pmx: pd.DataFrame) -> pd.DataFrame:
    """Para cada par de partidos consecutivos del club (ambos con minutos): cuántos jugadores
    repitieron 60+ minutos. Mide cuánto rota cada club según el descanso."""
    rows = []
    for team, d in pmx.groupby("team"):
        by_match = {n: set(g.loc[g["minutes"] >= FULL_MINUTES, "player_id"])
                    for n, g in d.groupby("match_n")}
        meta = d.drop_duplicates("match_n").set_index("match_n")
        for n in sorted(by_match):
            if n - 1 in by_match:
                rows.append(dict(team=team, match_n=n, date=meta.at[n, "date"], comp=meta.at[n, "comp"],
                                 rest_days=meta.at[n, "rest_days"], microcycle=meta.at[n, "microcycle_before"],
                                 repetidos_60=len(by_match[n] & by_match[n - 1])))
    return pd.DataFrame(rows)


def squad_usage(pmx: pd.DataFrame) -> pd.DataFrame:
    """Cuántos jugadores usó cada club y qué tan concentrados están los minutos."""
    rows = []
    for team, d in pmx.groupby("team"):
        mins = d.groupby("player_id")["minutes"].sum().sort_values(ascending=False)
        rows.append(dict(team=team, jugadores_usados=int((mins > 0).sum()),
                         jugadores_1000min=int((mins >= 1000).sum()),
                         pct_min_top11=round(mins.head(11).sum() / mins.sum() * 100, 1),
                         partidos_con_minutos=d["match_n"].nunique()))
    return pd.DataFrame(rows).set_index("team")


def run(tm: pd.DataFrame) -> dict:
    pm = attach_context(load_minutes(), tm)
    pt = player_table(pm)
    ct = continuity(pm)
    su = squad_usage(pm)
    cont_summary = (ct.groupby(["team", "microcycle"], observed=True)["repetidos_60"]
                      .agg(["size", "mean"]).round(2).unstack())
    OUTPUTS.mkdir(exist_ok=True)
    pt.to_csv(OUTPUTS / "player_load_2026.csv", index=False)
    ct.to_csv(OUTPUTS / "lineup_continuity.csv", index=False)
    su.to_csv(OUTPUTS / "squad_usage.csv")
    return {"players": pt, "continuity": ct, "continuity_summary": cont_summary, "squad": su, "minutes": pm}
