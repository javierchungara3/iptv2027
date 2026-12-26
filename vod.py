import urllib.request
import urllib.parse
import json

CONSULTAS = [
    ("Películas en Español", 'mediatype:movies AND language:(Spanish OR spa) AND format:"MPEG4"'),
    ("Dramas Coreanos / Asiáticos", 'mediatype:movies AND (korean OR dorama OR "drama coreano") AND format:"MPEG4"'),
    ("Comedia y Clásicos TV", 'mediatype:movies AND (chavo OR chespirito OR cantinflas OR comedia) AND language:(Spanish OR spa) AND format:"MPEG4"')
]

catalogo = []
vistos = set()

for categoria, query in CONSULTAS:
    try:
        q_enc = urllib.parse.quote(query)
        url = f"https://archive.org/advancedsearch.php?q={q_enc}&fl[]=identifier,title&rows=80&output=json"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = json.loads(urllib.request.urlopen(req, timeout=45).read().decode('utf-8'))
        docs = data.get("response", {}).get("docs", [])
        for d in docs:
            ident = d.get("identifier", "")
            titulo = d.get("title", ident)
            if isinstance(titulo, list):
                titulo = titulo[0]
            if ident and ident not in vistos:
                vistos.add(ident)
                # Enlace directo de descarga/streaming MP4 ligero de Archive.org
                video_url = f"https://archive.org/download/{ident}/{ident}.mp4"
                catalogo.append({
                    "n": str(titulo)[:70],
                    "g": categoria,
                    "u": video_url,
                    "tipo": "mp4"
                })
    except Exception as e:
        print(f"Error en consulta {categoria}: {e}")

with open("vod.json", "w", encoding="utf-8") as f:
    json.dump(catalogo, f, separators=(',', ':'), ensure_ascii=False)

print(f"Total videos VOD generados: {len(catalogo)}")
