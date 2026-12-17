#!/usr/bin/env python3
# Diagnostic: what IPA does kokoro-ru-v2 RuG2P produce for the trv03.04 sentence
# under different stress-mark variants? Run on BOSGAME with ~/.venvs/kokoro-ru.
import sys
sys.path.insert(0, "/home/aih/kokoro-work")
from ru_g2p import RuG2P

STRESS = chr(0x0301)  # combining acute accent

g2p = RuG2P()

# Build variants. Base words (no marks) + explicit stress positions.
spinka = chr(0x441)+chr(0x43F)+chr(0x438)+chr(0x43D)+chr(0x43A)+chr(0x430)      # спинка
stula  = chr(0x441)+chr(0x442)+chr(0x443)+chr(0x43B)+chr(0x430)                 # стула
byla   = chr(0x431)+chr(0x44B)+chr(0x43B)+chr(0x430)                            # была
slamana= chr(0x441)+chr(0x43B)+chr(0x43E)+chr(0x43C)+chr(0x430)+chr(0x43D)+chr(0x430)  # сломана

def cap(w):
    return chr(0x421)+w[1:] if w else w  # placeholder; we capitalize С only for first word

def mark_after(word, idx):
    # insert combining acute AFTER character at idx
    return word[:idx+1] + STRESS + word[idx+1:]

# Variant A: original unmarked (R1 pack text)
vA = spinka + " " + stula + " " + byla + " " + slamana + "."
# Variant B: R2-fed (wrong: стула marked FINAL, сломана UNMARKED)
vB = mark_after(spinka,2) + " " + mark_after(stula,4) + " " + mark_after(byla,3) + " " + slamana + "."
# Variant C: CORRECT targets (спи́нка first, сту́ла FIRST/root, была́ final, сломана́ final)
vC = mark_after(spinka,2) + " " + mark_after(stula,2) + " " + mark_after(byla,3) + " " + mark_after(slamana,6) + "."

for name, text in [("A_unmarked_R1", vA), ("B_R2fed_wrong", vB), ("C_correct_targets", vC)]:
    # capitalize first letter of sentence
    fed = chr(0x421) + text[1:]
    ipa, oov = g2p(fed)
    print("==", name, "==")
    print("  text:", fed)
    print("  ipa :", ipa)
    print("  oov :", sorted(oov) if oov else "[]")
    print("  len :", len(ipa))