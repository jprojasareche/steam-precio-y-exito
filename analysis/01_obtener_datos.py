"""Etapa 1 - Obtener: descarga el dataset público de juegos de Steam (TidyTuesday 2019-07-30).

Fuente original: Steam Spy (https://steamspy.com), recopilado por Liza Wood y publicado
en el repositorio TidyTuesday (licencia CC0 1.0).
"""
from pathlib import Path
from urllib.request import urlopen
from datetime import date

URL = ("https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/"
       "data/2019/2019-07-30/video_games.csv")
RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "data" / "raw" / "video_games.csv"


def main():
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(URL, timeout=60) as resp:
        contenido = resp.read()
    DESTINO.write_bytes(contenido)
    (DESTINO.parent / "fecha_descarga.txt").write_text(
        f"Descargado el {date.today().isoformat()} desde {URL}\n", encoding="utf-8")
    print(f"Guardado {DESTINO} ({len(contenido):,} bytes)")


if __name__ == "__main__":
    main()
