"""한국어 1000자의 기대 토큰 수 측정 실험.

다양한 장르의 한국어 텍스트 샘플을 사용하여
각 LLM 토크나이저에서의 토큰 수를 측정한다.
"""

import json
import os
import statistics
from pathlib import Path

import tiktoken
import anthropic
from google import genai


def count_tokens_gpt4o(text: str) -> int:
    """GPT-4o 토크나이저(tiktoken)로 토큰 수를 계산한다.

    Args:
        text: 토큰화할 텍스트.

    Returns:
        토큰 수.
    """
    enc = tiktoken.encoding_for_model("gpt-4o")
    return len(enc.encode(text))


def count_tokens_claude(client: anthropic.Anthropic, text: str) -> int:
    """Claude 토크나이저(API)로 토큰 수를 계산한다.

    Args:
        client: Anthropic API 클라이언트.
        text: 토큰화할 텍스트.

    Returns:
        토큰 수.
    """
    response = client.messages.count_tokens(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": text}],
    )
    return response.input_tokens


def count_tokens_gemini(text: str) -> int:
    """Gemini 토크나이저(로컬)로 토큰 수를 계산한다.

    Args:
        text: 토큰화할 텍스트.

    Returns:
        토큰 수.
    """
    client = genai.Client()
    result = client.models.count_tokens(
        model="gemini-2.5-flash",
        contents=text,
    )
    return result.total_tokens


def calculate_stats(values: list[int]) -> dict:
    """숫자 리스트의 통계를 계산한다.

    Args:
        values: 정수 리스트.

    Returns:
        평균, 최소, 최대, 표준편차를 포함한 딕셔너리.
    """
    return {
        "평균": round(statistics.mean(values), 2),
        "최소": min(values),
        "최대": max(values),
        "표준편차": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
    }


def main():
    """실험을 실행하고 결과를 JSON 파일로 저장한다."""
    from samples import SAMPLES

    # 토크나이저 정의
    tokenizers = {}

    # GPT-4o (tiktoken, 로컬)
    tokenizers["GPT-4o"] = lambda text: count_tokens_gpt4o(text)

    # Claude (API 키 필요)
    if os.environ.get("ANTHROPIC_API_KEY"):
        anthropic_client = anthropic.Anthropic()
        tokenizers["Claude"] = lambda text: count_tokens_claude(anthropic_client, text)
    else:
        print("ANTHROPIC_API_KEY가 설정되지 않아 Claude 토크나이저를 건너뜁니다.")

    # Gemini (API 키 필요)
    if os.environ.get("GOOGLE_API_KEY"):
        tokenizers["Gemini"] = lambda text: count_tokens_gemini(text)
    else:
        print("GOOGLE_API_KEY가 설정되지 않아 Gemini 토크나이저를 건너뜁니다.")

    # 결과 저장용
    results = {
        "샘플_정보": {},
        "장르별_결과": {},
        "토크나이저별_전체_통계": {},
        "토크나이저별_글자당_토큰": {},
    }

    all_tokens = {name: [] for name in tokenizers}

    for genre, texts in SAMPLES.items():
        genre_results = []

        for i, text in enumerate(texts):
            char_count_with_space = len(text)
            char_count_without_space = len(text.replace(" ", ""))

            sample_result = {
                "샘플_번호": i + 1,
                "글자수_공백포함": char_count_with_space,
                "글자수_공백미포함": char_count_without_space,
                "토큰수": {},
            }

            for tokenizer_name, tokenize_fn in tokenizers.items():
                token_count = tokenize_fn(text)
                sample_result["토큰수"][tokenizer_name] = token_count
                all_tokens[tokenizer_name].append(token_count)
                print(
                    f"  [{genre}] 샘플 {i + 1} - {tokenizer_name}: {token_count} 토큰"
                )

            genre_results.append(sample_result)

        # 장르별 통계
        genre_stats = {}
        for tokenizer_name in tokenizers:
            values = [r["토큰수"][tokenizer_name] for r in genre_results]
            genre_stats[tokenizer_name] = calculate_stats(values)

        results["장르별_결과"][genre] = {
            "샘플": genre_results,
            "통계": genre_stats,
        }

    # 전체 통계
    for tokenizer_name, values in all_tokens.items():
        results["토크나이저별_전체_통계"][tokenizer_name] = calculate_stats(values)

        # 글자당 토큰 수 계산 (공백 포함 기준)
        total_chars = sum(
            sample["글자수_공백포함"]
            for genre_data in results["장르별_결과"].values()
            for sample in genre_data["샘플"]
        )
        total_tokens = sum(values)
        results["토크나이저별_글자당_토큰"][tokenizer_name] = round(
            total_tokens / total_chars, 4
        )

    # 샘플 정보
    total_samples = sum(len(texts) for texts in SAMPLES.values())
    results["샘플_정보"] = {
        "장르_수": len(SAMPLES),
        "장르_목록": list(SAMPLES.keys()),
        "총_샘플_수": total_samples,
    }

    # 결과 저장
    output_dir = Path(__file__).parent / "results"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "result.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n결과가 {output_path}에 저장되었습니다.")

    # 요약 출력
    print("\n=== 토크나이저별 전체 통계 ===")
    for name, stats in results["토크나이저별_전체_통계"].items():
        print(f"  {name}: 평균 {stats['평균']} 토큰 (±{stats['표준편차']})")

    print("\n=== 글자당 평균 토큰 수 ===")
    for name, ratio in results["토크나이저별_글자당_토큰"].items():
        print(f"  {name}: {ratio} 토큰/글자")


if __name__ == "__main__":
    main()
