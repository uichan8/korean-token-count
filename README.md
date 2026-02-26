# 한국어 1000자의 기대 토큰 수 측정

한국어 1000자가 각 LLM 토크나이저에서 몇 토큰으로 변환되는지 측정하는 실험.

**결과 페이지**: https://uichan8.github.io/experiment/

## 실험 결과 요약

| 토크나이저 | 평균 토큰 수 | 글자당 토큰 |
|-----------|------------|-----------|
| Gemini (gemini-2.5-flash) | 378 | 0.5548 |
| GPT-4o (tiktoken) | 412.88 | 0.6059 |
| Claude (claude-sonnet-4-20250514) | 737.75 | 1.0827 |

## 텍스트 샘플

4개 장르, 각 2개 샘플 (약 1000자)

- 뉴스
- 일상대화
- 소설
- 기술문서

## 프로젝트 구조

```
experiment/
├── korean_token_count/
│   ├── main.py              # 실험 실행 스크립트
│   ├── samples.py           # 한국어 텍스트 샘플
│   ├── requirements.txt     # 의존성
│   └── results/
│       └── result.json      # 실험 결과
├── docs/
│   ├── index.html           # 결과 시각화 페이지
│   └── result.json          # 시각화용 결과 데이터
└── .env                     # API 키 (gitignore 대상)
```

## 실행 방법

```bash
# 가상환경 생성 및 활성화
python3 -m venv .venv
source .venv/bin/activate

# 패키지 설치
pip install -r korean_token_count/requirements.txt

# .env에 API 키 설정
# ANTHROPIC_API_KEY=...  (Claude용)
# GOOGLE_API_KEY=...     (Gemini용)
# GPT-4o는 API 키 불필요 (tiktoken 로컬 실행)

# 실험 실행
export $(grep -v '^#' .env | grep -v '^$' | xargs)
cd korean_token_count
python main.py
```

## 토크나이저별 사용 방법

| 모델 | 패키지 | API 키 | 방식 |
|------|--------|--------|------|
| GPT-4o | `tiktoken` | 불필요 | 로컬 |
| Claude | `anthropic` | ANTHROPIC_API_KEY | API 호출 |
| Gemini | `google-genai` | GOOGLE_API_KEY | API 호출 |
