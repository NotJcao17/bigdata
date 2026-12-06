# Residuos en vía pública · Nueva York, 2025

Aarón Martínez Garcidueñas (81424) y Juan Carlos Orozco Nieto (82168). Tópicos de Big Data, tercer parcial.

## Si es la primera vez que abres el proyecto

El 311 es el servicio de atención ciudadana de Nueva York. Cuando alguien reporta un problema, se genera una solicitud con un folio, fecha, tipo de problema y ubicación. La pregunta del equipo es cuándo y dónde se reportaron problemas de residuos en la vía pública durante 2025. Medimos reportes ciudadanos. Un mismo incidente puede dar lugar a varios folios.

| Para qué lo necesitas | Qué abres | Qué haces ahí |
|---|---|---|
| Explicar el proyecto al grupo | El archivo [PowerPoint](Residuos_NYC_2025.pptx) | Empieza por los registros originales, los dos ejemplos de contenedor y la división territorial. Después revisa el método y las gráficas. |
| Enseñar cómo obtuvimos las cifras | [El notebook anual en Databricks](https://dbc-b742f173-16f6.cloud.databricks.com/editor/notebooks/1181651870457882?o=7474652868528115) | Un notebook es un cuaderno de código: cada bloque puede ejecutar una operación y mostrar su resultado. Para ver la corrida anterior entra al enlace de ejecución de abajo. Para repetirla en el notebook, deja **actualizar = no** y pulsa **Run all**. |
| Explorar las cuatro gráficas | Tableau Reader en Windows y el archivo [Residuos_NYC_2025.twbx](Residuos_NYC_2025.twbx) | En el Explorador, abre la carpeta del proyecto y haz doble clic en el archivo. Si Windows pregunta con qué abrirlo, selecciona **Tableau Reader**. También puedes buscar **Tableau Reader** en Inicio y elegir **Archivo → Abrir**. Los datos están dentro del archivo y se puede volver a abrir después de cerrar Databricks. |
| Compartir con el docente | [Carpeta de entrega en main](https://github.com/NotJcao17/bigdata/tree/main/P3_residuos_nyc_311) | Los archivos se encuentran en la rama principal del repositorio bigdata. |

## Databricks, paso a paso

**Workspace → tu carpeta de usuario → bigdata → P3_residuos_nyc_311 → proyecto_2025.** Es un notebook, un cuaderno que intercala texto, instrucciones de Python o SQL y resultados. El otro cuaderno, piloto_enero, sirvió para ensayar con un mes. La carpeta de prueba externa se eliminó. La ubicación de la entrega está dentro de bigdata.

1. Abre proyecto_2025 con el enlace de arriba. Deja **actualizar = no** para usar los mismos archivos del análisis. Si la interfaz pide elegir cómputo, selecciona **Serverless**. El cómputo es la máquina que hará las operaciones.
2. Pulsa **Run all / Ejecutar todo**. Databricks recorre las celdas de arriba abajo. Las de texto explican y las de código trabajan. El botón triangular junto a una celda ejecuta solo esa celda. Si empiezas por la mitad en una sesión nueva, pueden faltar variables creadas más arriba.
3. Lee las salidas debajo de cada bloque. En exploración se ven las siete columnas, dos folios de ejemplo y las combinaciones de tipo y detalle. Al final se muestran los meses extremos y el distrito con más reportes. También puedes abrir la ejecución guardada y elegir la tarea **anual** para ver los resultados que ya se generaron.
4. Para encontrar los datos, entra a **Catalog → workspace → p3_residuos_nyc_311**. El catálogo es el contenedor principal y el esquema organiza las tablas de este trabajo. Dentro del volumen **archivos → anual** están los doce CSV mensuales. **archivos → tableau_2025.csv** contiene el resumen. Bajo **Tables** están origen_2025 (326 780 solicitudes), clasificado_2025 (158 419 folios seleccionados) y tableau_2025 (5 022 combinaciones). Una tabla Delta mantiene los datos guardados después de que termina el cómputo.
5. Al repetir la ejecución se vuelven a escribir esas tres tablas y el CSV del volumen. El archivo .twbx de tu computadora contiene una copia de la captura de la entrega. Para mostrar las gráficas basta abrirlo en Tableau Reader.

Ruta completa de los archivos mensuales: `/Volumes/workspace/p3_residuos_nyc_311/archivos/anual/`. En el código, `workspace.p3_residuos_nyc_311.origen_2025` indica catálogo, esquema y tabla, en ese orden.

## Leer el código de principio a fin

| Bloque del notebook | Qué significa el código y qué conviene mirar |
|---|---|
| Bibliotecas y variables | import pone herramientas a disposición de Python. requests consulta la API (la dirección de internet que entrega registros); csv escribe las filas; Path construye rutas; date calcula el periodo; F es el nombre corto para las funciones de PySpark. FIELDS guarda los siete nombres de columna. |
| descargar(mes, destino) | def define una receta que se puede llamar varias veces. La fecha inicial entra en el filtro y el primer día del mes siguiente queda fuera. En diciembre, el final pasa al 1 de enero de 2026. El otro requisito es agency = DSNY. |
| consultar y paginar | La función interna consultar envía una petición y devuelve JSON, un formato de campos y valores. Primero solicita count(*) para saber cuántos registros debe recibir. El ciclo while pide hasta 10 000 por página, ordena por folio y avanza el desplazamiento. Retry permite repetir ciertas peticiones si el servidor falla. |
| Guardar la descarga | DictWriter coloca cada campo en su columna y escribe la cabecera. Mientras llegan datos, se usa un archivo .part. Solo al coincidir la cantidad recibida y esperada se sustituye el CSV definitivo. |
| Preparar el año | El selector actualizar decide si se usa la copia existente. range(1, 13) recorre enero a diciembre. archivos es una lista de las doce rutas que leerá Spark. |
| Leer y explorar | spark.read lee los CSV con encabezados y esquema explícito. bronce es el nombre de esa tabla en el código. guardar registra una tabla Delta con overwrite, que reemplaza la versión anterior. printSchema enseña los tipos; isNull cuenta huecos por columna; groupBy y count permiten descubrir las combinaciones originales de tipo y detalle. |
| Depurar folios | dropDuplicates elimina filas idénticas en los siete campos. countDistinct cuenta folios diferentes. assert detiene la ejecución si un folio tiene versiones en conflicto o falta su identificador. Otro control comprueba agencia y año. |
| Clasificar | trim quita espacios. isin compara un valor contra una lista; & significa «y» y la barra vertical significa «o». Se definen dos condiciones llamadas limpieza y basura. withColumn y when crean serie. dropna elimina de la selección las filas a las que no se asignó grupo. Antes se comprueba que ningún folio satisfaga ambos. |
| Preparar la geografía y el mes | upper unifica mayúsculas; regexp_extract separa el número de distrito y la zona; los límites varían según el borough. lpad convierte 1 en 01 para comparar números de dos dígitos. Si algo falla se escribe Sin distrito válido. to_date y trunc agrupan las fechas por mes. plata conserva los folios incluidos. |
| Contar con SQL | SELECT escoge columnas, GROUP BY reúne filas con los mismos valores y COUNT(*) cuenta cuántos folios hay en cada conjunto. oro es la tabla resumida. SUM(cantidad) permite volver a sumar por mes, distrito, tipo o grupo. Se verifica que haya 24 combinaciones mes-grupo y que los totales coincidan con los folios únicos. |
| Mostrar y exportar | display muestra tablas bajo la celda. ORDER BY ordena los resultados. El ranking excluye los distritos sin ubicación válida; el total de ciudad los conserva. Solo el resumen se convierte a una tabla de pandas y se escribe en CSV para Tableau. |
| Revisar días extremos | Se construye un calendario de 365 días. Un left join conserva incluso días sin solicitudes incluidas y fillna asigna cero a esos días. Q1 y Q3 son los percentiles 25 y 75 del conteo diario. Se marcan los días fuera de Q1 − 1,5 × (Q3 − Q1) o Q3 + 1,5 × (Q3 − Q1) para revisión. Se mantienen en el análisis. |
| Leer los hallazgos | La última celda suma por mes, ordena de mayor a menor y al revés, e imprime máximo, mínimo y distrito líder. Estos valores sustentan las conclusiones de la presentación. |

## Qué traía un registro original

El [catálogo técnico oficial](https://data.cityofnewyork.us/api/views/erm2-nwe9) enumera **44 campos más 4 campos geográficos calculados por el portal**. La consulta de este trabajo pide siete campos a la API pública de NYC Open Data para el registro 311; DSNY identifica a la dependencia responsable en la columna agency. Los datos descargados conservan los valores originales de esas siete columnas, incluida la hora. Ejemplos reales:

| Campo de la API | Significado | Folio incluido | Folio excluido |
|---|---|---|---|
| unique_key | Folio de la solicitud | 63592824 | 63597997 |
| created_date | Fecha y hora local de creación | 2025-01-01 22:23:08 | 2025-01-02 07:10:10 |
| agency | Dependencia responsable | DSNY | DSNY |
| complaint_type | Tipo general («Problem» en el portal) | Dumpster Complaint | Dumpster Complaint |
| descriptor | Detalle («Problem Detail») | Overflowing dumpster | Blocking Sidewalk or Street |
| borough | Zona de la ciudad | MANHATTAN | MANHATTAN |
| community_board | Distrito comunitario | 09 MANHATTAN | 02 MANHATTAN |

La fuente ya trae las palabras en inglés. La columna nueva es serie. Para este tipo, la regla en Python equivale a: «si tipo es Dumpster Complaint y detalle es Overflowing dumpster, contar en basura y recolección». Todo el inventario de decisiones se describe abajo. [Distribución oficial de los 59 distritos entre los cinco boroughs](https://www.nyc.gov/site/communityboards/about/about-nyc-cbs.page).

<details><summary>Ver las 48 columnas que enumera el catálogo de NYC 311</summary>

| Columna en el portal | Nombre en la API | Uso en el proyecto |
|---|---|---|
| Unique Key | `unique_key` | Descargada |
| Created Date | `created_date` | Descargada |
| Closed Date | `closed_date` | Disponible en la fuente |
| Agency | `agency` | Descargada |
| Agency Name | `agency_name` | Disponible en la fuente |
| Problem (formerly Complaint Type) | `complaint_type` | Descargada |
| Problem Detail (formerly Descriptor) | `descriptor` | Descargada |
| Additional Details | `descriptor_2` | Disponible en la fuente |
| Location Type | `location_type` | Disponible en la fuente |
| Incident Zip | `incident_zip` | Disponible en la fuente |
| Incident Address | `incident_address` | Disponible en la fuente |
| Street Name | `street_name` | Disponible en la fuente |
| Cross Street 1 | `cross_street_1` | Disponible en la fuente |
| Cross Street 2 | `cross_street_2` | Disponible en la fuente |
| Intersection Street 1 | `intersection_street_1` | Disponible en la fuente |
| Intersection Street 2 | `intersection_street_2` | Disponible en la fuente |
| Address Type | `address_type` | Disponible en la fuente |
| City | `city` | Disponible en la fuente |
| Landmark | `landmark` | Disponible en la fuente |
| Facility Type | `facility_type` | Disponible en la fuente |
| Status | `status` | Disponible en la fuente |
| Due Date | `due_date` | Disponible en la fuente |
| Resolution Description | `resolution_description` | Disponible en la fuente |
| Resolution Action Updated Date | `resolution_action_updated_date` | Disponible en la fuente |
| Community Board | `community_board` | Descargada |
| Council District | `council_district` | Disponible en la fuente |
| Police Precinct | `police_precinct` | Disponible en la fuente |
| BBL | `bbl` | Disponible en la fuente |
| Borough | `borough` | Descargada |
| X Coordinate (State Plane) | `x_coordinate_state_plane` | Disponible en la fuente |
| Y Coordinate (State Plane) | `y_coordinate_state_plane` | Disponible en la fuente |
| Open Data Channel Type | `open_data_channel_type` | Disponible en la fuente |
| Park Facility Name | `park_facility_name` | Disponible en la fuente |
| Park Borough | `park_borough` | Disponible en la fuente |
| Vehicle Type | `vehicle_type` | Disponible en la fuente |
| Taxi Company Borough | `taxi_company_borough` | Disponible en la fuente |
| Taxi Pick Up Location | `taxi_pick_up_location` | Disponible en la fuente |
| Bridge Highway Name | `bridge_highway_name` | Disponible en la fuente |
| Bridge Highway Direction | `bridge_highway_direction` | Disponible en la fuente |
| Road Ramp | `road_ramp` | Disponible en la fuente |
| Bridge Highway Segment | `bridge_highway_segment` | Disponible en la fuente |
| Latitude | `latitude` | Disponible en la fuente |
| Longitude | `longitude` | Disponible en la fuente |
| Location | `location` | Disponible en la fuente |
| Community Districts | `:@computed_region_f5dn_yrer` | Calculada por el portal |
| Borough Boundaries | `:@computed_region_yeji_bk3q` | Calculada por el portal |
| Police Precincts | `:@computed_region_sbqj_enih` | Calculada por el portal |
| City Council Districts | `:@computed_region_92fq_4b7q` | Calculada por el portal |

</details>

## Cómo pasamos de 326 780 a 158 419

La consigna indicó los temas «limpieza» y «basura y recolección». Los dos enlaces asignados llevan al mismo registro. La correspondencia entre sus etiquetas en inglés y los temas de clase es una decisión metodológica del equipo. Primero seleccionamos las solicitudes creadas entre enero y diciembre de 2025 asignadas a Sanidad (DSNY). Después examinamos el tipo de solicitud y, en los casos indicados, su descripción.

| Grupo | Etiqueta original de NYC 311 | Cuándo entra |
|---|---|---|
| Limpieza | Dirty Condition; Street Sweeping Complaint | Todas las quejas de suciedad o barrido. |
| Limpieza | Highway Condition | Solo el detalle Litter, basura en una carretera o vía rápida. |
| Basura y recolección | Missed Collection; Illegal Dumping; Litter Basket Complaint; Recycling Basket Complaint | Recolección omitida, vertidos ilegales o quejas sobre papeleras de basura o reciclaje. Incluimos los vertidos como aproximación: el registro no siempre permite confirmar la titularidad del terreno. |
| Basura y recolección | Dumpster Complaint | Solo Overflowing dumpster, contenedor desbordado. |
| Basura y recolección | Commercial Disposal Complaint | Solo Waste Left in Front of Residence, residuos comerciales dejados frente a una vivienda. |
| Basura y recolección | Residential Disposal Complaint | Basura frente a otra vivienda, contenedores dejados después de la recolección, contenedores sacados demasiado pronto o residuos sacados fuera del horario. |
| Fuera del análisis | Cualquier otro tipo o detalle | Por ejemplo, instalar una papelera, grafiti, nieve o hielo, o una queja que solo dice que el hogar no separó sus residuos. |

El resultado fueron **69 168 de limpieza + 89 251 de basura y recolección = 158 419 reportes incluidos**. Los otros **168 361** corresponden a solicitudes fuera de esa selección. El código comprueba que los folios sean únicos después de quitar duplicados exactos y que ninguno entre en ambos grupos. Si falta el distrito válido, el reporte todavía cuenta para la ciudad. Eso ocurrió con 2 329 reportes. Por ejemplo, 673 indicaban QUEENS como zona y UNSPECIFIED QUEENS como distrito. Se suman al total de Queens, pero no al de Queens 12 ni al de ningún otro distrito comunitario.

## Un ejemplo que puedes explicar en clase

En enero de 2025, el distrito comunitario 12 de Queens registró **97 reportes de recolección omitida**. PySpark, que usamos dentro de Databricks, revisa los folios y reconoce el tipo Missed Collection. SQL agrupa los registros con el mismo mes, zona, distrito, grupo y tipo. En el archivo enviado a Tableau esos 97 reportes ocupan **una fila con cantidad = 97**. Por eso las gráficas suman cantidad. Contar filas daría 1 para ese ejemplo.

En Tableau, **Zona de la ciudad** elige un borough, una de las cinco grandes divisiones de Nueva York. Queens contiene varios distritos comunitarios. Con **QUEENS** las gráficas muestran sus datos y la suma de los doce meses es **42 296**, valor confirmado por el equipo en Reader. Con **Toda la ciudad** vuelven a aparecer los **158 419**. Dentro de Queens, su distrito 12 tuvo **5 528** en todo el año. El filtro solo cambia la vista.

## Abrir los tres entregables

1. **Presentación.** [Descargar la presentación en PowerPoint](Residuos_NYC_2025.pptx).
2. **Notebook.** [Abrir en el workspace del equipo](https://dbc-b742f173-16f6.cloud.databricks.com/editor/notebooks/1181651870457882?o=7474652868528115) · [Ejecución anual con resultados](https://dbc-b742f173-16f6.cloud.databricks.com/?o=7474652868528115#job/341449618474848/run/780667326272428) · [Código fuente](proyecto_2025.py).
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




[Revisión criterio por criterio de la rúbrica](REVISION_RUBRICA.md).

