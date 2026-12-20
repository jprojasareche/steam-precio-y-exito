# Especificación

## Pregunta principal
¿Qué rango de precio y qué nivel de calidad (Metascore) se asocian con que un juego de PC en Steam alcance
una base grande de jugadores (≥ 200 mil propietarios estimados)?

## Usuario y decisión
Estudio independiente de videojuegos que prepara un lanzamiento en Steam. Decisión: precio de lanzamiento y
cuánto invertir en calidad y reseñas antes de publicar.

## Alcance
- Incluye: juegos de Steam lanzados 2004–2018 (dataset Steam Spy / TidyTuesday).
- Queda para después: modelos predictivos, géneros, datos de reseñas de usuarios, datos posteriores a 2019.

## Flujo
obtener (`01_obtener_datos.py`) → limpiar (`02_limpieza.py`) → analizar y visualizar (`03_analisis.py`) → publicar (`04_generar_pagina.py`, `docs/`)

## Preguntas de análisis
| # | Pregunta | Cálculo | Gráfico |
| --- | --- | --- | --- |
| P1 | ¿Cuántos juegos se lanzan por año? | conteo por año, % éxito por año | barras |
| P2 | ¿Qué rango de precio tiene más juegos con ≥ 200k propietarios? | % por banda de precio | barras |
| P3 | ¿Mejor Metascore = más propietarios? | % éxito y mediana por banda, correlación de Spearman | cajas (escala log) |
| P4 | ¿Qué juegos se siguen jugando? | % con tiempo mediano > 0 en 2 semanas | barras (2 paneles) |

## Supuestos
- "Éxito" = límite inferior del rango de propietarios ≥ 200,000.
- Precio faltante = gratis o sin precio publicado; no se imputa.
- Fechas sin día ("Jun 2009") se fijan al día 1.

## Criterios de aceptación
| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Obtener | archivo descargado | 26,688 filas | ✅ |
| Limpiar | sin duplicados por juego + desarrollador | 0 duplicados | ✅ |
| Limpiar | rangos válidos | Metascore 0–100, precio ≥ 0 | ✅ (assert) |
| Analizar | gráficos con título, ejes y fuente | 4 PNG en outputs/ | ✅ |
| Publicar | página carga en URL pública | docs/index.html en GitHub Pages | pendiente |
