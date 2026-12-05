# 달리는 직원 — Gemini 7명 그림 2장 → chars/r01~r14.webp (투명 배경, 발이 그림 맨 아래)
#   직원_뒷모습A.png (마젠타 배경, 녹색 제복 때문) → r01~r07 : 경찰·정장 여성·녹색 제복·소방관·의료진·주황 작업복·서류 든 여성
#   직원_뒷모습B.png (초록 배경, 분홍 재킷 때문)   → r08~r14 : 조끼 작업자·분홍 재킷·하늘색 조끼·정장 여성·정장 남성·베이지 재킷·흰 셔츠 경찰
#   뒷모습(화면 안쪽으로 달려감) 2줄 시트지만 아래 줄이 위 줄과 거의 같은 동작이라 위 줄만 쓴다.
#   (예전 옆모습: 직원_묶음A/B.png 한 줄 — JOBS 의 그림 이름과 '위 절반' 값만 바꾸면 됨)
#   게임은 높이 기준으로 그리므로 높이만 맞춘다(옛 그림 166px → 선명하게 240px).
#   python tools/make_chars.py
import os
import cv2
import numpy as np
from PIL import Image
from make_plate import keyed, SRC_DIR, HERE

OH = 240
HIP = .58                                                           # 다리가 시작되는 높이(위에서부터)


def legs_swap(im):
    """걸음 2번째 그림: 엉덩이 아래만 좌우로 뒤집어 앞·뒤 다리를 바꾼다. 두 그림을 엉덩이 중심이 가운데인 같은 캔버스에.
    ponytail: 팔은 그대로 — Gemini 로 반대 걸음 그림(팔·다리 모두)을 받으면 그걸 rXXb 로 쓸 것"""
    a = np.asarray(im); h, w = a.shape[:2]
    ny = int(h * HIP); xs = np.nonzero(a[ny, :, 3] > 128)[0]; px = (xs.min() + xs.max()) / 2
    half = int(np.ceil(max(px, w - px))) + 2
    A = np.zeros((h, 2 * half, 4), np.uint8); o = int(round(half - px)); A[:, o:o + w] = a
    B = A.copy(); B[ny:] = A[ny:, ::-1]
    return Image.fromarray(A), Image.fromarray(B)


JOBS = [('직원_뒷모습A.png', 1, 'magenta', True), ('직원_뒷모습B.png', 8, 'green', True)]   # (그림, 첫 번호, 배경, 위 절반만)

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
        for suf, fr in zip(('', 'b'), legs_swap(im)):
            out = os.path.join(HERE, '..', 'chars', f'r{first + k:02d}{suf}.webp')
            fr.save(out, 'WEBP', quality=90, method=6)
        print(f'r{first + k:02d}(+b)', fr.size, os.path.getsize(out) // 1024, 'KB')
