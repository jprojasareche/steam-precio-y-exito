"""Etapa 3 - Analizar y visualizar.

Entrada : data/clean/video_games_limpio.csv
Salidas : outputs/estadisticas_descriptivas.csv, outputs/resultados.json, outputs/fig*.png
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "clean" / "video_games_limpio.csv"
OUTPUTS = RAIZ / "outputs"
FUENTE = "Fuente: Steam Spy vía TidyTuesday (2019-07-30). Elaboración propia con Python."

ORDEN_PRECIO = ["Gratis / sin precio", "< US$5", "US$5–9.99", "US$10–19.99", "US$20–39.99", "≥ US$40"]
ORDEN_META = ["< 60", "60–69", "70–79", "80–89", "90–100"]
AZUL, GRIS, NARANJA = "#2563eb", "#9ca3af", "#ea580c"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12,
})


def banda_meta(m):
    if pd.isna(m):
        return np.nan
    if m < 60:
        return "< 60"
    if m < 70:
        return "60–69"
    if m < 80:
        return "70–79"
    if m < 90:
        return "80–89"
    return "90–100"


def guardar(fig, nombre):
    fig.text(0.01, 0.01, FUENTE, fontsize=8, color="#6b7280", ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUTPUTS / nombre, bbox_inches="tight")
    plt.close(fig)


def etiquetar_barras(ax, barras, valores, fmt):
    for b, v in zip(barras, valores):
        ax.annotate(fmt(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9, xytext=(0, 2), textcoords="offset points")


def main():
    OUTPUTS.mkdir(exist_ok=True)
    df = pd.read_csv(ENTRADA, parse_dates=["fecha_lanzamiento"])
    df["banda_precio"] = pd.Categorical(df["banda_precio"], ORDEN_PRECIO, ordered=True)
    df["banda_metascore"] = pd.Categorical(df["metascore"].map(banda_meta), ORDEN_META, ordered=True)
    df["activo_2sem"] = df["tiempo_mediana_2sem_min"].fillna(0) > 0
    res = {}

    # ---------- Estadísticas descriptivas ----------
    pagados = df[~df["sin_precio"]]
    desc = pd.DataFrame({
        "Precio (US$, juegos con precio)": pagados["precio_usd"],
        "Metascore (juegos con nota)": df["metascore"],
        "Propietarios estimados (punto medio)": df["propietarios_medio"],
        "Tiempo de juego mediano últimas 2 semanas (min)": df["tiempo_mediana_2sem_min"],
    }).describe().T[["count", "mean", "50%", "std", "min", "max"]]
    desc.columns = ["n", "media", "mediana", "desv_estandar", "minimo", "maximo"]
    desc.round(2).to_csv(OUTPUTS / "estadisticas_descriptivas.csv", encoding="utf-8")
    res["descriptivas"] = desc.round(2).reset_index(names="variable").to_dict(orient="records")
    res["total_juegos"] = len(df)
    res["pct_exito_global"] = round(df["exito_200k"].mean() * 100, 1)
    res["pct_menos_20k"] = round((df["propietarios_max"] <= 20_000).mean() * 100, 1)
    res["pct_activos_global"] = round(df["activo_2sem"].mean() * 100, 1)

    # ---------- P1: lanzamientos por año ----------
    por_anio = df.groupby("anio").agg(juegos=("juego", "size"), pct_exito=("exito_200k", "mean"))
    por_anio["pct_exito"] = (por_anio["pct_exito"] * 100).round(1)
    por_anio.to_csv(OUTPUTS / "tabla_por_anio.csv", encoding="utf-8")
    res["por_anio"] = por_anio.reset_index().to_dict(orient="records")

    fig, ax = plt.subplots(figsize=(9, 4.6))
    barras = ax.bar(por_anio.index.astype(str), por_anio["juegos"], color=AZUL)
    etiquetar_barras(ax, barras, por_anio["juegos"], lambda v: f"{v:,}")
    ax.set_title("P1. ¿Cuántos juegos se lanzan en Steam cada año?")
    ax.set_xlabel("Año de lanzamiento")
    ax.set_ylabel("Número de juegos lanzados")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    guardar(fig, "fig1_lanzamientos_por_anio.png")

    # ---------- P2: precio vs probabilidad de llegar a 200 mil propietarios ----------
    por_precio = df.groupby("banda_precio", observed=False).agg(
        juegos=("juego", "size"), pct_exito=("exito_200k", "mean"),
        propietarios_mediana=("propietarios_medio", "median"))
    por_precio["pct_exito"] = (por_precio["pct_exito"] * 100).round(1)
    por_precio.to_csv(OUTPUTS / "tabla_por_precio.csv", encoding="utf-8")
    res["por_precio"] = por_precio.reset_index().to_dict(orient="records")

    fig, ax = plt.subplots(figsize=(9, 4.6))
    colores = [GRIS] + [AZUL] * (len(ORDEN_PRECIO) - 1)
    barras = ax.bar(por_precio.index.astype(str), por_precio["pct_exito"], color=colores)
    etiquetar_barras(ax, barras, por_precio["pct_exito"], lambda v: f"{v:.1f}%")
    for b, n in zip(barras, por_precio["juegos"]):
        ax.text(b.get_x() + b.get_width() / 2, 0.3, f"n={n:,}", ha="center", va="bottom",
                fontsize=8, color="white", fontweight="bold")
    ax.axhline(res["pct_exito_global"], ls="--", color=NARANJA, lw=1)
    ax.text(1.5, res["pct_exito_global"] + 0.4, f"Promedio general: {res['pct_exito_global']}%",
            color=NARANJA, ha="center", fontsize=9)
    ax.set_title("P2. ¿Qué rango de precio tiene más juegos con ≥ 200 mil propietarios?")
    ax.set_xlabel("Rango de precio de lanzamiento")
    ax.set_ylabel("% de juegos con ≥ 200 mil propietarios")
    guardar(fig, "fig2_exito_por_precio.png")

    # ---------- P3: nota de la crítica vs propietarios ----------
    con_nota = df.dropna(subset=["metascore"])
    por_meta = con_nota.groupby("banda_metascore", observed=False).agg(
        juegos=("juego", "size"), pct_exito=("exito_200k", "mean"),
        propietarios_mediana=("propietarios_medio", "median"))
    por_meta["pct_exito"] = (por_meta["pct_exito"] * 100).round(1)
    por_meta.to_csv(OUTPUTS / "tabla_por_metascore.csv", encoding="utf-8")
    res["por_metascore"] = por_meta.reset_index().to_dict(orient="records")
    res["spearman_metascore_propietarios"] = round(
        # Spearman = Pearson sobre los rangos (evita depender de scipy)
        con_nota["metascore"].rank().corr(con_nota["propietarios_medio"].rank()), 3)
    res["pct_exito_sin_nota"] = round(df[df["metascore"].isna()]["exito_200k"].mean() * 100, 1)
    res["pct_exito_con_nota"] = round(con_nota["exito_200k"].mean() * 100, 1)

    fig, ax = plt.subplots(figsize=(9, 4.6))
    orden_log = np.log10(con_nota["propietarios_medio"])
    datos = [orden_log[con_nota["banda_metascore"] == b] for b in ORDEN_META]
    caja = ax.boxplot(datos, tick_labels=ORDEN_META, patch_artist=True, widths=0.55, showfliers=False,
                      medianprops={"color": NARANJA, "lw": 2})
    for p in caja["boxes"]:
        p.set_facecolor("#bfdbfe")
        p.set_edgecolor(AZUL)
    ticks = [4, 5, 6, 7]
    ax.set_yticks(ticks, ["10 mil", "100 mil", "1 millón", "10 millones"])
    for i, (b, fila) in enumerate(por_meta.iterrows(), start=1):
        ax.text(i, 8.25, f"n={int(fila['juegos']):,}\n{fila['pct_exito']:.0f}% ≥200k", ha="center", fontsize=8)
    ax.set_ylim(3.8, 8.75)
    ax.set_title(f"P3. ¿Mejor nota de la crítica = más propietarios? (Spearman ρ = "
                 f"{res['spearman_metascore_propietarios']:.2f})")
    ax.set_xlabel("Metascore (nota de la crítica, 0–100)")
    ax.set_ylabel("Propietarios estimados (escala log)")
    guardar(fig, "fig3_metascore_vs_propietarios.png")

    # ---------- P4: ¿qué juegos se siguen jugando? ----------
    act = df.groupby("banda_precio", observed=False).agg(juegos=("juego", "size"), pct_activos=("activo_2sem", "mean"))
    act["pct_activos"] = (act["pct_activos"] * 100).round(1)
    act_meta = con_nota.assign(activo=con_nota["tiempo_mediana_2sem_min"].fillna(0) > 0).groupby(
        "banda_metascore", observed=False)["activo"].mean().mul(100).round(1)
    act.to_csv(OUTPUTS / "tabla_activos_por_precio.csv", encoding="utf-8")
    res["activos_por_precio"] = act.reset_index().to_dict(orient="records")
    res["activos_por_metascore"] = {k: v for k, v in act_meta.items()}

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
    b1 = axes[0].bar(act.index.astype(str), act["pct_activos"], color=colores)
    etiquetar_barras(axes[0], b1, act["pct_activos"], lambda v: f"{v:.0f}%")
    axes[0].set_title("Según precio", fontsize=11)
    axes[0].set_xlabel("Rango de precio")
    axes[0].set_ylabel("% de juegos con actividad reciente")
    axes[0].tick_params(axis="x", rotation=30)
    b2 = axes[1].bar(act_meta.index.astype(str), act_meta.values, color=AZUL)
    etiquetar_barras(axes[1], b2, act_meta.values, lambda v: f"{v:.0f}%")
    axes[1].set_title("Según Metascore (solo juegos con nota)", fontsize=11)
    axes[1].set_xlabel("Metascore")
    fig.suptitle("P4. ¿Qué juegos se siguen jugando? (tiempo mediano > 0 en las últimas 2 semanas)",
                 fontweight="bold", fontsize=12)
    guardar(fig, "fig4_juegos_activos.png")

    (OUTPUTS / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=str),
                                             encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("por_anio", "descriptivas")},
                     ensure_ascii=False, indent=1, default=str))
    print(desc.round(2).to_string())
    print(por_anio.to_string())


if __name__ == "__main__":
    main()
