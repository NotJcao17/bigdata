# Residuos en vía pública · Nueva York, 2025

Martínez Garcidueñas Aarón (81424) y Orozco Nieto Juan Carlos (82168). Tópicos de Big Data, tercer parcial.

## Abrir los tres entregables

1. **Presentación.** [Descargar las ocho diapositivas en PowerPoint](Residuos_NYC_2025.pptx).
2. **Notebook.** [Abrir en el workspace del equipo](https://dbc-b742f173-16f6.cloud.databricks.com/editor/notebooks/366521474074960?o=7474652868528115) · [Ejecución anual con resultados](https://dbc-b742f173-16f6.cloud.databricks.com/?o=7474652868528115#job/15703177002488/run/606560048366389) · [Código fuente](proyecto_2025.py).
3. **Dashboard.** Descarga [el libro empaquetado de Tableau](Residuos_NYC_2025.twbx) y ábrelo con Tableau Desktop o Reader. Contiene una extracción Hyper de [la tabla agregada anual](tableau_2025.csv). Puedes abrirlo sin una conexión activa a Databricks.

## La pregunta y los resultados

¿Cómo variaron las quejas por basura y limpieza durante 2025 y en qué distritos se concentraron? Los dos enlaces de la asignación corresponden a [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9). Construimos dos subconjuntos excluyentes a partir del tipo y el detalle. El análisis comprende las solicitudes creadas durante 2025 y asignadas al Departamento de Sanidad (DSNY).

| Indicador | Resultado |
|---|---:|
| Solicitudes DSNY descargadas | 326 780 |
| Reportes incluidos | 158 419 |
| Basura y recolección | 89 251 |
| Limpieza | 69 168 |
| Solicitudes fuera de las reglas temáticas | 168 361 |
| Reportes incluidos sin distrito válido | 2 329 |
| Filas de la tabla agregada | 5 022 |

Julio alcanzó 17 028 reportes frente a 8 883 en febrero. Las series alcanzaron sus máximos en meses distintos. Basura y recolección llegó a 9 451 en abril y limpieza a 7 727 en julio. Queens 12 acumuló 5 528 en el año. Los tres tipos más frecuentes fueron suciedad (61 047), recolección omitida (42 977) y vertidos ilegales (39 002). En conjunto representan el 90,3 %.

## Qué hace el notebook y cómo demostrarlo

1. **Ingesta.** Los archivos CSV mensuales conservan siete campos del JSON original de la API en el volumen de Unity Catalog. Abre el notebook anual y ejecuta **Run all** con el selector **actualizar = no** para reproducir la captura del equipo. Con **sí** el código consulta la API y reemplaza la captura mensual. La fuente puede recibir correcciones con el tiempo.
2. **Exploración y limpieza en PySpark.** La tabla Delta origen_2025 conserva las categorías excluidas. El código cuenta nulos y duplicados, valida fechas y compara el tipo y el detalle con las reglas. Por ejemplo, una queja por contenedor desbordado cuenta en basura y recolección. Una solicitud para instalar una papelera queda fuera. Los valores diarios extremos se muestran para revisión con los límites de Tukey.
3. **Integración.** clasificado_2025 reúne ambas series y conserva un identificador por solicitud. Un distrito inválido queda etiquetado para que el reporte siga contando en la ciudad. Varios ciudadanos pueden reportar el mismo incidente.
4. **Agregación con SQL.** tableau_2025 cuenta las solicitudes de cada combinación de mes, borough, distrito, serie y tipo. Las comprobaciones exigen 24 combinaciones mes-serie y que la suma coincida con los identificadores únicos.
5. **Exposición en Tableau.** Muestra las cuatro gráficas y elige QUEENS en el selector de zona. El total de las doce marcas mensuales para Queens debe ser 42 296. Al volver a Toda la ciudad debe ser 158 419. Explica por qué el ranking usa únicamente los distritos válidos y por qué cada visualización suma cantidad.
6. **Interpretación.** Un volumen alto ayuda a ubicar demanda de atención. Para comparar tasas harían falta denominadores de población y para explicar los cambios habría que estudiar el uso de 311 y las condiciones del servicio.

### Reproducir en otro workspace

Crea el esquema p3_residuos_nyc_311 en tu catálogo y el volumen administrado archivos en ese esquema. Ajusta las variables esquema y volumen del notebook si el catálogo se llama de otra forma. Con acceso de red a NYC Open Data el notebook descarga cualquier CSV mensual faltante. Si el cómputo restringe la salida a internet, ejecuta descargar.py para cada mes (por ejemplo, python descargar.py 2025-02 2025-02.csv) y sube los doce CSV al directorio anual dentro del volumen. Después ejecuta todas las celdas en orden.

---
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


