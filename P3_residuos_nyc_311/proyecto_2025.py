# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Residuos en vía pública · Nueva York, 2025
# MAGIC **Aarón Martínez Garcidueñas y Juan Carlos Orozco Nieto** · Clima y ambiente.
# MAGIC ¿Cómo variaron las quejas por basura y limpieza durante 2025 y en qué áreas se concentraron?
# MAGIC Comparamos los doce meses por fecha de creación y localizamos los distritos con más reportes. Una unidad es una solicitud distinta, fechada por su creación en hora local.
# MAGIC Las dos series proceden de [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9), restringido al Departamento de Sanidad (DSNY).
# MAGIC **Objetivo:** identificar los meses y distritos con más reportes y comparar la evolución de limpieza con la de basura y recolección.
# MAGIC Se consultó la [API pública de NYC Open Data para las solicitudes 311](https://data.cityofnewyork.us/resource/erm2-nwe9.json). El servicio devuelve registros en JSON. El filtro agency = DSNY selecciona los asignados al Departamento de Sanidad entre las dependencias de la ciudad.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Ingesta y almacenamiento
# MAGIC La API devuelve JSON. Se guardan archivos CSV mensuales en un volumen de Unity Catalog y tablas Delta en el esquema del proyecto. Por defecto se reutiliza la captura validada. Para consultar la fuente de nuevo, selecciona «sí» en actualizar y vuelve a ejecutar. En entornos sin salida hacia NYC Open Data, descargar.py permite cargar los mismos archivos desde un equipo con acceso a Internet.

# COMMAND ----------

import csv
from pathlib import Path
from datetime import date
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
FIELDS = "unique_key created_date agency complaint_type descriptor borough community_board".split()


# Un mes por archivo. Se incluye el primer día y se excluye el primer día del mes siguiente.
def descargar(mes, destino):
    inicio = date.fromisoformat(mes + "-01")
    fin = date(inicio.year + (inicio.month == 12), inicio.month % 12 + 1, 1)
    filtro = f"agency='DSNY' AND created_date >= '{inicio}' AND created_date < '{fin}'"
    # La sesión reintenta ante saturación o fallos temporales del servidor.
    sesion = requests.Session()
    sesion.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=1,
                 status_forcelist=[429, 500, 502, 503, 504])))
    def consultar(**params):
        respuesta = sesion.get(URL, params=params, timeout=120)
        respuesta.raise_for_status()
        return respuesta.json()
    # Primero se pide el total esperado. Después se solicitan páginas de hasta 10 000 filas.
    esperado = int(consultar(**{"$select": "count(*) as n", "$where": filtro})[0]["n"])
    destino = Path(destino)
    temporal = destino.with_suffix(".part")
    total = 0
    with temporal.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=FIELDS)
        escritor.writeheader()
        while total < esperado:
            filas = consultar(**{"$select": ",".join(FIELDS), "$where": filtro,
                              "$order": "unique_key", "$limit": 10000, "$offset": total})
            if not filas:
                break
            escritor.writerows(filas)
            total += len(filas)
    if total != esperado or total == 0:
        raise ValueError(f"Descarga incompleta: {total} de {esperado}")
    # El archivo .part solo sustituye al CSV definitivo cuando el conteo coincide.
    temporal.replace(destino)
    print(f"{mes}: {total} solicitudes DSNY")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Los doce archivos
# MAGIC Se filtra por mes de creación y agencia, se ordena por folio y se solicitan páginas de hasta 10 000 registros. El conteo previo permite detectar una descarga incompleta.
# MAGIC El parámetro actualizar = no reproduce la captura guardada; sí solicita los datos vigentes en el portal.

# COMMAND ----------

from pyspark.sql import functions as F

esquema = "workspace.p3_residuos_nyc_311"
volumen = "/Volumes/workspace/p3_residuos_nyc_311/archivos"
dbutils.widgets.dropdown("actualizar", "no", ["no", "sí"])
carpeta = Path(volumen) / "anual"
carpeta.mkdir(exist_ok=True)
archivos = []
for numero_mes in range(1, 13):
    periodo = f"2025-{numero_mes:02d}"
    ruta = carpeta / f"{periodo}.csv"
    if dbutils.widgets.get("actualizar") == "sí" or not ruta.exists():
        descargar(periodo, ruta)
    archivos.append(str(ruta))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Exploración
# MAGIC Revisamos la dimensión de la extracción, los nulos y el inventario de tipos y descripciones. La tabla de origen permite volver a examinar las exclusiones.

# COMMAND ----------

campos = FIELDS
bronce = (spark.read.option("header", True).option("mode", "FAILFAST")
          .schema(", ".join(f"{c} STRING" for c in campos)).csv(archivos))
# df es una tabla en memoria de Spark. overwrite regenera la tabla de destino al repetir la demo.
def guardar(df, nombre):
    df.write.format("delta").mode("overwrite").saveAsTable(f"{esquema}.{nombre}")

guardar(bronce, "origen_2025")
print("Filas de origen:", bronce.count(), "· Columnas:", len(campos))
bronce.printSchema()
# Dos registros reales de enero permiten leer la diferencia entre tipo y detalle antes de clasificarlos.
display(bronce.filter(F.col("unique_key").isin("63592824", "63597997")).select(*campos).orderBy("unique_key"))
display(bronce.select([F.count(F.when(F.col(c).isNull(), 1)).alias(c) for c in campos]))
display(bronce.groupBy("complaint_type", "descriptor").count().orderBy("complaint_type", "descriptor"))
# Inventario observado para las quejas de contenedores en los doce meses de DSNY.
display(bronce.filter(F.col("complaint_type") == "Dumpster Complaint")
        .groupBy("descriptor").count().orderBy(F.desc("count")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Reglas de inclusión y calidad
# MAGIC Limpieza comprende suciedad, barrido deficiente y basura en vialidades. Basura y recolección comprende recolección omitida, vertidos ilegales, quejas sobre papeleras, contenedores desbordados y residuos domiciliarios o comerciales expresamente vinculados con la calle o el frente de una vivienda.
# MAGIC Excluimos solicitudes de infraestructura, lotes de acceso incierto y quejas administrativas. La categoría Illegal Dumping se incluye como aproximación al problema de vertidos, sin confirmar la titularidad del predio.
# MAGIC La revisión anual añadió los contenedores sacados antes de horario. Las quejas por falta de separación o por no usar contenedor quedan fuera porque el detalle no ubica el residuo en vía pública.
# MAGIC Exigimos identificador, fecha de 2025 y agencia DSNY. Un duplicado exacto se conserva una vez. Dos versiones diferentes del mismo identificador requieren revisión.
# MAGIC Conservamos distritos desconocidos en el total y señalamos su condición. Para el ranking aceptamos únicamente los números de distrito comunitario definidos para cada borough.

# COMMAND ----------

datos = bronce.dropDuplicates()
identidad = datos.agg(F.count("*").alias("n"), F.countDistinct("unique_key").alias("ids")).first()
print("Duplicados exactos:", bronce.count() - identidad.n)
assert identidad.n == identidad.ids, "Revisar identificadores nulos o en conflicto"
assert datos.filter("agency IS NULL OR agency <> 'DSNY' OR try_cast(created_date AS DATE) IS NULL OR year(try_cast(created_date AS DATE)) <> 2025").count() == 0

# COMMAND ----------

# MAGIC %md
# MAGIC ## Tipo, detalle y grupo
# MAGIC La fuente llama Problem al tipo general (complaint_type) y Problem Detail al detalle (descriptor). Se eligieron las etiquetas del inventario mostrado arriba para representar los dos temas asignados. El grupo final, serie, se crea aquí.
# MAGIC En esta captura se observaron 27 tipos y 84 detalles distintos. En Dumpster Complaint hubo 928 contenedores desbordados, 807 obstrucciones y 183 contenedores pequeños sin tapa. Las etiquetas se revisaron en los doce meses antes de definir las reglas.
# MAGIC trim elimina espacios. isin prueba si el tipo figura en una lista. El signo & exige ambas condiciones; | acepta cualquiera. Para Dumpster Complaint solo se acepta el detalle Overflowing dumpster. Blocking Sidewalk or Street corresponde a una obstrucción.

# COMMAND ----------

tipo, detalle = F.trim("complaint_type"), F.trim("descriptor")
limpieza = tipo.isin("Dirty Condition", "Street Sweeping Complaint") | ((tipo == "Highway Condition") & (detalle == "Litter"))
basura = (tipo.isin("Missed Collection", "Illegal Dumping", "Litter Basket Complaint", "Recycling Basket Complaint")
          | ((tipo == "Dumpster Complaint") & (detalle == "Overflowing dumpster"))
          | ((tipo == "Commercial Disposal Complaint") & (detalle == "Waste Left in Front of Residence"))
          | ((tipo == "Residential Disposal Complaint") & detalle.isin("Waste Left in Front of Other Residence",
               "Containers Left Out After Collection", "Containers Set Out Too Early", "Waste Set Out Too Early or Too Late")))
assert datos.filter(limpieza & basura).count() == 0
incluidos = datos.withColumn("serie", F.when(limpieza, "Limpieza").when(basura, "Basura y recolección")).dropna(subset=["serie"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Borough y distrito comunitario
# MAGIC La ciudad tiene cinco boroughs. Bronx y Manhattan tienen 12 distritos comunitarios cada uno, Brooklyn 18, Queens 14 y Staten Island 3. El número se repite entre zonas: 12 QUEENS y 12 MANHATTAN son lugares distintos.
# MAGIC upper y trim uniforman el texto; regexp_extract separa número y nombre; create_map guarda el último número válido de cada zona. lpad permite comparar 01, 02, … Si falta el dato o no coincide, se conserva el reporte con la etiqueta Sin distrito válido. trunc lleva la fecha al primer día de su mes para agrupar.

# COMMAND ----------

barrio = F.upper(F.trim("borough"))
junta = F.upper(F.trim("community_board"))
numero = F.regexp_extract(junta, r"^([0-9]{1,2}) ", 1)
limites = F.create_map(*[F.lit(x) for x in ("MANHATTAN",12,"BRONX",12,"BROOKLYN",18,"QUEENS",14,"STATEN ISLAND",3)])
distrito_valido = ((numero != "") & (F.regexp_extract(junta,r"^[0-9]{1,2} (.+)$",1) == barrio)
                   & (F.lpad(numero,2,"0").between("01", F.lpad(limites[barrio].cast("string"),2,"0"))))
plata = incluidos.select("unique_key", F.trunc(F.to_date("created_date"),"month").alias("mes"),
    F.coalesce(barrio, F.lit("UNKNOWN")).alias("borough"),
    F.when(distrito_valido, junta).otherwise("Sin distrito válido").alias("distrito"),
    tipo.alias("tipo"), "serie")
guardar(plata, "clasificado_2025")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Agregación y conciliación
# MAGIC Cada fila exportada representa un mes, borough, distrito, serie y tipo. En Tableau se utiliza SUM(cantidad).

# COMMAND ----------

oro = spark.sql(f"""SELECT mes, borough, distrito, serie, tipo, COUNT(*) AS cantidad
    FROM {esquema}.clasificado_2025 GROUP BY mes, borough, distrito, serie, tipo""")
guardar(oro, "tableau_2025")
totales = oro.groupBy("serie").sum("cantidad").collect()
resumen = {r["serie"]: r["sum(cantidad)"] for r in totales}
assert len(resumen) == 2 and sum(resumen.values()) == plata.select("unique_key").distinct().count()
assert oro.select("mes", "serie").distinct().count() == 24, "Revisar cobertura de los 12 meses y ambas series"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Las cuatro preguntas de Tableau
# MAGIC COUNT(*) cuenta folios ya depurados por combinación de mes, zona, distrito, serie y tipo. Por ejemplo, 97 folios de recolección omitida en Queens 12 en enero pasan a una fila con cantidad = 97. Las dos comprobaciones anteriores exigen que la suma cuadre y que existan los doce meses para ambos grupos.
# MAGIC SUM(cantidad) vuelve a juntar los conteos según la pregunta. mensual permite comparar los dos grupos o sumarlos para la tendencia total. distritos ordena de mayor a menor los lugares identificados. tipos cuenta cada problema.

# COMMAND ----------

mensual = spark.sql(f"""SELECT mes, serie, SUM(cantidad) AS quejas FROM {esquema}.tableau_2025
    GROUP BY mes, serie ORDER BY mes, serie""")
distritos = spark.sql(f"""SELECT distrito, SUM(cantidad) AS quejas FROM {esquema}.tableau_2025
    WHERE distrito <> 'Sin distrito válido' GROUP BY distrito ORDER BY quejas DESC, distrito""")
tipos = oro.groupBy("tipo").agg(F.sum("cantidad").alias("quejas")).orderBy(F.desc("quejas"))
display(mensual)
display(distritos)
display(tipos)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Archivo para Tableau
# MAGIC orderBy organiza la salida. toPandas recoge solo la tabla resumida de 5 022 filas. to_csv escribe tableau_2025.csv en el volumen. El libro .twbx de la entrega ya contiene una copia de ese resumen; volver a correr el cuaderno regenera el CSV en Databricks.

# COMMAND ----------

oro.orderBy("mes","borough","distrito","serie","tipo").toPandas().to_csv(
    Path(volumen) / "tableau_2025.csv", index=False)
print("Solicitudes DSNY:", identidad.n, "· Excluidas:", identidad.n - sum(resumen.values()), "· Series:", resumen)


# COMMAND ----------

# MAGIC %md
# MAGIC ## Revisión de valores atípicos y conclusiones
# MAGIC Para detectar días con volúmenes inusuales aplicamos los límites de Tukey al conteo diario de reportes incluidos. Conservamos los picos porque pueden reflejar cambios reales en el volumen reportado. El distrito desconocido contribuye al total de la ciudad.

# COMMAND ----------

diario = incluidos.groupBy(F.to_date("created_date").alias("dia")).count()
calendario = spark.sql("SELECT explode(sequence(date'2025-01-01', date'2025-12-31')) AS dia")
diario = calendario.join(diario, "dia", "left").fillna(0, subset=["count"])
# Se incluyen incluso los días con cero reportes. Q1 y Q3 son los percentiles 25 y 75.
q1, q3 = diario.approxQuantile("count", [0.25, 0.75], 0.0)
margen = 1.5 * (q3 - q1)
print("Intervalo de revisión diaria:", max(0, q1 - margen), "a", q3 + margen)
display(diario.filter(~F.col("count").between(q1 - margen, q3 + margen)).orderBy("dia"))
# La revisión marca días para investigar y conserva sus folios en el resultado.
por_mes = mensual.groupBy("mes").agg(F.sum("quejas").alias("quejas"))
for etiqueta, orden in [("Mayor", F.desc("quejas")), ("Menor", F.asc("quejas"))]:
    fila = por_mes.orderBy(orden, "mes").first()
    print(f"{etiqueta} volumen mensual: {fila.mes:%Y-%m}, con {fila.quejas:,} reportes.")
lider = distritos.first()
print(f"El distrito {lider.distrito} encabeza el ranking con {lider.quejas:,} reportes.")
print("El volumen observado depende también de la población y de la disposición a reportar al 311.")
