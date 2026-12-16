"""Minutos por jugador en la Copa AUF Uruguay 2026 (Torque, Juventud, Peñarol, Nacional).

FBref no cubre la Copa AUF. Fuentes:
  data/raw/copa_auf_minutes_tm_2026.csv         Transfermarkt (19 partidos). Minutos calculados desde
                                                titulares, cambios (minuto decodificado del reloj de la
                                                ficha) y expulsiones. Cambio de entretiempo (46') = 45.
  data/raw/copa_auf_tm_matches.csv              fecha local (Uruguay) de cada ficha de Transfermarkt,
                                                que muestra hora europea.
  data/raw/copa_auf_minutes_sofascore_2026.csv  Sofascore: 4 partidos que no están en Transfermarkt y
                                                1 ficha de Transfermarkt con error (Atenas-Peñarol).

Control contra Sofascore: titulares y cambios coinciden en las fichas revisadas, con diferencias
de 1-2 minutos en algunos cambios (normales entre fuentes).

Los jugadores se emparejan con los de FBref por nombre normalizado dentro del mismo club.
Los que no juegan el Campeonato uruguayo ni CONMEBOL quedan con un id propio ("tm…" / "ss…").
"""
import re
import unicodedata

import pandas as pd

from .config import RAW

# Casos que el emparejamiento automático no puede resolver (verificados a mano).
MANUAL = {
    ("Juventud–LP", "martin-boselli"): "Juan Boselli",           # Juan Martín Boselli
    ("Juventud–LP", "angel morosini"): "David Morosini",
    ("Nacional", "alexander dos santos"): "Alexander dos Santos",
    ("Nacional", "agustin-dos-santos"): "Alexander dos Santos",  # Alexander Agustín Dos Santos
    ("Nacional", "juan-cruz-de-los-santos"): "Juan De los Santos",
    ("Peñarol", "franco-romero"): "Franco Gastón Romero",        # mismo jugador figura en Torque en FBref
    ("Peñarol", "stiven-muhlethaler"): "Stiven Mülhethaler",
    ("Torque", "santiago-zampieri"): "Santiago Zampiero",         # FBref lo escribe con "o"
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z ]", " ", s.lower().replace("-", " ")).strip()


def _fbref_players(fb: pd.DataFrame) -> pd.DataFrame:
    p = fb.groupby(["team", "player_id"]).agg(player=("player", "last"), pos=("pos", "last")).reset_index()
    p["key"] = p["player"].map(norm)
    return p


def _match(team: str, raw: str, players: pd.DataFrame) -> tuple[str | None, str | None]:
    """Devuelve (player_id, player) de FBref o (None, None)."""
    manual = MANUAL.get((team, raw)) or MANUAL.get((team, norm(raw)))
    if manual:
        hit = players[players["player"] == manual]
        if len(hit):
            return hit.iloc[0]["player_id"], hit.iloc[0]["player"]
    key = norm(raw)
    toks = key.split()
    cand = players[players["team"] == team]
    exact = cand[cand["key"] == key]
    if len(exact) == 1:
        return exact.iloc[0]["player_id"], exact.iloc[0]["player"]
    # todas las palabras de un nombre contenidas en el otro (p. ej. "salomon rodriguez" / "salomon rodriguez")
    sub = cand[cand["key"].map(lambda k: set(k.split()) <= set(toks) or set(toks) <= set(k.split()))]
    if len(sub) == 1:
        return sub.iloc[0]["player_id"], sub.iloc[0]["player"]
    return None, None


def build(fb: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Filas de minutos de Copa AUF con el mismo esquema que el archivo de FBref + tabla de emparejamiento."""
    players = _fbref_players(fb)
    tm = pd.read_csv(RAW / "copa_auf_minutes_tm_2026.csv", sep="|", dtype={"tm_match": str, "tm_pid": str})
    tmm = pd.read_csv(RAW / "copa_auf_tm_matches.csv", sep="|", dtype={"tm_match": str})
    tm = tm.merge(tmm[["tm_match", "date"]], on="tm_match", how="left", validate="many_to_one")
    # Fichas de Transfermarkt con errores, reemplazadas por Sofascore (mismo partido):
    #   5041816 Atenas-Peñarol: Umpiérrez figura saliendo dos veces (57' y 69'); suma 1.023 minutos.
    tm = tm[~((tm["tm_match"] == "5041816") & (tm["team"] == "Peñarol"))]
    assert tm["date"].notna().all(), "Ficha de Transfermarkt sin fecha local"
    ss = pd.read_csv(RAW / "copa_auf_minutes_sofascore_2026.csv", sep="|")

    rows, mapping = [], []
    for _, r in tm.iterrows():
        pid, name = _match(r["team"], r["slug"], players)
        mapping.append(dict(source="TM", team=r["team"], raw=r["slug"], player_id=pid, player=name))
        rows.append(dict(date=r["date"], comp="Copa AUF", team=r["team"], match_id=f"tm{r['tm_match']}",
                         player_id=pid or f"tm{r['tm_pid']}",
                         player=name or r["slug"].replace("-", " ").title(), pos="", minutes=r["minutes"]))
    for _, r in ss.iterrows():
        pid, name = _match(r["team"], r["player"], players)
        mapping.append(dict(source="Sofascore", team=r["team"], raw=r["player"], player_id=pid, player=name))
        # sin id de FBref: se busca el mismo jugador en Transfermarkt por nombre para no duplicarlo
        if pid is None:
            alt = tm[(tm["team"] == r["team"]) & (tm["slug"].map(norm) == norm(r["player"]))]
            pid = f"tm{alt.iloc[0]['tm_pid']}" if len(alt) else "ss_" + norm(r["player"]).replace(" ", "_")
        rows.append(dict(date=r["date"], comp="Copa AUF", team=r["team"], match_id=f"ss{r['date']}{r['team'][:3]}",
                         player_id=pid, player=name or r["player"], pos="", minutes=r["minutes"]))
    out = pd.DataFrame(rows)
    out["date"] = pd.to_datetime(out["date"])
    return out, pd.DataFrame(mapping).drop_duplicates()
