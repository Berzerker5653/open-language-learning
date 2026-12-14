#!/usr/bin/env python3
"""FIX-RU-LINT-STRESS-MARKS-001: fetch ru.wiktionary pages and extract
dictionary-stressed headword forms for the 128 flagged lexicon readings.

Usage: fetch_stress.py <words.json> <out.json> [start] [end]
words.json: {row: {id, primary, reading, pos}}
Writes per-word extraction records to out.json.
"""
import json, re, sys, time, html as H, unicodedata as ud
import urllib.request, urllib.parse

ACUTE = '\u0301'
CYR = re.compile(r'[а-яё]', re.I)

def fetch_html(title, retries=3):
    url = ('https://ru.wiktionary.org/w/api.php?action=parse&page='
           + urllib.parse.quote(title) + '&format=json&prop=text&redirects=1')
    req = urllib.request.Request(url, headers={'User-Agent': 'LTS-lane/1.0 (dictionary stress verification, one-off content lane)'})
    last = None
    for i in range(retries):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=25))
            if 'parse' in d:
                return d['parse'], None
            last = 'api-error: ' + json.dumps(d.get('error', {}), ensure_ascii=False)[:200]
        except Exception as e:
            last = f'{type(e).__name__}: {e}'
        time.sleep(2 * (i + 1))
    return None, last

def extract(w):
    """Return list of (marked_token, position_in_stripped_1based) for exact-base occurrences."""
    out = []
    # tokens with an acute: find each acute, expand to the Cyrillic word around it
    for m in re.finditer(ACUTE, w_html_cache[0]):
        s = m.start()
        # expand left
        i = s - 1
        while i >= 0 and (CYR.match(w_html_cache[0][i])):
            i -= 1
        left = i + 1
        # expand right over cyrillic (skipping acutes attached)
        j = s + 1
        while j < len(w_html_cache[0]) and (CYR.match(w_html_cache[0][j]) or w_html_cache[0][j] == ACUTE):
            j += 1
        tok = w_html_cache[0][left:j]
        if ACUTE not in tok:
            continue
        stripped = tok.replace(ACUTE, '')
        if ud.normalize('NFC', stripped).lower() != ud.normalize('NFC', w).lower():
            continue
        # position = 1-based index of the accented char in stripped
        # find which stripped char carried the acute: walk tok
        pos = 0
        p = 0
        while p < len(tok):
            if tok[p] == ACUTE:
                break
            pos += 1
            p += 1
        out.append((tok, pos + 1 - 0))  # pos counts chars before acute; acute follows a letter -> 1-based index of that letter = pos+1? compute below
    # recompute cleanly: for each acute inside tok, the accented letter is tok[k-1]
    out2 = []
    for tok, _ in out:
        k = tok.index(ACUTE)
        # accented letter = last char before the acute; its 1-based index in the
        # stripped base = number of chars before the acute (matches table convention:
        # полка -> по́лка = [2])
        out2.append((tok, len(tok[:k])))
    return out2

w_html_cache = ['']

def main():
    words = json.load(open(sys.argv[1]))
    outfile = sys.argv[2]
    start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    end = int(sys.argv[4]) if len(sys.argv) > 4 else len(words)
    results = {}
    keys = sorted(words.keys(), key=int)[start:end]
    for k in keys:
        w = words[k]['reading']
        rec = {'row': int(k), 'id': words[k]['id'], 'word': w, 'pos_of_headword': words[k]['pos']}
        page, err = fetch_html(w)
        if page is None:
            page, err2 = fetch_html(w.capitalize())
            if page is None:
                rec['status'] = 'fetch_fail'
                rec['error'] = (err or '') + ' | ' + (err2 or '')
                results[k] = rec
                print(k, w, 'FETCH FAIL', rec['error'][:120], flush=True)
                time.sleep(1)
                continue
        html = page['text']['*']
        rec['title'] = page.get('title')
        # strip tags + entities so marked tokens are contiguous
        txt = re.sub(r'<[^>]+>', '', html)
        txt = H.unescape(txt).replace('\u00a0', ' ')
        w_html_cache[0] = txt
        occ = extract(w)
        positions = sorted({p for _, p in occ})
        rec['marked_forms'] = sorted({t for t, _ in occ})[:12]
        rec['positions'] = positions
        rec['status'] = 'ok_unique' if len(positions) == 1 else ('ok_ambiguous' if len(positions) > 1 else 'no_marked_headword')
        results[k] = rec
        print(k, w, rec['status'], positions, flush=True)
        time.sleep(4.0)
    with open(outfile, 'w') as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print('BATCH DONE', len(results))

if __name__ == '__main__':
    main()
