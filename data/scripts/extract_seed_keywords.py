"""
기존 수집 데이터 + 신규 수집 데이터에서 꿈 상징 시드 키워드를 통합 추출한다.

5개 소스에서 키워드를 추출하여 빈도 분석 후 통합:
  1. 조선왕조실록 (sillok_dreams_detail.json)
  2. 한국민족문화대백과사전 (encykorea_articles.json)
  3. 한국어 위키백과 (wikipedia_articles.json)
  4. DreamScrape (data/raw/github/DreamScrape/dreams/*.json)
  5. Freud/Jung (data/raw/gutenberg/*.txt)

출력: data/processed/seed_keywords.json (250-300개 키워드)

Usage:
  python extract_seed_keywords.py          # 전체 추출
  python extract_seed_keywords.py --quick  # 빠른 테스트 (DreamScrape 5파일만)
"""
import json
import re
import os
import sys
import glob
from collections import Counter, defaultdict
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(SCRIPT_DIR, "..")
RAW_KOREAN = os.path.join(BASE_DIR, "raw", "korean")
RAW_GITHUB = os.path.join(BASE_DIR, "raw", "github", "DreamScrape", "dreams")
RAW_GUTENBERG = os.path.join(BASE_DIR, "raw", "gutenberg")
CONFIG_DIR = os.path.join(BASE_DIR, "config")
OUTPUT_DIR = os.path.join(BASE_DIR, "processed")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "seed_keywords.json")

# ── 한국어 꿈 맥락 키워드 패턴 ──
# "꿈에/꿈을/꿈속에서" 주변 명사를 추출하기 위한 패턴
DREAM_CONTEXT_PATTERN = re.compile(
    r'꿈[에을속이]서?\s*.{0,20}?'
    r'([\uAC00-\uD7A3]{2,6})',  # 한글 2-6자 명사 후보
    re.UNICODE
)

# 한국어 상징 키워드 사전 (카테고리별)
KO_SYMBOL_KEYWORDS = {
    "동물": [
        "뱀", "돼지", "용", "호랑이", "개", "고양이", "물고기", "말", "소", "닭",
        "쥐", "토끼", "새", "독수리", "곰", "사슴", "늑대", "사자", "코끼리",
        "개구리", "거북이", "거미", "벌레", "나비", "고래", "상어", "게",
        "백룡", "흑룡", "청룡", "황룡", "봉황", "학", "잉어", "까마귀", "까치",
    ],
    "자연": [
        "물", "불", "산", "바다", "하늘", "비", "눈", "바람", "나무", "꽃",
        "강", "호수", "숲", "태양", "달", "별", "구름", "땅", "폭풍", "번개",
        "홍수", "지진", "해", "이슬", "서리", "안개", "무지개",
    ],
    "신체/행동": [
        "이빨", "치아", "죽음", "비행", "추락", "도주", "수영", "임신", "출산",
        "아기", "머리카락", "피", "울음", "싸움", "결혼", "시험", "벌거벗은",
        "달리는", "쫓기는", "떨어지는", "하늘 나는", "죽은 사람", "죽은사람",
    ],
    "사물/장소": [
        "돈", "금", "집", "배", "다리", "자동차", "길", "문", "열쇠", "거울",
        "칼", "총", "반지", "왕관", "옷", "신발", "음식", "과일", "사과", "달걀",
        "계단", "사다리", "동굴", "섬", "성", "절", "교회", "학교", "병원", "감옥",
    ],
    "인물": [
        "어머니", "아버지", "부모", "왕", "여왕", "성직자", "의사", "낯선 사람",
        "적", "친구", "연인", "귀신", "악마", "천사", "신", "조상", "임금", "신인",
    ],
    "개념": [
        "꿈", "악몽", "자각몽", "예언", "징조", "행운", "불운", "상징", "원형",
        "무의식", "그림자", "변신", "재탄생", "태몽", "길몽", "흉몽", "해몽",
        "점복", "점괘", "예지몽",
    ],
}

# 모든 한국어 키워드를 카테고리와 함께 평면화
ALL_KO_KEYWORDS = {}
for category, words in KO_SYMBOL_KEYWORDS.items():
    for word in words:
        ALL_KO_KEYWORDS[word] = category


def load_en_ko_mapping():
    """영한 매핑 사전을 로드한다."""
    mapping_path = os.path.join(CONFIG_DIR, "en_ko_mapping.json")
    if not os.path.exists(mapping_path):
        print(f"경고: 영한 매핑 사전 없음 ({mapping_path})")
        return {}, {}

    with open(mapping_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 평면화: en→ko 매핑
    en_to_ko = {}
    ko_to_en = {}
    for section_key, section in data.items():
        if section_key.startswith("_"):
            continue
        if isinstance(section, dict):
            for en, ko in section.items():
                # "이빨/치아" 같은 복합 매핑은 첫 번째만 사용
                ko_primary = ko.split("/")[0]
                en_to_ko[en.lower()] = ko_primary
                ko_to_en[ko_primary] = en.lower()

    return en_to_ko, ko_to_en


def extract_from_sillok():
    """조선왕조실록에서 꿈 맥락 키워드를 추출한다."""
    path = os.path.join(RAW_KOREAN, "sillok_dreams_detail.json")
    if not os.path.exists(path):
        print("  실록 데이터 없음, 건너뜀")
        return Counter(), []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    counter = Counter()
    excerpts = []  # (keyword, excerpt) 쌍

    for article in data.get("articles", []):
        text = article.get("dream_excerpt", "") or article.get("full_korean", "")
        if not text:
            continue

        # 미리 정의된 키워드 매칭
        for keyword, category in ALL_KO_KEYWORDS.items():
            if keyword in text:
                counter[keyword] += 1
                # 첫 발견 시 excerpt 저장
                if not any(e[0] == keyword and e[2] == "sillok" for e in excerpts):
                    # 키워드 주변 100자 추출
                    idx = text.find(keyword)
                    start = max(0, idx - 50)
                    end = min(len(text), idx + len(keyword) + 50)
                    excerpt = text[start:end].replace("\n", " ").strip()
                    if start > 0:
                        excerpt = "..." + excerpt
                    if end < len(text):
                        excerpt = excerpt + "..."
                    excerpts.append((keyword, excerpt, "sillok"))

        # 꿈 맥락에서 추가 명사 추출
        for match in DREAM_CONTEXT_PATTERN.finditer(text):
            noun = match.group(1)
            # 조사/어미 제거 (간단)
            noun = re.sub(r'(이|가|을|를|에|에서|의|와|과|은|는|도|로|으로)$', '', noun)
            if len(noun) >= 2 and noun not in ALL_KO_KEYWORDS:
                counter[noun] += 1

    print(f"  실록: {len(counter)}개 키워드, {sum(counter.values())}회 출현")
    return counter, excerpts


def extract_from_encykorea():
    """한국민족문화대백과사전에서 상징 용어를 추출한다."""
    path = os.path.join(RAW_KOREAN, "encykorea_articles.json")
    if not os.path.exists(path):
        print("  대백과사전 데이터 없음, 건너뜀")
        return Counter(), []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    counter = Counter()
    excerpts = []

    for article in data.get("articles", []):
        # 제목에서 키워드 매칭
        title = article.get("title", "")
        body = article.get("body_text", "")
        text = title + " " + body

        for keyword, category in ALL_KO_KEYWORDS.items():
            if keyword in text:
                counter[keyword] += 1
                if not any(e[0] == keyword and e[2] == "encykorea" for e in excerpts):
                    idx = text.find(keyword)
                    start = max(0, idx - 50)
                    end = min(len(text), idx + len(keyword) + 50)
                    excerpt = text[start:end].replace("\n", " ").strip()
                    if start > 0:
                        excerpt = "..." + excerpt
                    if end < len(text):
                        excerpt = excerpt + "..."
                    excerpts.append((keyword, excerpt, "encykorea"))

        # 섹션 제목에서 추가 키워드
        for section in article.get("sections", []):
            heading = section.get("heading", "")
            for keyword in ALL_KO_KEYWORDS:
                if keyword in heading:
                    counter[keyword] += 1

    print(f"  대백과: {len(counter)}개 키워드, {sum(counter.values())}회 출현")
    return counter, excerpts


def extract_from_wikipedia():
    """한국어 위키백과에서 키워드를 추출한다."""
    path = os.path.join(RAW_KOREAN, "wikipedia_articles.json")
    if not os.path.exists(path):
        print("  위키백과 데이터 없음, 건너뜀")
        return Counter(), []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    counter = Counter()
    excerpts = []

    for article in data.get("articles", []):
        title = article.get("title", "")
        extract = article.get("extract", "")
        text = title + " " + extract

        # 문서 제목이 키워드인 경우 가중치
        for keyword, category in ALL_KO_KEYWORDS.items():
            if keyword == title or keyword in title:
                counter[keyword] += 5  # 제목 가중치

            if keyword in extract:
                counter[keyword] += 1
                if not any(e[0] == keyword and e[2] == "wikipedia" for e in excerpts):
                    idx = extract.find(keyword)
                    start = max(0, idx - 50)
                    end = min(len(extract), idx + len(keyword) + 50)
                    excerpt = extract[start:end].replace("\n", " ").strip()
                    if start > 0:
                        excerpt = "..." + excerpt
                    if end < len(extract):
                        excerpt = excerpt + "..."
                    excerpts.append((keyword, excerpt, "wikipedia"))

    print(f"  위키백과: {len(counter)}개 키워드, {sum(counter.values())}회 출현")
    return counter, excerpts


def extract_from_dreamscrape(quick=False):
    """DreamScrape 영어 꿈 보고서에서 상징 빈도를 분석한다."""
    dream_files = sorted(glob.glob(os.path.join(RAW_GITHUB, "*.json")))
    if not dream_files:
        print("  DreamScrape 데이터 없음, 건너뜀")
        return Counter(), []

    if quick:
        dream_files = dream_files[:5]
        print(f"  (빠른 모드: {len(dream_files)}개 파일만)")

    en_to_ko, _ = load_en_ko_mapping()

    # 영어 키워드 목록 (소문자)
    en_keywords = list(en_to_ko.keys())

    # 영어 빈도 카운터
    en_counter = Counter()
    total_dreams = 0

    for fpath in dream_files:
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue

        dreams = data.get("dreams", [])
        total_dreams += len(dreams)

        for dream in dreams:
            content = dream.get("content", "").lower()
            if not content:
                continue

            for en_kw in en_keywords:
                # 단어 경계 매칭 (부분 매칭 방지)
                pattern = r'\b' + re.escape(en_kw) + r'\b'
                count = len(re.findall(pattern, content))
                if count > 0:
                    en_counter[en_kw] += count

    # 영어→한국어 매핑
    ko_counter = Counter()
    excerpts = []

    for en_kw, count in en_counter.items():
        ko_kw = en_to_ko.get(en_kw)
        if ko_kw:
            ko_counter[ko_kw] += count
            if not any(e[0] == ko_kw and e[2] == "dreamscrape" for e in excerpts):
                excerpts.append((
                    ko_kw,
                    f"[영어 '{en_kw}' → 한국어 '{ko_kw}'] DreamScrape에서 {count}회 출현",
                    "dreamscrape",
                ))

    print(f"  DreamScrape: {total_dreams}개 꿈, {len(ko_counter)}개 매핑 키워드")
    return ko_counter, excerpts


def extract_from_gutenberg():
    """Freud/Jung 텍스트에서 상징 용어를 추출한다."""
    en_to_ko, _ = load_en_ko_mapping()
    en_keywords = list(en_to_ko.keys())

    files = [
        os.path.join(RAW_GUTENBERG, "freud_interpretation_of_dreams.txt"),
        os.path.join(RAW_GUTENBERG, "jung_psychology_of_unconscious.txt"),
    ]

    en_counter = Counter()
    excerpts = []

    for fpath in files:
        if not os.path.exists(fpath):
            print(f"  파일 없음: {fpath}")
            continue

        with open(fpath, "r", encoding="utf-8") as f:
            text = f.read().lower()

        source_name = "freud" if "freud" in fpath else "jung"

        for en_kw in en_keywords:
            pattern = r'\b' + re.escape(en_kw) + r'\b'
            matches = list(re.finditer(pattern, text))
            if matches:
                en_counter[en_kw] += len(matches)

                # 첫 번째 매치에서 excerpt 추출
                ko_kw = en_to_ko.get(en_kw)
                if ko_kw and not any(e[0] == ko_kw and e[2] == "gutenberg" for e in excerpts):
                    m = matches[0]
                    start = max(0, m.start() - 80)
                    end = min(len(text), m.end() + 80)
                    excerpt_text = text[start:end].replace("\n", " ").strip()
                    excerpts.append((
                        ko_kw,
                        f"[{source_name}] ...{excerpt_text}...",
                        "gutenberg",
                    ))

    # 영어→한국어 매핑
    ko_counter = Counter()
    for en_kw, count in en_counter.items():
        ko_kw = en_to_ko.get(en_kw)
        if ko_kw:
            ko_counter[ko_kw] += count

    print(f"  Gutenberg: {len(ko_counter)}개 매핑 키워드")
    return ko_counter, excerpts


def merge_and_build(source_results):
    """
    모든 소스의 결과를 통합하여 최종 키워드 리스트를 생성한다.

    source_results: dict of {source_name: (counter, excerpts)}
    """
    _, ko_to_en = load_en_ko_mapping()

    # 키워드별 통합 데이터
    keywords_data = defaultdict(lambda: {
        "frequency": defaultdict(int),
        "total_frequency": 0,
        "source_excerpts": [],
        "category": "",
    })

    for source_name, (counter, excerpts) in source_results.items():
        for keyword, count in counter.items():
            kd = keywords_data[keyword]
            kd["frequency"][source_name] += count
            kd["total_frequency"] += count

        for keyword, excerpt, src in excerpts:
            kd = keywords_data[keyword]
            # 소스별 최대 2개 excerpt
            source_excerpts = [e for e in kd["source_excerpts"] if e["source"] == src]
            if len(source_excerpts) < 2:
                kd["source_excerpts"].append({
                    "source": src,
                    "excerpt": excerpt,
                })

    # 카테고리 + 영어 매핑 보강
    for keyword, kd in keywords_data.items():
        if keyword in ALL_KO_KEYWORDS:
            kd["category"] = ALL_KO_KEYWORDS[keyword]
        else:
            kd["category"] = "기타"

    # 빈도순 정렬 → 상위 300개
    sorted_keywords = sorted(
        keywords_data.items(),
        key=lambda x: x[1]["total_frequency"],
        reverse=True,
    )[:300]

    # 최종 출력 형식
    result_keywords = []
    for keyword, kd in sorted_keywords:
        if kd["total_frequency"] < 1:
            continue

        entry = {
            "keyword_ko": keyword,
            "keyword_en": ko_to_en.get(keyword, ""),
            "category": kd["category"],
            "frequency": dict(kd["frequency"]),
            "total_frequency": kd["total_frequency"],
            "source_excerpts": kd["source_excerpts"][:3],  # 최대 3개
        }
        result_keywords.append(entry)

    return result_keywords


def validate_keywords(keywords):
    """검증: 상위 20개에 SEO 핵심 키워드 포함 여부"""
    seo_must_have = [
        "뱀", "돼지", "이빨", "물", "죽은 사람", "죽은사람", "태몽",
        "불", "개", "고양이", "용", "물고기", "하늘 나는",
    ]

    top_20 = {kw["keyword_ko"] for kw in keywords[:20]}
    found = []
    missing = []

    for seo_kw in seo_must_have:
        if seo_kw in top_20:
            found.append(seo_kw)
        else:
            missing.append(seo_kw)

    print(f"\n  SEO 검증 (상위 20개 중):")
    print(f"    포함: {len(found)}/{len(seo_must_have)} - {', '.join(found)}")
    if missing:
        print(f"    누락: {', '.join(missing)}")
        # 누락된 키워드가 전체에는 있는지 확인
        all_kws = {kw["keyword_ko"] for kw in keywords}
        really_missing = [m for m in missing if m not in all_kws]
        if really_missing:
            print(f"    전체에서도 누락: {', '.join(really_missing)}")


def main():
    quick = "--quick" in sys.argv

    print("=" * 60)
    print("시드 키워드 통합 추출")
    print("=" * 60)
    print()

    # 각 소스에서 추출
    source_results = {}

    print("[1/5] 조선왕조실록...")
    source_results["sillok"] = extract_from_sillok()

    print("[2/5] 한국민족문화대백과사전...")
    source_results["encykorea"] = extract_from_encykorea()

    print("[3/5] 한국어 위키백과...")
    source_results["wikipedia"] = extract_from_wikipedia()

    print("[4/5] DreamScrape (영어 꿈 보고서)...")
    source_results["dreamscrape"] = extract_from_dreamscrape(quick=quick)

    print("[5/5] Freud/Jung (Gutenberg)...")
    source_results["gutenberg"] = extract_from_gutenberg()

    # 통합
    print(f"\n{'='*60}")
    print("키워드 통합 중...")
    keywords = merge_and_build(source_results)
    print(f"총 {len(keywords)}개 키워드 생성")

    # 검증
    validate_keywords(keywords)

    # 소스별 커버리지
    source_names = ["sillok", "encykorea", "wikipedia", "dreamscrape", "gutenberg"]
    print(f"\n  소스별 키워드 수:")
    for src in source_names:
        count = sum(1 for kw in keywords if src in kw["frequency"])
        print(f"    {src}: {count}개")

    has_multi = sum(1 for kw in keywords if len(kw["frequency"]) >= 2)
    print(f"  2개+ 소스 근거: {has_multi}개")

    # 카테고리별 분포
    cat_counter = Counter(kw["category"] for kw in keywords)
    print(f"\n  카테고리별 분포:")
    for cat, cnt in cat_counter.most_common():
        print(f"    {cat}: {cnt}개")

    # 저장
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_data = {
        "total": len(keywords),
        "extracted_at": datetime.now().strftime("%Y-%m-%d"),
        "sources": source_names,
        "keywords": keywords,
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    print(f"\n저장: {OUTPUT_FILE}")

    # 상위 20개 출력
    print(f"\n{'='*60}")
    print("상위 20개 키워드")
    print(f"{'='*60}")
    print(f"{'순위':>4} {'키워드':<12} {'영어':<15} {'카테고리':<10} {'빈도':>6} {'소스'}")
    print("-" * 70)
    for i, kw in enumerate(keywords[:20]):
        sources = ", ".join(kw["frequency"].keys())
        print(
            f"{i+1:>4} {kw['keyword_ko']:<12} {kw['keyword_en']:<15} "
            f"{kw['category']:<10} {kw['total_frequency']:>6} {sources}"
        )


if __name__ == "__main__":
    main()
