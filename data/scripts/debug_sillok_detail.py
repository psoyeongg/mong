"""조선왕조실록 상세 페이지 HTML 구조 디버깅"""
import requests
from bs4 import BeautifulSoup

url = "https://sillok.history.go.kr/id/kaa_000018"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://sillok.history.go.kr/main/main.do",
}

resp = requests.get(url, headers=headers, timeout=15)
print(f"Status: {resp.status_code}, Length: {len(resp.text)}")

with open("data/raw/korean/debug_sillok_detail.html", "w", encoding="utf-8") as f:
    f.write(resp.text)

soup = BeautifulSoup(resp.text, "html.parser")

# Try various selectors
selectors = [
    ".ins_view_left", ".ins_view_right",
    ".ins_left_in", ".ins_right_in",
    ".ins_view", ".view_text",
    "#view_text", ".article_text",
    ".ins_view_in", "#ins_view_left",
    ".paragraph", ".content_view",
]

for sel in selectors:
    el = soup.select_one(sel)
    if el:
        text = el.get_text()[:200]
        print(f"\n[FOUND] {sel} -> {len(el.get_text())} chars")
        print(f"  {text[:150]}...")
    else:
        print(f"[MISS] {sel}")
