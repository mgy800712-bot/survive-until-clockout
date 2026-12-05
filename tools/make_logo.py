# 제목 로고 — Gemini 초록 배경 그림(새소재\로고.png) → 투명 배경 ui/logo.webp
#   글자 덩어리들(+ 곁의 반짝이·시계)만 남기고, 멀리 떨어진 ✦ 표시는 버린다.
#   python tools/make_logo.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재\로고.png'
OUT = os.path.join(HERE, '..', 'ui', 'logo.webp')

a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = g - np.maximum(r, b)                              # 초록이 얼마나 우세한가
alpha = np.clip(1 - (green - 40) / 80, 0, 1)
a[..., 1] = g - np.maximum(0, green)                      # 테두리 초록 번짐 제거
n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > .5).astype(np.uint8))
big = st[1:, cv2.CC_STAT_AREA].max()
keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > big * 0.05]   # 글자 덩어리
x0 = min(st[i, 0] for i in keep); y0 = min(st[i, 1] for i in keep)
x1 = max(st[i, 0] + st[i, 2] for i in keep); y1 = max(st[i, 1] + st[i, 3] for i in keep)
m = 30                                                    # 글자 곁(반짝이·시계)까지만
x0, y0, x1, y1 = max(0, x0 - m), max(0, y0 - m), x1 + m, y1 + m
im = Image.fromarray(np.dstack([a, alpha * 255]).clip(0, 255).astype(np.uint8)[y0:y1, x0:x1], 'RGBA')
im = im.crop(im.getbbox())
im = im.resize((1000, round(1000 * im.height / im.width)), Image.LANCZOS)
im.save(OUT, 'WEBP', quality=90, method=6)
print('logo.webp', im.size, '비율 h/w =', round(im.height / im.width, 3), os.path.getsize(OUT) // 1024, 'KB')
