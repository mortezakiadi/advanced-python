"""Illustrated Advanced Python, lesson 3: Text versus bytes.

Run it with: python 03-text-and-bytes.py
"""

# ---- Code points and bytes ----
word = "café"
data = word.encode("utf-8")
print(len(word), len(data))
print([hex(ord(ch)) for ch in word])
print(data, list(data))
print(data.decode("utf-8") == word)

# ---- Code points and bytes ----
for ch in ["A", "é", "€", "😀"]:
    print(ch, f"U+{ord(ch):04X}", len(ch.encode("utf-8")), "bytes:", ch.encode("utf-8"))

# ---- Where to convert ----
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("naïve café ☕")
with open("notes.txt", "rb") as f:
    raw = f.read()
with open("notes.txt", encoding="utf-8") as f:
    text = f.read()
print(raw)
print(text, len(raw), len(text))

# ---- Where to convert ----
try:
    data = "café".encode("utf-8")
    print(data.decode("utf-8"))
    print(data.decode("latin-1"))         # garbled, no error
    print(data.decode("ascii", errors="replace"))
    data.decode("ascii")                  # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Text that looks equal ----
from unicodedata import normalize, name

s1 = "caf\u00e9"
s2 = "cafe\u0301"
print(s1, s2, s1 == s2, len(s1), len(s2))
print([name(c) for c in s2[-2:]])
print(normalize("NFC", s1) == normalize("NFC", s2))
print("Straße".casefold() == "STRASSE".casefold())   # casefold: lower() for comparing
