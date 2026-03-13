"""
한국어 위키백과에서 꿈/상징 관련 문서를 수집하는 스크립트.
MediaWiki API를 사용하여 전문(full text)을 수집한다.

API 키 불필요 — MediaWiki API는 인증 없이 자유 접근 가능
라이선스: CC BY-SA 3.0 (출처 표시 + 동일조건 변경 허락)

Usage:
  python fetch_wikipedia.py          # 테스트 (키워드 10개)
  python fetch_wikipedia.py --full   # 전체 수집 (~50개 키워드)
"""
import requests
import time
import json
import sys
import os
from datetime import datetime
from urllib.parse import quote

API_URL = "https://ko.wikipedia.org/w/api.php"
HEADERS = {
    "User-Agent": "DreamerBot/1.0 (dream interpretation research; contact: dreamer-project)",
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "..", "raw", "korean")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "wikipedia_articles.json")

DELAY = 1.0  # 초당 1 요청 (보수적)

# 전체 검색 키워드 (~50개)
ALL_KEYWORDS = [
    # 핵심 꿈 관련
    "꿈", "해몽", "꿈의 해석", "태몽", "예지몽", "자각몽", "악몽", "REM 수면",

    # 동물 상징 (12종 — 한국 검색량 상위)
    "뱀", "돼지", "용", "호랑이", "개", "고양이", "물고기", "말 (동물)",
    "소 (동물)", "닭", "쥐", "토끼",

    # 자연/원소 (10종)
    "물", "불", "산", "바다", "하늘", "비 (날씨)", "눈 (날씨)", "바람",
    "나무", "꽃",

    # 신체/행동 (8종)
    "치아", "죽음", "임신", "출산", "비행", "추락", "도주", "수영",

    # 사물/장소 (5종)
    "돈", "금", "집", "배 (탈것)", "다리 (건축)",

    # 심리학/문화
    "지그문트 프로이트", "카를 융", "상징", "원형 (심리학)", "무의식",
    "한국의 민간신앙", "점복", "십이지", "음양오행",
]

# 테스트 키워드 (10개)
TEST_KEYWORDS = [
    "꿈", "해몽", "태몽", "뱀", "용", "호랑이",
    "지그문트 프로이트", "카를 융", "자각몽", "점복",
]


def fetch_article(title):
    """위키백과 문서의 전문 + 카테고리를 수집한다."""
    params = {
        "action": "query",
        "titles": title,
        "prop": "extracts|categories|info",
        "explaintext": True,  # HTML 대신 plain text
        "exsectionformat": "plain",
        "cllimit": "50",  # 카테고리 최대 50개
        "inprop": "url",
        "format": "json",
        "formatversion": 2,
    }

    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    pages = data.get("query", {}).get("pages", [])
    if not pages:
        return None

    page = pages[0]

    # missing 페이지 체크
    if page.get("missing", False):
        # 검색으로 대체 시도
        return search_and_fetch(title)

    categories = [
        cat["title"].replace("분류:", "")
        for cat in page.get("categories", [])
    ]

    return {
        "title": page.get("title", title),
        "pageid": page.get("pageid"),
        "extract": page.get("extract", ""),
        "categories": categories,
        "url": page.get("fullurl", f"https://ko.wikipedia.org/wiki/{quote(title)}"),
    }


def search_and_fetch(keyword):
    """정확한 문서명이 없을 때 검색으로 가장 관련 높은 문서를 찾아 수집한다."""
    params = {
        "action": "query",
        "list": "search",
        "srsearch": keyword,
        "srlimit": 1,
        "format": "json",
        "formatversion": 2,
    }

    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    results = data.get("query", {}).get("search", [])
    if not results:
        return None

    found_title = results[0]["title"]
    time.sleep(DELAY)

    return fetch_article(found_title)


def main():
    full_mode = "--full" in sys.argv
    keywords = ALL_KEYWORDS if full_mode else TEST_KEYWORDS

    print(f"{'전체' if full_mode else '테스트'} 수집 모드")
    print(f"키워드: {len(keywords)}개")
    print(f"API: {API_URL}")
    print()

    articles = []
    seen_pageids = set()
    skipped = 0
    errors = 0

    for i, keyword in enumerate(keywords):
        progress = f"[{i+1}/{len(keywords)}]"
        sys.stdout.write(f"\r{progress} '{keyword}'...".ljust(80))
        sys.stdout.flush()

        try:
            article = fetch_article(keyword)

            if article is None:
                sys.stdout.write(f"\r{progress} '{keyword}' → 문서 없음".ljust(80) + "\n")
                sys.stdout.flush()
                skipped += 1
            elif article["pageid"] in seen_pageids:
                sys.stdout.write(f"\r{progress} '{keyword}' → 중복 ('{article['title']}')".ljust(80) + "\n")
                sys.stdout.flush()
                skipped += 1
            else:
                seen_pageids.add(article["pageid"])
                articles.append(article)
                extract_len = len(article.get("extract", ""))
                sys.stdout.write(
                    f"\r{progress} '{keyword}' → '{article['title']}' ({extract_len}자)".ljust(80) + "\n"
                )
                sys.stdout.flush()

        except Exception as e:
            errors += 1
            sys.stdout.write(f"\r{progress} '{keyword}' ERROR: {e}".ljust(80) + "\n")
            sys.stdout.flush()

        if i < len(keywords) - 1:
            time.sleep(DELAY)

    # 저장
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_data = {
        "source": "한국어 위키백과",
        "collected_at": datetime.now().strftime("%Y-%m-%d"),
        "total": len(articles),
        "articles": articles,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    # 통계
    print(f"\n{'='*60}")
    print(f"수집 완료")
    print(f"{'='*60}")
    print(f"총 문서: {len(articles)}건 (건너뜀: {skipped}건, 에러: {errors}건)")
    has_extract = sum(1 for a in articles if a.get("extract"))
    avg_len = 0
    if has_extract:
        avg_len = sum(len(a["extract"]) for a in articles if a.get("extract")) / has_extract
    print(f"본문 있음: {has_extract}건")
    print(f"평균 본문 길이: {avg_len:.0f}자")
    print(f"저장: {OUTPUT_FILE}")

    # 샘플 출력
    if articles:
        print(f"\n{'='*60}")
        print("샘플 (처음 3건)")
        print(f"{'='*60}")
        for a in articles[:3]:
            print(f"\n--- {a['title']} (pageid: {a['pageid']}) ---")
            extract = a.get("extract", "")[:300]
            print(f"  본문: {extract}...")
            print(f"  카테고리: {a.get('categories', [])[:5]}")
            print(f"  URL: {a['url']}")


if __name__ == "__main__":
    main()
