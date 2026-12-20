# Datos

- **Fuente:** https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/data/2019/2019-07-30/video_games.csv
- **Origen:** estimaciones de Steam Spy (https://steamspy.com), recopiladas por Liza Wood (2019) y publicadas en TidyTuesday.
- **Licencia:** repositorio TidyTuesday con licencia CC0 1.0 (dominio público). Se descarga sin pagar ni iniciar sesión.
- **Método:** descarga directa con `analysis/01_obtener_datos.py` (fecha registrada en `data/raw/fecha_descarga.txt`).
- **Datos personales:** ninguno; cada fila es un juego.

## Diccionario (original → limpio)
| Original | Limpio | Tipo | Significado | Unidad |
| --- | --- | --- | --- | --- |
| number | — | entero | índice del dataset (se descarta) | — |
| game | juego | texto | nombre del juego | — |
| release_date | fecha_lanzamiento, anio | fecha / entero | fecha de lanzamiento | — |
| price | precio_usd, sin_precio, banda_precio | decimal / bool / categoría | precio de lista | US$ |
| owners | rango_propietarios, propietarios_min/max/medio, exito_200k | categoría / número / bool | propietarios estimados | personas |
| developer | desarrollador | texto | estudio desarrollador | — |
| publisher | publicador | texto | publicador | — |
| average_playtime | tiempo_prom_2sem_min | decimal | tiempo promedio en las últimas 2 semanas | minutos |
| median_playtime | tiempo_mediana_2sem_min | decimal | tiempo mediano en las últimas 2 semanas | minutos |
| metascore | metascore, tiene_metascore | decimal / bool | nota de la crítica | 0–100 |

## Problemas detectados y reglas de limpieza
| Problema | Regla | Filas afectadas |
| --- | --- | --- |
| Espacios duros (U+00A0) en `owners` | reemplazar por espacio normal | todas |
| Juegos sin nombre | eliminar | 3 |
| Fecha sin día ("Jun 2009") | asumir día 1 | 41 |
| Fecha no interpretable | eliminar | 1 |
| Re-listados (mismo juego y desarrollador, otra fecha) | conservar el más antiguo | 41 |
| Precio faltante | marcar `sin_precio`, no imputar | 3,092 |
| Metascore faltante | dejar NaN | 23,810 |
| Desarrollador/publicador faltante | "Desconocido" | ~150 |
| Tiempo de juego = últimas 2 semanas | se interpreta como actividad reciente | — |
