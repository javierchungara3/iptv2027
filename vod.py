import urllib.request
import json
import re

FUENTES_ES = [
    "https://github.io" + "/iptv/languages/spa.m3u",
    "https://github.io" + "/iptv/categories/movies.m3u",
    "https://github.io" + "/iptv/categories/comedy.m3u",
    "https://github.io" + "/iptv/categories/series.m3u"
]

PALABRAS = ["cine", "pelicula", "película", "movie", "drama", "novela", "comedia", "chavo", "chespirito", "retro", "serie", "estelar", "accion", "acción", "terror", "korean", "asia", "humor"]

catalogo = []
vistos = set()

# 1. Extraer de fuentes especializadas en espanol y cine
for url in FUENTES_ES:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        texto = urllib.request.urlopen(req, timeout=45).read().decode('utf-8', errors='ignore')
        nombre = ""
        for linea in texto.splitlines():
            linea = linea.strip()
            if linea.startswith("#EXTINF:"):
                nombre = linea.split(",")[-1].strip()
            elif linea.startswith("http"):
                nl = nombre.lower()
                if nombre and linea not in vistos and any(p in nl for p in PALABRAS):
                    vistos.add(linea)
                    cat = "Comedia y Clásicos" if any(x in nl for x in ["comedia", "chavo", "retro", "humor"]) else ("Dramas y Novelas" if any(x in nl for x in ["drama", "novela", "korean", "asia"]) else "Películas en Español")
                    catalogo.append({"n": nombre, "g": cat, "u": linea, "tipo": "hls"})
                nombre = ""
    except Exception as e:
        print(f"Saltando {url}: {e}")

# 2. Sumar tambien canales de cine/drama/comedia ya presentes en canales.json
try:
    for c in json.load(open("canales.json", encoding="utf-8")):
        nl = c["n"].lower()
        if c["u"] not in vistos and any(p in nl for p in PALABRAS):
            vistos.add(c["u"])
            cat = "Comedia y Clásicos" if any(x in nl for x in ["comedia", "chavo", "retro", "humor"]) else ("Dramas y Novelas" if any(x in nl for x in ["drama", "novela", "korean", "asia"]) else "Películas y Series")
            catalogo.append({"n": c["n"], "g": cat, "u": c["u"], "tipo": "hls"})
except Exception:
    pass

with open("vod.json", "w", encoding="utf-8") as f:
    json.dump(catalogo, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total Peliculas, Dramas y Comedia listos: {len(catalogo)}")
