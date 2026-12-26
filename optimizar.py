import urllib.request
import json
import re

URL_LISTA = "https://" + "iptv-org.github.io/iptv/index.m3u"
req = urllib.request.Request(URL_LISTA, headers={'User-Agent': 'Mozilla/5.0'})
texto = urllib.request.urlopen(req, timeout=45).read().decode('utf-8', errors='ignore')

canales = []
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
            canales.append({"n": nombre, "g": grupo, "u": linea})
            nombre = ""

with open("canales.json", "w", encoding="utf-8") as f:
    json.dump(canales, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total procesados: {len(canales)}")
