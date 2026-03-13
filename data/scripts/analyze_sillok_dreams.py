"""조선왕조실록 꿈 검색 결과에서 진짜 꿈 관련 기사 vs 오탐 분석"""
import json
import re

with open("data/raw/korean/sillok_dreams_search.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# "꿈"이 실제 꿈(dream)인지, "바꿈"(change) 같은 다른 의미인지 분류
false_positive_patterns = [
    r"바꿈",    # 교체
    r"갈아꿈",  # 갈아치움
    r"옮겨꿈",  # 옮겨서
    r"꿈틀",    # 꿈틀거림
]

true_dream_keywords = [
    r"꿈에",    # 꿈에 ~하다
    r"꿈을",    # 꿈을 꾸다
    r"꿈이",    # 꿈이 ~하다
    r"의\s*꿈",  # ~의 꿈
    r"밤꿈",    # 밤에 꾼 꿈
    r"태몽",    # 태몽
    r"몽사",    # 몽사 (꿈 이야기)
    r"길몽",    # 길한 꿈
    r"흉몽",    # 흉한 꿈
    r"해몽",    # 꿈 해석
    r"꿈속",    # 꿈속에서
]

dream_articles = []
non_dream_articles = []
ambiguous = []

for article in data["articles"]:
    text = article["title"] + " " + article["preview"]

    # 오탐 체크
    is_false = False
    for fp in false_positive_patterns:
        if re.search(fp, text):
            # "바꿈"만 있고 실제 꿈 키워드는 없는 경우
            has_true = any(re.search(tk, text) for tk in true_dream_keywords)
            if not has_true:
                is_false = True
                break

    if is_false:
        non_dream_articles.append(article)
    else:
        # 진짜 꿈 키워드 있는지 확인
        has_dream = any(re.search(tk, text) for tk in true_dream_keywords)
        if has_dream:
            dream_articles.append(article)
        else:
            ambiguous.append(article)

print(f"총 기사: {len(data['articles'])}건")
print(f"확실한 꿈 관련: {len(dream_articles)}건")
print(f"오탐 (바꿈 등): {len(non_dream_articles)}건")
print(f"애매함 (추가 확인 필요): {len(ambiguous)}건")

print("\n=== 오탐 샘플 (처음 5건) ===")
for a in non_dream_articles[:5]:
    title = a["title"][:60]
    preview = a["preview"][:80]
    print(f"  [{a['id']}] {title}")
    print(f"    {preview}")

print(f"\n=== 애매한 기사 샘플 (처음 10건) ===")
for a in ambiguous[:10]:
    title = a["title"][:60]
    preview = a["preview"][:80]
    print(f"  [{a['id']}] {title}")
    print(f"    {preview}")

print(f"\n=== 확실한 꿈 기사 샘플 (처음 5건) ===")
for a in dream_articles[:5]:
    title = a["title"][:60]
    preview = a["preview"][:80]
    print(f"  [{a['id']}] {title}")
    print(f"    {preview}")
