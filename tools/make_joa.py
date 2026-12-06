# 조아용 그림 — 용인런 공식 3D 조아용 시트(투명 배경, 3줄×4칸, 칸 362px)에서 자세를 골라 자른다
#   선택 판 위(ui/joa_L·joa_R, 폭 200):
#     joa_L : 3줄 3칸 — 정면, 두 팔 번쩍 반짝눈
#     joa_R : 2줄 3칸 — 한 팔 번쩍 뛰어오름, 좌우로 뒤집어 왼쪽(가운데)을 봄
#   보스 통과 축하(ui/joa_s0~s4, 폭 300) — 2026-12-06 2D 설정화 → 3D로 교체. 축하 자세가 4개뿐이라 뒤집어 다섯을 만든다:
#     s0 두 팔 번쩍 · s1 한 팔 뛰어오름 · s2 신나게 점프 · s3 신나게 미끄럼 · s4 신나게 점프(뒤집음)
#   python tools/make_joa.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET3D = np.asarray(Image.open(os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-3d-sprite-sheet-v1.png')).convert('RGBA'))
C = 362
JOBS = [((2, 2), False, 'joa_L.webp', 200), ((2, 1), True, 'joa_R.webp', 200),
        ((2, 2), False, 'joa_s0.webp', 300), ((2, 1), False, 'joa_s1.webp', 300), ((1, 1), False, 'joa_s2.webp', 300),
        ((0, 2), False, 'joa_s3.webp', 300), ((1, 1), True, 'joa_s4.webp', 300)]
for (col, row), flip, out, w in JOBS:
    a = SHEET3D[row * C:(row + 1) * C, col * C:(col + 1) * C].copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                     # 몸만 (반짝이 별·먼지는 버림)
    a[..., 3] *= lab == i
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(HERE, '..', 'ui', out), 'WEBP', quality=90, method=6)
    print(out, im.size)
