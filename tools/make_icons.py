# 아이콘 — Gemini 마젠타 배경 한 장에 나란히 그린 아이콘 → 투명 배경 ui/*.webp (왼쪽부터 순서대로)
#   아이콘_4종.png  : 하트·팔·조끼·악수        → 상태 바 ic_*
#   아이콘_장비5종.png: 클립보드·확성기·조끼·말풍선·소화기 → 대응 수단 am0~4
#   아이콘_아이템7종.png: 길에서 줍는 아이템. 가운데 두 칸이 위아래 2단이라 (열, 위→아래) 순서
#       매뉴얼 · 비상벨 · [표지판 / 하트(상담)] · [무전기 / 방연마스크] · 옥내소화전 → it_*
#   python tools/make_icons.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
JOBS = [('아이콘_4종.png', ['ic_h.webp', 'ic_p.webp', 'ic_s.webp', 'ic_t.webp']),
        ('아이콘_장비5종.png', ['am0.webp', 'am1.webp', 'am2.webp', 'am3.webp', 'am4.webp']),
        ('아이콘_아이템7종.png', ['it_manual.webp', 'it_bell.webp', 'it_sign.webp', 'it_eap.webp',
                              'it_radio.webp', 'it_mask.webp', 'it_hydrant.webp'], 15, 300, 192)]
SIZE = 128


def make(src, outs, grow=1, col=None, size=SIZE):
    """grow: 떨어진 조각(말풍선 등)을 한 아이콘으로 묶는 팽창 크기, col: 2단 배치일 때 열 폭(px) — (열, 위→아래) 순서"""
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = np.minimum(r, b) - g                              # 마젠타가 얼마나 우세한가
    alpha = np.clip(1 - (mag - 110) / 90, 0, 1)             # 110 이하는 불투명, 200 이상은 투명
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.dilate((alpha > .5).astype(np.uint8), np.ones((grow, grow), np.uint8)))
    big = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:len(outs)]   # 큰 덩어리 = 아이콘 (✦ 표시는 버림)
    assert len(big) == len(outs) and min(st[i, cv2.CC_STAT_AREA] for i in big) > st[big[0], cv2.CC_STAT_AREA] / 4, '아이콘 개수가 안 맞음'
    spill = np.clip(mag, 0, None) * (1 - alpha)              # 반투명 가장자리의 분홍 번짐 제거
    a[..., 0] -= spill; a[..., 2] -= spill
    order = (lambda i: (round(cen[i][0] / col), cen[i][1])) if col else (lambda i: st[i, 0])
    for k, out in zip(sorted(big, key=order), outs):
        keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8))
        x, y, w, h = st[k, :4]; p = 4
        x0, y0 = max(0, x - p), max(0, y - p)
        rgba = np.dstack([a, alpha * keep * 255]).clip(0, 255).astype(np.uint8)[y0:y + h + p, x0:x + w + p]
        im = Image.fromarray(rgba, 'RGBA')
        im.thumbnail((size, size), Image.LANCZOS)
        path = os.path.join(HERE, '..', 'ui', out)
        im.save(path, 'WEBP', quality=92, method=6)
        print(out, im.size, os.path.getsize(path) // 1024, 'KB')


for src, outs, *opt in JOBS:
    if os.path.exists(os.path.join(SRC_DIR, src)):
        make(os.path.join(SRC_DIR, src), outs, *opt)
    else:
        print('없음(건너뜀):', src)
