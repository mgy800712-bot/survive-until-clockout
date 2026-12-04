# 상태 바 아이콘 4종 — Gemini 마젠타 배경 한 장(왼쪽부터 하트·팔·조끼·악수) → 투명 배경 ui/ic_*.webp
#   python tools/make_icons.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재\아이콘_4종.png'
OUTS = ['ic_h.webp', 'ic_p.webp', 'ic_s.webp', 'ic_t.webp']
SIZE = 128

a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mag = np.minimum(r, b) - g                              # 마젠타가 얼마나 우세한가
alpha = np.clip(1 - (mag - 110) / 90, 0, 1)             # 110 이하는 불투명, 200 이상은 투명
n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > .5).astype(np.uint8))
big = sorted(range(1, n), key=lambda i: -st[i, cv2.CC_STAT_AREA])[:4]   # 큰 덩어리 4개 = 아이콘 (✦ 표시는 버림)
assert len(big) == 4 and min(st[i, cv2.CC_STAT_AREA] for i in big) > st[big[0], cv2.CC_STAT_AREA] / 4, '아이콘 4개를 못 찾음'
spill = np.clip(mag, 0, None) * (1 - alpha)              # 반투명 가장자리의 분홍 번짐 → 초록 채널로 메움
a[..., 0] -= spill; a[..., 2] -= spill
for k, out in zip(sorted(big, key=lambda i: st[i, 0]), OUTS):
    keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8))
    x, y, w, h = st[k, :4]; p = 4
    x0, y0 = max(0, x - p), max(0, y - p)
    rgba = np.dstack([a, alpha * keep * 255]).clip(0, 255).astype(np.uint8)[y0:y + h + p, x0:x + w + p]
    im = Image.fromarray(rgba, 'RGBA')
    im.thumbnail((SIZE, SIZE), Image.LANCZOS)
    sq = Image.new('RGBA', (SIZE, SIZE)); sq.paste(im, ((SIZE - im.width) // 2, (SIZE - im.height) // 2))
    path = os.path.join(HERE, '..', 'ui', out)
    sq.save(path, 'WEBP', quality=92, method=6)
    print(out, im.size, os.path.getsize(path) // 1024, 'KB')
