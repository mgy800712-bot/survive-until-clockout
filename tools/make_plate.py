# 판 그림 — Gemini 초록 배경 그림 → 투명 배경 ui/*.webp
#   판_조아용2종.png (마젠타 배경, 조아용이 위에서 빼꼼 · 왼쪽 노랑·오른쪽 하늘색 크림 안내판) → plate_left / plate_neutral
#   (예비: 판_안내2종.png = 조아용 없는 크림 안내판, 초록 배경)
#   판_장애물3종.png (왼쪽부터 공사 표지판·위험 판·장비 이름판) → sign_top / plate_brown / plate_wood
#   python tools/make_plate.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
# (그림, [(출력, 게임에서 그리는 가로:세로 비율 — None 이면 그림 비율 그대로)])
JOBS = [# 갈림길 선택 판 — 조아용 크림 안내판 두 개(왼쪽 노랑 테두리 · 오른쪽 하늘색). 조아용이 초록이라 마젠타 배경
        ('판_조아용2종.png', [('plate_left.webp', None), ('plate_neutral.webp', None)], 'magenta'),
        ('판_장애물3종.png', [('sign_top.webp', None), ('plate_brown.webp', 4.0), ('plate_wood.webp', 1 / 0.24)]),
        ('늪.png', [('pit.webp', None)])]                 # 업무의 늪 — 눈 달린 진흙 웅덩이 (초록 배경)


def stretch(im, ratio):
    """가로로 늘린다 — 양 끝(모서리·볼트)은 그대로, 가운데 띠만 늘인다 (9-slice 가로판)."""
    w, h = im.size
    W = round(h * ratio)
    if W <= w: return im
    c = min(w // 3, round(h * 0.45))
    out = Image.new('RGBA', (W, h))
    out.paste(im.crop((0, 0, c, h)), (0, 0))
    out.paste(im.crop((w - c, 0, w, h)), (W - c, 0))
    out.paste(im.crop((c, 0, w - c, h)).resize((W - 2 * c, h), Image.LANCZOS), (c, 0))
    return out


def keyed(src, key='green'):
    """단색 배경 → (번짐 뺀 RGB float, 알파 0~1)"""
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if key == 'magenta':                                  # 마젠타가 얼마나 우세한가 (초록 캐릭터가 있을 때)
        mag = np.minimum(r, b) - g
        alpha = np.clip(1 - (mag - 110) / 90, 0, 1)
        spill = np.clip(mag, 0, None)                     # 가장자리 보라 번짐 제거(크림·노랑·하늘·초록은 mag<0 라 그대로)
        a[..., 0] -= spill; a[..., 2] -= spill
    else:
        green = g - np.maximum(r, b)                      # 초록이 얼마나 우세한가
        alpha = np.clip(1 - (green - 40) / 80, 0, 1)      # 40 이하는 불투명, 120 이상은 투명
        a[..., 1] = g - np.maximum(0, green)              # 테두리의 초록 번짐 제거
    return a, alpha


def make(src, outs, key='green'):
    a, alpha = keyed(src, key)
    n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > .5).astype(np.uint8))
    big = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:len(outs)]   # 큰 덩어리 = 판 (구석 ✦ 표시 등은 버림)
    assert len(big) == len(outs), '판 개수가 안 맞음'
    for k, (out, ratio) in zip(sorted(big, key=lambda i: st[i, 0]), outs):
        keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8))
        x, y, w, h = st[k, :4]
        rgba = np.dstack([a, alpha * keep * 255]).clip(0, 255).astype(np.uint8)[y:y + h, x:x + w]
        im = Image.fromarray(rgba, 'RGBA')
        if ratio: im = stretch(im, ratio)
        im = im.resize((560, round(560 * im.height / im.width)), Image.LANCZOS)
        path = os.path.join(HERE, '..', 'ui', out)
        im.save(path, 'WEBP', quality=90, method=6)
        print(out, im.size, '비율 h/w =', round(im.height / im.width, 3), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
  for src, outs, *key in JOBS:
    if os.path.exists(os.path.join(SRC_DIR, src)):
        make(os.path.join(SRC_DIR, src), outs, *key)
    else:
        print('없음(건너뜀):', src)
