"""조선왕조실록 검색 HTML 구조 디버깅"""
import requests

url = "https://sillok.history.go.kr/search/searchResultList.do"
params = {"topSearchWord": "꿈", "pageIndex": 1}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://sillok.history.go.kr/main/main.do",
}

resp = requests.get(url, params=params, headers=headers, timeout=15)
print(f"Status: {resp.status_code}")
print(f"Content-Type: {resp.headers.get('content-type')}")
print(f"Content length: {len(resp.text)}")
print()

# Save full HTML for inspection
with open("data/raw/korean/debug_sillok_search.html", "w", encoding="utf-8") as f:
    f.write(resp.text)
print("HTML saved to debug file")
print()

# Print first 3000 chars
print("=== First 3000 chars ===")
print(resp.text[:3000])
