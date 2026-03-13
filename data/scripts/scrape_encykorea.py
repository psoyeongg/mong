"""
한국민족문화대백과사전에서 꿈/해몽/상징 관련 문서를 수집하는 스크립트.
encykorea.aks.ac.kr 검색 결과를 파싱하여 JSON으로 저장.

공공누리 제1유형 (출처표시, 상업이용 허용)

2단계 수집:
  Step A: 키워드 검색 → 문서 ID 수집
  Step B: 개별 문서 상세 수집

Usage:
  python scrape_encykorea.py              # 테스트 (키워드 3개, 상세 5건)
  python scrape_encykorea.py --full       # 전체 수집 (~60-100건)
  python scrape_encykorea.py --skip-search  # 기존 ID로 상세만 수집
"""
import requests
import time
import json
import re
import sys
import os
from datetime import datetime
from bs4 import BeautifulSoup

BASE_URL = "https://encykorea.aks.ac.kr"
SEARCH_URL = f"{BASE_URL}/Article/Search"
ARTICLE_URL = f"{BASE_URL}/Article"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "ko-KR,ko;q=0.9",
    "Referer": BASE_URL,
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "..", "raw", "korean")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "encykorea_articles.json")
IDS_FILE = os.path.join(OUTPUT_DIR, "encykorea_article_ids.json")

# 검색 키워드 (~18개)
SEARCH_KEYWORDS = [
    "꿈", "해몽", "태몽", "길몽", "흉몽", "점복",
    "동물숭배", "민간신앙", "뱀", "돼지", "용", "호랑이",
    "물", "불", "산", "꽃", "민화", "상징",
]

# 테스트 키워드 (3개)
TEST_KEYWORDS = ["꿈", "해몽", "태몽"]

DELAY = 1.5  # 요청 간 딜레이 (초)
MAX_RETRIES = 3


def request_with_retry(url, params=None, retries=MAX_RETRIES):
    """요청 + exponential backoff 재시도"""
    for attempt in range(retries):
        try:
            resp = requests.get(
                url, params=params, headers=HEADERS,
                timeout=15, allow_redirects=True,
            )
            resp.raise_for_status()
            return resp
        except requests.RequestException as e:
            wait = 2 ** attempt * 2  # 2, 4, 8초
            if attempt < retries - 1:
                print(f"  요청 실패 ({e}), {wait}초 후 재시도... ({attempt+1}/{retries})")
                time.sleep(wait)
            else:
                print(f"  요청 최종 실패: {e}")
                raise


def search_keyword(keyword, max_pages=3):
    """키워드로 검색하여 문서 ID 리스트를 반환한다."""
    article_ids = []

    try:
        for page in range(1, max_pages + 1):
            params = {"keyword": keyword}
            if page > 1:
                params["page"] = page

            resp = request_with_retry(SEARCH_URL, params=params)
            soup = BeautifulSoup(resp.text, "html.parser")

            page_ids = []

            # 검색 결과에서 /Article/E0XXXXXX 링크 추출
            for link in soup.select("a[href]"):
                href = link.get("href", "")
                match = re.search(r'/Article/(E\d+)', href)
                if match:
                    aid = match.group(1)
                    # 검색/목록 링크 제외, 문서 링크만
                    if "/Search" not in href and "/List/" not in href:
                        if aid not in article_ids and aid not in page_ids:
                            page_ids.append(aid)

            # JavaScript/data 속성에서도 추출
            for script in soup.select("script"):
                text = script.string or ""
                for match in re.finditer(r"['\"]?(E\d{7})['\"]?", text):
                    aid = match.group(1)
                    if aid not in article_ids and aid not in page_ids:
                        page_ids.append(aid)

            article_ids.extend(page_ids)

            # 다음 페이지가 없으면 중단
            if not page_ids or not soup.select(".pagination a, .paging a, a.next"):
                break

            if page < max_pages:
                time.sleep(DELAY)

        print(f"  '{keyword}' → {len(article_ids)}건")

    except Exception as e:
        print(f"  '{keyword}' 검색 실패: {e}")

    return article_ids


def fetch_article(article_id):
    """개별 문서의 상세 내용을 수집한다."""
    url = f"{ARTICLE_URL}/{article_id}"

    resp = request_with_retry(url)
    soup = BeautifulSoup(resp.text, "html.parser")

    # 제목: h1.content-head-title
    title = ""
    el = soup.select_one("h1.content-head-title, h1")
    if el:
        title = el.get_text(strip=True)

    # 카테고리: .category
    category = ""
    el = soup.select_one(".category")
    if el:
        category = el.get_text(strip=True)

    # 섹션별 구조 추출: .detail-section 들
    sections = []
    body_parts = []

    for section_el in soup.select(".detail-section"):
        section_id = section_el.get("id", "")
        # 메타/목차/참고문헌 섹션 스킵
        if section_id in ("cm_meta", "cm_reference"):
            continue
        if "section-toc" in section_el.get("class", []):
            continue

        # 섹션 제목
        heading_el = section_el.select_one(".section-title")
        heading = heading_el.get_text(strip=True) if heading_el else ""

        # 섹션 본문
        body_el = section_el.select_one(".section-body")
        if not body_el:
            continue

        # 불필요한 요소 제거
        for tag in body_el.select("script, style, .pdf-hidden-layer"):
            tag.decompose()

        # .text-detail 안의 텍스트 추출
        text_els = body_el.select(".text-detail")
        if text_els:
            content = "\n".join(el.get_text(separator=" ", strip=True) for el in text_els)
        else:
            content = body_el.get_text(separator=" ", strip=True)

        content = re.sub(r' {2,}', ' ', content).strip()

        if content and len(content) > 5:
            sections.append({"heading": heading, "content": content})
            body_parts.append(content)

    body_text = "\n\n".join(body_parts)

    # 내용 요약 (#cm_smry) — 본문에 추가
    summary_el = soup.select_one("#cm_smry .text-detail")
    if summary_el:
        summary = summary_el.get_text(separator=" ", strip=True)
        if summary:
            body_text = summary + "\n\n" + body_text

    # 관련 문서 링크: 본문 내 /Article/E... 링크
    related_articles = []
    contents_el = soup.select_one(".contents-detail-contents")
    if contents_el:
        for link in contents_el.select("a[href]"):
            href = link.get("href", "")
            match = re.search(r'/Article/(E\d+)', href)
            if match:
                rid = match.group(1)
                if rid != article_id and rid not in related_articles:
                    related_articles.append(rid)

    return {
        "id": article_id,
        "title": title,
        "category": category,
        "body_text": body_text,
        "sections": sections,
        "related_articles": related_articles[:20],
        "url": url,
    }


def save_results(articles, path=OUTPUT_FILE):
    """결과를 JSON으로 저장"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = {
        "source": "한국민족문화대백과사전",
        "collected_at": datetime.now().strftime("%Y-%m-%d"),
        "total": len(articles),
        "articles": articles,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    full_mode = "--full" in sys.argv
    skip_search = "--skip-search" in sys.argv

    keywords = SEARCH_KEYWORDS if full_mode else TEST_KEYWORDS
    print(f"{'전체' if full_mode else '테스트'} 수집 모드")
    print(f"검색 키워드: {len(keywords)}개")
    print()

    # ── Step A: 검색 기반 문서 ID 수집 ──
    all_ids = []

    if skip_search and os.path.exists(IDS_FILE):
        # 기존 ID 파일 사용
        with open(IDS_FILE, "r", encoding="utf-8") as f:
            ids_data = json.load(f)
        all_ids = ids_data.get("article_ids", [])
        print(f"기존 ID 파일 로드: {len(all_ids)}건")
    else:
        print("=" * 60)
        print("[Step A] 키워드 검색 → 문서 ID 수집")
        print("=" * 60)

        seen_ids = set()
        for i, keyword in enumerate(keywords):
            print(f"[{i+1}/{len(keywords)}] 검색: '{keyword}'")
            ids = search_keyword(keyword)
            for aid in ids:
                if aid not in seen_ids:
                    seen_ids.add(aid)
                    all_ids.append(aid)

            if i < len(keywords) - 1:
                time.sleep(DELAY)

        print(f"\n총 고유 문서 ID: {len(all_ids)}건")

        # ID 리스트 저장
        os.makedirs(os.path.dirname(IDS_FILE), exist_ok=True)
        with open(IDS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "keywords": keywords,
                "total": len(all_ids),
                "article_ids": all_ids,
            }, f, ensure_ascii=False, indent=2)
        print(f"ID 리스트 저장: {IDS_FILE}")

    if not all_ids:
        print("수집할 문서가 없습니다.")
        return

    # ── Step B: 개별 문서 상세 수집 ──
    print(f"\n{'='*60}")
    print("[Step B] 개별 문서 상세 수집")
    print("=" * 60)

    # 기존 수집 데이터가 있으면 이어서 수집
    existing = {}
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
            existing = {a["id"]: a for a in existing_data.get("articles", [])}
        print(f"기존 수집 데이터: {len(existing)}건 (이어서 수집)")

    articles = list(existing.values())
    collected_ids = set(existing.keys())
    errors = 0

    # 테스트 모드에서는 최대 5건만
    target_ids = all_ids if full_mode else all_ids[:5]
    print(f"수집 대상: {len(target_ids)}건")

    for i, aid in enumerate(target_ids):
        if aid in collected_ids:
            continue

        progress = f"[{i+1}/{len(target_ids)}]"
        sys.stdout.write(f"\r{progress} {aid}...".ljust(80))
        sys.stdout.flush()

        try:
            article = fetch_article(aid)
            articles.append(article)
            collected_ids.add(aid)

            if article["title"]:
                sys.stdout.write(f"\r{progress} {aid} - {article['title'][:40]} ({len(article['body_text'])}자)".ljust(80))
            sys.stdout.flush()
        except Exception as e:
            errors += 1
            sys.stdout.write(f"\r{progress} ERROR: {aid} - {e}".ljust(80) + "\n")
            sys.stdout.flush()

        # 50건마다 중간 저장
        if len(articles) % 50 == 0 and articles:
            save_results(articles)
            print(f"\n  (중간 저장: {len(articles)}건)")

        time.sleep(DELAY)

    # 최종 저장
    save_results(articles)

    # ── 통계 ──
    print(f"\n\n{'='*60}")
    print(f"수집 완료")
    print(f"{'='*60}")
    print(f"총 문서: {len(articles)}건 (에러: {errors}건)")
    has_body = sum(1 for a in articles if a.get("body_text"))
    has_sections = sum(1 for a in articles if a.get("sections"))
    avg_body = 0
    if has_body:
        avg_body = sum(len(a["body_text"]) for a in articles if a.get("body_text")) / has_body
    print(f"본문 있음: {has_body}건")
    print(f"섹션 구조: {has_sections}건")
    print(f"평균 본문 길이: {avg_body:.0f}자")
    print(f"저장: {OUTPUT_FILE}")

    # 샘플 출력
    if articles:
        print(f"\n{'='*60}")
        print("샘플 (처음 3건)")
        print(f"{'='*60}")
        for a in articles[:3]:
            print(f"\n--- [{a['id']}] {a['title']} ---")
            print(f"  카테고리: {a['category']}")
            print(f"  본문: {a['body_text'][:200]}...")
            print(f"  섹션: {len(a['sections'])}개")
            print(f"  관련 문서: {len(a['related_articles'])}개")


if __name__ == "__main__":
    main()
