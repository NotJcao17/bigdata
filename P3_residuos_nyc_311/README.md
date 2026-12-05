# Residuos en vía pública · NYC 311

Martínez Garcidueñas Aarón y Orozco Nieto Juan Carlos. Tópicos de Big Data, tercer parcial.

## Piloto de enero de 2025

Este primer corte prueba el recorrido completo desde la API hasta el CSV para Tableau. La pregunta anual es cómo variaron las quejas por basura y limpieza y en qué áreas se concentraron. Enero permite validar las reglas y el ranking espacial. La evolución entre meses requiere completar el año.

### Reproducir

1. En un entorno Python con requests instalado, ejecutar desde esta carpeta:

       python descargar.py 2025-01 2025-01.csv

2. En Catalog de Databricks, abrir el volumen workspace.p3_residuos_nyc_311.archivos y subir el CSV con el nombre 2025-01.csv. Con el perfil local configurado se puede usar:

       databricks fs cp 2025-01.csv dbfs:/Volumes/workspace/p3_residuos_nyc_311/archivos/2025-01.csv --overwrite -p bigdata

3. Abrir piloto_enero.py como notebook de Databricks y seleccionar Run all con cómputo serverless. La ejecución regenera las tablas Delta enero_origen, enero_clasificado y enero_tableau dentro del esquema p3_residuos_nyc_311. Los chequeos detienen la ejecución ante identificadores en conflicto, fechas fuera de enero o solapamientos entre las dos series.
4. Descargar tableau_2025-01.csv del mismo volumen. En Tableau conectarlo como archivo de texto, usar mes como fecha y SUM(cantidad) como medida. Para el ranking de distritos, excluir «Sin distrito válido» solo en esa hoja. Para los totales, conservar todas las filas.

### Defender las decisiones

- La fuente es [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9). Se extraen solicitudes creadas por fecha local y asignadas a DSNY. Una solicitud representa un reporte ciudadano y varias solicitudes podrían referirse al mismo incidente.
- La tabla de origen conserva el tipo de problema, el detalle y las categorías excluidas. La segunda tabla aplica las reglas de inclusión documentadas en el notebook. La tercera agrupa por mes, borough, distrito comunitario, serie y tipo. El total de cantidad debe coincidir con los identificadores distintos de la segunda tabla.
- Los incidentes de suciedad y barrido se clasifican en limpieza. Los de recolección, vertidos y manejo de basura seleccionados se clasifican en basura y recolección. Los casos ambiguos requieren examinar el detalle. Por ejemplo, el piloto incluye contenedores desbordados y excluye quejas por obstrucción de la vía.
- El ranking compara números absolutos de reportes. La población y los hábitos de reporte pueden variar entre distritos. Antes de generalizar al año se debe revisar el inventario de tipos y detalles de los otros once meses.

### Resultado verificado de enero

El notebook procesó 26 370 solicitudes únicas de DSNY. Las reglas incluyeron 10 633 y excluyeron 15 737. La serie de basura y recolección sumó 6 159 y limpieza sumó 4 474. El CSV de Tableau contiene 381 grupos. Su medida cantidad suma exactamente 10 633. Entre los reportes incluidos, 130 carecen de distrito comunitario válido. El distrito 03 de Staten Island encabezó el ranking con 454 reportes, seguido del 01 de Brooklyn con 434.

[Ejecución del piloto en Databricks](https://dbc-b742f173-16f6.cloud.databricks.com/?o=7474652868528115#job/709350192242428/run/482638837427913).
