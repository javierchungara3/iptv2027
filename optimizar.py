import urllib.request
import gzip
import xml.etree.ElementTree as ET
import json
import re
from datetime import datetime, timezone, timedelta

FUENTES_M3U = [
    "https://" + "iptv-org.github.io/iptv/index.m3u",
    "https://" + "i.mjh.nz/SamsungTVPlus/all.m3u8",
    "https://" + "i.mjh.nz/PlutoTV/all.m3u8",
    "https://" + "i.mjh.nz/RakutenTV/all.m3u8",
    "https://" + "i.mjh.nz/Plex/all.m3u8",
    "https://" + "i.mjh.nz/Roku/all.m3u8"
]

FUENTES_EPG = [
    "https://" + "iptv-org.github.io/epg/guides/bo/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/ar/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/mx/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/co/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/pe/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/cl/gatotv.com.xml",
    "https://" + "iptv-org.github.io/epg/guides/es/movistarplus.es.xml",
    "https://" + "iptv-org.github.io/epg/guides/us/tvtv.us.xml",
    "https://" + "i.mjh.nz/PlutoTV/all.xml.gz",
    "https://" + "i.mjh.nz/SamsungTVPlus/all.xml.gz",
    "https://" + "i.mjh.nz/RakutenTV/all.xml.gz",
    "https://" + "i.mjh.nz/Plex/all.xml.gz",
    "https://" + "i.mjh.nz/Roku/all.xml.gz",
    "https://" + "epg.pw/xmltv/epg_lite.xml.gz"
]

urls_vistas = set()
ligeros, pesados = [], []

for url in FUENTES_M3U:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        texto = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', errors='ignore')
        nombre, grupo, tvgid = "", "General", ""
        for linea in texto.splitlines():
            linea = linea.strip()
            if linea.startswith("#EXTINF:"):
                m_g = re.search(r'group-title="([^"]*)"', linea)
                grupo = m_g.group(1) if m_g and m_g.group(1) else "General"
                m_id = re.search(r'tvg-id="([^"]*)"', linea)
                tvgid = m_id.group(1).strip() if m_id else ""
                nombre = linea.split(",")[-1].strip()
            elif linea.startswith("http"):
                if nombre and linea not in urls_vistas:
                    urls_vistas.add(linea)
                    item = {"n": nombre, "g": grupo, "u": linea, "id": tvgid}
                    if any(x in nombre.lower() for x in ["1080p", "720p", "4k"]):
                        pesados.append(item)
                    else:
                        ligeros.append(item)
                    nombre, tvgid = "", ""
    except Exception as e:
        print(f"Saltando M3U: {e}")

with open("canales.json", "w", encoding="utf-8") as f:
    json.dump(ligeros + pesados, f, separators=(',', ':'), ensure_ascii=False)

ahora = datetime.now(timezone.utc)
limite_inf = ahora - timedelta(hours=2)
limite_sup = ahora + timedelta(hours=14)
epg_data = {}

def parse_time(ts):
    m = re.match(r'^(\d{14})\s*([+-]\d{4})?', ts.strip())
    if not m: return None
    dt = datetime.strptime(m.group(1), "%Y%m%d%H%M%S")
    if m.group(2):
        s = 1 if m.group(2)[0] == '+' else -1
        tz = timezone(timedelta(hours=s*int(m.group(2)[1:3]), minutes=s*int(m.group(2)[3:5])))
        return dt.replace(tzinfo=tz).astimezone(timezone.utc)
    return dt.replace(tzinfo=timezone.utc)

for url in FUENTES_EPG:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        raw = urllib.request.urlopen(req, timeout=75).read()
        if url.endswith(".gz"): raw = gzip.decompress(raw)
        root = ET.fromstring(raw)
        alias = {}
        for ch_el in root.findall("channel"):
            cid = ch_el.attrib.get("id", "").strip().lower()
            dn = ch_el.find("display-name")
            if cid and dn is not None and dn.text:
                alias[cid] = re.sub(r'\(.*?\)|\[.*?\]', '', dn.text).strip().lower()
        for prog in root.findall("programme"):
            ch = prog.attrib.get("channel", "").strip().lower()
            st = parse_time(prog.attrib.get("start", ""))
            sp = parse_time(prog.attrib.get("stop", ""))
            ti = prog.find("title")
            if ch and st and sp and ti is not None and ti.text:
                if sp >= limite_inf and st <= limite_sup:
                    reg = [int(st.timestamp()), int(sp.timestamp()), ti.text.strip()[:50]]
                    epg_data.setdefault(ch, []).append(reg)
                    if ch in alias and alias[ch] and alias[ch] != ch:
                        epg_data.setdefault(alias[ch], []).append(reg)
    except Exception as e:
        print(f"Saltando EPG: {e}")

for ch in list(epg_data.keys()):
    epg_data[ch].sort(key=lambda x: x[0])

with open("epg.json", "w", encoding="utf-8") as f:
    json.dump(epg_data, f, separators=(',', ':'), ensure_ascii=False)
