import urllib.request
import json
import re

FUENTES_VOD = [
    ("Películas y Series", "https://" + "https://githubusercontent.com"),
    ("Películas y Series", "https://" + "https://githubusercontent.com"),
    ("Películas y Series", "https://" + "https://githubusercontent.com"),
    ("Películas y Series", "https://" + "https://githubusercontent.com"),
    ("Películas y Series", "https://" + "https://githubusercontent.com")
]

PALABRAS_CLAVE = ["cine", "pelicula", "película", "movie", "drama", "novela", "comedia", "chavo", "chespirito", "retro", "serie", "estelar", "accion", "acción", "terror", "korean", "asia"]

catalogo = []
vistos = set()

for _, url in FUENTES_VOD:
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
                if nombre and linea not in vistos and any(p in nl for p in PALABRAS_CLAVE):
                    vistos.add(linea)
                    cat = "Comedia y Clásicos" if any(x in nl for x in ["comedia", "chavo", "retro", "humor"]) else ("Dramas y Novelas" if any(x in nl for x in ["drama", "novela", "korean", "asia"]) else "Películas en Español")
                    catalogo.append({"n": nombre, "g": cat, "u": linea, "tipo": "hls"})
                nombre = ""
    except Exception as e:
        print(f"Saltando: {e}")

with open("vod.json", "w", encoding="utf-8") as f:
    json.dump(catalogo, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total canales/listas de Cine, Dramas y Comedia en espanol: {len(catalogo)}")
