# 갈림길 선택 판 — Gemini 초록 배경 그림 → 투명 배경 ui/*.webp
#   판_중립.png → plate_neutral.webp (오른쪽, 파랑)   판_왼쪽.png → plate_left.webp (왼쪽, 주황)
#   python tools/make_plate.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
JOBS = [('판_중립.png', 'plate_neutral.webp'), ('판_왼쪽.png', 'plate_left.webp')]

def make(SRC, OUT):
    a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = g - np.maximum(r, b)                         # 초록이 얼마나 우세한가
    alpha = np.clip(1 - (green - 40) / 80, 0, 1)         # 40 이하는 불투명, 120 이상은 투명
    m = (alpha > .5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))     # 가장 큰 덩어리 = 판 (구석 ✦ 표시 등은 버림)
    keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8))
    alpha *= keep
    spill = np.maximum(0, g - np.maximum(r, b))           # 테두리의 초록 번짐 제거
    a[..., 1] = g - spill
    x, y, w, h = st[k, :4]
    rgba = np.dstack([a, alpha * 255]).clip(0, 255).astype(np.uint8)[y:y + h, x:x + w]
    im = Image.fromarray(rgba, 'RGBA')
    im = im.resize((560, round(560 * h / w)), Image.LANCZOS)
    im.save(OUT, 'WEBP', quality=90, method=6)
    print(os.path.basename(OUT), im.size, '비율 h/w =', round(h / w, 3), os.path.getsize(OUT) // 1024, 'KB')


for src, out in JOBS:
    if os.path.exists(os.path.join(SRC_DIR, src)):
        make(os.path.join(SRC_DIR, src), os.path.join(HERE, '..', 'ui', out))
    else:
        print('없음(건너뜀):', src)
