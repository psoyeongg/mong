"""
조선왕조실록에서 '꿈' 관련 기사를 수집하는 스크립트.
sillok.history.go.kr 검색 결과를 파싱하여 JSON으로 저장.

Usage:
  python scrape_sillok_dreams.py          # 테스트 (1페이지, ~30건)
  python scrape_sillok_dreams.py --full    # 전체 수집 (~697건)
"""
import requests
import time
import json
import re
import sys
import os
from bs4 import BeautifulSoup

BASE_URL = "https://sillok.history.go.kr"
SEARCH_URL = f"{BASE_URL}/search/searchResultList.do"
VIEW_URL = f"{BASE_URL}/id/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": f"{BASE_URL}/main/main.do",
    "Accept-Language": "ko-KR,ko;q=0.9",
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "raw", "korean")


def search_page(keyword, page=1):
    """검색 결과 한 페이지를 가져와서 파싱한다."""
    params = {"topSearchWord": keyword, "pageIndex": page}
    resp = requests.get(SEARCH_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # 총 건수
    total_el = soup.select_one("#totalCount")
    total = int(total_el["value"]) if total_el else 0

    # 기사 목록: goView('기사ID', index) 패턴
    articles = []
    for box in soup.select(".result-box"):
        link = box.select_one("a.subject")
        if not link:
            continue

        # 기사 ID 추출: goView('kaa_000011', 0)
        href = link.get("href", "")
        match = re.search(r"goView\('([^']+)'", href)
        if not match:
            continue
        article_id = match.group(1)

        # 제목 (HTML 태그 제거)
        title = link.get_text(strip=True)
        # 번호 제거 (e.g., "1. 태조실록..." -> "태조실록...")
        title = re.sub(r"^\d+\.\s*", "", title)

        # 미리보기 텍스트
        text_el = box.select_one("p.text")
        preview = text_el.get_text(strip=True) if text_el else ""

        articles.append({
            "id": article_id,
            "title": title,
            "preview": preview,
        })

    return {"total": total, "articles": articles}


def fetch_article_detail(article_id):
    """개별 기사의 상세 국역 텍스트를 가져온다."""
    url = f"{VIEW_URL}{article_id}"
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # 국역 (한국어 번역)
    kor_el = soup.select_one(".ins_view_left, .ins_left_in")
    kor_text = ""
    if kor_el:
        for tag in kor_el.select("sup, .ins_footnote, .ins_source, .ins_view_line"):
            tag.decompose()
        kor_text = " ".join(kor_el.get_text().split())

    # 원문 (한문)
    lzh_el = soup.select_one(".ins_view_right, .ins_right_in")
    lzh_text = ""
    if lzh_el:
        for tag in lzh_el.select("sup, .ins_footnote, .ins_source, .ins_view_line"):
            tag.decompose()
        lzh_text = " ".join(lzh_el.get_text().split())

    return {
        "id": article_id,
        "korean": kor_text,
        "classical_chinese": lzh_text,
        "url": url,
    }


def main():
    keyword = "꿈"
    full_mode = "--full" in sys.argv
    detail_mode = "--detail" in sys.argv
    max_pages = 24 if full_mode else 1  # 697건 / 30건 per page ≈ 24
    delay = 1.0

    print(f"{'전체' if full_mode else '테스트'} 수집 모드 (최대 {max_pages}페이지)")
    print()

    # Step 1: 검색 결과에서 기사 목록 수집
    all_articles = []
    for page in range(1, max_pages + 1):
        print(f"[검색] 페이지 {page}/{max_pages}...")
        try:
            result = search_page(keyword, page)
            if page == 1:
                total = result["total"]
                print(f"  총 검색 결과: {total}건")
                actual_pages = (total + 29) // 30
                if not full_mode:
                    max_pages = 1
                else:
                    max_pages = min(max_pages, actual_pages)
                    print(f"  예상 페이지 수: {actual_pages}")

            articles = result["articles"]
            if not articles:
                print("  더 이상 결과 없음.")
                break

            all_articles.extend(articles)
            print(f"  {len(articles)}건 (누적: {len(all_articles)}건)")
        except Exception as e:
            print(f"  오류: {e}")

        if page < max_pages:
            time.sleep(delay)

    print(f"\n총 {len(all_articles)}개 기사 목록 수집 완료")

    # 검색 결과만 우선 저장 (미리보기 포함)
    search_output = os.path.join(OUTPUT_DIR, "sillok_dreams_search.json")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(search_output, "w", encoding="utf-8") as f:
        json.dump({
            "keyword": keyword,
            "total": len(all_articles),
            "articles": all_articles,
        }, f, ensure_ascii=False, indent=2)
    print(f"검색 결과 저장: {search_output}")

    # Step 2: 상세 내용 수집 (--detail 플래그)
    if detail_mode and all_articles:
        print(f"\n[상세 수집] {len(all_articles)}건...")
        detailed = []
        for i, article in enumerate(all_articles):
            aid = article["id"]
            print(f"  [{i+1}/{len(all_articles)}] {aid} - {article['title'][:40]}...")
            try:
                detail = fetch_article_detail(aid)
                detail["title"] = article["title"]
                detail["preview"] = article["preview"]
                detailed.append(detail)
                kor = detail["korean"]
                if kor:
                    print(f"    국역: {kor[:60]}...")
                else:
                    print(f"    (국역 없음)")
            except Exception as e:
                print(f"    오류: {e}")
            time.sleep(delay)

        detail_output = os.path.join(OUTPUT_DIR, "sillok_dreams_detail.json")
        with open(detail_output, "w", encoding="utf-8") as f:
            json.dump({
                "keyword": keyword,
                "total": len(detailed),
                "articles": detailed,
            }, f, ensure_ascii=False, indent=2)
        print(f"\n상세 결과 저장: {detail_output}")
        has_kor = sum(1 for d in detailed if d["korean"])
        print(f"국역 포함: {has_kor}건 / {len(detailed)}건")

    # 샘플 출력 (인코딩 안전)
    if all_articles:
        sample_lines = ["\n=== 샘플 (처음 5건) ==="]
        for a in all_articles[:5]:
            sample_lines.append(f"\n[{a['id']}]")
            sample_lines.append(f"  제목: {a['title']}")
            preview = a['preview'][:100]
            sample_lines.append(f"  미리보기: {preview}...")
        try:
            print("\n".join(sample_lines))
        except UnicodeEncodeError:
            # Windows cp949 fallback
            for line in sample_lines:
                print(line.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
