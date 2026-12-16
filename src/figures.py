"""Gráficos para LinkedIn (PNG a 300 DPI). Uso: python -m src.figures

Requiere haber corrido main.py (usa data/processed y outputs/).
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from . import players
from .config import (COLORS, FULL_MINUTES, GRID, HIGHLIGHT, MICROCYCLE_LABELS, MUTED, OUTPUTS, PROCESSED, RAW, SUD_BAND,
                     TEXT, TEXT_2)

FIG_DIR = OUTPUTS / "figures"
DPI = 300
SOURCE = "Fuente: FBref, RSSSF, Transfermarkt y Sofascore, temporada 2026. Análisis: Néstor Fabián Domínguez."
SHORT_NAMES = {"Juventud–LP": "Juventud", "Albion FC": "Albion", "Central Español": "C. Español",
               "Boston River": "Boston River", "Cerro Largo": "Cerro Largo"}


def _setup_style() -> None:
    family = "Fira Sans" if any("Fira Sans" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": family, "font.size": 11, "text.color": TEXT, "axes.labelcolor": TEXT_2,
        "xtick.color": TEXT_2, "ytick.color": TEXT, "axes.edgecolor": GRID, "axes.spines.top": False,
        "axes.spines.right": False, "axes.titleweight": "bold", "figure.facecolor": "white",
        "savefig.facecolor": "white",
    })


SLIDE = False          # True: versión para lámina de carrusel (sin título/pie internos, más compacta)
K_SLIDE = 0.72         # escala del tamaño de figura en modo lámina (la letra queda relativamente más grande)
HEADER_IN, FOOTER_IN = 0.75, 0.38


def _figsize(w: float, h: float) -> tuple[float, float]:
    return (w * K_SLIDE, h * K_SLIDE) if SLIDE else (w, h)


def _layout(fig, left: float, right: float, top_in: float, bottom_in: float) -> None:
    """Márgenes superior/inferior en pulgadas; en modo lámina se descuentan el título y el pie."""
    h, w = fig.get_figheight(), fig.get_figwidth()
    left_in, right_in = left * 8, (1 - right) * 8               # márgenes laterales fijos en pulgadas
    if SLIDE:
        top_in, bottom_in = top_in - HEADER_IN, bottom_in - FOOTER_IN
    fig.subplots_adjust(left=left_in / w, right=1 - right_in / w, top=1 - top_in / h, bottom=bottom_in / h)


def _legend_y(fig, y_in: float = 1.0) -> float:
    return 1 - (y_in - (HEADER_IN - 0.05 if SLIDE else 0)) / fig.get_figheight()


def _header(fig, title: str, subtitle: str) -> None:
    if SLIDE:
        return
    h = fig.get_figheight()                                    # posiciones fijas en pulgadas desde arriba
    fig.text(0.04, 1 - 0.26 / h, title, fontsize=17, fontweight="bold", va="top", ha="left")
    fig.text(0.04, 1 - 0.63 / h, subtitle, fontsize=11.5, color=TEXT_2, va="top", ha="left")


def _check_fit(fig) -> None:
    """Falla si algún texto de la figura se sale del ancho del lienzo."""
    r = fig.canvas.get_renderer()
    W = fig.bbox.width
    for txt in fig.texts + fig.legends:
        bb = txt.get_window_extent(r)
        assert bb.x1 <= W + 1, f"Texto cortado ({bb.x1:.0f} > {W:.0f} px): {txt.get_text()[:60]!r}"


def _footer(fig, note: str = "") -> None:
    if SLIDE:
        return
    fig.text(0.04, 0.02, (note + "\n" if note else "") + SOURCE, fontsize=8.5, color=TEXT_2, va="bottom", ha="left")


def _legend_microcycle(fig) -> None:
    y = _legend_y(fig)
    short = {MICROCYCLE_LABELS[0]: "≤3 días", MICROCYCLE_LABELS[1]: "4-5 días", MICROCYCLE_LABELS[2]: "≥6 días"}
    handles = [Patch(facecolor=COLORS[l], edgecolor="none", label=short[l] if SLIDE else l)
               for l in MICROCYCLE_LABELS]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.035, y), ncol=3, frameon=False,
               fontsize=10, handlelength=1.2, columnspacing=1.4, title="Días desde el partido anterior",
               title_fontsize=9.5, alignment="left")


def _save(fig, name: str) -> None:
    out = FIG_DIR / "slides" if SLIDE else FIG_DIR
    out.mkdir(parents=True, exist_ok=True)
    _check_fit(fig)
    fig.savefig(out / name, dpi=DPI)
    plt.close(fig)


def fig_temporada(tm: pd.DataFrame) -> None:
    """Cada partido oficial de cada club, coloreado por el descanso previo."""
    order = tm.groupby("team").size().sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=_figsize(8, 7.4))
    _layout(fig, 0.15, 0.9, top_in=1.63, bottom_in=0.81)
    for y, team in enumerate(order.index):
        d = tm[tm["team"] == team]
        colors = d["microcycle_before"].astype(object).map(COLORS).fillna(MUTED)
        ax.bar(d["date"], 0.62, bottom=y - 0.31, width=1.5, color=colors, linewidth=0)
        ax.text(1.005, y, f"{order[team]}", transform=ax.get_yaxis_transform(), va="center", ha="left",
                fontsize=11, fontweight="bold" if team in ("Torque", "Juventud–LP", "Progreso", "Cerro") else "normal",
                color=TEXT if team in ("Torque", "Juventud–LP", "Progreso", "Cerro") else TEXT_2)
    ax.set_yticks(range(len(order)), [SHORT_NAMES.get(t, t) for t in order.index])
    for lbl in ax.get_yticklabels():
        if lbl.get_text() in ("Torque", "Juventud"):
            lbl.set_fontweight("bold")
    ax.text(1.005, len(order) - 0.35, "partidos", transform=ax.get_yaxis_transform(), fontsize=9, color=TEXT_2,
            va="bottom")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_xlim(pd.Timestamp("2026-02-01"), pd.Timestamp("2026-12-10"))
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    _header(fig, "Temporada 2026: cada barra es un partido oficial",
            "Campeonato uruguayo + Copa AUF + Libertadores/Sudamericana.\nClubes ordenados por cantidad de partidos.")
    _legend_microcycle(fig)
    _footer(fig, "Gris: primer partido de la temporada (sin partido anterior).")
    _save(fig, "fig1_temporada_por_club.png")


def fig_microciclos(summary: pd.DataFrame) -> None:
    """Distribución de los intervalos entre partidos por tipo de microciclo (100%)."""
    s = summary.copy()
    tot = s[MICROCYCLE_LABELS].sum(axis=1)
    pct = s[MICROCYCLE_LABELS].div(tot, axis=0) * 100
    pct = pct.sort_values(MICROCYCLE_LABELS[2], ascending=False)        # Torque queda arriba (menor % completo)
    fig, ax = plt.subplots(figsize=_figsize(8, 7.4))
    _layout(fig, 0.15, 0.9, top_in=1.63, bottom_in=1.11)
    left = np.zeros(len(pct))
    y = np.arange(len(pct))
    for lab in MICROCYCLE_LABELS:
        ax.barh(y, pct[lab], left=left, height=0.64, color=COLORS[lab], edgecolor="white", linewidth=2)
        left += pct[lab].values
    for i, team in enumerate(pct.index):
        val = pct.loc[team, MICROCYCLE_LABELS[2]]
        bold = team in ("Torque", "Progreso")
        ax.text(101, i, f"{val:.0f}%", va="center", ha="left", fontsize=10.5,
                fontweight="bold" if bold else "normal", color=TEXT if bold else TEXT_2)
    ax.text(101, len(pct) - 0.35, "completo", fontsize=9, color=TEXT_2, va="bottom")
    ax.set_yticks(y, [SHORT_NAMES.get(t, t) for t in pct.index])
    for lbl in ax.get_yticklabels():
        if lbl.get_text() in ("Torque", "Progreso"):
            lbl.set_fontweight("bold")
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(pct) - 0.3)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("% de los intervalos entre partidos")
    _header(fig, "Semanas con microciclo completo, por club (2026)",
            "Proporción de los intervalos entre partidos según los días disponibles para entrenar.")
    _legend_microcycle(fig)
    _footer(fig, "Torque: 13 de 56 intervalos con 6 días o más. Microciclo completo = lugar para días de carga "
                 "MD-4/MD-3 (convención del análisis).")
    _save(fig, "fig2_microciclos_por_club.png")


def fig_continuidad(cont: pd.DataFrame) -> None:
    """Jugadores que repiten 60+ minutos respecto del partido anterior, según el descanso."""
    g = cont.groupby(["team", "microcycle"], observed=True)["repetidos_60"].agg(["mean", "size"]).reset_index()
    fig, ax = plt.subplots(figsize=_figsize(8, 7.4))
    _layout(fig, 0.1, 0.83, top_in=1.48, bottom_in=1.04)
    x = {lab: i for i, lab in enumerate(MICROCYCLE_LABELS)}
    # posiciones de las etiquetas finales separadas al menos 0,45 para que no se pisen
    ends = (g[g["microcycle"] == MICROCYCLE_LABELS[2]].set_index("team")["mean"].sort_values())
    label_y, last = {}, -1.0
    for team, v in ends.items():
        label_y[team] = max(v, last + (0.5 if SLIDE else 0.33))
        last = label_y[team]
    for team, d in g.groupby("team"):
        d = d.set_index("microcycle").reindex(MICROCYCLE_LABELS)
        xs = [x[l] for l in MICROCYCLE_LABELS]
        is_t = team == "Torque"
        ax.plot(xs, d["mean"], color=HIGHLIGHT if is_t else MUTED, lw=2.6 if is_t else 1.8, zorder=3 if is_t else 2,
                marker="o", markersize=9 if is_t else 7, markeredgecolor="white", markeredgewidth=2)
        ax.text(2.08, label_y[team], SHORT_NAMES.get(team, team), va="center", fontsize=11,
                fontweight="bold" if is_t else "normal", color=TEXT if is_t else TEXT_2)
        if is_t:
            for xi, (m, n) in zip(xs, zip(d["mean"], d["size"])):
                if xi == 1:
                    continue                                          # el valor del medio va en el pie
                ax.annotate(f"{m:.1f}\n(n={n:.0f})".replace(".", ","), (xi, m), textcoords="offset points",
                            xytext=(14, 0) if xi == 0 else (-12, 10), va="center" if xi == 0 else "bottom",
                            ha="left" if xi == 0 else "right", fontsize=10, color=HIGHLIGHT, fontweight="bold")
    ax.set_xticks(range(3), ["≤3 días", "4-5 días", "≥6 días"])
    ax.set_xlim(-0.3, 2.3)
    ax.set_ylim(0, 10)
    ax.set_ylabel("Jugadores que repiten 60+ minutos (promedio)")
    ax.set_xlabel("Días desde el partido anterior")
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ns = g[g["microcycle"] == MICROCYCLE_LABELS[0]].set_index("team")["size"]
    others = ", ".join(f"{SHORT_NAMES.get(t, t)} {n}" for t, n in ns.items() if t != "Torque")
    _header(fig, "Jugadores que repiten 60+ minutos, según el descanso",
            "Promedio de jugadores con 60+ minutos en dos partidos seguidos. Todas las competencias, 2026.")
    mid = g[(g["team"] == "Torque") & (g["microcycle"] == MICROCYCLE_LABELS[1])].iloc[0]
    _footer(fig, f"Torque con 4-5 días: {mid['mean']:.1f} (n={mid['size']:.0f}). ".replace(".", ",", 1)
                 + f"Pares con ≤3 días en los otros clubes: {others}.")
    _save(fig, "fig3_rotacion_por_descanso.png")


def fig_torque_heatmap(pm: pd.DataFrame) -> None:
    """Minutos por jugador y partido de Torque: el equipo de la copa y el del Campeonato uruguayo."""
    t = pm[pm["team"] == "Torque"].copy()
    matches = t[["date", "comp"]].drop_duplicates().sort_values("date").reset_index(drop=True)
    mat = t.pivot_table(index="player", columns="date", values="minutes", aggfunc="sum", fill_value=0)
    mat = mat[matches["date"]]
    sud_cols = (matches["comp"] == "Sudamericana").values
    tot = mat.sum(axis=1)
    sud = mat.loc[:, sud_cols].sum(axis=1)
    keep = tot[tot >= 500].index
    mat = mat.loc[keep]
    mat = mat.loc[(sud[keep] / tot[keep]).sort_values(ascending=False).index]
    bins = np.digitize(mat.values, [1, 60])                        # 0: no jugó, 1: 1-59', 2: 60+'
    cmap = ListedColormap(["#F1F3F5", "#9EC5F2", "#1F5FAE"])
    fig, ax = plt.subplots(figsize=(8, 7.4) if not SLIDE else (8, 7.0))   # 57 columnas: no se reduce
    _layout(fig, 0.24, 0.97, top_in=1.92, bottom_in=0.89)
    ax.imshow(bins, aspect="auto", cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    for j in range(mat.shape[1] + 1):
        ax.axvline(j - 0.5, color="white", lw=0.8)
    for i in range(mat.shape[0] + 1):
        ax.axhline(i - 0.5, color="white", lw=0.8)
    cup_cols = (matches["comp"] == "Copa AUF").values
    for j, (is_sud, is_cup) in enumerate(zip(sud_cols, cup_cols)):
        if is_sud:
            ax.add_patch(plt.Rectangle((j - 0.5, -1.6), 1, 0.8, color=SUD_BAND, clip_on=False, lw=0))
        if is_cup:
            ax.add_patch(plt.Rectangle((j - 0.5, -2.6), 1, 0.8, color="#7A2416", clip_on=False, lw=0))
    ax.text(-0.6, -1.2, "Sudamericana", ha="right", va="center", fontsize=9.5, color=SUD_BAND, fontweight="bold")
    ax.text(-0.6, -2.2, "Copa AUF", ha="right", va="center", fontsize=9.5, color="#7A2416", fontweight="bold")
    ax.set_yticks(range(len(mat)), mat.index, fontsize=9.5)
    months = matches["date"].dt.strftime("%b")
    pos = []
    for i in np.where(~months.duplicated())[0]:
        if pos and i - pos[-1] < 3:                                 # etiquetas pegadas (Jun/Jul): queda la última
            pos[-1] = i
        else:
            pos.append(i)
    ax.set_xticks(pos, months.iloc[pos], fontsize=9.5)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_ylim(len(mat) - 0.5, -2.7)
    handles = [Patch(facecolor=c, label=l) for c, l in
               zip(["#F1F3F5", "#9EC5F2", "#1F5FAE"], ["No jugó", "1-59 minutos", "60+ minutos"])]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.035, _legend_y(fig)), ncol=3, frameon=False, fontsize=10,
               handlelength=1.2)
    _header(fig, "Torque 2026: minutos por jugador en cada partido",
            f"Columnas: sus {mat.shape[1]} partidos oficiales. Jugadores con 500+ minutos,\n"
            "ordenados por la proporción de sus minutos jugados en la Sudamericana.")
    _footer(fig, "Minutos: FBref (Campeonato uruguayo y Sudamericana); Transfermarkt y Sofascore (Copa AUF).")
    _save(fig, "fig4_torque_minutos_por_partido.png")


def torque_pairs(pm: pd.DataFrame, max_days: int = 3) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Pares (partido del Campeonato uruguayo, partido de Sudamericana) de Torque separados por <= max_days.
    Para cada partido del Campeonato uruguayo se toma la Sudamericana siguiente; si no hay, la anterior."""
    t = pm[pm["team"] == "Torque"][["date", "comp"]].drop_duplicates()
    sud = t.loc[t["comp"] == "Sudamericana", "date"].sort_values()
    pairs = []
    for d in t.loc[t["comp"] == "Liga AUF", "date"].sort_values():
        after = sud[(sud > d) & ((sud - d).dt.days <= max_days)]
        before = sud[(sud < d) & ((d - sud).dt.days <= max_days)]
        if len(after) or len(before):
            pairs.append((d, after.iloc[0] if len(after) else before.iloc[-1]))
    return pairs


def fig_torque_dos_equipos(pm: pd.DataFrame) -> None:
    """Alineaciones de Torque en cada cruce Campeonato uruguayo-Sudamericana con <=3 días: quién jugó 60+ en cada partido."""
    t = pm[pm["team"] == "Torque"]
    pairs = torque_pairs(pm)
    cols = []                                          # (fecha, es_copa) en orden: copa | Campeonato uruguayo dentro de cada par
    for liga, copa in pairs:                           # dentro de cada par, en orden cronológico
        cols += sorted([(copa, True), (liga, False)])
    mins = t.pivot_table(index="player", columns="date", values="minutes", aggfunc="sum", fill_value=0)
    dates = [d for d, _ in cols]
    mat = mins.reindex(columns=dates, fill_value=0)
    full = mat >= FULL_MINUTES
    copa_cnt = full[[d for d, c in cols if c]].sum(axis=1)
    liga_cnt = full[[d for d, c in cols if not c]].sum(axis=1)
    keep = (copa_cnt + liga_cnt) > 0
    order = pd.DataFrame({"c": copa_cnt, "l": liga_cnt})[keep]
    order["grupo"] = np.where(order["c"] >= order["l"], 0, 1)
    order = order.sort_values(["grupo", "c", "l"], ascending=[True, False, True])
    fig, ax = plt.subplots(figsize=(8, 8.2) if not SLIDE else (8, 7.6))   # 12 columnas: no se reduce
    _layout(fig, 0.25, 0.83, top_in=2.1, bottom_in=1.25)
    n_rows = len(order)
    gap = 0.6
    xs = [i + (i // 2) * gap for i in range(len(cols))]
    for r, player in enumerate(order.index):
        for x, (d, is_copa) in zip(xs, cols):
            m = mat.at[player, d]
            if m >= FULL_MINUTES:
                color = SUD_BAND if is_copa else "#7A2416"
            elif m > 0:
                color = "#C9DDF6" if is_copa else "#EBC3B5"
            else:
                color = "#F1F3F5"
            ax.add_patch(plt.Rectangle((x - 0.45, r - 0.42), 0.9, 0.84, color=color, lw=0))
    # separador entre grupos de jugadores
    split = int((order["grupo"] == 0).sum())
    ax.axhline(split - 0.5, color=TEXT_2, lw=1, ls=(0, (3, 3)))
    ax.text(xs[-1] + 0.7, (split - 1) / 2, "Equipo de\nSudamericana", va="center", ha="left", fontsize=10.5,
            color=SUD_BAND, fontweight="bold")
    ax.text(xs[-1] + 0.7, (split + n_rows - 1) / 2, "Equipo del\nCampeonato", va="center", ha="left", fontsize=10.5,
            color="#7A2416", fontweight="bold")
    # repetidos 60+ en cada par
    for k, (liga, copa) in enumerate(pairs):
        rep = int((full[liga] & full[copa]).sum())
        note = "\nsemifinal" if k == len(pairs) - 1 else ""
        ax.text((xs[2 * k] + xs[2 * k + 1]) / 2, n_rows + 0.35, f"repiten: {rep}{note}", ha="center", va="top",
                fontsize=9.5, color=TEXT if rep <= 2 else TEXT_2, fontweight="bold" if rep <= 2 else "normal")
    labels = [f"{'Sud.' if c else 'Camp.'}\n{d.day}/{d.month}" for d, c in cols]
    ax.set_xticks(xs, labels, fontsize=8.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(n_rows), order.index, fontsize=9.5)
    ax.set_xlim(-0.6, xs[-1] + 0.6)
    ax.set_ylim(n_rows + 0.9, -0.6)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    handles = [Patch(facecolor=SUD_BAND, label="60+ min en Sudamericana"),
               Patch(facecolor="#7A2416", label="60+ min en Campeonato uruguayo"),
               Patch(facecolor="#C9DDF6", label="1-59 min"), Patch(facecolor="#EBC3B5", label="1-59 min")]
    fig.legend(handles=handles[:2], loc="upper left", bbox_to_anchor=(0.035, _legend_y(fig)), ncol=2,
               frameon=False, fontsize=10, handlelength=1.2)
    _header(fig, "Torque: quién jugó en cada cruce a ≤3 días",
            f"Los {len(pairs)} cruces de 2026. Cada par: partido de Sudamericana (Sud.) y el del\n"
            "Campeonato uruguayo (Camp.) más cercano.")
    _footer(fig, "Color claro: entró menos de 60 minutos. Gris: no jugó.")
    _save(fig, "fig6_torque_dos_equipos.png")


def fig_efecto_resultado(model: pd.DataFrame, n: int) -> None:
    """Efecto estimado del descanso corto sobre la diferencia de gol (con IC 95%)."""
    rows = [("short_h", "Local con ≤3 días\nde descanso"), ("short_a", "Visitante con ≤3 días\nde descanso")]
    fig, ax = plt.subplots(figsize=_figsize(8, 5.2))
    _layout(fig, 0.27, 0.95, top_in=1.46, bottom_in=1.04)
    for i, (k, lab) in enumerate(rows):
        c, lo, hi = model.loc[k, ["coef", "ci_low", "ci_high"]]
        ax.plot([lo, hi], [i, i], color=TEXT_2, lw=2.2, solid_capstyle="round")
        ax.plot(c, i, "o", color=TEXT, markersize=10, markeredgecolor="white", markeredgewidth=2)
        ax.text(hi + 0.05, i, f"{c:+.2f}  [{lo:+.2f}; {hi:+.2f}]".replace(".", ","), ha="left", va="center",
                fontsize=10, color=TEXT)
    ax.axvline(0, color=TEXT, lw=1)
    ax.set_yticks(range(2), [r[1] for r in rows])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlim(-1.2, 1.8)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:+.1f}".replace(".", ",").replace("+0,0", "0"))
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Efecto en la diferencia de gol del local (goles)")
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    _header(fig, "Descanso corto y diferencia de gol en el Campeonato uruguayo 2026",
            f"Estimación con intervalo de confianza del 95%. n = {n} partidos, controlando la fuerza de cada club.")
    _footer(fig, "Ambos intervalos incluyen el 0: con estos datos no se detecta un efecto. Muestra chica (28 casos por lado).")
    _save(fig, "fig5_efecto_descanso_resultado.png")


def main() -> None:
    _setup_style()
    tm = pd.read_csv(PROCESSED / "team_matches_2026.csv", parse_dates=["date"])
    tm["microcycle_before"] = pd.Categorical(tm["microcycle_before"], categories=MICROCYCLE_LABELS, ordered=True)
    summary = pd.read_csv(OUTPUTS / "club_congestion_summary.csv", index_col=0)
    cont = pd.read_csv(OUTPUTS / "lineup_continuity.csv")
    cont["microcycle"] = pd.Categorical(cont["microcycle"], categories=MICROCYCLE_LABELS, ordered=True)
    model = pd.read_csv(OUTPUTS / "rest_effect_goal_diff.csv", index_col=0)
    n = int(model["n"].iloc[0])
    pm = players.load_minutes()                       # FBref + Copa AUF (Transfermarkt/Sofascore)

    global SLIDE
    for SLIDE in (False, True):                       # versión para post y versión para el carrusel
        fig_temporada(tm)
        fig_microciclos(summary)
        fig_continuidad(cont)
        fig_torque_heatmap(pm)
        fig_torque_dos_equipos(pm)
        fig_efecto_resultado(model, n)
    SLIDE = False
    print("Gráficos en", FIG_DIR, "y", FIG_DIR / "slides")


if __name__ == "__main__":
    main()
