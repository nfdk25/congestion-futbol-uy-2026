"""Carrusel PDF para LinkedIn (1080 x 1350 px, 10 láminas). Uso: python -m src.carousel

Requiere los gráficos de outputs/figures (python -m src.figures).
"""
from pathlib import Path

import matplotlib
from fpdf import FPDF

from .config import HIGHLIGHT, OUTPUTS, TEXT, TEXT_2

W, H = 1080, 1350
M = 70                                         # margen
ACCENT_2 = "#7A2416"                           # mismo tono que "recuperar y jugar"
FIG = OUTPUTS / "figures" / "slides"
OUT = OUTPUTS / "carrusel_congestion_futbol_uy_2026.pdf"
TOTAL = 10
TAG = "Congestión de calendario · Fútbol uruguayo 2026"
AUTHOR = "Néstor Fabián Domínguez · Data Analytics & ML · Fuentes: FBref, RSSSF, Transfermarkt, Sofascore"


def _stats() -> dict:
    """Cifras que aparecen en las láminas, leídas de los resultados (nada escrito a mano)."""
    import pandas as pd
    from . import players
    from .config import MICROCYCLE_LABELS
    s = pd.read_csv(OUTPUTS / "club_congestion_summary.csv", index_col=0)
    cont = pd.read_csv(OUTPUTS / "lineup_continuity.csv")
    model = pd.read_csv(OUTPUTS / "rest_effect_goal_diff.csv", index_col=0)
    tm = pd.read_csv(OUTPUTS.parent / "data" / "processed" / "team_matches_2026.csv")
    full, short = MICROCYCLE_LABELS[2], MICROCYCLE_LABELS[0]
    t = s.loc["Torque"]
    pm = players.load_minutes()
    tor = cont[cont["team"] == "Torque"].groupby("microcycle")["repetidos_60"].agg(["mean", "size"])
    n_int = int(t[MICROCYCLE_LABELS].sum())
    f = lambda x: f"{x:.1f}".replace(".", ",")
    return dict(
        max_p=int(s["partidos"].max()), min_p=int(s["partidos"].min()),
        top=" y ".join(s.index[s["partidos"] == s["partidos"].max()].str.replace("Juventud–LP", "Juventud")),
        low=" y ".join(s.index[s["partidos"] == s["partidos"].min()]),
        t_full=int(t[full]), t_int=n_int, t_pct=round(t["pct_completo"]), streak=int(t["racha_max_cortos"]),
        prog_pct=round(s.loc["Progreso", "pct_completo"]),
        rep_short=f(tor.loc[short, "mean"]), rep_full=f(tor.loc[full, "mean"]),
        n_short=int(tor.loc[short, "size"]),
        n_model=int(model["n"].iloc[0]),
        n_rows=f"{len(pm):,}".replace(",", "."),
        **_semifinal_week(pm),
        # partidos distintos: un cruce entre dos clubes de Primera cuenta una sola vez
        n_matches=len(tm.assign(k=tm.apply(lambda r: (r["date"], r["comp"], *sorted([r["team"], str(r["opponent"])])), axis=1))
                        .drop_duplicates("k")),
    )


def _semifinal_week(pm) -> dict:
    """Último cruce Campeonato-Sudamericana de Torque (semana de la semifinal): jugadores que repiten 60+
    y cuántos repitieron, en promedio, en los cruces anteriores."""
    import pandas as pd
    from .figures import torque_pairs
    t = pm[pm["team"] == "Torque"]
    full = t[t["minutes"] >= 60].groupby("date")["player_id"].apply(set)
    reps = [len(full.get(l, set()) & full.get(c, set())) for l, c in torque_pairs(pm)]
    liga, copa = torque_pairs(pm)[-1]
    return dict(semi_rep=reps[-1], prev_max=max(reps[:-1]), n_prev=len(reps) - 1,
                semi_l=f"{liga.day}/{liga.month}", semi_c=f"{copa.day}/{copa.month}")


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _fonts() -> dict[str, Path]:
    """Fira Sans si está instalada; si no, DejaVu Sans (incluida con matplotlib)."""
    fira = Path("/usr/share/fonts/truetype/google-fonts/ofl/firasans")
    if (fira / "FiraSans-Regular.ttf").exists():
        return {"": fira / "FiraSans-Regular.ttf", "B": fira / "FiraSans-Bold.ttf"}
    dv = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    return {"": dv / "DejaVuSans.ttf", "B": dv / "DejaVuSans-Bold.ttf"}


class Carousel(FPDF):
    def __init__(self):
        super().__init__(unit="pt", format=(W, H))
        self.set_auto_page_break(False)
        self.set_margins(M, M, M)
        for style, path in _fonts().items():
            self.add_font("Sans", style, str(path))

    # --- piezas comunes ---
    def chrome(self, n: int) -> None:
        self.add_page()
        self.set_fill_color(*_rgb(HIGHLIGHT))
        self.rect(0, 0, W, 14, "F")
        self.set_font("Sans", "", 22)
        self.set_text_color(*_rgb(TEXT_2))
        self.set_xy(M, 42)
        self.cell(W - 2 * M - 80, 30, TAG)
        self.set_xy(W - M - 80, 42)
        self.cell(80, 30, f"{n}/{TOTAL}", align="R")
        self.set_xy(M, H - 70)
        self.set_font("Sans", "", 20)
        self.cell(W - 2 * M, 26, AUTHOR)

    def heading(self, text: str, y: float = 110, size: int = 50, color: str = TEXT) -> float:
        self.set_xy(M, y)
        self.set_font("Sans", "B", size)
        self.set_text_color(*_rgb(color))
        self.multi_cell(W - 2 * M, size * 1.15, text, align="L")
        return self.get_y()

    def para(self, text: str, y: float, size: int = 32, color: str = TEXT_2, bold: bool = False) -> float:
        self.set_xy(M, y)
        self.set_font("Sans", "B" if bold else "", size)
        self.set_text_color(*_rgb(color))
        self.multi_cell(W - 2 * M, size * 1.35, text, align="L")
        return self.get_y()

    def figure(self, name: str, y: float, max_h: float) -> None:
        from PIL import Image
        with Image.open(FIG / name) as im:
            iw, ih = im.size
        w = W - 2 * M + 20
        h = w * ih / iw
        if h > max_h:
            h = max_h
            w = h * iw / ih
        self.image(str(FIG / name), x=(W - w) / 2, y=y, w=w, h=h)

    def chart_slide(self, n: int, title: str, caption: str, fig: str) -> None:
        self.chrome(n)
        y = self.heading(title, size=44)
        y = self.para(caption, y + 12, size=28)
        self.figure(fig, y + 20, H - 110 - (y + 20))


def build() -> Path:
    st = _stats()
    pdf = Carousel()

    # 1. Portada
    pdf.chrome(1)
    pdf.set_fill_color(*_rgb(ACCENT_2))
    pdf.rect(M, 250, 120, 12, "F")
    y = pdf.heading(f"{st['max_p']} partidos.\n{st['t_full']} semanas completas para entrenar.", y=300, size=72)
    y = pdf.para("Cuánto tiempo deja el calendario para planificar la carga en el fútbol uruguayo 2026.",
                 y + 40, size=36)
    pdf.para(f"16 clubes de Primera · Campeonato uruguayo, Copa AUF y CONMEBOL\n{st['n_matches']} partidos · {st['n_rows']} registros de minutos",
             y + 50, size=28, color=HIGHLIGHT, bold=True)

    # 2. Por qué importa
    pdf.chrome(2)
    y = pdf.heading("Los días entre partidos deciden qué se puede entrenar", size=50)
    blocks = [
        ("≤3 días · Recuperar y jugar", "Recuperación (MD+1) y activación (MD-1). No hay día de carga.", "#7A2416"),
        ("4-5 días · Microciclo corto", "Cabe, como mucho, un estímulo.", "#D0623A"),
        ("≥6 días · Microciclo completo", "Hay lugar para los días de carga: MD-4 y MD-3.", "#E39A6B"),
    ]
    y += 50
    for head, txt, color in blocks:
        pdf.set_fill_color(*_rgb(color))
        pdf.rect(M, y + 6, 14, 110, "F")
        pdf.set_xy(M + 40, y)
        pdf.set_font("Sans", "B", 34)
        pdf.set_text_color(*_rgb(TEXT))
        pdf.cell(W - 2 * M - 40, 46, head)
        pdf.set_xy(M + 40, y + 52)
        pdf.set_font("Sans", "", 30)
        pdf.set_text_color(*_rgb(TEXT_2))
        pdf.multi_cell(W - 2 * M - 40, 40, txt, align="L")
        y += 190

    # 3-7. Gráficos
    pdf.chart_slide(3, f"{st['top']} jugaron {st['max_p']} partidos.\n{st['low']} jugaron {st['min_p']} partidos.",
                    "Cada barra es un partido oficial.\nEl color indica los días desde el partido anterior.",
                    "fig1_temporada_por_club.png")
    pdf.chart_slide(4, f"Torque: microciclo completo en {st['t_full']} de {st['t_int']} intervalos ({st['t_pct']}%)",
                    f"Progreso lo tuvo en {st['prog_pct']}%.\nTorque llegó a encadenar {st['streak']} intervalos seguidos "
                    "sin una semana completa.",
                    "fig2_microciclos_por_club.png")
    pdf.chart_slide(5, "El costo del calendario aparece en el plantel",
                    f"Con ≤3 días, Torque repitió {st['rep_short']} {'jugador' if st['rep_short'] < '2' else 'jugadores'} "
                    f"por partido ({st['n_short']} casos).\nCon ≥6 días, {st['rep_full']}.",
                    "fig3_rotacion_por_descanso.png")
    pdf.chart_slide(6, "Torque: minutos de cada jugador en cada partido",
                    "Arriba, el núcleo que jugó la Sudamericana. La Copa AUF la jugó el equipo alternativo, "
                    "salvo la semifinal de la Copa AUF ante Nacional.",
                    "fig4_torque_minutos_por_partido.png")
    pdf.chart_slide(7, "Torque jugó con dos equipos",
                    "Arriba, el once de la Sudamericana; abajo, el del Campeonato uruguayo. "
                    "Solo repitió antes de la semifinal de la Sudamericana.",
                    "fig6_torque_dos_equipos.png")

    # 8. Qué significa
    pdf.chrome(8)
    y = pdf.heading("Qué significa para planificar", size=54)
    points = [
        "La carga se diseña dentro de la ventana que deja el calendario.",
        "Distinta cantidad de días, distintos objetivos: con 3 días se recupera; con 6, se puede cargar.",
        f"En Torque, rotar fue la regla: en {st['n_prev']} cruces a ≤3 días repitieron como máximo "
        f"{st['prev_max']} jugadores. La excepción fue la semana de la semifinal de la Sudamericana: "
        f"{st['semi_rep']} titulares jugaron el Campeonato ({st['semi_l']}) y la vuelta ({st['semi_c']}).",
    ]
    y += 40
    for i, p in enumerate(points):
        pdf.set_xy(M, y)
        pdf.set_font("Sans", "B", 36)
        pdf.set_text_color(*_rgb(HIGHLIGHT))
        pdf.cell(60, 44, f"{i + 1}")
        pdf.set_xy(M + 70, y + 2)
        pdf.set_font("Sans", "", 30)
        pdf.set_text_color(*_rgb(TEXT))
        pdf.multi_cell(W - 2 * M - 70, 40, p, align="L")
        y = pdf.get_y() + 36

    # recuadro: la tesis
    y += 40
    box_x, box_w, pad = M, W - 2 * M, 34
    tesis = ("Un modelo que estima la carga GPS de cada jugador a partir de la sesión planificada, "
             "antes de entrenar, y valida la estimación contra la carga medida.")
    pdf.set_font("Sans", "", 30)
    lines = len(pdf.multi_cell(box_w - 2 * pad, 40, tesis, dry_run=True, output="LINES"))
    box_h = pad + 46 + lines * 40 + pad
    pdf.set_fill_color(*_rgb("#EAF2FC"))
    pdf.set_draw_color(*_rgb(HIGHLIGHT))
    pdf.set_line_width(3)
    pdf.rect(box_x, y, box_w, box_h, "DF")
    pdf.set_xy(box_x + pad, y + pad)
    pdf.set_font("Sans", "B", 32)
    pdf.set_text_color(*_rgb(HIGHLIGHT))
    pdf.cell(box_w - 2 * pad, 40, "El paso siguiente: mi tesis")
    pdf.set_xy(box_x + pad, y + pad + 46)
    pdf.set_font("Sans", "", 30)
    pdf.set_text_color(*_rgb(TEXT))
    pdf.multi_cell(box_w - 2 * pad, 40, tesis, align="L")
    if y + box_h > H - 100:
        raise ValueError("La lámina 8 no entra: acortar el texto")

    # 9. Límites
    pdf.chrome(9)
    y = pdf.heading("Límites del análisis", size=54)
    lims = [
        "Minutos ≠ carga física. No hay datos GPS públicos del fútbol uruguayo.",
        "Copa AUF: minutos de Transfermarkt y Sofascore; entre fuentes hay diferencias de 1-2 minutos.",
        "Microciclo: convención explícita (≤3, 4-5, ≥6 días).",
    ]
    y += 40
    for li in lims:
        pdf.set_fill_color(*_rgb(TEXT_2))
        pdf.rect(M, y + 20, 10, 10, "F")
        pdf.set_xy(M + 36, y)
        pdf.set_font("Sans", "", 32)
        pdf.set_text_color(*_rgb(TEXT))
        pdf.multi_cell(W - 2 * M - 36, 44, li, align="L")
        y = pdf.get_y() + 34

    # 10. Cierre
    pdf.chrome(10)
    pdf.set_fill_color(*_rgb(ACCENT_2))
    pdf.rect(M, 250, 120, 12, "F")
    y = pdf.heading("¿Cómo planifica tu equipo una semana de 3 días?", y=300, size=64)
    y = pdf.para("Datos, código y metodología en GitHub. El link está en los comentarios.", y + 40, size=34)
    pdf.para("Fuentes: FBref, RSSSF, Transfermarkt y Sofascore. Validado cruzando fuentes.", y + 40, size=26)

    OUT.parent.mkdir(exist_ok=True)
    pdf.output(str(OUT))
    return OUT


if __name__ == "__main__":
    print("Carrusel:", build())
