"""make_er_visits.py — 시군구별 월간 응급실 방문 '합성 대체본' 생성기 (Day08, 수업용)

실행: uv run python days/day08/tools/make_er_visits.py
읽는 것: data/synthetic/day08_population_synth.csv (먼저 make_region_data.py 로 만들어 둘 것)
결과: data/synthetic/day08_er_visits_synth.csv  시군구 229곳 × 2026-01~2026-11 월별 응급실 방문 건수(UTF-8)

합성 대체본 — 실제 통계 아님. 시군구 이름은 인구 파일과 같은 가짜 이름이고 건수도 모두 가짜다.
인구 10만 명당 한 해 약 3만 건 수준에 겨울이 많은 계절 흐름을 넣었다. 같은 시드라 누가 실행해도 같은 파일이 나온다.
"""
import csv
import hashlib
import random
from pathlib import Path

SEED = 20261209
POP = Path("data/synthetic/day08_population_synth.csv")
OUT = Path("data/synthetic/day08_er_visits_synth.csv")
MONTHS = [f"2026-{m:02d}" for m in range(1, 12)]
SEASON = {1: 1.18, 2: 1.10, 3: 0.98, 4: 0.93, 5: 0.97, 6: 0.95, 7: 1.02, 8: 1.04, 9: 0.99, 10: 0.97, 11: 1.03}
PER_100K_YEAR = 30000                                # 인구 10만 명당 한 해 응급실 방문(합성 기준값)


def read_districts():
    """인구 파일에서 2026-11 기준 시군구 행만 골라 (시도명, 시군구명, 인구)를 돌려준다."""
    with open(POP, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        name = r["시군구명"].strip()
        if not name or r["기준월"] != "2026-11":
            continue
        out.append((r["시도명"], name, int(r["총인구수"].replace(",", ""))))
    return out


def main():
    rng = random.Random(SEED)
    rows = []
    for sido, sgg, pop in read_districts():
        level = rng.lognormvariate(0, 0.25)            # 지역마다 다른 응급실 이용 수준
        if sgg.endswith("군"):
            level *= 0.8                               # 군 지역은 가까운 응급실이 적어 방문이 적다
        for ym in MONTHS:
            base = pop / 100000 * PER_100K_YEAR / 12 * SEASON[int(ym[5:])] * level
            visits = max(0, round(rng.gauss(base, base * 0.06)))
            night = round(visits * rng.uniform(0.38, 0.48))   # 18시~다음날 08시 방문
            rows.append({"시도명": sido, "시군구명": sgg, "기준월": ym,
                         "응급실방문건수": visits, "야간방문건수": night})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("합성 대체본 — 실제 통계 아님")
    print(f"만든 파일: {OUT} · {len(rows):,}행 · 지문 {hashlib.sha256(OUT.read_bytes()).hexdigest()[:12]}")


if __name__ == "__main__":
    main()
