"""회차 원고의 글자 수(공백 포함)와 문체 금지 항목을 센다.

사용법: python3 도구/글자수.py 원고/0001화.md [원고/0002화.md ...]
제목 줄('# ')·줄바꿈·줄 끝 공백은 세지 않고, 문장 안 띄어쓰기는 센다.
"""

import re
import sys

MIN_CHARS, MAX_CHARS = 5500, 6500

# (설명, 정규식, 한 화 허용 횟수)
BANNED = [
    ("~것이다/것이었다", r"것이(다|었다)", 2),
    ("마치 ~처럼", r"마치", 2),
    ("그 순간/바로 그때", r"그 순간|바로 그때|그때였다", 1),
    ("묘한/형언할 수 없는/알 수 없는 감정", r"묘한|형언할 수 없|알 수 없는 감정", 0),
    ("미소를 지었다", r"미소를 지", 1),
    ("고개를 끄덕", r"고개를 끄덕", 1),
    ("한숨을 쉬", r"한숨을 쉬", 1),
    ("~하지 않을 수 없었다", r"않을 수 없었다", 1),
    ("~할 수밖에 없었다", r"수밖에 없었다", 1),
    ("번역투(~에 대해/~을 통해/~에 있어서)", r"에 대해|을 통해|를 통해|에 있어서", 1),
    ("피동(되어지)", r"되어지", 0),
    ("대시(—)", r"—", 0),
    ("스포성 회고(그때는 몰랐다 등)", r"그때는 몰랐|줄은 몰랐다|훗날", 0),
    ("심장이 쿵/등골이 서늘/숨이 멎", r"심장이 쿵|등골이 서늘|숨이 멎", 0),
    ("말줄임표 형식 불일치(... 하나로 통일)", r"…|·{2,}|(?<!\.)\.\.(?!\.)|\.{4,}", 0),
    ("도치 '~말이다.'", r"말이다\.", 4),
]


def body_of(text: str) -> str:
    # 제목 줄을 빼고, 마크다운 줄바꿈용 줄 끝 공백과 귓속말 표시의 역슬래시는 세지 않는다.
    lines = [ln.rstrip().replace("\\- ", "- ") for ln in text.splitlines() if not ln.startswith("# ")]
    return "\n".join(lines)


def check(path: str) -> bool:
    with open(path, encoding="utf-8") as f:
        body = body_of(f.read())

    chars = len(body.replace("\n", "").replace("\r", ""))
    no_space = len(re.sub(r"\s", "", body))
    paragraphs = [p for p in body.split("\n") if p.strip()]
    long_paras = [p for p in paragraphs if len(p) > 150]
    sentences = re.split(r"(?<=[.!?…])\s+|\n", body)
    long_sents = [s.strip() for s in sentences if len(s.strip()) > 60]
    dialog_chars = sum(len(m) for m in re.findall(r"\"[^\"]*\"|“[^”]*”", body))
    last_line = paragraphs[-1].strip() if paragraphs else ""

    ok = MIN_CHARS <= chars <= MAX_CHARS
    print(f"== {path}")
    print(f"공백 포함: {chars:,}자 ({'통과' if ok else f'기준 {MIN_CHARS:,}~{MAX_CHARS:,} 벗어남'})")
    print(f"공백 제외: {no_space:,}자 / 문단 {len(paragraphs)}개 / 대사 비율 약 {dialog_chars * 100 // max(chars, 1)}%")
    print(f"마지막 문장: {len(last_line)}자 {'(30자 초과!)' if len(last_line) > 30 else ''} → {last_line}")
    if long_paras:
        print(f"긴 문단(150자 초과) {len(long_paras)}개:")
        for p in long_paras[:5]:
            print(f"  - {p[:40]}…")
    if long_sents:
        print(f"긴 문장(60자 초과) {len(long_sents)}개:")
        for s in long_sents[:5]:
            print(f"  - {s[:40]}…")

    problems = []
    for label, pattern, allowed in BANNED:
        n = len(re.findall(pattern, body))
        if n > allowed:
            problems.append(f"  - {label}: {n}회 (허용 {allowed})")
    if problems:
        print("문체 금지 항목 초과:")
        print("\n".join(problems))
    else:
        print("문체 금지 항목: 없음")
    print()
    return ok and not problems


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    results = [check(p) for p in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
