# 배경 그림의 가짜 글자를 지운다. (원본은 git 에 있다: git checkout -- bg/)
#   - 4_lounge: '휴게실' 간판 아래 엉터리 영어 'Rort Stos'
#   - 0_commute: 청사 정부 상징 위 알아볼 수 없는 글자
# 둘 다 색이 고른 작은 판이라, 판에서 글자가 아닌 픽셀의 색으로 칠하면 깨끗하다.
# (노을빛 벽 위 깃발처럼 바탕이 고르지 않은 곳은 이 방법이 안 통했다)
#   python tools/fix_bg_text.py
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(HERE, '..', 'bg')

# (파일, 칠할 상자(원본 좌표), 바탕을 고르는 기준: 'dark' 판이 어두움 / 'light' 판이 밝음)
JOBS = [
    ('4_lounge.webp', (33, 600, 69, 610), 'dark'),
    ('0_commute.webp', (352, 143, 412, 157), 'light'),
]


def fix(name, box, base):
    p = os.path.join(BG, name)
    a = np.asarray(Image.open(p).convert('RGB')).copy()
    x0, y0, x1, y1 = box
    reg = a[y0:y1, x0:x1].reshape(-1, 3).astype(int)
    lum = reg.mean(1)
    if base == 'dark':
        pick = reg[lum < np.percentile(lum, 40)]
    else:   # 밝은 판: 글자 주변 번진 회색까지 섞이면 판보다 어두워진다(실제로 회색 띠가 보였다) → 가장 밝은 쪽
        pick = reg[lum > np.percentile(lum, 85)]
    a[y0:y1, x0:x1] = np.median(pick, 0).astype(np.uint8)
    im = Image.fromarray(a)
    if base == 'light':     # 원래 흐릿한 그림이라, 칠한 네모의 가장자리를 살짝 번지게 해 티 나지 않게
        from PIL import ImageFilter
        b = (x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(1.3)), b[:2])
    im.save(p, 'WEBP', quality=90, method=6)
    return p


if __name__ == '__main__':
    for name, box, base in JOBS:
        fix(name, box, base)
        print('고침:', name, box)
