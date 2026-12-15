#!/usr/bin/env python3
"""Desktop quick-audition server for FIX-RU-STRESS-STOIT-COST-002 canary round.

Russian one-card-at-a-time UI per lts-pack-audio-qa owner-audio policy.
GET /            -> card page (items from items.json)
GET /a/<file>    -> wav (unquoted path, Range support)
POST /v          -> appends {"id","verdict","comment","ts"} to verdicts.jsonl
"""
import json, os, sys, time, argparse, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--items", default=os.path.join(HERE, "items.json"))
ap.add_argument("--port", type=int, default=8793)
args = ap.parse_args()

ITEMS = json.load(open(args.items))
VERDICTS = os.path.join(HERE, "verdicts.jsonl")

PAGE = """<!doctype html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Проверка произношения</title><style>
body{font-family:system-ui,sans-serif;background:#14161a;color:#f2f2f2;display:flex;
flex-direction:column;align-items:center;justify-content:center;min-height:100vh;margin:0}
.card{max-width:760px;width:92%%;background:#1e2128;border-radius:16px;padding:34px;
box-shadow:0 8px 30px rgba(0,0,0,.5);text-align:center}
#label{font-size:1.05em;color:#9fb3c8;margin-bottom:8px}
#text{font-size:1.9em;margin:10px 0 18px}
#q{font-size:1.15em;color:#ffd479;margin-bottom:22px}
audio{width:100%%;margin-bottom:24px}
.btns{display:flex;gap:26px;justify-content:center}
button{font-size:2.4em;border:0;border-radius:14px;padding:14px 34px;cursor:pointer;background:#2a2f3a;color:#fff}
button:hover{background:#3a4150}
#comment{width:92%%;font-size:1.1em;padding:10px;border-radius:8px;border:1px solid #444;
background:#12141a;color:#fff;display:none;margin-top:18px}
#save{font-size:1.1em!important;padding:8px 22px!important;display:none}
#done{font-size:1.6em;color:#8fd694;display:none}
#save.disabled{opacity:.35}
</style></head><body>
<div class="card" id="card">
<div id="label"></div><div id="text"></div><div id="q"></div>
<audio id="a" controls autoplay></audio>
<div class="btns"><button id="good" class="g">👍 Так произносят</button>
<button id="bad" class="b">👎 Не так</button></div>
<textarea id="comment" placeholder="Что не так? (например: ударение не на том слоге)"></textarea>
<button id="save">Сохранить</button>
</div>
<div class="card" id="done">Спасибо! Все карточки оценены. Можно закрыть страницу.</div>
<script>
const ITEMS = %s;
let cur = -1, verdict = null;
function doneIds(){ return new Set(ITEMS.filter(i=>i._v).map(i=>i.id)); }
function render(){
  const dn = doneIds();
  cur = ITEMS.findIndex(i=>!dn.has(i.id));
  if (cur < 0){ document.getElementById('card').style.display='none';
    document.getElementById('done').style.display='block'; return; }
  const it = ITEMS[cur];
  document.getElementById('label').textContent = 'Карточка ' + (ITEMS.filter(i=>dn.has(i.id)).length+1) + ' из ' + ITEMS.length + ' · ' + it.kind;
  document.getElementById('text').textContent = it.label;
  document.getElementById('q').textContent = it.q;
  const a = document.getElementById('a'); a.src = '/a/' + encodeURIComponent(it.file); a.load();
  verdict = null;
  document.getElementById('comment').style.display='none';
  document.getElementById('comment').value='';
  document.getElementById('save').style.display='none';
}
function post(v){
  fetch('/v', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({id: ITEMS[cur].id, verdict: v, comment: document.getElementById('comment').value})})
  .then(r=>r.ok ? (ITEMS[cur]._v = v, render()) : alert('Не сохранилось, повторите'));
}
document.getElementById('good').addEventListener('click', ()=>post('good'));
document.getElementById('bad').addEventListener('click', ()=>{ verdict='bad';
  document.getElementById('comment').style.display='block';
  const s=document.getElementById('save'); s.style.display='inline-block'; s.classList.add('disabled');
  document.getElementById('comment').focus(); });
document.getElementById('comment').addEventListener('input', ()=>{
  document.getElementById('save').classList.toggle('disabled',
    document.getElementById('comment').value.trim()===''); });
document.getElementById('save').addEventListener('click', ()=>{
  if (document.getElementById('comment').value.trim()==='') return; post('bad'); });
if (location.hash==='#selftest'){ ITEMS[0]._v='good'; }
render();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            items_pub = [{k: it[k] for k in ("id", "kind", "file", "label", "q")} for it in ITEMS]
            # mark already-verdicted ids so refresh skips them
            seen = set()
            if os.path.exists(VERDICTS):
                for line in open(VERDICTS):
                    try: seen.add(json.loads(line)["id"])
                    except Exception: pass
            for it in items_pub:
                if it["id"] in seen: it["_v"] = "done"
            self._send(200, "text/html; charset=utf-8",
                       (PAGE % json.dumps(items_pub, ensure_ascii=False)).encode())
        elif u.path.startswith("/a/"):
            name = unquote(u.path[3:])
            fp = os.path.normpath(os.path.join(HERE, name))
            if not fp.startswith(HERE) or not os.path.isfile(fp):
                self._send(404, "text/plain", b"not found"); return
            data = open(fp, "rb").read()
            rng = self.headers.get("Range")
            if rng:
                part = rng.split("=", 1)[1].split("-", 1)
                s = int(part[0]) if part[0] else 0
                e = int(part[1]) if part[1] else len(data) - 1
                e = min(e, len(data) - 1)
                self.send_response(206)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Range", f"bytes {s}-{e}/{len(data)}")
                self.send_header("Content-Length", str(e - s + 1))
                self.end_headers()
                self.wfile.write(data[s:e + 1])
            else:
                self._send(200, "audio/wav", data)
        else:
            self._send(404, "text/plain", b"")

    def do_POST(self):
        if urlparse(self.path).path != "/v":
            self._send(404, "text/plain", b""); return
        n = int(self.headers.get("Content-Length", 0))
        try:
            rec = json.loads(self.rfile.read(n))
            assert rec["id"] and rec["verdict"] in ("good", "bad")
        except Exception:
            self._send(400, "text/plain", b"bad"); return
        rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        with open(VERDICTS, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n"); f.flush()
        self._send(200, "text/plain", b"ok")

if __name__ == "__main__":
    print(f"serving {len(ITEMS)} items on 127.0.0.1:{args.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), H).serve_forever()
