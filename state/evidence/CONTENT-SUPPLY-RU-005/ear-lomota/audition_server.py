#!/usr/bin/env python3
"""Quick-audition server for the native RU reviewer (t_b4b98b03).

Desktop quick-audition variant (lts-pack-audio-qa): one card at a time,
Russian UI, giant thumbs, verdicts auto-appended to verdicts.jsonl.
Source is deliberately pure ASCII: every Russian string is built from
codepoints via _s() so no transport layer can silently mangle Cyrillic.
Stdlib only. Binds 127.0.0.1 by default.
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _s(*cps):
    return "".join(chr(c) for c in cps)


# Russian UI strings, codepoint-exact.
RU = {
    "q": _s(0x421, 0x43B, 0x43E, 0x432, 0x43E, 0x20,
            0x43F, 0x440, 0x43E, 0x438, 0x437, 0x43D, 0x435, 0x441, 0x435, 0x43D, 0x43E, 0x20,
            0x43F, 0x440, 0x430, 0x432, 0x438, 0x43B, 0x44C, 0x43D, 0x43E, 0x3F),
    "good": _s(0x1F44D, 0x20,
               0x422, 0x430, 0x43A, 0x20,
               0x43F, 0x440, 0x43E, 0x438, 0x437, 0x43D, 0x43E, 0x441, 0x44F, 0x442),
    "bad": _s(0x1F44E, 0x20,
              0x41D, 0x435, 0x20,
              0x442, 0x430, 0x43A),
    "play": _s(0x1F3A7, 0x20,
               0x41F, 0x440, 0x43E, 0x441, 0x43B, 0x443, 0x448, 0x430, 0x442, 0x44C),
    "comment": _s(0x41A, 0x43E, 0x43C, 0x43C, 0x435, 0x43D, 0x442, 0x430, 0x440, 0x438, 0x439,
                  0x20, 0x28,
                  0x43D, 0x435, 0x43E, 0x431, 0x44F, 0x437, 0x430, 0x442, 0x435, 0x43B, 0x44C, 0x43D, 0x43E,
                  0x29),
    "saved": _s(0x2705, 0x20,
                0x41E, 0x446, 0x435, 0x43D, 0x43A, 0x430, 0x20,
                0x441, 0x43E, 0x445, 0x440, 0x430, 0x43D, 0x435, 0x43D, 0x430, 0x2E, 0x20,
                0x421, 0x43F, 0x430, 0x441, 0x438, 0x431, 0x43E, 0x21),
    "err": _s(0x41D, 0x435, 0x20,
              0x441, 0x43E, 0x445, 0x440, 0x430, 0x43D, 0x438, 0x43B, 0x43E, 0x441, 0x44C),
    "done": _s(0x2705, 0x20,
               0x423, 0x436, 0x435, 0x20,
               0x43E, 0x446, 0x435, 0x43D, 0x435, 0x43D, 0x43E, 0x3A, 0x20),
}

TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITLE@@</title>
<style>
  html { font-size: 22px; }
  body { background:#101418; color:#f2f4f6; font-family: system-ui, sans-serif;
         display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0; }
  .card { background:#1a2026; border-radius:18px; padding:48px; max-width:760px; width:92vw;
          text-align:center; box-shadow:0 8px 40px rgba(0,0,0,.5); }
  .label { font-size:4.5rem; font-weight:700; margin:0 0 8px; }
  .q { font-size:1.6rem; color:#c9d2da; margin:0 0 32px; }
  button { font-size:2.2rem; border:0; border-radius:14px; padding:24px 28px; cursor:pointer;
           width:100%; margin:10px 0; min-height:96px; }
  .play { background:#2b6cb0; color:#fff; }
  .good { background:#1f7a3d; color:#fff; }
  .bad  { background:#8f2f36; color:#fff; }
  .btns { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .btns button { margin:10px 0; }
  input[type=text] { width:100%; font-size:1.2rem; padding:14px; border-radius:10px;
                     border:1px solid #3a4550; background:#10161c; color:#f2f4f6;
                     box-sizing:border-box; margin-top:18px; }
  .state { font-size:1.5rem; min-height:2rem; margin-top:18px; color:#9fd39b; }
  .state.errtxt { color:#e59aa0; }
</style>
</head>
<body>
  <div class="card">
    <p class="label">@@LABEL@@</p>
    <p class="q">@@Q@@</p>
    <button id="play" class="play">@@PLAY@@</button>
    <audio id="clip" src="@@SRC@@" preload="auto"></audio>
    @@RATED@@
    @@BTNS@@
    <input type="text" id="comment" placeholder="@@COMMENT@@">
    <div class="state" id="state"></div>
  </div>
<script>
var ITEM_ID = @@IDJSON@@;
var SAVED_TXT = @@SAVEDJSON@@;
var ERR_TXT = @@ERRJSON@@;
var clip = document.getElementById('clip');
function playClip() {
  clip.currentTime = 0;
  var p = clip.play();
  if (p && p.catch) { p.catch(function () {}); }
}
document.getElementById('play').addEventListener('click', playClip);
function vote(v) {
  var c = document.getElementById('comment');
  var payload = { id: ITEM_ID, verdict: v, comment: c ? c.value : '' };
  fetch('/v', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      var st = document.getElementById('state');
      if (d && d.ok) {
        st.textContent = SAVED_TXT;
        st.classList.remove('errtxt');
        var b = document.getElementById('btns');
        if (b) { b.style.display = 'none'; }
      } else {
        st.textContent = ERR_TXT;
        st.classList.add('errtxt');
      }
    })
    .catch(function () {
      var st = document.getElementById('state');
      st.textContent = ERR_TXT;
      st.classList.add('errtxt');
    });
}
var g = document.getElementById('good');
if (g) { g.addEventListener('click', function () { vote('good'); }); }
var bbtn = document.getElementById('bad');
if (bbtn) { bbtn.addEventListener('click', function () { vote('bad'); }); }
</script>
</body>
</html>
"""


def load_items(d):
    with open(os.path.join(d, "items.json"), encoding="utf-8") as f:
        return json.load(f)


def load_verdicts(d):
    """latest verdict per id from verdicts.jsonl"""
    out = {}
    p = os.path.join(d, "verdicts.jsonl")
    if not os.path.exists(p):
        return out
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "id" in r:
                out[r["id"]] = r
    return out


def render_page(items, verdicts):
    item = items[0]
    vid = item["id"]
    rated = verdicts.get(vid)
    if rated:
        mark = _s(0x1F44D) if rated.get("verdict") == "good" else _s(0x1F44E)
        rated_html = ('<p class="state" id="state-done">' + RU["done"] + mark + "</p>")
        btns_html = ""
    else:
        rated_html = ""
        btns_html = (
            '<div class="btns" id="btns">\n'
            '      <button id="good" class="good">' + RU["good"] + "</button>\n"
            '      <button id="bad" class="bad">' + RU["bad"] + "</button>\n"
            "    </div>"
        )
    html = TEMPLATE
    reps = {
        "@@TITLE@@": RU["q"],
        "@@LABEL@@": str(item["label"]),
        "@@Q@@": str(item.get("q", RU["q"])),
        "@@PLAY@@": RU["play"],
        "@@SRC@@": "/a/" + urllib.parse.quote(str(item["file"])),
        "@@RATED@@": rated_html,
        "@@BTNS@@": btns_html,
        "@@COMMENT@@": RU["comment"],
        "@@IDJSON@@": json.dumps(vid),
        "@@SAVEDJSON@@": json.dumps(RU["saved"]),
        "@@ERRJSON@@": json.dumps(RU["err"]),
    }
    for k, v in reps.items():
        html = html.replace(k, v)
    return html


class Handler(BaseHTTPRequestHandler):
    d = None  # evidence dir, set on the class
    media = None  # dir holding the wavs

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % args))
        sys.stderr.flush()

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(data)
        except BrokenPipeError:
            pass

    def do_GET(self):
        path = urllib.parse.unquote(self.path.split("?", 1)[0])
        if path == "/" or path == "/index.html":
            items = load_items(self.d)
            verdicts = load_verdicts(self.d)
            self._send(200, render_page(items, verdicts))
            return
        if path.startswith("/a/"):
            name = os.path.basename(path[3:])
            fp = os.path.join(self.media, name)
            if not os.path.isfile(fp):
                self._send(404, b"not found", "text/plain")
                return
            size = os.path.getsize(fp)
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes="):
                try:
                    spec = rng[6:].split("-", 1)
                    start = int(spec[0]) if spec[0] else 0
                    end = int(spec[1]) if len(spec) > 1 and spec[1] else size - 1
                except ValueError:
                    start, end = 0, size - 1
                if start >= size or end >= size or start > end:
                    start, end = 0, size - 1
                with open(fp, "rb") as f:
                    f.seek(start)
                    data = f.read(end - start + 1)
                self._send(206, data, "audio/wav", {
                    "Content-Range": "bytes %d-%d/%d" % (start, end, size),
                    "Accept-Ranges": "bytes",
                })
            else:
                with open(fp, "rb") as f:
                    data = f.read()
                self._send(200, data, "audio/wav", {"Accept-Ranges": "bytes"})
            return
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        path = urllib.parse.unquote(self.path.split("?", 1)[0])
        if path != "/v":
            self._send(404, '{"ok": false}', "application/json")
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length)
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self._send(400, '{"ok": false}', "application/json")
            return
        vid = body.get("id")
        verdict = body.get("verdict")
        comment = body.get("comment") or ""
        ids = {it["id"] for it in load_items(self.d)}
        if vid not in ids or verdict not in ("good", "bad"):
            self._send(400, '{"ok": false}', "application/json")
            return
        row = {
            "id": vid,
            "verdict": verdict,
            "comment": str(comment)[:2000],
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        out = os.path.join(self.d, "verdicts.jsonl")
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        sys.stderr.write("VERDICT %s\n" % json.dumps(row, ensure_ascii=False))
        sys.stderr.flush()
        self._send(200, '{"ok": true}', "application/json")


def selftest():
    for k, v in RU.items():
        print(k, "len=%d" % len(v), repr(v))
    assert RU["q"].endswith(chr(0x3F))
    assert RU["good"].startswith(chr(0x1F44D))
    assert RU["bad"].startswith(chr(0x1F44E))
    import unicodedata
    for k, v in RU.items():
        assert unicodedata.normalize("NFC", v) == v, k
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="evidence dir: items.json + verdicts.jsonl")
    ap.add_argument("--media", required=True, help="dir with the wavs")
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    Handler.d = os.path.abspath(args.dir)
    Handler.media = os.path.abspath(args.media)
    load_items(Handler.d)  # fail fast if items.json missing
    srv = ThreadingHTTPServer((args.bind, args.port), Handler)
    sys.stderr.write("listening http://%s:%d/\n" % (args.bind, args.port))
    sys.stderr.flush()
    srv.serve_forever()


if __name__ == "__main__":
    main()
