"""조건 수를 늘린 재확인 (12/3 추가, PC 모의). compare.py·recommend.py를 그대로 쓴다.

    python3 sharekey/experiments/robustness.py --out <임시 폴더>            # 원래 후보
    python3 sharekey/experiments/robustness.py --out <임시 폴더> --extra-n 16  # D-현실 16회 후보 추가

- 시드 20261116~20261125(10개) 각각으로 조건 표를 만들고(make_conditions), 상황 1·2만 돌린다.
- <out>/<시드>/ 에 시드별 conditions.csv·raw.csv·recommend.md, <out>/pooled/ 에 10개를 합친 것을 쓴다.
  합칠 때 조건 번호 앞에 시드 끝 두 자리를 붙인다(예: 16-S1-R01).
- --extra-n 은 D-현실 "기간 안 오프라인 N회 상한" 후보를 더한다. 결과를 본 뒤 추가한 후보이므로
  원래 추천 규칙의 사전 고정 후보가 아니다. docs/results/ 의 원래 결과(시드 20261116)는 바꾸지 않는다.
- 결과 파일이 크므로(합친 raw.csv 약 23만 줄) 저장소에는 요약만 둔다: docs/results/robustness_280.md
"""
import argparse
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import compare          # noqa: E402
import make_conditions  # noqa: E402

SEEDS = list(range(20261116, 20261126))


def write(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description="조건 수를 늘린 재확인 (PC 모의)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra-n", type=int, action="append", default=[],
                    help="D-현실 기간 안 상한 후보 추가 (여러 번 가능)")
    a = ap.parse_args()

    caps = list(compare.REAL_CAPS) + [("n", n) for n in a.extra_n]
    methods = compare.CORE_METHODS + [("R", (cap, v, m)) for cap, v in caps for m in compare.REAL_M]
    compare.REAL_METHODS[:] = [m for m in methods if m[0] == "R"]

    pooled_c, pooled_r = [], []
    for seed in SEEDS:
        conds = [{k: str(v) for k, v in r.items()} for r in make_conditions.make_rows(seed)]
        conds = [c for c in conds if c["situation"] in ("1", "2")]
        raw = [r for c in conds for m, p in methods for r in compare.run_s12(c, m, p)]
        d = os.path.join(a.out, str(seed))
        os.makedirs(d, exist_ok=True)
        write(os.path.join(d, "conditions.csv"), list(conds[0]), conds)
        write(os.path.join(d, "raw.csv"), compare.RAW_FIELDS, raw)
        tag = f"{seed % 100:02d}-"
        pooled_c += [dict(c, cond_id=tag + c["cond_id"]) for c in conds]
        pooled_r += [dict(r, cond_id=tag + r["cond_id"]) for r in raw]
    d = os.path.join(a.out, "pooled")
    os.makedirs(d, exist_ok=True)
    write(os.path.join(d, "conditions.csv"), list(pooled_c[0]), pooled_c)
    write(os.path.join(d, "raw.csv"), compare.RAW_FIELDS, pooled_r)

    for sub in [str(s) for s in SEEDS] + ["pooled"]:
        subprocess.run([sys.executable, os.path.join(HERE, "recommend.py"), "--out", os.path.join(a.out, sub)],
                       check=True, stdout=subprocess.DEVNULL)
    print(f"시드 {len(SEEDS)}개 + pooled → {a.out}")


if __name__ == "__main__":
    main()
