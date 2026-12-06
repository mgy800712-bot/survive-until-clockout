# 달리는 직원 — Gemini 7명 그림 2장
#   2026-12-06 ㉓-A·B 3D판으로 교체: 직원_3D_A.png(마젠타)·직원_3D_B.png(초록). 7번째 사람 신발에 겹친 ✦(투명도 0.29)는
#   B 시트 배경에서 뜬 투명도로 되돌려 빼고(unblend) 테두리 2px만 inpaint 한 사본이다.
#   직원_정면뒷모습A.png (⑲-A, 바로 뒤에서 본 좌우 대칭 달리기, ✦ 지운 사본) → r01~r07
#   직원_정면뒷모습B.png (⑲-B, 같은 자세, ✦ 지운 사본) → r08~r14 — 게임이 걸음마다 좌우로 뒤집어 팔·다리를 번갈아 낸다 → chars/r01~r14.webp (투명 배경, 발이 그림 맨 아래)
#   직원_뒷모습A.png (마젠타 배경, 녹색 제복 때문) → r01~r07 : 경찰·정장 여성·녹색 제복·소방관·의료진·주황 작업복·서류 든 여성
#   직원_뒷모습B.png (초록 배경, 분홍 재킷 때문)   → r08~r14 : 조끼 작업자·분홍 재킷·하늘색 조끼·정장 여성·정장 남성·베이지 재킷·흰 셔츠 경찰
#   뒷모습(화면 안쪽으로 달려감) 2줄 시트지만 아래 줄이 위 줄과 거의 같은 동작이라 위 줄만 쓴다.
#   (예전 옆모습: 직원_묶음A/B.png 한 줄 — JOBS 의 그림 이름과 '위 절반' 값만 바꾸면 됨)
#   게임은 높이 기준으로 그리므로 높이만 맞춘다(옛 그림 166px → 선명하게 240px).
#   다리만 뒤집은 둘째 걸음(rXXb)은 팔·다리가 같은 쪽으로 나가 이상해서 뺐다.
#   python tools/make_chars.py
import os
import cv2
import numpy as np
from PIL import Image
from make_plate import keyed, SRC_DIR, HERE

OH = 240
JOBS = [('직원_3D_A.png', 1, 'magenta', False), ('직원_3D_B.png', 8, 'green', False)]   # (그림, 첫 번호, 배경, 위 절반만)

for src, first, key, top in JOBS:
    a, alpha = keyed(os.path.join(SRC_DIR, src), key)
    if top: a, alpha = a[:a.shape[0] // 2], alpha[:alpha.shape[0] // 2]
    solid = (alpha > .5).astype(np.uint8)
    # 모자·서류처럼 몸에서 살짝 떨어진 조각도 한 사람으로 묶는다
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(solid, np.ones((5, 5), np.uint8)))
    big = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:7]   # 구석 ✦ 표시는 작아서 빠진다
    assert len(big) == 7, src + ': 7명이 아님'
    for k, i in enumerate(sorted(big, key=lambda i: st[i, 0])):
        x, y, w, h = st[i, :4]
        m = (lab[y:y + h, x:x + w] == i) * alpha[y:y + h, x:x + w]
        ys, xs = np.nonzero(m > .02)                                       # 팽창 여백을 걷어 내고 딱 맞게
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([a[y:y + h, x:x + w], m * 255]).clip(0, 255).astype(np.uint8)[y0:y1, x0:x1]
        im = Image.fromarray(rgba, 'RGBA')
        im = im.resize((round(im.width * OH / im.height), OH), Image.LANCZOS)
        out = os.path.join(HERE, '..', 'chars', f'r{first + k:02d}.webp')
        im.save(out, 'WEBP', quality=90, method=6)
        print(f'r{first + k:02d}', im.size, os.path.getsize(out) // 1024, 'KB')
