"""Descarga un mes de solicitudes DSNY desde NYC Open Data."""
import csv
import sys
from pathlib import Path
from datetime import date
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
FIELDS = "unique_key created_date agency complaint_type descriptor borough community_board".split()


def descargar(mes, destino):
    inicio = date.fromisoformat(mes + "-01")
    fin = date(inicio.year + (inicio.month == 12), inicio.month % 12 + 1, 1)
    filtro = f"agency='DSNY' AND created_date >= '{inicio}' AND created_date < '{fin}'"
    sesion = requests.Session()
    sesion.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=1,
                 status_forcelist=[429, 500, 502, 503, 504])))
    def consultar(**params):
        respuesta = sesion.get(URL, params=params, timeout=120)
        respuesta.raise_for_status()
        return respuesta.json()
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
    temporal.replace(destino)
    print(f"{mes}: {total} solicitudes DSNY")


if __name__ == "__main__":
    descargar(sys.argv[1], sys.argv[2])
