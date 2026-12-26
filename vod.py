import urllib.request
import urllib.parse
import json

CONSULTAS = [
    ("Películas en Español", 'mediatype:movies AND language:(Spanish OR spa) AND format:"MPEG4"'),
    ("Dramas y Series", 'mediatype:movies AND (korean OR dorama OR "drama coreano" OR novela) AND format:"MPEG4"'),
    ("Comedia y Clásicos TV", 'mediatype:movies AND (chavo OR chespirito OR cantinflas OR comedia) AND language:(Spanish OR spa) AND format:"MPEG4"')
]

catalogo = []
vistos = set()

for categoria, query in CONSULTAS:
    try:
        q_enc = urllib.parse.quote(query)
        url = "https://archive.org" + f"/advancedsearch.php?q={q_enc}&fl[]=identifier,title&rows=60&output=json"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = json.loads(urllib.request.urlopen(req, timeout=45).read().decode('utf-8'))
        for d in data.get("response", {}).get("docs", []):
            ident = d.get("identifier", "")
            titulo = d.get("title", ident)
            if isinstance(titulo, list): titulo = titulo[0]
            if not ident or ident in vistos: continue
            vistos.add(ident)
            try:
                meta_url = "https://archive.org" + f"/metadata/{ident}/files"
                m_req = urllib.request.Request(meta_url, headers={'User-Agent': 'Mozilla/5.0'})
                files = json.loads(urllib.request.urlopen(m_req, timeout=15).read().decode('utf-8')).get("result", [])
                mp4s = [f for f in files if f.get("name", "").lower().endswith(".mp4")]
                if mp4s:
                    # Elige el MP4 mas liviano para senal baja H+
                    mp4s.sort(key=lambda x: int(x.get("size", 999999999)))
                    nombre_real = urllib.parse.quote(mp4s[0]["name"])
                    video_url = "https://archive.org" + f"/download/{ident}/{nombre_real}"
                    catalogo.append({"n": str(titulo)[:70], "g": categoria, "u": video_url, "tipo": "mp4"})
            except Exception:
                pass
    except Exception as e:
        print(f"Error en {categoria}: {e}")

with open("vod.json", "w", encoding="utf-8") as f:
    json.dump(catalogo, f, separators=(',', ':'), ensure_ascii=False)

print(f"Videos verificados listos: {len(catalogo)}")
