# -*- coding: utf-8 -*-
"""
Datos bursátiles REALES (nunca simulados).

Fuente principal: Yahoo Finance (API "chart", gratuita, sin clave, NO oficial:
Yahoo no la garantiza y puede limitarla). Respaldo: Stooq (CSV diario).
Si ninguna responde, el índice se omite y la web lo dice claramente.
Los datos pueden llevar retraso (normalmente 15 minutos o más).
"""

import csv
import io
import time
import urllib.error
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from . import config
from .utiles import a_madrid, descargar, descargar_json


def url_yahoo(simbolo, rango, intervalo, host="query1"):
    return (f"https://{host}.finance.yahoo.com/v8/finance/chart/"
            f"{urllib.parse.quote(simbolo)}?range={rango}&interval={intervalo}&includePrePost=false")


def parsear_yahoo(datos):
    """Devuelve (meta, [(t, valor)]) o lanza ValueError si el formato no es el esperado."""
    try:
        res = datos["chart"]["result"][0]
        meta = res.get("meta", {})
        ts = res.get("timestamp") or []
        cierres = res["indicators"]["quote"][0]["close"]
    except (KeyError, IndexError, TypeError) as e:
        raise ValueError("respuesta de Yahoo sin datos") from e
    puntos = [(int(t), float(v)) for t, v in zip(ts, cierres) if v is not None]
    if not puntos:
        raise ValueError("serie vacía")
    return meta, puntos


def reducir(puntos, maximo=config.PUNTOS_MAX):
    """Reduce la muestra a `maximo` puntos conservando el primero y el último."""
    if len(puntos) <= maximo:
        return list(puntos)
    n = len(puntos)
    idx = sorted({round(i * (n - 1) / (maximo - 1)) for i in range(maximo)})
    return [puntos[i] for i in idx]


def _pedir(url_fn, descargador):
    """Prueba query1 y, si falla, query2 (a veces Yahoo limita un host)."""
    ultimo = None
    for host in ("query1", "query2"):
        try:
            return descargar_json(url_fn(host), descargador)
        except urllib.error.HTTPError as e:
            ultimo = e
            if e.code in (429, 500, 502, 503):
                time.sleep(1.5)
        except Exception as e:  # noqa: BLE001
            ultimo = e
    raise ultimo


def _cotizacion(meta, diarios):
    """Valor actual y cierre anterior a partir de la serie diaria."""
    desfase = int(meta.get("gmtoffset") or 0)
    valor = meta.get("regularMarketPrice")
    valor = float(valor) if valor is not None else diarios[-1][1]
    t_mercado = meta.get("regularMarketTime") or diarios[-1][0]
    fecha_mercado = (datetime.fromtimestamp(t_mercado, timezone.utc) + timedelta(seconds=desfase)).date()
    previos = [v for t, v in diarios
               if (datetime.fromtimestamp(t, timezone.utc) + timedelta(seconds=desfase)).date() < fecha_mercado]
    previo = previos[-1] if previos else None
    return valor, previo, int(t_mercado)


def _indice_yahoo(simbolo, descargador):
    rangos = {}
    base = None
    for rango, intervalo, etiqueta in config.RANGOS:
        try:
            datos = _pedir(lambda h, r=rango, i=intervalo: url_yahoo(simbolo, r, i, h), descargador)
            meta, puntos = parsear_yahoo(datos)
        except Exception:  # noqa: BLE001
            if etiqueta == config.RANGO_BASE:
                raise
            continue
        rangos[etiqueta] = reducir(puntos)
        if etiqueta == config.RANGO_BASE:
            base = (meta, puntos)
    meta, diarios = base
    valor, previo, t = _cotizacion(meta, diarios)
    return valor, previo, t, rangos, "Yahoo Finance", True


def _indice_stooq(simbolo_stooq, descargador):
    url = f"https://stooq.com/q/d/l/?s={urllib.parse.quote(simbolo_stooq)}&i=d"
    texto = descargador(url).decode("utf-8", errors="replace")
    lector = list(csv.DictReader(io.StringIO(texto)))
    filas = [(r["Date"], float(r["Close"])) for r in lector if r.get("Close") not in (None, "", "null")]
    if len(filas) < 3:
        raise ValueError("Stooq sin datos")
    puntos = [(int(datetime.strptime(f, "%Y-%m-%d").replace(tzinfo=timezone.utc, hour=16).timestamp()), v)
              for f, v in filas]
    rangos = {"1M": reducir(puntos[-22:]), "6M": reducir(puntos[-130:]), "1A": reducir(puntos[-260:])}
    return puntos[-1][1], puntos[-2][1], puntos[-1][0], rangos, "Stooq", False


def obtener_indice(simbolo, nombre, mercado, simbolo_stooq, descargador=descargar, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    fallos = []
    for fuente in (lambda: _indice_yahoo(simbolo, descargador),
                   lambda: _indice_stooq(simbolo_stooq, descargador)):
        try:
            valor, previo, t, rangos, origen, con_hora = fuente()
            break
        except Exception as e:  # noqa: BLE001
            fallos.append(type(e).__name__)
    else:
        raise RuntimeError("; ".join(fallos))
    cambio = (valor - previo) if previo else None
    pct = (cambio / previo * 100) if previo else None
    momento = datetime.fromtimestamp(t, timezone.utc)
    return {
        "simbolo": simbolo, "nombre": nombre, "mercado": mercado,
        "valor": round(valor, 2), "previo": round(previo, 2) if previo else None,
        "cambio": round(cambio, 2) if cambio is not None else None,
        "pct": round(pct, 2) if pct is not None else None,
        "t": t, "con_hora": con_hora, "origen": origen,
        "actualizado": momento.isoformat(),
        "actualizado_txt": (f"{a_madrid(momento).day} {config.MESES[a_madrid(momento).month - 1][:3]}, "
                            f"{a_madrid(momento):%H:%M}") if con_hora else
                           f"cierre del {a_madrid(momento).day} {config.MESES[a_madrid(momento).month - 1][:3]}",
        "antiguo": ahora - momento > timedelta(days=4),
        "rangos": {k: [[t_, round(v_, 2)] for t_, v_ in v] for k, v in rangos.items()},
    }


def cargar_mercados(descargador=descargar, verbose=True, ahora=None):
    """Devuelve la lista de índices que se han podido descargar (puede estar vacía)."""
    def tarea(ind):
        simbolo, nombre, mercado, stooq = ind
        try:
            return ind, obtener_indice(simbolo, nombre, mercado, stooq, descargador, ahora), None
        except Exception as e:  # noqa: BLE001
            return ind, None, e

    resultado = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        for ind, dato, error in pool.map(tarea, config.INDICES):
            if dato:
                resultado.append(dato)
                if verbose:
                    print(f"  [OK] {ind[1]}: {dato['valor']} ({dato['origen']})")
            elif verbose:
                print(f"  [--] {ind[1]}: no disponible ({error})")
    return resultado
