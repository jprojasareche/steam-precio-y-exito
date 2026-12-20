# ¿Qué precio y qué calidad acompañan a un juego exitoso en Steam?

Proyecto final del curso **Fundamentos de Ciencia de Datos (ISIL, 2026-20)**.

**Pregunta principal:** ¿qué rango de precio y qué nivel de calidad (Metascore) se asocian con que un juego de PC
en Steam alcance 200 mil propietarios o más?
**Usuario:** un estudio independiente que debe decidir el precio de lanzamiento de su juego.

- Página publicada: https://jprojasareche.github.io/steam-precio-y-exito/
- Fuente de datos: Wood, L. (2019). *Video games dataset*. Steam Spy, vía TidyTuesday (licencia CC0).
  https://github.com/rfordatascience/tidytuesday/tree/master/data/2019/2019-07-30

## Estructura

```
data/raw/        datos originales descargados (no se editan a mano)
data/clean/      datos limpios generados por el código
analysis/        scripts de Python: obtención, limpieza, análisis y página
outputs/         tablas (CSV/JSON) y gráficos (PNG) generados
docs/            página publicada (index.html) creada a partir de outputs/
especificacion.md, datos.md, AGENTS.md, CLAUDE.md, memory.md   contexto del proyecto (skill inicia-tu-proyecto-datos)
```

## Cómo reproducir

```bash
pip install -r requirements.txt
python analysis/01_obtener_datos.py   # descarga data/raw/video_games.csv
python analysis/02_limpieza.py        # 26,688 -> 26,643 registros
python analysis/03_analisis.py        # estadísticas y 4 gráficos en outputs/
python analysis/04_generar_pagina.py  # genera docs/index.html
```

## Resultados principales

| Hallazgo | Dato |
| --- | --- |
| Juegos con ≥ 200 mil propietarios | 9.3% del total |
| Éxito en juegos de menos de US$5 | 4.2% |
| Éxito en juegos de US$20–39.99 | 24.5% |
| Éxito con Metascore < 60 vs 80–89 | 16.1% vs 64.2% |
| Lanzamientos en 2013 vs 2018 | 556 vs 8,845 |

## Herramientas

Python 3.13, pandas, NumPy, Matplotlib. Asistente de programación: Claude Code, con la skill
`inicia-tu-proyecto-datos` como guía para la estructura y los archivos de contexto.
