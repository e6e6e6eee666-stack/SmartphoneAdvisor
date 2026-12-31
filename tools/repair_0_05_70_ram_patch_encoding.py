#!/usr/bin/env python3
"""Recover the 0.05.70 RAM patch only when its exact catalog output is reproducible.

A Base64 insertion can produce several syntactically valid gzip/Python candidates.
Syntax alone is insufficient. Each candidate is therefore applied to an isolated
copy of the exact 0.05.69 project input, and accepted only if phones.json matches
the SHA-256 recorded in the 0.05.70 evidence audit.
"""
from __future__ import annotations

import ast
import base64
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "patches" / "apply_0_05_70_ram_backfill.py.gz.b64"
OUTPUT = ROOT / "patches" / "apply_0_05_70_ram_backfill.py"
PROJECT_ROOT = Path(os.environ.get("ANDROID_PROJECT_DIR", "")).resolve()
PHONES_RELATIVE = Path("app/src/main/assets/phones.json")

# Verified against the selected 0.05.69 source artifact and the 0.05.70
# physical-RAM evidence audit (46 backfills; four iPhone Duo variants unchanged).
EXPECTED_INPUT_PHONES_SHA256 = "d82f08c4b6887c336b528528f4cdf9d1d381407d0eab0d27a6489478bd6177c7"
EXPECTED_OUTPUT_PHONES_SHA256 = "967039ad17af2b69f40a959c4f041e8d814b5c0ea853c87431448fc426ab4f4b"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

if not PROJECT_ROOT.is_dir():
    raise SystemExit("ANDROID_PROJECT_DIR is required; refusing syntax-only recovery.")
input_phones = PROJECT_ROOT / PHONES_RELATIVE
if not input_phones.is_file():
    raise SystemExit(f"Missing source catalog: {input_phones}")
input_sha = hashlib.sha256(input_phones.read_bytes()).hexdigest()
if input_sha != EXPECTED_INPUT_PHONES_SHA256:
    raise SystemExit(
        "Unexpected 0.05.69 input catalog SHA-256; "
        f"expected {EXPECTED_INPUT_PHONES_SHA256}, got {input_sha}. No patch written."
    )

encoded = SOURCE.read_text(encoding="ascii").strip()
if len(encoded) % 4 != 3:
    raise SystemExit(f"Unexpected Base64 length: {len(encoded)}")
if not encoded.endswith("=="):
    raise SystemExit("Unexpected Base64 padding; refusing heuristic repair")

matches_by_source_sha = {}
for position in range(len(encoded) + 1):
    prefix = encoded[:position]
    suffix = encoded[position:]
    for character in ALPHABET:
        candidate = prefix + character + suffix
        try:
            compressed = base64.b64decode(candidate, validate=True)
            source = gzip.decompress(compressed)
            patch_text = source.decode("utf-8")
            ast.parse(patch_text, filename=str(OUTPUT))
        except Exception:
            continue

        required = ("phones.json", "0.05.70")
        if not all(marker in patch_text for marker in required):
            continue

        # Execute only against a disposable copy. A candidate is valid only if
        # it reproduces the exact audited output catalog hash.
        with tempfile.TemporaryDirectory(prefix="sa070-recovery-") as temp_dir:
            trial_root = Path(temp_dir) / "project"
            shutil.copytree(
                PROJECT_ROOT,
                trial_root,
                ignore=shutil.ignore_patterns(".git", ".gradle", "build", "*.apk"),
            )
            trial_patch = Path(temp_dir) / "apply_candidate.py"
            trial_patch.write_bytes(source)
            try:
                completed = subprocess.run(
                    [sys.executable, str(trial_patch), str(trial_root)],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    timeout=90,
                    check=False,
                )
            except Exception:
                continue
            if completed.returncode != 0:
                continue

            trial_phones = trial_root / PHONES_RELATIVE
            if not trial_phones.is_file():
                continue
            output_sha = hashlib.sha256(trial_phones.read_bytes()).hexdigest()
            if output_sha == EXPECTED_OUTPUT_PHONES_SHA256:
                source_sha = hashlib.sha256(source).hexdigest()
                matches_by_source_sha.setdefault(
                    source_sha, (position, character, source, output_sha)
                )

matches = list(matches_by_source_sha.values())
if len(matches) != 1:
    raise SystemExit(
        "Expected exactly one unique patch source reproducing the audited phones.json SHA-256; "
        f"found {len(matches)} unique source contents. No patch was written."
    )

position, character, source, output_sha = matches[0]
OUTPUT.write_bytes(source)
print(
    f"Recovered patch: offset={position}, inserted={character!r}, "
    f"input_sha256={input_sha}, expected_output_sha256={output_sha}, "
    f"Python AST=valid, isolated application=reproduced"
)
