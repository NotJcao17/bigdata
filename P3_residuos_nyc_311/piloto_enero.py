# Databricks notebook source
# MAGIC %md
# MAGIC # Residuos en vía pública · Piloto de enero de 2025
# MAGIC **Aarón Martínez Garcidueñas y Juan Carlos Orozco Nieto** · Clima y ambiente.
# MAGIC ¿Cómo variaron las quejas por basura y limpieza durante 2025 y en qué áreas se concentraron?
# MAGIC Este piloto comprueba la clasificación y el flujo para un mes. Una unidad es una solicitud distinta, fechada por su creación en hora local.
# MAGIC Las dos series proceden de [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9), restringido al Departamento de Sanidad (DSNY).
# MAGIC El script descargar.py obtiene por API las siete columnas utilizadas, pagina por identificador y comprueba el total antes de guardar el CSV en el volumen.

# COMMAND ----------

from pathlib import Path
from pyspark.sql import functions as F

esquema = "workspace.p3_residuos_nyc_311"
volumen = "/Volumes/workspace/p3_residuos_nyc_311/archivos"
campos = "unique_key created_date agency complaint_type descriptor borough community_board".split()
bronce = (spark.read.option("header", True).option("mode", "FAILFAST")
          .schema(", ".join(f"{c} STRING" for c in campos)).csv(f"{volumen}/2025-01.csv"))
def guardar(df, nombre):
    df.write.format("delta").mode("overwrite").saveAsTable(f"{esquema}.{nombre}")

guardar(bronce, "enero_origen")
bronce.printSchema()
display(bronce.select([F.count(F.when(F.col(c).isNull(), 1)).alias(c) for c in campos]))
display(bronce.groupBy("complaint_type", "descriptor").count().orderBy("complaint_type", "descriptor"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Reglas de inclusión y calidad
# MAGIC Limpieza comprende suciedad, barrido deficiente y basura en vialidades. Basura y recolección comprende recolección omitida, vertidos ilegales, quejas sobre papeleras, contenedores desbordados y residuos domiciliarios o comerciales expresamente vinculados con la calle o el frente de una vivienda.
# MAGIC Excluimos solicitudes de infraestructura, lotes de acceso incierto y quejas administrativas. La categoría Illegal Dumping se incluye como aproximación al problema de vertidos, sin confirmar la titularidad del predio.
# MAGIC Exigimos identificador, fecha de enero y agencia DSNY. Un duplicado exacto se conserva una vez. Dos versiones diferentes del mismo identificador requieren revisión.
# MAGIC Conservamos distritos desconocidos en el total y señalamos su condición. Para el ranking aceptamos únicamente los números de distrito comunitario definidos para cada borough.

# COMMAND ----------

datos = bronce.dropDuplicates()
identidad = datos.agg(F.count("*").alias("n"), F.countDistinct("unique_key").alias("ids")).first()
assert identidad.n == identidad.ids, "Revisar identificadores nulos o en conflicto"
assert datos.filter("agency IS NULL OR agency <> 'DSNY' OR try_cast(created_date AS DATE) IS NULL OR substring(created_date,1,7) <> '2025-01'").count() == 0
tipo, detalle = F.trim("complaint_type"), F.trim("descriptor")
limpieza = tipo.isin("Dirty Condition", "Street Sweeping Complaint") | ((tipo == "Highway Condition") & (detalle == "Litter"))
basura = (tipo.isin("Missed Collection", "Illegal Dumping", "Litter Basket Complaint", "Recycling Basket Complaint")
          | ((tipo == "Dumpster Complaint") & (detalle == "Overflowing dumpster"))
          | ((tipo == "Commercial Disposal Complaint") & (detalle == "Waste Left in Front of Residence"))
          | ((tipo == "Residential Disposal Complaint") & detalle.isin("Waste Left in Front of Other Residence",
               "Containers Left Out After Collection", "Waste Set Out Too Early or Too Late")))
assert datos.filter(limpieza & basura).count() == 0
incluidos = datos.withColumn("serie", F.when(limpieza, "Limpieza").when(basura, "Basura y recolección")).dropna(subset=["serie"])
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
guardar(plata, "enero_clasificado")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Agregación y conciliación
# MAGIC Cada fila exportada representa un mes, borough, distrito, serie y tipo. En Tableau se utiliza SUM(cantidad).
# COMMAND ----------

oro = spark.sql(f"""SELECT mes, borough, distrito, serie, tipo, COUNT(*) AS cantidad
    FROM {esquema}.enero_clasificado GROUP BY mes, borough, distrito, serie, tipo""")
guardar(oro, "enero_tableau")
totales = oro.groupBy("serie").sum("cantidad").collect()
resumen = {r["serie"]: r["sum(cantidad)"] for r in totales}
assert len(resumen) == 2 and sum(resumen.values()) == plata.select("unique_key").distinct().count()
display(oro.orderBy(F.desc("cantidad")))
oro.orderBy("mes","borough","distrito","serie","tipo").toPandas().to_csv(
    Path(volumen) / "tableau_2025-01.csv", index=False)
print("Solicitudes DSNY:", identidad.n, "· Excluidas:", identidad.n - sum(resumen.values()), "· Series:", resumen)
