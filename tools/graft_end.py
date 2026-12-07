# 엔딩 그림의 가짜 조아용을 진짜 용인시 조아용으로 통째로 바꾼다 → ui/end_art.webp
#   Gemini 는 공식 조아용을 못 그려서(매번 자기 식으로 다시 그림), 가짜는 지우고
#   용인런(조아용과 뛰어용)의 공식 3D 조아용 시트에서 '두 팔 번쩍 축하' 자세를 그대로 붙인다.
#   (머리만 바꿔 붙이는 방식은 이어 붙인 티가 나서 버림)
#   python tools/graft_end.py
import os
import cv2
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
END = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재\엔딩_3D.png'   # 2026-12-07 ㉘ 3D 엔딩(용인시청 앞). 옛 2D판: 엔딩_진짜조아용.png
SHEET = os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-3d-sprite-sheet-v1.png')
CELL = (740, 730, 1010, 1040)             # 시트 3줄 3칸: 두 팔 번쩍, 반짝이는 눈
FEET, CX, HGT = 704, 548, 366             # 발이 닿을 y · 가운데 x · 키 (엔딩 원본 좌표, 옆 직원과 비슷하게 → 지운 자리를 덮는다)
CROP = (176, 66, 1240, 712)               # 오른쪽 아래 제미나이 ✦ 를 빼고, 시청 꼭대기~발밑 그림자까지


def joayong():
    a = np.array(Image.open(SHEET).convert('RGBA'))[CELL[1]:CELL[3], CELL[0]:CELL[2]]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                      # 몸만 (둘레 반짝이 별은 엔딩 그림에 이미 있음)
    a[..., 3] = np.where(lab == i, a[..., 3], 0)
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    im = im.transpose(Image.FLIP_LEFT_RIGHT)                         # 꼬리를 왼쪽으로 → 지운 가짜 꼬리 자리를 덮는다
    return im.resize((round(im.width * HGT / im.height), HGT), Image.LANCZOS)


def fill(img, hole, skip, P=9, R=60):
    """구멍(hole)을 둘레에서 가장 닮은 9x9 조각을 한 조각씩 옮겨 메운다 (Criminisi 2004 단순판).
    유리창·바닥 타일처럼 무늬가 있는 곳은 cv2.inpaint 처럼 흐리게 번지지 않는다.
    skip: 메울 필요 없는 곳(진짜 조아용이 덮음) — 옮겨 올 조각으로도 쓰지 않는다."""
    h, k3 = P // 2, np.ones((3, 3), np.uint8)
    ys, xs = np.nonzero(hole)
    y0, x0 = max(ys.min() - R - P, 0), max(xs.min() - R - P, 0)
    y1, x1 = min(ys.max() + R + P, img.shape[0]), min(xs.max() + R + P, img.shape[1])
    im = img[y0:y1, x0:x1].astype(np.float32)
    todo = hole[y0:y1, x0:x1].copy(); known = ~(todo | skip[y0:y1, x0:x1])
    src = cv2.erode(known.astype(np.uint8), np.ones((P, P), np.uint8), borderValue=0) > 0   # 조각 전체가 원본인 자리
    conf = known.astype(np.float32)
    while todo.any():
        fy, fx = np.nonzero(todo & (cv2.dilate(known.astype(np.uint8), k3) > 0))
        if not len(fy): break
        C = cv2.boxFilter(conf, -1, (P, P))
        gr = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        ok = cv2.erode(known.astype(np.uint8), k3) > 0
        gx, gy = cv2.Sobel(gr, cv2.CV_32F, 1, 0) * ok, cv2.Sobel(gr, cv2.CV_32F, 0, 1) * ok
        kb = cv2.GaussianBlur(known.astype(np.float32), (5, 5), 0)
        nx, ny = cv2.Sobel(kb, cv2.CV_32F, 1, 0), cv2.Sobel(kb, cv2.CV_32F, 0, 1)
        mag = gx * gx + gy * gy
        best = -1
        for y, x in zip(fy, fx):                                     # 선(건물 모서리)이 구멍으로 들어오는 곳부터
            i = mag[y - h:y + h + 1, x - h:x + h + 1].argmax(); qy, qx = y - h + i // P, x - h + i % P
            d = abs(gx[qy, qx] * ny[y, x] - gy[qy, qx] * nx[y, x]) / (np.hypot(nx[y, x], ny[y, x]) + 1e-6) / 1020
            if C[y, x] * (d + 1e-3) > best: best, py, px = C[y, x] * (d + 1e-3), y, x
        cy0, cy1 = max(py - R, h), min(py + R + 1, im.shape[0] - h)
        cx0, cx1 = max(px - R, h), min(px + R + 1, im.shape[1] - h)
        win = np.lib.stride_tricks.sliding_window_view(im[cy0 - h:cy1 + h, cx0 - h:cx1 + h], (P, P), axis=(0, 1))
        tp = im[py - h:py + h + 1, px - h:px + h + 1].transpose(2, 0, 1)
        dd = (((win - tp) ** 2) * known[py - h:py + h + 1, px - h:px + h + 1]).sum(axis=(2, 3, 4))
        dd[~src[cy0:cy1, cx0:cx1]] = np.inf
        j = dd.argmin(); qy, qx = cy0 + j // dd.shape[1], cx0 + j % dd.shape[1]
        sub = todo[py - h:py + h + 1, px - h:px + h + 1].copy()
        im[py - h:py + h + 1, px - h:px + h + 1][sub] = im[qy - h:qy + h + 1, qx - h:qx + h + 1][sub]
        conf[py - h:py + h + 1, px - h:px + h + 1][sub] = C[py, px]
        known[py - h:py + h + 1, px - h:px + h + 1][sub] = True; todo[py - h:py + h + 1, px - h:px + h + 1][sub] = False
    out = img.copy(); out[y0:y1, x0:x1] = im.clip(0, 255).astype(np.uint8)
    return out


end = np.array(Image.open(END).convert('RGB'))
jy = joayong(); JX, JY = CX - jy.width // 2, FEET - jy.height
cover = np.zeros(end.shape[:2], np.uint8)
cover[JY:JY + jy.height, JX:JX + jy.width] = np.array(jy)[..., 3] > 250
cover = cv2.erode(cover, np.ones((5, 5), np.uint8)) > 0              # 진짜 조아용이 확실히 가리는 곳
# 1) 가짜 조아용 지우기: 초록 몸을 찾고, 그 바로 옆의 연노랑 배·어두운 외곽선·갈색 사슴뿔만 더한다
#    (해질녘 건물 유리창도 어둡고 갈색빛이라, 몸에서 먼 곳까지 잡으면 건물이 지워져 안개처럼 번졌다)
Y0, Y1, X0, X1 = 318, 718, 396, 692
s = end[Y0:Y1, X0:X1].astype(int); r, g, b = s[..., 0], s[..., 1], s[..., 2]
green = ((g > r + 12) & (g >= b)).astype(np.uint8)          # 파란 유리창(g>r 이지만 b가 더 큼)은 빼기
olive = (g > b + 25) & (r - g < 20) & (r < 170)                     # 그늘진 몸 테두리(올리브색) — 세로줄로 남았었다
near = cv2.dilate(green, np.ones((17, 17), np.uint8)) > 0
cream = (r > 225) & (g > 215) & (b > 150) & (r - b < 75)
dark = s.sum(2) < 200
fake = (green > 0) | ((cream | dark | olive) & near)
yy, xx = np.mgrid[Y0:Y1, X0:X1]
fake |= (r > g + 15) & (g > b + 5) & (r < 190) & (r > 60) & (yy < 405) & (xx > 480) & (xx < 660)   # 갈색 사슴뿔 두 개 자리만
m = np.zeros(end.shape[:2], np.uint8); m[Y0:Y1, X0:X1] = fake
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)))
m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
m = cv2.dilate(cv2.drawContours(np.zeros_like(m), cnt, -1, 1, -1), np.ones((13, 13), np.uint8))
for a, b_, c, d in [(612, 386, 652, 424), (604, 452, 668, 480), (640, 462, 688, 512)]:
    m[b_:d, a:c] = 1                                                 # 색으로 안 잡히는 오른쪽 귀 안쪽·수염 끝·든 손
woman = np.zeros(m.shape, bool); woman[:, 688:] = True; woman[398:458, 668:] = True   # 옆 직원(몸·흔드는 손)
m[woman] = 0                                                         # 지키고, 옮겨 올 조각으로도 안 쓴다(소매 남색이 번졌음)
end = fill(end, (m > 0) & ~cover, ((m > 0) & cover) | woman)
# 2) 진짜 조아용 + 발밑 그림자
im = Image.fromarray(end).convert('RGBA')
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sm = np.zeros((im.height, im.width), np.uint8)
cv2.ellipse(sm, (CX, FEET - 4), (round(jy.width * .42), 16), 0, 0, 360, 110, -1)
sh.putalpha(Image.fromarray(sm).filter(ImageFilter.GaussianBlur(7)))
im.alpha_composite(sh)
im.alpha_composite(jy, (JX, JY))
im.convert('RGB').save(os.path.join(os.environ.get('TEMP', '.'), 'end_graft_full.png'))
Image.fromarray(m * 255).save(os.path.join(os.environ.get('TEMP', '.'), 'end_graft_mask.png'))
out = im.convert('RGB').crop(CROP)
out = out.resize((720, round(out.height * 720 / out.width)), Image.LANCZOS)
out.save(os.path.join(HERE, '..', 'ui', 'end_art.webp'), 'WEBP', quality=88, method=6)
print('end_art', out.size, '조아용', jy.size)
