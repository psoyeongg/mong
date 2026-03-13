"""
조선왕조실록 확실한 꿈 관련 546건의 상세 본문을 수집하고,
꿈 관련 단락만 추출하여 저장한다.

Usage:
  python fetch_sillok_dream_details.py          # 테스트 (10건)
  python fetch_sillok_dream_details.py --full    # 전체 546건
"""
import requests
import time
import json
import re
import sys
import os
from bs4 import BeautifulSoup

BASE_URL = "https://sillok.history.go.kr"
VIEW_URL = f"{BASE_URL}/id/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": f"{BASE_URL}/main/main.do",
    "Accept-Language": "ko-KR,ko;q=0.9",
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "..", "raw", "korean")

# 오탐 패턴 (꿈이 아닌 것)
FALSE_PATTERNS = [r"바꿈", r"갈아꿈", r"옮겨꿈", r"꿈틀"]

# 진짜 꿈 키워드
TRUE_DREAM_KW = [r"꿈에", r"꿈을", r"꿈이", r"의\s*꿈", r"밤꿈", r"태몽", r"몽사", r"길몽", r"흉몽", r"해몽", r"꿈속"]


def is_true_dream_article(article):
    """확실한 꿈 관련 기사인지 판별"""
    text = article["title"] + " " + article["preview"]
    for fp in FALSE_PATTERNS:
        if re.search(fp, text):
            if not any(re.search(tk, text) for tk in TRUE_DREAM_KW):
                return False
    return any(re.search(tk, text) for tk in TRUE_DREAM_KW)


def fetch_article_detail(article_id):
    """개별 기사의 상세 국역 텍스트를 가져온다."""
    url = f"{VIEW_URL}{article_id}"
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # 국역: .view-item.left .view-text 안의 p.paragraph 들
    kor_text = ""
    kor_container = soup.select_one(".view-item.left .view-text")
    if kor_container:
        paragraphs = kor_container.select("p.paragraph")
        kor_parts = []
        for p in paragraphs:
            # 인명 등 툴팁 태그 안의 텍스트는 유지하되, 각주/출처 제거
            for tag in p.select("sup, .ins_footnote"):
                tag.decompose()
            kor_parts.append(p.get_text(strip=True))
        kor_text = "\n".join(kor_parts)

    # 원문(한문): .view-item.right .view-text 안의 p.paragraph
    lzh_text = ""
    lzh_container = soup.select_one(".view-item.right .view-text")
    if lzh_container:
        paragraphs = lzh_container.select("p.paragraph")
        lzh_parts = []
        for p in paragraphs:
            for tag in p.select("sup, .ins_footnote"):
                tag.decompose()
            lzh_parts.append(p.get_text(strip=True))
        lzh_text = "\n".join(lzh_parts)

    return kor_text, lzh_text


def extract_dream_paragraphs(text, context_sentences=2):
    """
    텍스트에서 꿈 관련 단락만 추출한다.
    꿈 키워드가 포함된 문장 + 전후 context_sentences개 문장을 반환.
    """
    if not text:
        return ""

    # 문장 단위로 분리 (마침표, 줄바꿈 기준)
    # 한문 혼용이라 다양한 구분자 사용
    sentences = re.split(r'(?<=[.。다라고며네요까지])\s+|\n+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return ""

    # 꿈 키워드가 포함된 문장의 인덱스
    dream_kw_pattern = re.compile(r'꿈[에을이속으]|꿈\b|밤꿈|태몽|몽사|길몽|흉몽|해몽|夢')
    dream_indices = set()
    for i, sent in enumerate(sentences):
        if dream_kw_pattern.search(sent):
            # "바꿈" 오탐 제외
            if re.search(r'바꿈|갈아꿈|옮겨꿈', sent) and not dream_kw_pattern.search(sent.replace('바꿈', '').replace('갈아꿈', '').replace('옮겨꿈', '')):
                continue
            dream_indices.add(i)

    if not dream_indices:
        # 키워드가 분리되지 않은 경우, 전체 텍스트에서 "꿈" 주변 추출
        full = " ".join(sentences)
        matches = list(re.finditer(r'꿈', full))
        if not matches:
            return ""
        # 각 매치 전후 200자 추출
        excerpts = []
        for m in matches:
            start = max(0, m.start() - 200)
            end = min(len(full), m.end() + 200)
            excerpt = full[start:end]
            if start > 0:
                excerpt = "..." + excerpt
            if end < len(full):
                excerpt = excerpt + "..."
            excerpts.append(excerpt)
        return "\n\n".join(excerpts)

    # 전후 문장 포함하여 추출 범위 계산
    extract_indices = set()
    for idx in dream_indices:
        for offset in range(-context_sentences, context_sentences + 1):
            target = idx + offset
            if 0 <= target < len(sentences):
                extract_indices.add(target)

    # 연속 구간으로 묶어서 반환
    sorted_indices = sorted(extract_indices)
    paragraphs = []
    current_para = []
    prev_idx = -10

    for idx in sorted_indices:
        if idx - prev_idx > 1:
            if current_para:
                paragraphs.append(" ".join(current_para))
            current_para = []
        current_para.append(sentences[idx])
        prev_idx = idx

    if current_para:
        paragraphs.append(" ".join(current_para))

    return "\n\n".join(paragraphs)


def main():
    full_mode = "--full" in sys.argv
    delay = 1.2

    # 검색 결과 로드
    search_path = os.path.join(DATA_DIR, "sillok_dreams_search.json")
    with open(search_path, "r", encoding="utf-8") as f:
        search_data = json.load(f)

    # 확실한 꿈 관련 기사만 필터링
    dream_articles = [a for a in search_data["articles"] if is_true_dream_article(a)]
    print(f"확실한 꿈 관련 기사: {len(dream_articles)}건")

    if not full_mode:
        dream_articles = dream_articles[:10]
        print(f"테스트 모드: 처음 {len(dream_articles)}건만 수집")

    # 이미 수집된 데이터가 있으면 이어서 수집
    output_path = os.path.join(DATA_DIR, "sillok_dreams_detail.json")
    existing = {}
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
            existing = {a["id"]: a for a in existing_data.get("articles", [])}
        print(f"기존 수집 데이터: {len(existing)}건 (이어서 수집)")

    results = list(existing.values())
    collected_ids = set(existing.keys())
    errors = 0

    for i, article in enumerate(dream_articles):
        aid = article["id"]

        # 이미 수집된 기사 스킵
        if aid in collected_ids:
            continue

        progress = f"[{i+1}/{len(dream_articles)}]"
        title_short = article["title"][:50]
        sys.stdout.write(f"\r{progress} {aid} - {title_short}...".ljust(100))
        sys.stdout.flush()

        try:
            kor_text, lzh_text = fetch_article_detail(aid)
            dream_excerpt = extract_dream_paragraphs(kor_text)

            result = {
                "id": aid,
                "title": article["title"],
                "full_korean": kor_text,
                "dream_excerpt": dream_excerpt,
                "classical_chinese": lzh_text,
                "url": f"{VIEW_URL}{aid}",
            }
            results.append(result)
            collected_ids.add(aid)

        except Exception as e:
            errors += 1
            sys.stdout.write(f"\r{progress} ERROR: {aid} - {e}".ljust(100) + "\n")
            sys.stdout.flush()

        # 50건마다 중간 저장
        if len(results) % 50 == 0 and results:
            _save(output_path, results)

        time.sleep(delay)

    # 최종 저장
    _save(output_path, results)

    # 통계
    print(f"\n\n{'='*60}")
    print(f"수집 완료: {len(results)}건 (에러: {errors}건)")
    has_excerpt = sum(1 for r in results if r.get("dream_excerpt"))
    has_full = sum(1 for r in results if r.get("full_korean"))
    avg_excerpt = 0
    if has_excerpt:
        avg_excerpt = sum(len(r["dream_excerpt"]) for r in results if r.get("dream_excerpt")) / has_excerpt
    print(f"국역 포함: {has_full}건")
    print(f"꿈 단락 추출: {has_excerpt}건")
    print(f"꿈 단락 평균 길이: {avg_excerpt:.0f}자")
    print(f"저장: {output_path}")

    # 샘플 3건 출력
    print(f"\n{'='*60}")
    print("샘플 (꿈 관련 단락 추출 결과)")
    print(f"{'='*60}")
    samples = [r for r in results if r.get("dream_excerpt")][:3]
    for r in samples:
        print(f"\n--- [{r['id']}] {r['title'][:60]} ---")
        excerpt = r["dream_excerpt"][:500]
        try:
            print(excerpt)
        except UnicodeEncodeError:
            print(excerpt.encode("ascii", errors="replace").decode("ascii"))
        if len(r["dream_excerpt"]) > 500:
            print("...(이하 생략)")


def _save(path, results):
    """중간/최종 저장"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({
            "description": "조선왕조실록 꿈 관련 기사 상세 (꿈 단락 추출)",
            "total": len(results),
            "articles": results,
        }, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
