# 보스 빌런 5종 — Gemini ㉒-A(평소)·㉒-B(맞는 모습) 초록 배경 그림 → ui/vil0~4.webp · ui/vil0h~4h.webp
#   두 그림은 같은 자리에 같은 빌런이 서 있어서, 빌런마다 두 그림을 합친 같은 상자로 잘라 바꿔 끼워도 발이 움직이지 않는다.
#   python tools/make_vil.py
import os
import cv2
import numpy as np
from PIL import Image
from make_plate import HERE, SRC_DIR, keyed

SRC = [('Gemini_Generated_Image_x94jrnx94jrnx94j.png', ''),    # ㉒-A 평소
       ('Gemini_Generated_Image_jkita6jkita6jkit.png', 'h')]    # ㉒-B 맞는 모습
TEXT_Y = 540                                                    # 아래 영어 이름 글자·✦ 표시는 잘라 낸다

sheets = []
for f, suf in SRC:
    a, al = keyed(os.path.join(SRC_DIR, f), 'green')
    a, al = a[:TEXT_Y], al[:TEXT_Y]
    n, lab, st, cen = cv2.connectedComponentsWithStats((al > .3).astype(np.uint8))
    big = sorted(sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:5], key=lambda i: cen[i, 0])
    own = np.full(n, -1)                                        # 덩어리 → 빌런 번호 (잡티는 -1)
    for i in range(1, n):                                       # 번개·연기 조각은 가장 가까운 빌런에 붙인다
        if st[i, cv2.CC_STAT_AREA] >= 40: own[i] = int(np.argmin([abs(cen[i, 0] - cen[b, 0]) for b in big]))
    sheets.append((a, al, own[lab] * (lab > 0) - (lab == 0), suf))

for k in range(5):
    ys, xs = np.where(sum((s[2] == k).astype(int) for s in sheets) > 0)   # 두 그림을 합친 같은 상자
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    for a, al, who, suf in sheets:
        rgba = np.dstack([a, al * (who == k) * 255]).clip(0, 255).astype(np.uint8)[y0:y1, x0:x1]
        out = os.path.join(HERE, '..', 'ui', f'vil{k}{suf}.webp')
        Image.fromarray(rgba, 'RGBA').save(out, 'WEBP', quality=88, method=6)
        print(f'vil{k}{suf}', (x1 - x0, y1 - y0), os.path.getsize(out) // 1024, 'KB')

# 오답 연출 시러용 — 용인런 「시러용」(조아용의 짝, 사용자 제작) 캐릭터 시트 첫 칸: 정면 팔짱, 날개 활짝 → ui/siro.webp
#   배경이 밝은 무채색 회색이라 '채도'로 몸을 가르고, 바닥 그림자(회색)는 버린다.
s = np.array(Image.open(os.path.join(HERE, '..', '..', '용인런', 'Assets', '시러용-3D-캐릭터시트-v1.png')).convert('RGB'))[24:423, 24:503]
m = ((s.max(2).astype(int) - s.min(2)) > 18).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
m = cv2.drawContours(np.zeros_like(m), cnt, -1, 255, -1)          # 눈 흰자·이빨 같은 안쪽 구멍 메우기
al = cv2.GaussianBlur(cv2.erode(m, np.ones((2, 2), np.uint8)), (3, 3), 0)
im = Image.fromarray(np.dstack([s, al]), 'RGBA'); im = im.crop(im.getbbox())
im = im.resize((round(im.width * 260 / im.height), 260), Image.LANCZOS)
im.save(os.path.join(HERE, '..', 'ui', 'siro.webp'), 'WEBP', quality=88, method=6)
print('siro', im.size)
