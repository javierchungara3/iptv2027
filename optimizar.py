import urllib.request
import json
import re

FUENTES = [
    "https://" + "iptv-org.github.io/iptv/index.m3u",
    "https://" + "iptv-org.github.io/iptv/index.nsfw.m3u",
    "https://" + "https://githubusercontent.com",
    "https://" + "i.mjh.nz/SamsungTVPlus/all.m3u8",
    "https://" + "i.mjh.nz/PlutoTV/all.m3u8",
    "https://" + "i.mjh.nz/RakutenTV/all.m3u8",
    "https://" + "i.mjh.nz/Plex/all.m3u8",
    "https://" + "i.mjh.nz/Roku/all.m3u8"
]

urls_vistas = set()
ligeros = []
pesados = []

for url in FUENTES:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        texto = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', errors='ignore')
        nombre = ""
        grupo = "General"
        for linea in texto.splitlines():
            linea = linea.strip()
            if linea.startswith("#EXTINF:"):
                m_grupo = re.search(r'group-title="([^"]*)"', linea)
                grupo = m_grupo.group(1) if m_grupo and m_grupo.group(1) else "General"
                nombre = linea.split(",")[-1].strip()
            elif linea.startswith("http"):
                if nombre and linea not in urls_vistas:
                    urls_vistas.add(linea)
                    item = {"n": nombre, "g": grupo, "u": linea}
                    n_low = nombre.lower()
                    if any(x in n_low for x in ["1080p", "720p", "4k"]):
                        pesados.append(item)
                    else:
                        ligeros.append(item)
                    nombre = ""
    except Exception as e:
        print(f"Error en fuente {url}: {e}")

canales = ligeros + pesados
with open("canales.json", "w", encoding="utf-8") as f:
    json.dump(canales, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total canales unicos procesados: {len(canales)}")
