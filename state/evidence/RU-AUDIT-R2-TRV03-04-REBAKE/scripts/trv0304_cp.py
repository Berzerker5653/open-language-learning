#!/usr/bin/env python3
import sys
sys.path.insert(0, "/home/aih/kokoro-work")
from ru_g2p import RuG2P
STRESS = chr(0x0301)
g2p = RuG2P()
spinka = chr(0x441)+chr(0x43F)+chr(0x438)+chr(0x43D)+chr(0x43A)+chr(0x430)
stula  = chr(0x441)+chr(0x442)+chr(0x443)+chr(0x43B)+chr(0x430)
byla   = chr(0x431)+chr(0x44B)+chr(0x43B)+chr(0x430)
slamana= chr(0x441)+chr(0x43B)+chr(0x43E)+chr(0x43C)+chr(0x430)+chr(0x43D)+chr(0x430)
def mark_after(word, idx): return word[:idx+1] + STRESS + word[idx+1:]
vC = mark_after(spinka,2)+" "+mark_after(stula,2)+" "+mark_after(byla,3)+" "+mark_after(slamana,6)+"."
fed = chr(0x421)+vC[1:]
ipa, oov = g2p(fed)
print("FED  :", fed)
print("IPA  :", ipa)
print("REPR :", repr(ipa))
print("OOV  :", sorted(oov) if oov else "[]")
print("--- per-char codepoints of IPA ---")
for i,ch in enumerate(ipa):
    print(f"{i:3d} U+{ord(ch):04X} {ch!r}")