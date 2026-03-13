# 데이터 수집 현황

> Dreamer 프로젝트 — AI 꿈해몽 플랫폼 심볼 사전 구축용 데이터
> 최종 업데이트: 2026-03-12

---

## 전체 요약

| 데이터 소스 | 건수 | 평균 길이 | 언어 | 라이선스 |
|-------------|------|-----------|------|----------|
| 조선왕조실록 | 545건 | 317자 (꿈 발췌) | 한국어 + 한문 | 공공데이터 |
| 한국민족문화대백과사전 | 66건 | 2,856자 | 한국어 | 공공누리 1유형 |
| 한국어 위키백과 | 52건 | 7,091자 | 한국어 | CC BY-SA 3.0 |
| DreamScrape | 29,345건 | 885자 | 영어 | Public Dataset |
| Freud/Jung 텍스트 | 2건 | ~120만자 | 영어 | Public Domain |
| **시드 키워드 (가공)** | **300개** | — | 한/영 | — |
| **영한 매핑 사전 (설정)** | **147개** | — | 영→한 | — |

**총 원시 데이터**: ~55MB, 약 30,010건의 레코드

---

## 1. 조선왕조실록 꿈 기사

**파일**: `data/raw/korean/sillok_dreams_detail.json` (14MB)
**수집 스크립트**: `data/scripts/scrape_sillok_dreams.py`, `fetch_sillok_dream_details.py`
**수집원**: sillok.history.go.kr

### 통계
- 전체 기사: 545건
- 꿈 발췌 추출 성공: 510건 (93.6%)
- 꿈 발췌 평균 길이: 317자
- 국역 전문 평균 길이: 5,949자

### 데이터 구조
```json
{
  "id": "kaa_000018",
  "title": "태조실록 1권, 총서 18번째기사 / ...",
  "full_korean": "도조의 꿈에 어느 사람이 말하기를...(전문)",
  "dream_excerpt": "꿈 관련 단락만 추출한 텍스트",
  "classical_chinese": "○度祖夢有告之者曰...(한문 원문)",
  "url": "https://sillok.history.go.kr/id/kaa_000018"
}
```

### 예시 기사

#### 예시 1 — 동물 꿈 (백룡/흑룡)
> **태조실록 1권, 총서 18번째기사**
>
> 도조의 꿈에 어느 사람이 말하기를, "나는 백룡(白龍)입니다. 지금 모처(某處)에 있는데, 흑룡(黑龍)이 나의 거처를 빼앗으려고 하니, 공(公)은 구원해 주십시오." 하였다. 도조가 꿈을 깨고 난 후에 보통으로 여기고 이상히 생각하지 않았더니, 또 꿈에 백룡이 다시 나타나서 간절히 청하기를...

#### 예시 2 — 상징 꿈 (태양/아기)
> **정종실록 3권, 정종 2년 1월 28일**
>
> 부인이 이르기를, "어제 밤 새벽녘 꿈에, 내가 신교(新敎)의 옛집에 있다가 보니, 태양(太陽)이 공중에 있었는데, 아기막동(莫同)이가 해 바퀴 가운데에 앉아 있었으니, 이것이 무슨 징조인가?" 하니, 정사파가 판단하기를, "공(公)이 마땅히 왕이 되어서 항상 이 아기를 안아 줄 징조입니다."

#### 예시 3 — 예언/흉몽
> **성종실록 4권, 성종 1년 4월 3일**
>
> 유자광이 아우 유자석(柳子晳)과 더불어 말하기를, '간밤에 꿈이 흉하였어. 해가 처음 떠오르는데 쏘아 맞혀 곧 떨어졌거든.' 하니, 유자석이 말하기를 '그것 참 좋은 꿈이오.' 하였습니다.

---

## 2. 한국민족문화대백과사전

**파일**: `data/raw/korean/encykorea_articles.json`
**수집 스크립트**: `data/scripts/scrape_encykorea.py`
**수집원**: encykorea.aks.ac.kr
**수집일**: 2026-03-11

### 통계
- 전체 문서: 66건
- 평균 본문 길이: 2,856자
- 평균 섹션 수: 5.9개
- 검색 키워드: 꿈, 해몽, 태몽, 길몽, 흉몽, 점복, 동물숭배, 민간신앙, 뱀, 돼지, 용, 호랑이, 물, 불, 산, 꽃, 민화, 상징 (18개)

### 데이터 구조
```json
{
  "id": "E0011278",
  "title": "꿈",
  "category": "현대문학",
  "body_text": "사람이 잠자는 동안에 생시처럼...(전문)",
  "sections": [
    {"heading": "내용 요약", "content": "..."},
    {"heading": "정의", "content": "..."},
    {"heading": "개설", "content": "..."},
    {"heading": "꿈에 관한 말들", "content": "..."},
    {"heading": "몽정·해몽", "content": "..."}
  ],
  "related_articles": ["E0058917", "E0022557", ...],
  "url": "https://encykorea.aks.ac.kr/Article/E0011278"
}
```

### 주요 수집 문서 (상위 10개)

| ID | 제목 | 카테고리 | 본문 길이 |
|----|------|----------|-----------|
| E0011278 | 꿈 | 현대문학 | 22,944자 |
| E0003901 | 고인돌 | 선사문화 | 13,065자 |
| E0018976 | 무당 | 민간신앙 | 8,623자 |
| E0001561 | 개 | 동물 | 7,684자 |
| E0000219 | 칠성 대곶이성당 | — | 7,236자 |
| E0024625 | 북 | 국악 | 6,961자 |
| E0000059 | 가야금 | — | 5,069자 |
| E0022557 | 범띠 | 민속/인류 | 4,970자 |
| E0013765 | 닭띠 | 민속/인류 | 4,864자 |
| E0022482 | 뱀띠 | 민속/인류 | 4,729자 |

### 예시 문서

#### 예시 1 — 범띠 (E0022557)
> 범띠는 12띠 중 세 번째의 띠이다. 인년생을 가리킨다. 시는 오전 3시부터 오전 5시까지, 방위는 동북동, 오행은 목에 배당되고 대응하는 서양 별자리는 수병좌이다. 원기가 왕성하며, 속임수와는 거리가 멀고 오직 정열과 정직만으로 인생을 살아간다.

#### 예시 2 — 내림굿 (E0012433)
> 내림굿은 몸에 내린 신을 맞아 무당이 되는 무속의례이다. 신굿, 명두굿, 강신제라 부르기도 한다. 무당이 될 사람에게 신이 내리면 밥을 먹지 못하고 잠을 자지 못하며 환청/환영이 나타나는 등 불가사의한 질병인 신병을 앓게 되는데, 이러한 증상은 내림굿을 하여 무당이 되어야만 낫는다.

---

## 3. 한국어 위키백과

**파일**: `data/raw/korean/wikipedia_articles.json`
**수집 스크립트**: `data/scripts/fetch_wikipedia.py`
**수집원**: ko.wikipedia.org (MediaWiki API)
**수집일**: 2026-03-11

### 통계
- 전체 문서: 52건
- 평균 본문 길이: 7,091자
- 본문 있는 문서: 46건 (6건은 빈 본문)

### 데이터 구조
```json
{
  "title": "꿈",
  "pageid": 118048,
  "extract": "꿈(영어: Dream)은 수면 시 경험하는...(전문, plain text)",
  "categories": ["꿈", "상징", "잠"],
  "url": "https://ko.wikipedia.org/wiki/꿈"
}
```

### 전체 수집 문서 목록 (52건)

**핵심 꿈 관련 (8건)**: 꿈, 해몽, 꿈의 해석, 태몽, 예지몽, 자각몽, 악몽, REM 수면

**동물 상징 (12건)**: 뱀, 돼지, 용, 호랑이, 개, 고양이, 물고기, 말 (동물), 동물, 닭, 쥐, 토끼

**자연/원소 (10건)**: 물, 불, 산, 바다, 하늘, 비 (날씨), 눈 (날씨), 바람, 나무, 꽃

**신체/행동 (8건)**: 치아, 죽음, 임신, 출산, 비행, 추락, 도주, 수영

**사물/장소 (3건)**: 돈, 금, 집 (+ 탈것, 건축은 redirect)

**심리학/문화 (9건)**: 지그문트 프로이트, 카를 융, 상징, 융의 원형, 무의식, 민간신앙, 점복, 십이지, 음양오행

### 예시 문서

#### 예시 1 — 꿈
> 꿈(영어: Dream)은 수면 시 경험하는 일련의 영상, 소리, 생각, 감정 등의 느낌을 말한다. 희망 사항, 되싶은 직업, 목표 등을 일컫는 말이기도 하다. 꿈에서 일어나는 일들은 종종 현실에서는 일어나기 어려운 것들이며, 대부분 꿈을 꾸는 이가 제어하기 어렵다.

#### 예시 2 — 해몽
> 꿈풀이 또는 해몽(解夢)은 사람들이 꿈에서 본 장면이나 상징물을 해석하여 그 의미를 이해하고자 하는 과정이다. 이는 고대부터 다양한 문화권에서 발전해 온 전통으로, 심리학, 종교, 민속학 등 여러 학문과도 연관되어 있다.

---

## 4. DreamScrape (영어 꿈 보고서)

**디렉토리**: `data/raw/github/DreamScrape/dreams/` (38MB)
**수집원**: DreamBank.net
**원본 저장소**: GitHub DreamScrape

### 통계
- 파일 수: 75개 (각 파일 = 1명의 dreamer)
- 전체 꿈 보고서: 29,345건
- 평균 꿈 내용 길이: 885자

### 데이터 구조
```json
{
  "dreamer": "alta",
  "description": "Alta: a detailed dreamer",
  "dreams": [
    {
      "number": "1",
      "head": "1957",
      "content": "The one at the Meads's house, where it's bigger inside than out..."
    }
  ]
}
```

### 주요 파일
`alta.json`, `angie.json`, `arlie.json`, `b-baseline.json`, `b.json`, `hall_female.json`, `norms-f.json`, `norms-m.json`, `vietnam_vet.json`, `zurich-f.de.json` 등 75개

### 예시 꿈 보고서

#### 예시 1
> The one at the Meads's house, where it's bigger inside than out; there's a European village just inside, with a cobblestone street and a Pied-Piper sort of man with curly hair, he can do things like juggle...

#### 예시 2
> I'm at a family reunion in a large fine house with grounds (or a maybe a rented public building like in a park) - maybe it's granite or something, very fine, large...

### 활용 방식
영어 꿈 보고서에서 상징 키워드(snake, water, flying 등)의 빈도를 분석하고, `en_ko_mapping.json`을 통해 한국어 키워드로 변환하여 시드 키워드 빈도에 반영한다.

---

## 5. Freud/Jung 텍스트 (Project Gutenberg)

**디렉토리**: `data/raw/gutenberg/`
**라이선스**: Public Domain

| 파일 | 크기 | 줄 수 |
|------|------|-------|
| `freud_interpretation_of_dreams.txt` | 1.24MB | 22,181줄 |
| `jung_psychology_of_unconscious.txt` | 1.15MB | 22,720줄 |

### 예시

#### Freud — 꿈의 해석
> In attempting a discussion of the Interpretation of Dreams, I do not believe that I have overstepped the bounds of neuropathological interest. For, on psychological investigation, the dream proves to be the first link in a chain of abnormal psychic structures whose other links, the hysterical phobia, the obsession, and the delusion must, for practical reasons, claim the interest of the physician.

#### Jung — 무의식의 심리학
> That humanity is seeking a new message, a new light upon the meaning of life, and something tangible, as it were, with which it can work towards a larger understanding of itself and its relation to the universe, is a fact I think none will gainsay.

### 활용 방식
텍스트에서 상징 용어(dream, snake, water, mother, death 등)의 출현 빈도를 분석하고, `en_ko_mapping.json`을 통해 한국어로 매핑하여 시드 키워드에 반영한다.

---

## 6. 시드 키워드 (가공 데이터)

**파일**: `data/processed/seed_keywords.json`
**생성 스크립트**: `data/scripts/extract_seed_keywords.py`
**생성일**: 2026-03-11

### 통계
- 전체 키워드: 300개
- 2개 이상 소스 근거: 150개 (50%)
- excerpt 포함: 156개
- 목표: 250-300개 ✅ 달성

### 카테고리 분포

| 카테고리 | 개수 | 비율 |
|----------|------|------|
| 기타 (자동 추출) | 153 | 51% |
| 동물 | 33 | 11% |
| 사물/장소 | 30 | 10% |
| 자연 | 27 | 9% |
| 신체/행동 | 20 | 7% |
| 개념 | 19 | 6% |
| 인물 | 18 | 6% |

### 상위 30개 키워드

| 순위 | 한국어 | 영어 | 카테고리 | 총빈도 | 소스 수 |
|------|--------|------|----------|--------|---------|
| 1 | 집 | home | 사물/장소 | 12,431 | 5 |
| 2 | 꿈 | dream | 개념 | 11,165 | 5 |
| 3 | 자동차 | car | 사물/장소 | 5,522 | 4 |
| 4 | 어머니 | mother | 인물 | 5,297 | 5 |
| 5 | 문 | door | 사물/장소 | 5,093 | 5 |
| 6 | 친구 | friend | 인물 | 4,484 | 5 |
| 7 | 학교 | school | 사물/장소 | 3,854 | 5 |
| 8 | 물 | water | 자연 | 3,812 | 5 |
| 9 | 아버지 | father | 인물 | 3,357 | 5 |
| 10 | 침대 | bed | 기타 | 2,775 | 2 |
| 11 | 아기 | baby | 신체/행동 | 1,942 | 4 |
| 12 | 길 | road | 사물/장소 | 1,878 | 5 |
| 13 | 창문 | window | 기타 | 1,772 | 2 |
| 14 | 머리카락 | hair | 신체/행동 | 1,755 | 3 |
| 15 | 배 | ship | 사물/장소 | 1,511 | 5 |
| 16 | 추락 | fall | 신체/행동 | 1,458 | 3 |
| 17 | 도주 | running | 신체/행동 | 1,444 | 5 |
| 18 | 계단 | stairs | 사물/장소 | 1,389 | 4 |
| 19 | 옷 | clothes | 사물/장소 | 1,351 | 5 |
| 20 | 불 | fire | 자연 | 1,291 | 5 |
| 21 | 교회 | church | 사물/장소 | 1,199 | 4 |
| 22 | 개 | dog | 동물 | 1,165 | 5 |
| 23 | 돈 | money | 사물/장소 | 1,162 | 5 |
| 24 | 신 | god | 인물 | 1,115 | 5 |
| 25 | 아이 | child | 기타 | 1,103 | 2 |
| 26 | 나무 | tree | 자연 | 1,085 | 5 |
| 27 | 음식 | food | 사물/장소 | 1,079 | 5 |
| 28 | 말 | horse | 동물 | 1,059 | 5 |
| 29 | 죽은 사람 | dead | 신체/행동 | 1,000 | 5 |
| 30 | 강 | river | 자연 | 907 | 5 |

### 키워드 상세 예시

#### "집" — 총 12,431회

```
소스별 빈도:
  실록: 71 | 대백과: 111 | 위키: 40 | DreamScrape: 12,047 | Gutenberg: 162

근거 발췌:
  [실록] "...부인이 이르기를, '어제 밤 새벽녘 꿈에, 내가 신교(新敎)의
          옛집에 있다가 보니, 태양(太陽)이 공중에 있었는데...'"
  [대백과] "...걸립 어떤 집단에 경비를 쓸 일이 있을 때 풍물을 치고
           집집마다 다니며..."
```

#### "아기" — 총 1,942회

```
소스별 빈도:
  실록: 1 | 위키: 6 | DreamScrape: 1,932 | Gutenberg: 3

근거 발췌:
  [실록] "...태양(太陽)이 공중에 있었는데, 아기막동(莫同)이가
          해 바퀴 가운데에 앉아 있었으니..."
  [위키]  "태몽(胎夢)은 아기의 임신을 전후하여 꾸는 특정한 꿈을 말하며..."
```

#### "친구" — 총 4,484회

```
소스별 빈도:
  실록: 3 | 대백과: 7 | 위키: 5 | DreamScrape: 4,285 | Gutenberg: 184

근거 발췌:
  [실록] "...옛 친구와 서로 기쁘게 노는데, 아직 초반도 안되었구나!"
  [대백과] "...예기치 않았던 곳으로부터 또는 새로 사귄
            친구들로부터 도움이 생기면서..."
```

---

## 7. 영한 매핑 사전 (설정 파일)

**파일**: `data/config/en_ko_mapping.json`
**총 매핑 수**: 147개

| 카테고리 | 매핑 수 | 예시 |
|----------|---------|------|
| animals | 30 | snake→뱀, pig→돼지, dragon→용 |
| nature | 23 | water→물, fire→불, mountain→산 |
| body_actions | 29 | teeth→이빨/치아, flying→비행/하늘 나는 |
| objects_places | 35 | money→돈, house→집, bridge→다리 |
| people_roles | 15 | mother→어머니, king→왕, ghost→귀신 |
| concepts | 15 | dream→꿈, nightmare→악몽, symbol→상징 |

---

## 스크립트 목록

| 파일 | 목적 | 출력 |
|------|------|------|
| `scrape_sillok_dreams.py` | 실록 검색 결과 수집 | `sillok_dreams_search.json` |
| `fetch_sillok_dream_details.py` | 실록 상세 본문 + 꿈 발췌 | `sillok_dreams_detail.json` |
| `scrape_encykorea.py` | 대백과사전 검색→상세 수집 | `encykorea_articles.json` |
| `fetch_wikipedia.py` | 위키백과 API 수집 | `wikipedia_articles.json` |
| `extract_seed_keywords.py` | 5개 소스 통합 키워드 추출 | `seed_keywords.json` |
| `debug_sillok.py` | 실록 검색 HTML 디버깅 | — |
| `debug_sillok_detail.py` | 실록 상세 HTML 디버깅 | — |
| `debug_encykorea.py` | 대백과 HTML 디버깅 | — |
| `analyze_sillok_dreams.py` | 실록 오탐/진짜 꿈 분류 | — |
| `inspect_data.py` | 전체 데이터 현황 출력 | — |

---

## 디렉토리 구조

```
data/
├── raw/                              # 원시 데이터 (~55MB)
│   ├── korean/                       # 한국어 소스 (14.5MB)
│   │   ├── sillok_dreams_detail.json     545건 (실록 꿈 기사)
│   │   ├── sillok_dreams_search.json     697건 (실록 검색 결과)
│   │   ├── encykorea_articles.json       66건  (대백과사전)
│   │   ├── encykorea_article_ids.json    66건  (문서 ID 목록)
│   │   └── wikipedia_articles.json       52건  (위키백과)
│   ├── github/DreamScrape/dreams/    # 영어 꿈 보고서 (38MB)
│   │   ├── alta.json                     75개 파일
│   │   ├── angie.json                    29,345건 총합
│   │   └── ...
│   └── gutenberg/                    # 심리학 텍스트 (2.4MB)
│       ├── freud_interpretation_of_dreams.txt
│       └── jung_psychology_of_unconscious.txt
├── processed/                        # 가공 데이터
│   └── seed_keywords.json                300개 키워드
├── config/                           # 설정 파일
│   └── en_ko_mapping.json                147개 영한 매핑
└── scripts/                          # 수집/분석 스크립트 (10개)
```

---

## 다음 단계

수집된 데이터를 기반으로:

1. **심볼 사전 생성**: 시드 키워드 300개 → LLM 기반 해몽 해석 생성 (한국 전통 + 서양 심리학 관점)
2. **벡터 임베딩**: 심볼 사전을 벡터화하여 Supabase pgvector에 적재
3. **RAG 파이프라인 구축**: 사용자 꿈 입력 → 유사 심볼 검색 → 해몽 생성
