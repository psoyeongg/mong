"""한국민족문화대백과사전 HTML 구조 디버깅

검색 결과와 개별 문서 페이지의 HTML 구조를 확인하여
scrape_encykorea.py에서 사용할 CSS 셀렉터를 결정한다.

Usage:
  python debug_encykorea.py
"""
import requests
import os
from bs4 import BeautifulSoup

BASE_URL = "https://encykorea.aks.ac.kr"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "ko-KR,ko;q=0.9",
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEBUG_DIR = os.path.join(SCRIPT_DIR, "..", "raw", "korean")
os.makedirs(DEBUG_DIR, exist_ok=True)


def debug_search():
    """검색 결과 페이지 HTML 구조 확인"""
    print("=" * 60)
    print("[1] 검색 결과 페이지 디버깅")
    print("=" * 60)

    search_url = f"{BASE_URL}/Search"
    params = {"keyword": "꿈"}

    resp = requests.get(search_url, params=params, headers=HEADERS, timeout=15)
    print(f"URL: {resp.url}")
    print(f"Status: {resp.status_code}")
    print(f"Content-Type: {resp.headers.get('content-type')}")
    print(f"Content length: {len(resp.text)}")

    # HTML 저장
    path = os.path.join(DEBUG_DIR, "debug_encykorea_search.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(resp.text)
    print(f"HTML saved: {path}")

    # 검색 결과 셀렉터 탐색
    soup = BeautifulSoup(resp.text, "html.parser")

    search_selectors = [
        ".search-result", ".search-list", ".result-list",
        ".srch_result", ".list_result", ".article-list",
        "ul.list", "div.list", "table.list",
        ".search_list", "#searchResult", "#result",
        ".contents-list", ".sub-content",
    ]

    print("\n--- 검색 결과 셀렉터 탐색 ---")
    for sel in search_selectors:
        els = soup.select(sel)
        if els:
            print(f"[FOUND] {sel} -> {len(els)}개")
            text = els[0].get_text()[:200]
            print(f"  {text[:150]}...")
        else:
            print(f"[MISS] {sel}")

    # 링크에서 문서 ID 패턴 탐색
    print("\n--- 링크 패턴 탐색 ---")
    links = soup.select("a[href*='Article'], a[href*='article'], a[href*='Contents']")
    if links:
        for link in links[:10]:
            href = link.get("href", "")
            text = link.get_text(strip=True)[:60]
            print(f"  {href} -> {text}")
    else:
        print("  Article 링크 없음. 전체 <a> 태그 탐색:")
        for link in soup.select("a")[:20]:
            href = link.get("href", "")
            text = link.get_text(strip=True)[:60]
            if href and text:
                print(f"  {href} -> {text}")

    print(f"\n첫 5000자:\n{resp.text[:5000]}")


def debug_article():
    """개별 문서 페이지 HTML 구조 확인"""
    print("\n" + "=" * 60)
    print("[2] 개별 문서 페이지 디버깅")
    print("=" * 60)

    # "꿈" 관련 예상 문서 URL 시도
    test_urls = [
        f"{BASE_URL}/Article/E0011278",  # "꿈" 문서 예상 ID
        f"{BASE_URL}/Contents/Item/E0011278",
    ]

    for url in test_urls:
        print(f"\nTrying: {url}")
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
            print(f"Status: {resp.status_code}, Final URL: {resp.url}")
            print(f"Content length: {len(resp.text)}")

            if resp.status_code == 200 and len(resp.text) > 1000:
                # HTML 저장
                path = os.path.join(DEBUG_DIR, "debug_encykorea_article.html")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(resp.text)
                print(f"HTML saved: {path}")

                soup = BeautifulSoup(resp.text, "html.parser")

                # 본문 셀렉터 탐색
                article_selectors = [
                    ".article-body", ".article-content", ".article_content",
                    ".content-body", ".content-text", ".contents-body",
                    "#article_content", "#contents", ".sub-content",
                    ".view-content", ".view-body", ".detail-content",
                    "article", ".entry-content", ".post-content",
                    ".text-content", "#content", "main",
                ]

                print("\n--- 본문 셀렉터 탐색 ---")
                for sel in article_selectors:
                    el = soup.select_one(sel)
                    if el:
                        text = el.get_text()[:300]
                        print(f"[FOUND] {sel} -> {len(el.get_text())} chars")
                        print(f"  {text[:200]}...")
                    else:
                        print(f"[MISS] {sel}")

                # 제목
                title_selectors = [
                    "h1", "h2", ".article-title", ".title",
                    ".content-title", "#title",
                ]
                print("\n--- 제목 셀렉터 ---")
                for sel in title_selectors:
                    el = soup.select_one(sel)
                    if el:
                        print(f"[FOUND] {sel} -> {el.get_text(strip=True)[:100]}")

                # 카테고리/분류
                cat_selectors = [
                    ".category", ".breadcrumb", ".classification",
                    ".article-category", ".tag", "nav",
                ]
                print("\n--- 카테고리 셀렉터 ---")
                for sel in cat_selectors:
                    el = soup.select_one(sel)
                    if el:
                        print(f"[FOUND] {sel} -> {el.get_text(strip=True)[:100]}")

                # 섹션 구조
                print("\n--- 섹션 구조 (h2, h3, h4) ---")
                for heading in soup.select("h2, h3, h4"):
                    print(f"  <{heading.name}> {heading.get_text(strip=True)[:80]}")

                # 관련 문서 링크
                print("\n--- 관련 문서 링크 ---")
                related = soup.select("a[href*='Article'], a[href*='E00']")
                for link in related[:10]:
                    href = link.get("href", "")
                    text = link.get_text(strip=True)[:60]
                    print(f"  {href} -> {text}")

                break  # 성공하면 중단
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    debug_search()
    debug_article()
    print("\n" + "=" * 60)
    print("디버깅 완료. HTML 파일을 확인하고 셀렉터를 결정하세요.")
    print("=" * 60)
