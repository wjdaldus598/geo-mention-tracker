# GEO Mention Tracker

ChatGPT, Claude, Gemini, Perplexity 같은 생성형 AI가 특정 질문에 답할 때
우리 브랜드를 언급하는지 자동으로 측정하고, 추이를 대시보드로 보는 도구다.

## 왜 만들었나 (GEO/AEO 측정 문제)

생성형 AI 검색 최적화(GEO)는 "노출 순위"가 아니라 "AI가 답변에 우리를 인용하는지"가
핵심 지표다. 이 지표는 구글 서치콘솔 같은 기존 SEO 툴로는 측정이 안 되기 때문에,
동일한 질문을 주기적으로 여러 AI에 던지고 응답 텍스트에서 브랜드 언급 여부를
직접 파싱하는 방식으로 측정했다.

## 구조

- `config.yaml` — 추적할 브랜드/경쟁사/질문 세트
- `providers.py` — OpenAI / Anthropic / Gemini / Perplexity 호출 래퍼
- `tracker.py` — 질문 × provider 전체 조합을 실행하고 `results.db`(SQLite)에 기록
- `dashboard.py` — Streamlit 대시보드 (주차별 언급률, provider별 언급률, 응답 로그)
- `.github/workflows/weekly-tracker.yml` — 매주 월요일 자동 실행 + 결과 자동 커밋

## 실행 방법

```bash
pip install -r requirements.txt
cp .env.example .env   # 사용할 provider의 API 키만 채우면 됨 (전부 안 채워도 동작)

python tracker.py              # 1회 측정 실행
streamlit run dashboard.py     # 대시보드 보기
```

## 다음에 해볼 것

- 언급 여부뿐 아니라 "언급 맥락"(추천 vs 단순 나열 vs 비교 열위)까지 LLM으로 분류
- 블로그 콘텐츠 발행 전/후 언급률 변화를 같은 대시보드에서 비교
- llms.txt, FAQ 스키마 적용 전/후 A/B 비교
