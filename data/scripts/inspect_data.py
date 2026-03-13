"""Inspect downloaded data sources and print summary."""
import json
import glob
import os

# 1. DreamScrape
print("=" * 60)
print("DreamScrape (30,000 dream reports)")
print("=" * 60)
dreams_dir = os.path.join(os.path.dirname(__file__), "..", "raw", "github", "DreamScrape", "dreams")
files = glob.glob(os.path.join(dreams_dir, "*.json"))
total_dreams = 0
for f in files:
    with open(f, "r", encoding="utf-8") as fp:
        data = json.load(fp)
        count = len(data.get("dreams", []))
        total_dreams += count

print(f"Files: {len(files)}")
print(f"Total dreams: {total_dreams}")

# Show sample
with open(files[0], "r", encoding="utf-8") as fp:
    data = json.load(fp)
    print(f"\nSample - Dreamer: {data['dreamer']}")
    print(f"Description: {data['description']}")
    if data["dreams"]:
        d = data["dreams"][0]
        print(f"Dream #{d['number']}:")
        print(f"  head: {d['head']}")
        print(f"  content: {d['content'][:300]}...")

# 2. Gutenberg files
print("\n" + "=" * 60)
print("Project Gutenberg texts")
print("=" * 60)
gut_dir = os.path.join(os.path.dirname(__file__), "..", "raw", "gutenberg")
for fname in os.listdir(gut_dir):
    fpath = os.path.join(gut_dir, fname)
    size = os.path.getsize(fpath)
    with open(fpath, "r", encoding="utf-8") as fp:
        lines = fp.readlines()
    print(f"\n{fname}")
    print(f"  Size: {size:,} bytes")
    print(f"  Lines: {len(lines):,}")

# 3. Sillok
print("\n" + "=" * 60)
print("Sillok (조선왕조실록)")
print("=" * 60)
sillok_dir = os.path.join(os.path.dirname(__file__), "..", "raw", "github", "sillok")
print("Files:", os.listdir(sillok_dir))
print("Note: This repo contains download.py script, not pre-downloaded data.")
print("The script scrapes from sillok.history.go.kr")
