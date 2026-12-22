import subprocess, os, sys
os.chdir('/home/hunter/game-dev/LTS')
files = subprocess.run(['git','ls-files','*.rs'],capture_output=True,text=True).stdout.split()

def doc_body(line):
    s = line.lstrip()
    for p in ('//!', '///'):
        if s.startswith(p):
            return s[len(p):]
    return None

def scan(get):
    """doc_lazy_continuation shape: a doc line whose body is a bullet ('- ...')
    followed by a doc line that continues the paragraph without >=2 extra spaces."""
    hits = []
    for f in files:
        try:
            lines = get(f).split(chr(10))
        except Exception:
            continue
        for i, l in enumerate(lines):
            b = doc_body(l)
            if b is None:
                continue
            if not b.lstrip(' ').startswith('- '):
                continue
            for j in range(i + 1, len(lines)):
                nb = doc_body(lines[j])
                if nb is None or nb.strip() == '':
                    break
                if nb.lstrip(' ').startswith('- '):
                    break                      # next bullet: legal
                if len(nb) - len(nb.lstrip(' ')) >= 3:
                    break                      # indented continuation: legal
                hits.append((f, i + 1, lines[i].strip()[:60], lines[j].strip()[:60]))
                break
    return hits

mode = sys.argv[1]
ref = None if mode == 'worktree' else sys.argv[2]
get = (lambda f: open(f, encoding='utf-8').read()) if ref is None else (
    lambda f: subprocess.run(['git', 'show', ref + ':' + f], capture_output=True, text=True).stdout)
hits = scan(get)
print('mode:', mode, 'ref:', ref, '| files scanned:', len(files), '| instances:', len(hits))
for h in hits[:20]:
    print('  ', h[0] + ':' + str(h[1]), '|', h[2], '||', h[3])
