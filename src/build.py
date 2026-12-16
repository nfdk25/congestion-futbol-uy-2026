"""Construye la tabla equipo-partido (una fila por club y partido) con todas las competencias 2026.

Fuentes (data/raw/):
  liga_auf_2026.csv    : FBref ("Liga AUF Uruguaya"), Campeonato uruguayo 2026 (Apertura, Intermedio, Clausura y definición).
  conmebol_2026.csv    : FBref, partidos de Libertadores y Sudamericana de clubes uruguayos.
  copa_auf_2026.csv    : RSSSF, Copa AUF Uruguay 2026 (solo partidos con clubes de Primera).
"""
import re
from math import asin, cos, radians, sin, sqrt

import numpy as np
import pandas as pd

from .config import AWAY_VENUES, MICROCYCLE_BINS, MICROCYCLE_LABELS, MONTEVIDEO, PROCESSED, RAW


def _goals(s: str) -> tuple[int, int]:
    """Extrae goles de '1–2', '(4) 2–2 (2)' o '2-0' (ignora la tanda de penales)."""
    s = re.sub(r"\(\d+\)", "", str(s)).strip()
    a, b = re.split(r"[–-]", s)
    return int(a), int(b)


def _first_int(s) -> int:
    """'4 (4)' -> 4 (FBref agrega los penales entre paréntesis)."""
    return int(str(s).split()[0])


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def load_liga() -> pd.DataFrame:
    df = pd.read_csv(RAW / "liga_auf_2026.csv", sep="|", dtype=str).fillna("")
    rows = []
    for _, r in df.iterrows():
        hg, ag = _goals(r["score"])
        stage = r["round"]
        for team, opp, gf, ga, ha in ((r.home, r.away, hg, ag, "H"), (r.away, r.home, ag, hg, "A")):
            rows.append(dict(team=team, opponent=opp, date=r["date"], kickoff=r["time"], comp="Liga AUF",
                             stage=stage, home_away=ha, gf=gf, ga=ga, venue=r["venue"], notes=r["notes"]))
    return pd.DataFrame(rows)


def load_conmebol() -> pd.DataFrame:
    df = pd.read_csv(RAW / "conmebol_2026.csv", sep="|", dtype=str).fillna("")
    out = pd.DataFrame(dict(
        team=df["team"],
        opponent=df["opponent"].str.split(" ", n=1).str[1],   # quita el prefijo de país ('co ', 'ar ', ...)
        date=df["date"], kickoff=df["time"], comp=df["comp"], stage=df["round"],
        home_away=df["venue"].map({"Home": "H", "Away": "A"}),
        gf=df["gf"].map(_first_int), ga=df["ga"].map(_first_int), venue="", notes=df["notes"],
    ))
    # Los cruces entre uruguayos (primera fase de Sudamericana) aparecen dos veces: una por club. Está bien así.
    return out


def load_copa_auf(primera: set[str]) -> pd.DataFrame:
    df = pd.read_csv(RAW / "copa_auf_2026.csv", sep="|", dtype=str).fillna("")
    rows = []
    for _, r in df.iterrows():
        hg, ag = _goals(r["score"])
        for team, opp, gf, ga, ha in ((r.home, r.away, hg, ag, "H"), (r.away, r.home, ag, hg, "A")):
            if team in primera:
                rows.append(dict(team=team, opponent=opp, date=r["date"], kickoff="", comp="Copa AUF",
                                 stage=r["round"], home_away=ha, gf=gf, ga=ga, venue="", notes=r["notes"]))
    return pd.DataFrame(rows)


def add_travel(df: pd.DataFrame) -> pd.DataFrame:
    """Kilómetros (ida, en línea recta desde Montevideo) y altitud para partidos de visitante en CONMEBOL.
    Los viajes dentro de Uruguay se dejan en 0: son cortos y no cambian la conclusión."""
    df = df.copy()
    df["away_city"], df["km_trip"], df["altitude_m"] = "", 0.0, MONTEVIDEO[2]
    m = df["comp"].isin(["Libertadores", "Sudamericana"]) & (df["home_away"] == "A")
    for i in df.index[m]:
        opp = df.at[i, "opponent"]
        if opp in AWAY_VENUES:
            city, lat, lon, alt = AWAY_VENUES[opp]
            df.at[i, "away_city"] = city
            df.at[i, "km_trip"] = round(haversine_km(MONTEVIDEO[0], MONTEVIDEO[1], lat, lon))
            df.at[i, "altitude_m"] = alt
        # Cruce Torque-Defensor (ambos de Montevideo): queda en 0 km.
    return df


def build_team_matches() -> pd.DataFrame:
    liga = load_liga()
    primera = set(liga["team"])
    df = pd.concat([liga, load_conmebol(), load_copa_auf(primera)], ignore_index=True)
    df["date"] = pd.to_datetime(df["date"])
    df = add_travel(df)

    df["result"] = np.select([df.gf > df.ga, df.gf < df.ga], ["W", "L"], "D")
    df["points"] = df["result"].map({"W": 3, "D": 1, "L": 0})
    df["international"] = df["comp"].isin(["Libertadores", "Sudamericana"])

    df = df.sort_values(["team", "date", "kickoff"]).reset_index(drop=True)
    g = df.groupby("team")
    df["match_n"] = g.cumcount() + 1
    df["rest_days"] = g["date"].diff().dt.days                      # días desde el partido anterior
    df["days_to_next"] = (-g["date"].diff(-1)).dt.days                # días hasta el próximo
    df["microcycle_before"] = pd.cut(df["rest_days"], MICROCYCLE_BINS, labels=MICROCYCLE_LABELS)
    df["prev_international"] = g["international"].shift(1).astype("boolean")
    df["prev_km_trip"] = g["km_trip"].shift(1)

    # Densidad: partidos en los 7 y 28 días previos (incluye el actual).
    def density(s: pd.Series, days: int) -> pd.Series:
        ones = pd.Series(1, index=s.values)
        return ones.rolling(f"{days}D").sum().values

    df["matches_last7"] = g["date"].transform(lambda s: density(s, 7))
    df["matches_last28"] = g["date"].transform(lambda s: density(s, 28))

    if (df["rest_days"] == 0).any():
        raise ValueError("Hay dos partidos del mismo club el mismo día: revisar duplicados.")

    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "team_matches_2026.csv", index=False)
    return df
