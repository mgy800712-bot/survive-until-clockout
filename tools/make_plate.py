# 판 그림 — Gemini 초록 배경 그림 → 투명 배경 ui/*.webp
#   판_칩화살표.png (마젠타 배경, 반도체 칩 + 화살표 유리판 · 왼쪽 호박색 ←, 오른쪽 하늘색 →) → plate_left / plate_neutral
#   (예비: 판_조아용2종.png = 조아용 크림 판 'magenta', 판_칩.png·판_화살표.png = 비교용 'glass', 판_안내2종.png = 크림 판 초록 배경)
#   판_장애물3종.png (왼쪽부터 공사 표지판·위험 판·장비 이름판) → sign_top / plate_brown / plate_wood
#   python tools/make_plate.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
# (그림, [(출력, 게임에서 그리는 가로:세로 비율 — None 이면 그림 비율 그대로)])
JOBS = [# 갈림길 선택 판 — 가운데가 비친 유리(뒤 배경이 보임), 글자는 게임이 흰색으로 얹는다
        ('판_칩화살표.png', [('plate_left.webp', None), ('plate_neutral.webp', None)], 'glass'),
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
    elif key == 'glass':                                  # 유리판: 마젠타와 섞인 만큼 반투명 → 안쪽 반사광이 비쳐 보인다
        M = np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), 0)   # 실제 배경색(가장자리 중앙값)
        mag = np.minimum(r, b) - g
        alpha = np.clip((1 - mag / (min(M[0], M[2]) - M[1]) - .05) / .95, 0, 1)
        al = np.maximum(alpha, 1e-3)[..., None]
        a[:] = (a - (1 - al) * M) / al                    # 섞인 배경색을 빼서 원래 색을 되살린다
    else:
        green = g - np.maximum(r, b)                      # 초록이 얼마나 우세한가
        alpha = np.clip(1 - (green - 40) / 80, 0, 1)      # 40 이하는 불투명, 120 이상은 투명
        a[..., 1] = g - np.maximum(0, green)              # 테두리의 초록 번짐 제거
    return a, alpha


GLASS = np.array([12, 24, 42], np.float32), .55          # 유리판 안쪽: 어두운 남색 반투명(흰 글자가 읽히게)


def make(src, outs, key='green', out_dir=None):
    a, alpha = keyed(src, key)
    solid = (alpha > .5).astype(np.uint8)
    if key == 'glass': solid = cv2.dilate(solid, np.ones((9, 9), np.uint8))   # 살짝 떨어진 핀도 판에 붙인다
    n, lab, st, _ = cv2.connectedComponentsWithStats(solid)
    big = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:len(outs)]   # 큰 덩어리 = 판 (구석 ✦ 표시 등은 버림)
    assert len(big) == len(outs), '판 개수가 안 맞음'
    for k, (out, ratio) in zip(sorted(big, key=lambda i: st[i, 0]), outs):
        keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8))
        x, y, w, h = st[k, :4]
        if key == 'glass':                                # 테두리 안(가장 큰 구멍)을 판에 넣고 어두운 유리를 깐다
            ff = keep.copy(); cv2.floodFill(ff, None, (0, 0), 1)
            m, hl, hs, _ = cv2.connectedComponentsWithStats((ff == 0).astype(np.uint8))
            inner = hl == 1 + np.argmax(hs[1:, cv2.CC_STAT_AREA])
            keep = keep | (ff == 0)
            ga = GLASS[1] * (1 - alpha[inner])
            a[inner] = (a[inner] * alpha[inner, None] + GLASS[0] * ga[:, None]) / (alpha[inner] + ga)[:, None]
            alpha[inner] += ga
            ix, iy, iw, ih = hs[1 + np.argmax(hs[1:, cv2.CC_STAT_AREA]), :4]
            print('  글자 자리(판 기준 가운데 x, y):', round((ix + iw / 2 - x) / w, 3), round((iy + ih / 2 - y) / h, 3))
        rgba = np.dstack([a, alpha * keep * 255]).clip(0, 255).astype(np.uint8)[y:y + h, x:x + w]
        im = Image.fromarray(rgba, 'RGBA')
        if ratio: im = stretch(im, ratio)
        im = im.resize((560, round(560 * im.height / im.width)), Image.LANCZOS)
        path = os.path.join(out_dir or os.path.join(HERE, '..', 'ui'), out)
        im.save(path, 'WEBP', quality=90, method=6)
        print(out, im.size, '비율 h/w =', round(im.height / im.width, 3), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
  for src, outs, *key in JOBS:
    if os.path.exists(os.path.join(SRC_DIR, src)):
        make(os.path.join(SRC_DIR, src), outs, *key)
    else:
        print('없음(건너뜀):', src)
