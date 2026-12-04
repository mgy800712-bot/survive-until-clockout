# 달리는 캐릭터(chars/r*.webp) 발밑에 남은 회색 그림자 조각을 지운다.
#   그림자 = 아래쪽 45% 안의 밝은 무채색 픽셀 덩어리 중, 위쪽 몸(흰 가운·셔츠)과 이어지지 않은 것
#   + 아래쪽의 반투명 얼룩(alpha<160) + 몸과 떨어진 작은 부스러기(60px 미만)
# 머리·모자 꼭대기가 원본 그림에서 납작하게 잘려 있다 → 꼭대기 몇 줄을 둥글게 깎아 돔처럼 보이게.
#   (잘린 부분을 되살릴 원본은 없다. 제대로 고치려면 그림을 다시 받아야 한다)
# 원본은 git 에 있다: git checkout -- chars/
#   python tools/fix_shadows.py
import glob, os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

def fix(p):
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    h = a.shape[0]; y0 = int(h * .55)
    rgb = a[..., :3].astype(int)
    grey = (rgb.mean(2) > 150) & (rgb.max(2) - rgb.min(2) < 30) & (a[..., 3] > 0)
    grey[:y0] = False
    n, lab = cv2.connectedComponents(grey.astype(np.uint8), connectivity=8)
    kill = np.zeros_like(grey)
    for k in range(1, n):
        m = lab == k
        if m[y0].any():                 # 위쪽 몸과 이어진 흰 옷자락은 둔다
            continue
        kill |= m
    faint = (a[..., 3] < 160); faint[:y0] = False
    kill |= faint
    before = int((a[..., 3] > 0).sum())
    a[kill, 3] = 0
    al = (a[..., 3] > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(al, connectivity=8)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 60:
            a[lab == k, 3] = 0
    xs = np.nonzero(a[0, :, 3] > 0)[0]
    if len(xs):                          # 꼭대기가 잘려 있으면 둥글게
        x0, x1 = xs[0], xs[-1]; cx = (x0 + x1) / 2; hw = (x1 - x0) / 2 + 1
        d = max(3, int(hw * .45))
        for y in range(d):
            w = hw * np.sqrt(1 - ((d - y) / (d + 1)) ** 2)
            xx = np.arange(a.shape[1])
            a[y, np.abs(xx - cx) > w, 3] = 0
    Image.fromarray(a).save(p, 'WEBP', lossless=True)
    return before - int((a[..., 3] > 0).sum())

if __name__ == '__main__':
    for p in sorted(glob.glob(os.path.join(HERE, '..', 'chars', 'r*.webp'))):
        print(os.path.basename(p), '지운 픽셀', fix(p))
