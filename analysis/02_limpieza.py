"""Etapa 2 - Limpiar: tipos, faltantes, duplicados y formatos.

Entrada : data/raw/video_games.csv
Salida  : data/clean/video_games_limpio.csv y outputs/resumen_limpieza.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "data" / "raw" / "video_games.csv"
SALIDA = RAIZ / "data" / "clean" / "video_games_limpio.csv"
OUTPUTS = RAIZ / "outputs"

ORDEN_PROPIETARIOS = [
    "0 .. 20,000", "20,000 .. 50,000", "50,000 .. 100,000", "100,000 .. 200,000",
    "200,000 .. 500,000", "500,000 .. 1,000,000", "1,000,000 .. 2,000,000",
    "2,000,000 .. 5,000,000", "5,000,000 .. 10,000,000", "10,000,000 .. 20,000,000",
    "20,000,000 .. 50,000,000", "50,000,000 .. 100,000,000", "100,000,000 .. 200,000,000",
]


def parsear_fecha(texto: str):
    """Acepta 'Nov 16, 2004' y, si falta el día, 'Jun 2009' (se asume día 1)."""
    for fmt in ("%b %d, %Y", "%b %Y"):
        fecha = pd.to_datetime(texto, format=fmt, errors="coerce")
        if pd.notna(fecha):
            return fecha
    return pd.NaT


def banda_precio(p):
    if pd.isna(p):
        return "Gratis / sin precio"
    if p < 5:
        return "< US$5"
    if p < 10:
        return "US$5–9.99"
    if p < 20:
        return "US$10–19.99"
    if p < 40:
        return "US$20–39.99"
    return "≥ US$40"


def main():
    pasos = []
    df = pd.read_csv(ENTRADA, encoding="utf-8")
    n_inicial = len(df)
    pasos.append({"paso": "Registros originales", "filas": n_inicial})

    # 1. Formatos de texto: quitar espacios duros (U+00A0) y espacios sobrantes
    for col in ["game", "owners", "developer", "publisher", "release_date"]:
        df[col] = df[col].astype("string").str.replace("\u00a0", " ", regex=False).str.strip()

    # 2. Faltantes en la clave: sin nombre de juego no se puede identificar el registro
    sin_nombre = int(df["game"].isna().sum())
    df = df.dropna(subset=["game"])
    pasos.append({"paso": f"Eliminar juegos sin nombre ({sin_nombre})", "filas": len(df)})

    # 3. Tipos: fecha de lanzamiento a datetime y año
    df["fecha_lanzamiento"] = df["release_date"].map(parsear_fecha)
    fechas_invalidas = int(df["fecha_lanzamiento"].isna().sum())
    df = df.dropna(subset=["fecha_lanzamiento"])
    df["anio"] = df["fecha_lanzamiento"].dt.year.astype(int)
    pasos.append({"paso": f"Eliminar fechas que no se pudieron interpretar ({fechas_invalidas})", "filas": len(df)})

    # 4. Duplicados: no hay filas idénticas, pero hay juegos re-listados con el mismo nombre y el mismo
    #    desarrollador y otra fecha (p. ej. 'Brothers in Arms' 2005 y 2008). Se conserva el lanzamiento más antiguo.
    #    Mismo nombre con distinto desarrollador = juegos distintos, se mantienen.
    clave = ["game", "developer"]
    exactos = int(df.drop(columns="number").duplicated().sum())
    df = df.sort_values("fecha_lanzamiento")
    duplicados = int(df.duplicated(subset=clave).sum())
    df = df.drop_duplicates(subset=clave, keep="first").sort_values("number")
    pasos.append({"paso": f"Eliminar re-listados duplicados por juego + desarrollador ({duplicados}; filas idénticas: {exactos})",
                  "filas": len(df)})

    # 5. Propietarios: el rango de texto se convierte a categoría ordenada + mínimo, máximo y punto medio
    df["owners"] = pd.Categorical(df["owners"], categories=ORDEN_PROPIETARIOS, ordered=True)
    limites = df["owners"].astype(str).str.replace(",", "").str.split(r" \.\. ", expand=True)
    df["propietarios_min"] = pd.to_numeric(limites[0])
    df["propietarios_max"] = pd.to_numeric(limites[1])
    df["propietarios_medio"] = (df["propietarios_min"] + df["propietarios_max"]) / 2
    df["exito_200k"] = df["propietarios_min"] >= 200_000

    # 6. Precio: faltante = juego gratuito o sin precio publicado -> se marca, no se imputa
    df["sin_precio"] = df["price"].isna()
    df["banda_precio"] = df["price"].map(banda_precio)

    # 7. Faltantes en texto: desarrollador/publicador desconocido
    df["developer"] = df["developer"].fillna("Desconocido")
    df["publisher"] = df["publisher"].fillna("Desconocido")

    # 8. Metascore: solo una parte de los juegos tiene nota de la crítica (se deja NaN)
    df["tiene_metascore"] = df["metascore"].notna()

    # 9. Validación de rangos
    assert df["metascore"].dropna().between(0, 100).all(), "Metascore fuera de 0-100"
    assert (df["price"].dropna() >= 0).all(), "Precio negativo"
    assert (df[["average_playtime", "median_playtime"]].fillna(0) >= 0).all().all()
    assert not df.duplicated(subset=clave).any()

    columnas = ["game", "fecha_lanzamiento", "anio", "price", "sin_precio", "banda_precio",
                "owners", "propietarios_min", "propietarios_max", "propietarios_medio", "exito_200k",
                "developer", "publisher", "average_playtime", "median_playtime",
                "metascore", "tiene_metascore"]
    df = df[columnas].rename(columns={"game": "juego", "price": "precio_usd", "owners": "rango_propietarios",
                                      "developer": "desarrollador", "publisher": "publicador",
                                      "average_playtime": "tiempo_prom_2sem_min",
                                      "median_playtime": "tiempo_mediana_2sem_min"})
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(SALIDA, index=False, encoding="utf-8")

    resumen = {
        "filas_antes": n_inicial,
        "filas_despues": len(df),
        "filas_eliminadas": n_inicial - len(df),
        "pasos": pasos,
        "faltantes_despues": {c: int(v) for c, v in df.isna().sum().items() if v > 0},
        "juegos_sin_precio": int(df["sin_precio"].sum()),
        "juegos_con_metascore": int(df["tiene_metascore"].sum()),
        "rango_anios": [int(df["anio"].min()), int(df["anio"].max())],
    }
    (OUTPUTS / "resumen_limpieza.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
