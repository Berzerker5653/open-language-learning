#!/usr/bin/env python3
"""Text canary server for FIX-M1-CONTENT-RU-001 owner review round (phone-friendly).

Cloned from FIX-RU-STRESS-STOIT-COST-002/audition_server.py, text variant (no audio).
GET  /  -> card page (items.json: id, kind, text, gloss, prompt)
POST /v -> appends {"id","verdict","comment","ts"} to verdicts.jsonl
"""
import json, os, time, argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--items", default=os.path.join(HERE, "items.json"))
ap.add_argument("--port", type=int, default=8794)
args = ap.parse_args()

ITEMS = json.load(open(args.items))
VERDICTS = os.path.join(HERE, "verdicts.jsonl")
for it in ITEMS:
    it["_v"] = None
if os.path.exists(VERDICTS):
    for line in open(VERDICTS):
        try:
            v = json.loads(line)
            for it in ITEMS:
                if it["id"] == v["id"]:
                    it["_v"] = v["verdict"]
        except Exception:
            pass

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Проверка написания</title><style>
body{font-family:system-ui,sans-serif;background:#14161a;color:#f2f2f2;display:flex;
flex-direction:column;align-items:center;justify-content:center;min-height:100vh;margin:0}
.card{max-width:760px;width:92%%;background:#1e2128;border-radius:16px;padding:34px;
box-shadow:0 8px 30px rgba(0,0,0,.5);text-align:center}
#label{font-size:1.0em;color:#9fb3c8;margin-bottom:8px}
#text{font-size:1.9em;margin:10px 0 6px;line-height:1.35}
#gloss{font-size:1.05em;color:#9fb3c8;font-style:italic;margin-bottom:16px}
#q{font-size:1.15em;color:#ffd479;margin-bottom:22px}
#note{font-size:.95em;color:#ff9b6b;margin-bottom:16px}
.btns{display:flex;gap:26px;justify-content:center}
button{font-size:2.0em;border:0;border-radius:14px;padding:14px 30px;cursor:pointer;background:#2a2f3a;color:#fff}
button:hover{background:#3a4150}
#comment{width:92%%;font-size:1.1em;padding:10px;border-radius:8px;border:1px solid #444;
background:#12141a;color:#fff;display:none;margin-top:18px}
#save{font-size:1.1em!important;padding:8px 22px!important;display:none}
#done{font-size:1.6em;color:#8fd694;display:none}
#prog{font-size:.85em;color:#667;margin-top:16px}
</style></head><body>
<div class="card" id="card">
<div id="label"></div><div id="text"></div><div id="gloss"></div><div id="note"></div>
<div id="q"></div>
<div class="btns"><button id="good">👍 Так</button><button id="bad">👎 Не так</button></div>
<textarea id="comment" placeholder="Что не так? (ударение / окончание / перевод)"></textarea>
<button id="save">Сохранить</button>
<div id="prog"></div>
</div>
<div class="card" id="done">Спасибо! Все карточки оценены. Можно закрыть страницу.</div>
<script>
const ITEMS = %s;
let cur=-1, verdict=null;
function doneIds(){ return new Set(ITEMS.filter(i=>i._v).map(i=>i.id)); }
function render(){
  const dn=doneIds();
  cur=ITEMS.findIndex(i=>!dn.has(i.id));
  document.getElementById('prog').textContent = dn.size+' / '+ITEMS.length;
  if(cur<0){document.getElementById('card').style.display='none';
    document.getElementById('done').style.display='block'; return;}
  const it=ITEMS[cur]; verdict=null;
  document.getElementById('label').textContent=(cur+1)+'. '+(it.kind||'');
  document.getElementById('text').innerHTML=it.text;
  document.getElementById('gloss').textContent=it.gloss||'';
  document.getElementById('note').textContent=it.note||'';
  document.getElementById('q').textContent=it.prompt||'Так правильно?';
  document.getElementById('comment').style.display='none';
  document.getElementById('save').style.display='none';
  document.getElementById('comment').value='';
}
function vote(v){ verdict=v;
  if(v==='bad'){document.getElementById('comment').style.display='block';
    document.getElementById('save').style.display='inline-block';}
  else submit(''); }
function submit(c){ fetch('/v',{method:'POST',headers:{'content-type':'application/json'},
  body:JSON.stringify({id:ITEMS[cur].id,verdict:verdict,comment:c})})
  .then(()=>{ITEMS[cur]._v=verdict; render();}); }
document.getElementById('good').onclick=()=>vote('good');
document.getElementById('bad').onclick=()=>vote('bad');
document.getElementById('save').onclick=()=>submit(document.getElementById('comment').value);
render();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if urlparse(self.path).path == "/":
            body = (PAGE % json.dumps(ITEMS, ensure_ascii=False)).encode()
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if urlparse(self.path).path != "/v":
            self.send_response(404)
            self.end_headers()
            return
        n = int(self.headers.get("content-length", 0))
        try:
            d = json.loads(self.rfile.read(n))
            assert d.get("id") and d.get("verdict") in ("good", "bad")
        except Exception:
            self.send_response(400)
            self.end_headers()
            return
        rec = {"id": d["id"], "verdict": d["verdict"], "comment": d.get("comment", ""),
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        with open(VERDICTS, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')


ThreadingHTTPServer(("127.0.0.1", args.port), H).serve_forever()
