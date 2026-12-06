# Revisión de la rúbrica del tercer parcial

**Proyecto:** Residuos en vía pública, Nueva York, enero–diciembre de 2025. **Equipo:** Aarón Martínez Garcidueñas y Juan Carlos Orozco Nieto.

Los puntos indican el peso de cada criterio. La calificación y la evaluación oral corresponden al docente. El [PowerPoint](Residuos_NYC_2025.pptx), el [notebook](proyecto_2025.py) y el [dashboard](Residuos_NYC_2025.twbx) se encuentran en la misma carpeta de main.

## Presentación · 20 puntos

| Criterio | Puntos | Evidencia |
|---|---:|---|
| Planteamiento del problema | 3 | Diapositivas 1–2: integrantes, contexto del 311 y pregunta temporal y territorial. La 12 explica la utilidad y el límite de los conteos. |
| Arquitectura de la solución | 3 | Diapositiva 7: diagrama desde NYC 311 hasta Tableau; volumen, PySpark, SQL y tablas Delta. |
| Metodología | 2 | Diapositivas 3–7: campos descargados, ejemplos reales, reglas de selección, distritos, revisión del folio y agregación. |
| Presentación e interpretación de resultados | 3 | Diapositivas 8–11: tendencia, comparación de series, distritos y tipos. Cada gráfica tiene interpretación numérica. |
| Conclusiones | 2 | Diapositiva 12: julio y Queens 12; alcance de una medición basada en reportes ciudadanos. |
| Calidad del material | 2 | PPTX editable de 12 diapositivas, títulos breves, cuatro gráficas, fuentes y un registro real explicado campo a campo. |
| Dominio individual | 5 | Se acredita en vivo. Cada integrante debe poder explicar el filtro DSNY, justificar una inclusión y una exclusión, leer el GROUP BY y demostrar el filtro Queens. |

## Notebook · 60 puntos

[Ver la ejecución anual en Databricks](https://dbc-b742f173-16f6.cloud.databricks.com/?o=7474652868528115#job/341449618474848/run/780667326272428). La tarea anual terminó en SUCCESS usando los doce CSV guardados. El código de ingesta también permite consultar de nuevo la fuente.

| Criterio | Puntos | Evidencia |
|---|---:|---|
| Planteamiento del problema | 3 | Portada del notebook con integrantes, contexto, pregunta, objetivo y unidad de análisis. |
| Identificación de fuentes | 3 | Enlaces al registro NYC 311 y a su API en NYC Open Data. Los dos subconjuntos asignados se distinguen por tipo y detalle; se documentan JSON, CSV, Delta y periodo. |
| Ingesta | 5 | descargar consulta el conteo esperado, pagina por folio y valida el total antes de guardar. El bucle mensual lee o descarga los doce archivos. |
| Arquitectura y almacenamiento | 6 | Catálogo workspace, esquema p3_residuos_nyc_311, volumen archivos, directorio anual y tablas origen_2025, clasificado_2025 y tableau_2025. |
| Exploración | 5 | Número de filas y columnas, esquema, nulos por columna, duplicados, identidades conflictivas, folios de ejemplo e inventario tipo–detalle. |
| Reglas de limpieza | 3 | Agencia y fecha válidas, folio único, reglas temáticas, límites por distrito y límites de Tukey para detectar días atípicos. |
| Limpieza y transformación | 5 | Deduplicación, normalización de texto y fecha, etiqueta de distrito desconocido y creación de mes y serie. |
| Integración | 6 | Los doce meses se leen juntos; los dos subconjuntos se integran en clasificado_2025 con serie como identificador. Se verifica que ningún folio pertenezca a ambos y que existan las 24 combinaciones de mes y grupo. |
| Procesamiento y análisis | 8 | PySpark clasifica y revisa los registros; Spark SQL agrupa y suma para los cuatro análisis. |
| Preparación para Tableau | 5 | Tabla Delta y CSV con 5 022 filas agregadas. La suma de cantidad coincide con 158 419 folios incluidos. |
| Documentación | 5 | Celdas Markdown, comentarios, definición de campos, ejemplos y resultados consultables en la ejecución enlazada. |
| Calidad y funcionamiento del código | 4 | Ejecución completa desde bigdata con la captura guardada; controles de conteo, solapamientos y cobertura temporal. |
| Conclusiones | 2 | Último bloque: máximo y mínimo mensual, distrito líder e interpretación del volumen reportado. |

## Dashboard y repositorio · 20 puntos

| Criterio | Puntos | Evidencia |
|---|---:|---|
| Visualización 1 · Tendencia mensual | 3 | Total mensual usa mes y SUM(cantidad); abarca los doce meses. |
| Visualización 2 · Distritos con más quejas | 3 | Barras ordenadas por cantidad. Solo este ranking excluye Sin distrito válido. |
| Visualización 3 · Distribución por tipo | 3 | Reportes por tipo presenta las diez categorías incluidas, ordenadas por volumen. |
| Visualización 4 · Comparativo de ambas series | 3 | Dos líneas mensuales en la misma escala, diferenciadas por serie. |
| Integración del dashboard | 2 | Las cuatro hojas comparten el mismo resumen procesado en Databricks y se muestran en un solo tablero. |
| Diseño y comunicación | 2 | Título, periodo, integrantes, fuente, títulos de hojas, ejes y leyenda de las series. El libro empaqueta los datos para abrirse en Reader. |
| Interactividad | 2 | Se comprobó en Reader que el selector QUEENS devuelve 42 296 y Toda la ciudad devuelve 158 419. |
| Cumplimiento del objetivo | 2 | Se pueden contrastar meses, zonas, distritos y problemas para explicar dónde y cuándo se concentró la demanda reportada. |

## Entrega y exposición

- Entregar el PPTX y el enlace a la carpeta del proyecto en GitHub. Ahí se incluyen el notebook de Databricks, el CSV agregado, la guía y el dashboard interactivo.
- Exponer en el orden solicitado: presentación, ejecución del notebook en Databricks y demostración del dashboard en Tableau. Las capturas ayudan a ensayar; el día de la evaluación conviene abrir el TWBX y mover el selector.
- Ambos integrantes deben participar y comprender el flujo completo. Practicar con el folio 63592824, reconstruir el total de las dos series y explicar por qué Queens y el distrito 12 de Queens tienen cifras distintas.
