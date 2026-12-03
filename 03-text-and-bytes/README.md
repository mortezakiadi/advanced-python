# Text versus bytes

Why 'café' is 4 characters but 5 bytes, and where conversions belong.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 3 of 18 · [All lessons](../README.md) · [This lesson's code](../code/03-text-and-bytes.py)*

---

## The big idea

A `str` holds characters as Unicode **code points**. A `bytes` object holds numbers from 0 to 255. An **encoding**, usually UTF-8, is the bridge between them. Keep text as `str` inside your program and convert only at the edges.

---

## Code points and bytes

![The word café as four characters, their four code points, and the five UTF-8 bytes they become.](images/layers.png)

Text in Python 3 lives at two levels, and most text bugs come from mixing them up.

- A `str` is a sequence of **code points**: numbers from the Unicode standard, one per character. `'é'` is U+00E9, which is 233.
- `bytes` is a sequence of numbers from 0 to 255: what actually goes into a file or over the network.
- An **encoding** is the rule that turns code points into bytes. UTF-8 is the common one. It uses 1 byte for plain English letters and 2 to 4 for everything else.

```python
word = "café"
data = word.encode("utf-8")
print(len(word), len(data))
print([hex(ord(ch)) for ch in word])
print(data, list(data))
print(data.decode("utf-8") == word)
```

What it prints:

```text
4 5
['0x63', '0x61', '0x66', '0xe9']
b'caf\xc3\xa9' [99, 97, 102, 195, 169]
True
```

![Bar chart: A is 1 byte, é is 2, the euro sign is 3, an emoji is 4.](images/widths.png)

Because the width varies, you cannot find the 10th character by jumping to byte 10. That is one reason Python keeps text as code points inside a `str` and only deals in bytes at the edges.

```python
for ch in ["A", "é", "€", "😀"]:
    print(ch, f"U+{ord(ch):04X}", len(ch.encode("utf-8")), "bytes:", ch.encode("utf-8"))
```

What it prints:

```text
A U+0041 1 bytes: b'A'
é U+00E9 2 bytes: b'\xc3\xa9'
€ U+20AC 3 bytes: b'\xe2\x82\xac'
😀 U+1F600 4 bytes: b'\xf0\x9f\x98\x80'
```

---

## Where to convert

![Bytes come in on the left, are decoded to str in the middle where the program works, and encoded to bytes on the right.](images/sandwich.png)

The simplest rule for text: bytes at the edges, `str` in the middle. Each conversion happens in exactly one place.

- Text mode files (`open(path, encoding='utf-8')`) decode when you read and encode when you write. You only see `str`.
- Without `encoding=`, Python uses a default that depends on the computer, which makes code that works on one machine break on another.
- Binary mode (`'rb'`, `'wb'`) gives you raw `bytes`: right for images, wrong for text.

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("naïve café ☕")
with open("notes.txt", "rb") as f:
    raw = f.read()
with open("notes.txt", encoding="utf-8") as f:
    text = f.read()
print(raw)
print(text, len(raw), len(text))
```

What it prints:

```text
b'na\xc3\xafve caf\xc3\xa9 \xe2\x98\x95'
naïve café ☕ 16 12
```

![Five bytes decoded as UTF-8 give café, as Latin-1 give garbled text, and as ASCII raise an error.](images/wrong.png)

A byte string carries no label. Read it with the wrong rule and you get either an error or, worse, garbage that looks almost right.

```python
data = "café".encode("utf-8")
print(data.decode("utf-8"))
print(data.decode("latin-1"))         # garbled, no error
print(data.decode("ascii", errors="replace"))
data.decode("ascii")                  # raises
```

What it prints:

```text
café
cafÃ©
caf��
Traceback (most recent call last):
  ...
UnicodeDecodeError: 'ascii' codec can't decode byte 0xc3 in position 3: ordinal not in range(128)
```

The garbled kind, called **mojibake**, is the more dangerous one because nothing stops your program. `errors='replace'` is a middle ground: it swaps bad bytes for `�` and carries on.

---

## Text that looks equal

![é as one code point and as e plus a combining accent; they are not equal until both are normalized with NFC.](images/normalize.png)

Unicode lets some characters be written in more than one way. A name typed on one keyboard may not equal the same name typed on another.

```python
from unicodedata import normalize, name

s1 = "caf\u00e9"
s2 = "cafe\u0301"
print(s1, s2, s1 == s2, len(s1), len(s2))
print([name(c) for c in s2[-2:]])
print(normalize("NFC", s1) == normalize("NFC", s2))
print("Straße".casefold() == "STRASSE".casefold())   # casefold: lower() for comparing
```

What it prints:

```text
café café False 4 5
['LATIN SMALL LETTER E', 'COMBINING ACUTE ACCENT']
True
True
```

`casefold()` is the comparing version of `lower()`. It knows, for example, that the German ß matches "ss".

---

## New words in this lesson

- **code point**: The number Unicode gives a character. `ord('é')` is 233, written U+00E9.
- **bytes**: An immutable sequence of numbers from 0 to 255: the raw form of data in files and on the network.
- **encoding**: A rule for turning code points into bytes, such as UTF-8.
- **encode and decode**: `str.encode()` makes bytes from text; `bytes.decode()` makes text from bytes.
- **Unicode sandwich**: The habit of decoding at input, working with `str`, and encoding at output.
- **mojibake**: Garbled text from decoding bytes with the wrong encoding.
- **normalization**: Rewriting text into one standard form (like NFC) so equal-looking strings compare equal.

## Summary

- A `str` is a sequence of code points. `bytes` is what goes in files and over networks.
- UTF-8 uses 1 to 4 bytes per character, so the number of bytes is not the number of characters.
- Decode at the edges, work with `str` inside, and always pass `encoding=` to `open`.
- Bytes do not record their encoding. A wrong guess gives an error or silent mojibake.
- Normalize with `unicodedata.normalize` and compare with `casefold` when text comes from outside.

---

**Previous:** [Lesson 2: Sequences, dicts and sets](../02-sequences-dicts-and-sets/README.md) · **Next:** [Lesson 4: Data classes, records and enums](../04-data-classes-and-enums/README.md) · [All lessons](../README.md)
