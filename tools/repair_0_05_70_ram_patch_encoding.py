#!/usr/bin/env python3
"""Recover a single missing Base64 character in the 0.05.70 gzip patch.

The committed payload is malformed (6,703 characters, including terminal ==).
This helper does not guess a RAM value: it reconstructs the original compressed
Python patch only when exactly one single-character insertion yields a valid
gzip stream and a syntactically valid patch containing expected markers.
"""
from __future__ import annotations

import ast
import base64
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "patches" / "apply_0_05_70_ram_backfill.py.gz.b64"
OUTPUT = ROOT / "patches" / "apply_0_05_70_ram_backfill.py"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

encoded = SOURCE.read_text(encoding="ascii").strip()
if len(encoded) % 4 != 3:
    raise SystemExit(f"Unexpected Base64 length: {len(encoded)}")
if not encoded.endswith("=="):
    raise SystemExit("Unexpected Base64 padding; refusing heuristic repair")

matches = []
for position in range(len(encoded) + 1):
    prefix = encoded[:position]
    suffix = encoded[position:]
    for character in ALPHABET:
        candidate = prefix + character + suffix
        try:
            compressed = base64.b64decode(candidate, validate=True)
            source = gzip.decompress(compressed)
            text = source.decode("utf-8")
            ast.parse(text, filename=str(OUTPUT))
        except (ValueError, UnicodeDecodeError, SyntaxError, EOFError, OSError):
            continue
        required = ("phones.json", "0.05.70")
        if not all(marker in text for marker in required):
            continue
        matches.append((position, character, source))

if len(matches) != 1:
    raise SystemExit(
        f"Expected exactly one valid single-character recovery; found {len(matches)}. "
        "No patch was written."
    )

position, character, source = matches[0]
OUTPUT.write_bytes(source)
print(
    f"Recovered patch: inserted Base64 character at offset {position}; "
    f"decoded Python bytes={len(source)}; syntax=valid"
)
