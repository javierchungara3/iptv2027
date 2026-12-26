import urllib.request
import json
import re

URL_LISTA = "https://" + "iptv-org.github.io/iptv/index.m3u"
req = urllib.request.Request(URL_LISTA, headers={'User-Agent': 'Mozilla/5.0'})
texto = urllib.request.urlopen(req, timeout=45).read().decode('utf-8', errors='ignore')

ligeros = []
pesados = []
nombre = ""
grupo = "General"

for linea in texto.splitlines():
    linea = linea.strip()
    if linea.startswith("#EXTINF:"):
        m_grupo = re.search(r'group-title="([^"]*)"', linea)
        grupo = m_grupo.group(1) if m_grupo and m_grupo.group(1) else "General"
        nombre = linea.split(",")[-1].strip()
    elif linea.startswith("http"):
        if nombre:
            item = {"n": nombre, "g": grupo, "u": linea}
            n_low = nombre.lower()
            if any(x in n_low for x in ["1080p", "720p", "4k"]):
                pesados.append(item)
            else:
                ligeros.append(item)
            nombre = ""

canales = ligeros + pesados
with open("canales.json", "w", encoding="utf-8") as f:
    json.dump(canales, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total: {len(canales)} | Ligeros primero: {len(ligeros)}")
