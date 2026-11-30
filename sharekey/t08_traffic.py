"""T08 갱신 통신량 합계. pi_relay.py --traffic-log 로 남긴 CSV를 읽어 종류별 바이트·주기를 낸다.

사용:  python3 t08_traffic.py t08.csv
CSV 한 줄 = 시각(초),방향(up/down),종류(SYNCREQ/SYNCACK/SYNC),바이트(줄바꿈 포함)
바이트는 메시지 줄 길이다(00 §7 계산값과 같은 기준). TCP/IP 머리 바이트는 포함하지 않는다."""
import sys
from collections import defaultdict

rows = []
with open(sys.argv[1], encoding="ascii") as f:
    for ln in f:
        p = ln.strip().split(",")
        if len(p) == 4:
            rows.append((float(p[0]), p[1], p[2], int(p[3])))
if len(rows) < 2:
    sys.exit("기록이 2줄 미만입니다. 중계를 --traffic-log 로 실행했는지 확인하세요.")

t0, t1 = rows[0][0], rows[-1][0]
dur = t1 - t0
cnt, byt = defaultdict(int), defaultdict(int)
for _, _, k, b in rows:
    cnt[k] += 1
    byt[k] += b
req_t = [t for t, _, k, _ in rows if k == "SYNCREQ"]
gaps = [b - a for a, b in zip(req_t, req_t[1:])]
total = sum(byt.values())

print(f"기록 시간  {dur:.1f}초 ({dur / 60:.2f}분), 줄 {len(rows)}개")
print(f"{'종류':<8} {'개수':>6} {'바이트 합':>10} {'평균 B':>8}")
for k in ("SYNCREQ", "SYNC", "SYNCACK"):
    if cnt[k]:
        print(f"{k:<8} {cnt[k]:>6} {byt[k]:>10} {byt[k] / cnt[k]:>8.1f}")
print(f"합계              {total:>10}")
if gaps:
    print(f"SYNCREQ 주기  평균 {sum(gaps) / len(gaps):.2f}초, 최소 {min(gaps):.2f}, 최대 {max(gaps):.2f}")
if cnt["SYNCREQ"]:
    print(f"주기 1회당    {total / cnt['SYNCREQ']:.1f} B")
if dur > 0:
    print(f"1분당         {total / dur * 60:.0f} B ({total / dur * 60 / 1024:.2f} KB)")
print(f"응답률        SYNC {cnt['SYNC']}/{cnt['SYNCREQ']} (서버가 답한 SYNCREQ)")
