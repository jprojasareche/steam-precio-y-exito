"""Etapa 4 - Publicar: genera docs/index.html solo con resultados producidos por los scripts anteriores.

Entradas: outputs/resumen_limpieza.json, outputs/resultados.json, outputs/fig*.png
Salida  : docs/index.html y docs/img/*.png  (GitHub Pages sirve la carpeta docs/)
"""
import json
import shutil
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
OUTPUTS = RAIZ / "outputs"
DOCS = RAIZ / "docs"

# Cambia esta URL por la de tu repositorio después de crearlo en GitHub
URL_REPO = "https://github.com/jprojasareche/steam-precio-y-exito"
URL_DATOS = "https://github.com/rfordatascience/tidytuesday/tree/master/data/2019/2019-07-30"


def num(v, dec=0):
    return f"{v:,.{dec}f}"


def fila(celdas, tag="td"):
    return "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in celdas) + "</tr>"


def main():
    limp = json.loads((OUTPUTS / "resumen_limpieza.json").read_text(encoding="utf-8"))
    r = json.loads((OUTPUTS / "resultados.json").read_text(encoding="utf-8"))
    (DOCS / "img").mkdir(parents=True, exist_ok=True)
    for png in OUTPUTS.glob("fig*.png"):
        shutil.copy(png, DOCS / "img" / png.name)

    precio = {d["banda_precio"]: d for d in r["por_precio"]}
    meta = {d["banda_metascore"]: d for d in r["por_metascore"]}
    act = {d["banda_precio"]: d for d in r["activos_por_precio"]}
    anio = {d["anio"]: d for d in r["por_anio"]}
    a0, a1 = limp["rango_anios"]

    tabla_limpieza = "".join(fila([escape(p["paso"]), num(p["filas"])]) for p in limp["pasos"])
    tabla_limpieza += fila(["<strong>Registros finales</strong>", f"<strong>{num(limp['filas_despues'])}</strong>"])

    tabla_desc = "".join(
        fila([escape(d["variable"]), num(d["n"]), num(d["media"], 2), num(d["mediana"], 2),
              num(d["desv_estandar"], 2), num(d["minimo"], 2), num(d["maximo"], 2)])
        for d in r["descriptivas"])

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>¿Qué precio y qué calidad acompañan a un juego exitoso en Steam?</title>
<style>
  :root {{ --azul:#2563eb; --naranja:#ea580c; --tinta:#111827; --gris:#6b7280; --fondo:#f8fafc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--tinta);
         background:var(--fondo); line-height:1.6; }}
  header {{ background:#0f172a; color:#fff; padding:3rem 1.25rem 2.5rem; }}
  header .wrap {{ max-width:960px; margin:auto; }}
  header p.kicker {{ color:#93c5fd; text-transform:uppercase; letter-spacing:.08em; font-size:.8rem; margin:0 0 .5rem; }}
  header h1 {{ margin:0 0 .75rem; font-size:clamp(1.6rem,3.5vw,2.4rem); line-height:1.2; }}
  header p {{ margin:.25rem 0; color:#cbd5e1; max-width:720px; }}
  main {{ max-width:960px; margin:auto; padding:1.5rem 1.25rem 3rem; }}
  section {{ background:#fff; border:1px solid #e5e7eb; border-radius:12px; padding:1.5rem; margin:1.25rem 0; }}
  h2 {{ margin-top:0; font-size:1.35rem; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:1rem; }}
  .kpi {{ border-left:4px solid var(--azul); padding:.5rem .9rem; background:var(--fondo); border-radius:6px; }}
  .kpi b {{ display:block; font-size:1.6rem; }}
  .kpi span {{ color:var(--gris); font-size:.9rem; }}
  figure {{ margin:1rem 0; }}
  figure img {{ width:100%; height:auto; border:1px solid #e5e7eb; border-radius:8px; }}
  .interp {{ background:#eff6ff; border-left:4px solid var(--azul); padding:.75rem 1rem; border-radius:6px; }}
  table {{ border-collapse:collapse; width:100%; font-size:.9rem; }}
  th, td {{ text-align:left; padding:.45rem .6rem; border-bottom:1px solid #e5e7eb; }}
  td:not(:first-child), th:not(:first-child) {{ text-align:right; }}
  .scroll {{ overflow-x:auto; }}
  ol li, ul li {{ margin:.35rem 0; }}
  footer {{ text-align:center; color:var(--gris); font-size:.85rem; padding:1rem; }}
  a {{ color:var(--azul); }}
</style>
</head>
<body>
<header><div class="wrap">
  <p class="kicker">Proyecto de ciencia de datos · Fundamentos de Ciencia de Datos</p>
  <h1>¿Qué precio y qué calidad acompañan a un juego exitoso en Steam?</h1>
  <p>Análisis de {num(limp['filas_despues'])} juegos de PC publicados en Steam entre {a0} y {a1}, pensado para
     estudios independientes que deben decidir el precio de lanzamiento de su juego.</p>
</div></header>
<main>

<section>
  <h2>Resumen</h2>
  <div class="kpis">
    <div class="kpi"><b>{num(limp['filas_despues'])}</b><span>juegos analizados ({a0}–{a1})</span></div>
    <div class="kpi"><b>{r['pct_menos_20k']}%</b><span>tiene menos de 20 mil propietarios</span></div>
    <div class="kpi"><b>{r['pct_exito_global']}%</b><span>llega a 200 mil propietarios o más</span></div>
    <div class="kpi"><b>{r['spearman_metascore_propietarios']:.2f}</b><span>correlación (Spearman) entre Metascore y propietarios</span></div>
  </div>
</section>

<section>
  <h2>1. Pregunta, datos y alcance</h2>
  <p><strong>Pregunta principal:</strong> ¿qué rango de precio y qué nivel de calidad (nota de la crítica) se asocian
  con que un juego de PC en Steam alcance una base grande de jugadores (200 mil propietarios o más)?</p>
  <p><strong>Para quién:</strong> un estudio independiente que prepara el lanzamiento de su juego y debe decidir el precio
  y cuánto invertir en pulir la calidad antes de salir.</p>
  <p><strong>Datos:</strong> estimaciones de Steam Spy recopiladas por Liza Wood y publicadas en el proyecto
  <a href="{URL_DATOS}">TidyTuesday (30/07/2019)</a> bajo licencia CC0 (uso libre). Variables: nombre, fecha de lanzamiento,
  precio en US$, rango estimado de propietarios, desarrollador, publicador, tiempo de juego promedio y mediano en
  las últimas 2 semanas (minutos) y Metascore (0–100).</p>
</section>

<section>
  <h2>2. Limpieza de datos</h2>
  <p>El script <code>analysis/02_limpieza.py</code> quita espacios duros y espacios sobrantes, convierte la fecha de texto
  a fecha, convierte el rango de propietarios en una categoría ordenada con mínimo, máximo y punto medio, marca los juegos
  sin precio (gratuitos o retirados) sin inventar un valor, y elimina juegos re-listados con el mismo nombre y desarrollador.</p>
  <div class="scroll"><table>
    <thead>{fila(["Paso", "Registros"], "th")}</thead>
    <tbody>{tabla_limpieza}</tbody>
  </table></div>
  <p>Valores faltantes que se conservan: precio en {num(limp['juegos_sin_precio'])} juegos (gratis o sin precio) y Metascore
  en {num(limp['faltantes_despues'].get('metascore', 0))} juegos (solo {num(limp['juegos_con_metascore'])} tienen nota de la crítica).</p>
</section>

<section>
  <h2>3. Estadísticas descriptivas</h2>
  <div class="scroll"><table>
    <thead>{fila(["Variable", "n", "Media", "Mediana", "Desv. est.", "Mín.", "Máx."], "th")}</thead>
    <tbody>{tabla_desc}</tbody>
  </table></div>
  <p>La media de propietarios ({num(r['descriptivas'][2]['media'])}) es muy superior a la mediana
  ({num(r['descriptivas'][2]['mediana'])}): unos pocos juegos concentran a la mayoría de jugadores. Por eso se usan
  porcentajes y medianas en lugar de promedios.</p>
</section>

<section>
  <h2>4. Visualizaciones</h2>

  <h3>P1. ¿Cuántos juegos se lanzan en Steam cada año?</h3>
  <figure><img src="img/fig1_lanzamientos_por_anio.png" alt="Barras con el número de juegos lanzados por año en Steam"></figure>
  <p class="interp">Los lanzamientos pasaron de {num(r['por_anio'][-6]['juegos'])}
  en {r['por_anio'][-6]['anio']} a {num(r['por_anio'][-1]['juegos'])} en {r['por_anio'][-1]['anio']}. La competencia por la atención del jugador
  se multiplicó: entre los juegos lanzados en {r['por_anio'][-1]['anio']} solo el {r['por_anio'][-1]['pct_exito']}% alcanzó 200 mil propietarios,
  frente al {r['por_anio'][-6]['pct_exito']}% de los lanzados en {r['por_anio'][-6]['anio']} (los juegos recientes también han tenido menos tiempo para venderse).</p>

  <h3>P2. ¿Qué rango de precio tiene más juegos con 200 mil propietarios o más?</h3>
  <figure><img src="img/fig2_exito_por_precio.png" alt="Porcentaje de juegos con al menos 200 mil propietarios por rango de precio"></figure>
  <p class="interp">Los juegos baratos son los menos exitosos: solo el {precio['< US$5']['pct_exito']}% de los juegos de menos de US$5
  llega a 200 mil propietarios, frente al {precio['US$10–19.99']['pct_exito']}% entre US$10 y 19.99 y el {precio['US$20–39.99']['pct_exito']}%
  entre US$20 y 39.99. Un precio bajo no compensa la falta de visibilidad; probablemente el precio refleja la inversión y la
  ambición del juego, no su causa.</p>

  <h3>P3. ¿Una mejor nota de la crítica se asocia con más propietarios?</h3>
  <figure><img src="img/fig3_metascore_vs_propietarios.png" alt="Diagramas de caja de propietarios según rango de Metascore"></figure>
  <p class="interp">Sí. Entre los juegos con Metascore, el {meta['< 60']['pct_exito']}% de los que tienen menos de 60 puntos supera 200 mil
  propietarios, contra el {meta['80–89']['pct_exito']}% de los que obtienen 80–89 y el {meta['90–100']['pct_exito']}% de los de 90 o más.
  La mediana sube de {num(meta['< 60']['propietarios_mediana'])} a {num(meta['90–100']['propietarios_mediana'])} propietarios. La correlación
  de Spearman es moderada (ρ = {r['spearman_metascore_propietarios']:.2f}). Además, tener una reseña ya es señal de visibilidad: el
  {r['pct_exito_con_nota']}% de los juegos con nota supera 200 mil propietarios, frente al {r['pct_exito_sin_nota']}% de los que no tienen.</p>

  <h3>P4. ¿Qué juegos se siguen jugando?</h3>
  <figure><img src="img/fig4_juegos_activos.png" alt="Porcentaje de juegos con actividad en las últimas dos semanas por precio y Metascore"></figure>
  <p class="interp">Solo el {r['pct_activos_global']}% de todos los juegos tuvo un tiempo de juego mediano mayor a cero en las dos
  semanas medidas. La actividad crece con el precio ({act['< US$5']['pct_activos']}% en juegos de menos de US$5 frente a
  {act['≥ US$40']['pct_activos']}% en los de US$40 o más) y con la nota de la crítica ({r['activos_por_metascore']['< 60']}% con menos de 60
  frente a {r['activos_por_metascore']['90–100']}% con 90 o más).</p>
</section>

<section>
  <h2>5. Hallazgos</h2>
  <ol>
    <li><strong>Vender barato no garantiza alcance.</strong> Los juegos de menos de US$5 son el grupo más grande
      ({num(precio['< US$5']['juegos'])} juegos) y el que menos llega a 200 mil propietarios ({precio['< US$5']['pct_exito']}%).
      El rango de US$10–39.99 concentra tasas de éxito entre {precio['US$10–19.99']['pct_exito']}% y {precio['US$20–39.99']['pct_exito']}%.</li>
    <li><strong>La calidad percibida marca una gran diferencia.</strong> Pasar de un Metascore menor a 60 a uno de 80–89 multiplica
      por {meta['80–89']['pct_exito'] / meta['< 60']['pct_exito']:.1f} la proporción de juegos que superan 200 mil propietarios.</li>
    <li><strong>El mercado está saturado.</strong> En {r['por_anio'][-1]['anio']} se lanzaron {num(r['por_anio'][-1]['juegos'])} juegos
      y el {r['pct_menos_20k']}% del catálogo tiene menos de 20 mil propietarios: destacar exige calidad y visibilidad, no solo precio.</li>
  </ol>
  <p><strong>Recomendación para un estudio indie:</strong> no competir por precio mínimo; ubicar el juego en un rango
  de US$10–20 si su contenido lo justifica e invertir en pulir la calidad y conseguir reseñas de la crítica antes del lanzamiento.</p>
</section>

<section>
  <h2>6. Limitaciones y ética</h2>
  <ul>
    <li>Los propietarios son <em>rangos estimados</em> por Steam Spy, no ventas reales; se usa el punto medio o el límite inferior.</li>
    <li>El tiempo de juego corresponde solo a las 2 semanas previas a la recolección (2019), por eso muchos valores son cero.</li>
    <li>Solo {num(limp['juegos_con_metascore'])} juegos tienen Metascore, y suelen ser los más visibles (sesgo de selección).</li>
    <li>Precio faltante mezcla juegos gratuitos y juegos retirados de la tienda; se analizan aparte.</li>
    <li>Los datos muestran <em>asociación</em>, no causalidad: subir el precio de un juego no lo hará más exitoso.</li>
    <li>Ética: los datos son agregados por juego, sin información personal de jugadores. Se cita la fuente y se respeta la licencia CC0.</li>
  </ul>
</section>

<section>
  <h2>Fuente y reproducibilidad</h2>
  <p>Wood, L. (2019). <em>Video games dataset</em> [Conjunto de datos]. Steam Spy, vía R for Data Science Online Learning
  Community, TidyTuesday. <a href="{URL_DATOS}">{URL_DATOS}</a></p>
  <p>Código, datos y gráficos: <a href="{URL_REPO}">{URL_REPO}</a>. Todo lo que aparece en esta página fue generado
  por los scripts de Python del repositorio (pandas y Matplotlib).</p>
</section>
</main>
<footer>Proyecto académico · Fundamentos de Ciencia de Datos · Página generada por <code>analysis/04_generar_pagina.py</code></footer>
</body>
</html>
"""
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print(f"Página generada: {DOCS / 'index.html'}")


if __name__ == "__main__":
    main()
