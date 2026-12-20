# Memoria del proyecto

## Estado actual
Obtención, limpieza, análisis y página generados y verificados en local. Pendiente: subir a GitHub y activar GitHub Pages.

## Decisiones confirmadas
- Tema: videojuegos. Dataset Steam Spy / TidyTuesday 2019 (CC0) por ser público, descargable sin login y con variables de precio, éxito y calidad.
- "Éxito" = ≥ 200 mil propietarios (límite inferior del rango estimado).
- Clave de duplicados: juego + desarrollador (no juego solo, porque hay juegos distintos con el mismo nombre).
- Precio faltante no se imputa a 0: incluye juegos gratuitos y retirados.

## Comprobaciones ejecutadas
| Etapa | Comprobación | Resultado esperado | Estado |
| --- | --- | --- | --- |
| Obtener | filas descargadas | 26,688 | ✅ |
| Limpiar | filas finales | 26,643 | ✅ |
| Limpiar | asserts de rango y duplicados | sin errores | ✅ |
| Analizar | 4 gráficos con título, ejes y fuente | outputs/fig1–fig4 | ✅ |
| Publicar | página local carga y muestra los 4 gráficos | docs/index.html | ✅ |
| Publicar | URL pública accesible | GitHub Pages | pendiente |

## Registro de IA
| Pedido al agente | Aceptado / cambiado | Cómo se comprobó |
| --- | --- | --- |
| Proponer dataset de videojuegos | Aceptado: Steam Spy / TidyTuesday | Se revisó el README y la licencia del repositorio fuente |
| Eliminar duplicados | Cambiado: la primera propuesta usaba juego + fecha + desarrollador y encontraba 0 duplicados; al revisar los 77 nombres repetidos se vio que eran re-listados con otra fecha → clave juego + desarrollador (41) | Inspección manual de los nombres repetidos (p. ej. "Brothers in Arms", 2005 y 2008) |
| Tratar precio faltante como 0 | Rechazado: incluía juegos retirados (p. ej. "Sam & Max 104") | Revisión de ejemplos con precio NaN |
| Correlación de Spearman | Aceptado, calculada como Pearson sobre rangos | Recalculada a mano con `rank()`: ρ = 0.39 |

## Preguntas abiertas
- ¿Conviene añadir géneros (otro dataset) para controlar el tipo de juego?

## Próximo paso
Crear repositorio en GitHub, subir la carpeta, activar Pages desde `/docs` y actualizar `URL_REPO` en `analysis/04_generar_pagina.py`.
