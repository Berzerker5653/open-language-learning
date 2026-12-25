import subprocess
def show(rev, path):
    return subprocess.run(['git','show',rev+':'+path],capture_output=True,text=True,cwd='/home/hunter/game-dev/LTS').stdout
NL=chr(10)
app = show('a35a50a1','apps/desktop/src/App.tsx')
appb = show('d95c618f','apps/desktop/src/App.tsx')
print("REVIEW reviewer arm P6: the phonology contrast-read gate, extracted from bytes and evaluated (no rendering, no vitest)")
i = app.index("const selectedPackInstalled =")
expr = app[i+len("const selectedPackInstalled ="):app.index(";", i)]
print("selectedPackInstalled expression (verbatim bytes):" + NL + expr.strip())
def val(selectedPack, installedUnknown, installed):
    return (selectedPack is not None) and (not installedUnknown) and any(r.get('pack_id')==selectedPack for r in installed)
import itertools
for sp,iu,inst in itertools.product([None,"org.openlanguage.ru-ru.reference"],[False,True],[[],[{"pack_id":"org.openlanguage.ru-ru.reference"}]]):
    print("  selectedPack=%-40s installedUnknown=%-5s installedHasPack=%-5s -> readGatedOpen=%s" % (str(sp), iu, bool(inst), val(sp,iu,inst)))
def effect(src, tail):
    j = src.index('void packRequest<PronDemo>(inv, selectedPack, "pronunciation_demo", {})')
    k = src.rindex("useEffect(() => {", 0, j)
    return src[k:src.index(tail, j)+len(tail)]
print(NL + "BASE contrast effect (no gate):" + NL + effect(appb, "}, [selectedPack]);"))
print(NL + "CLOSE contrast effect (gated):" + NL + effect(app, "}, [selectedPack, selectedPackInstalled]);"))
