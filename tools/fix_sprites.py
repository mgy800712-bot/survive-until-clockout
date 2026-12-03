# 달리는 캐릭터 그림(chars/r*.webp)의 결함을 고친다.
#   1) 왼쪽 위에 남은 그림판 번호("10", "1", "2") — 몸과 떨어진 작은 덩어리를 지운다
#   2) 머리 쪽에 뚫린 투명 구멍 — 주변 색으로 메우고 불투명하게 만든다
# 원본은 git 에 있으니 되돌리려면: git checkout -- chars/
#   python tools/fix_sprites.py
import glob
import os

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CHARS = os.path.join(HERE, '..', 'chars')


def _labels(al):
    """바깥과 이어지지 않은 투명 영역(구멍)에 번호를 매긴다. 가장자리 전체에서 바깥을 칠한다."""
    solid = (al > 120).astype(np.uint8)
    pad = np.pad(solid, 1) * 255
    m = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(pad, m, (0, 0), 128)
    holes = (pad[1:-1, 1:-1] == 0).astype(np.uint8)
    return cv2.connectedComponentsWithStats(holes, connectivity=4)[1]


def hole_candidates(al):
    lab = _labels(al)
    out = []
    for k in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) >= 6:
            out.append((k, int(xs.min()), int(ys.min()), int(np.ptp(xs) + 1), int(np.ptp(ys) + 1), len(ys)))
    return out


# 눈으로 확인하고 '진짜 구멍'으로 판정한 것만 (파일, 왼쪽 x, 위쪽 y)
HOLES_OK = {
    ('r09.webp', 36, 9),      # 여자 직원 이마 쪽 머리카락에 뚫린 구멍 (41px)
}


def fix(path):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).copy()
    al = a[:, :, 3]
    h, w = al.shape
    notes = []

    # 1) 번호 지우기: 위쪽 왼편에 있는, 몸통보다 훨씬 작은 덩어리
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 20).astype(np.uint8), connectivity=8)
    if n > 1:
        body = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        for k in range(1, n):
            if k == body:
                continue
            x, y, bw, bh, area = st[k]
            if y + bh <= h * 0.12 and x + bw <= w * 0.40 and area < st[body, cv2.CC_STAT_AREA] * 0.03:
                al[lab == k] = 0
                # 글자 테두리의 아주 옅은 픽셀(알파 20 이하)까지 지운다 — 처음엔 흐린 흔적이 남았다
                y0, y1, x0, x1 = max(0, y - 3), min(h, y + bh + 3), max(0, x - 3), min(w, x + bw + 3)
                box = al[y0:y1, x0:x1]
                box[box < 120] = 0
                notes.append(f'번호 지움({area}px)')

    # 2) 구멍 메우기 — 눈으로 확인한 그림에만 한다.
    #    처음엔 '윤곽 안쪽의 투명한 곳'을 전부 메웠더니, 팔을 들어 올린 자세에서
    #    팔과 머리 사이 빈 공간(900px 이 넘는)까지 채워 버렸다. 그래서 자동 판단은 후보 표시까지만.
    fill = np.zeros_like(al, dtype=np.uint8)
    for k, x, y, bw, bh, area in hole_candidates(al):
        if (os.path.basename(path), x, y) in HOLES_OK:
            fill[(_labels(al) == k)] = 1
            notes.append(f'구멍 메움({area}px)')
    if fill.any():
        grow = cv2.dilate(fill, np.ones((3, 3), np.uint8))
        rgb = cv2.inpaint(np.ascontiguousarray(a[:, :, :3]), grow, 3, cv2.INPAINT_TELEA)
        a[:, :, :3] = np.where(grow[:, :, None] == 1, rgb, a[:, :, :3])
        al[grow == 1] = np.maximum(al[grow == 1], 255)

    # 3) 흰 옷 비침 막기 — 배경을 지울 때 밝은 부분까지 반쯤 지워져, 흰 셔츠 사이로 길이 비쳐 보였다.
    #    몸 윤곽 안쪽(가장자리 2px 제외)의 반투명 픽셀을 불투명하게 만든다.
    #    발밑 15% 는 움직임 잔상이라 건드리지 않는다(불투명하게 하면 발에 흰 덩어리가 붙는다).
    body = (al > 20).astype(np.uint8)
    inner = cv2.erode(body, np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    inner[int(h * 0.85):, :] = False
    see = inner & (al > 60) & (al < 250)
    if see.any():
        al[see] = 255
        notes.append(f'비침 막음({int(see.sum())}px)')

    # 4) 흰 옷 메우기 — 흰 가운·흰 셔츠는 알파가 1~60 까지 지워져 거의 투명했다.
    #    배경색(연한 녹백색)과 옷 색이 같아 색으로는 구분이 안 되므로 '모양'으로 판단한다:
    #    윤곽을 닫고(closing) 바깥과 이어지지 않은 안쪽을 옷으로 본다.
    #    - 가장자리 2px 는 원래 알파 유지 (안 그러면 몸 둘레에 흰 테두리가 생긴다)
    #    - 위쪽 2/3 만 (아래는 다리와 움직임 잔상 — 잔상을 메우면 발치에 흰 덩어리가 생긴다)
    #    - 새로 드러나는 색은 압축 얼룩이 있어 5px 중간값으로 고르게
    m = cv2.morphologyEx((al > 8).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    pad = np.pad(m, 1) * 255
    ff = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(pad, ff, (0, 0), 128)
    filled = (pad[1:-1, 1:-1] != 128).astype(np.uint8)
    core = cv2.erode(filled, np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    core[int(h * 0.66):, :] = False
    new = core & (al < 250)
    if new.sum() > 30:
        smooth = cv2.medianBlur(np.ascontiguousarray(a[:, :, :3]).astype(np.uint8), 5)
        a[:, :, :3][new] = smooth[new]
        al[new] = 255
        notes.append(f'흰 옷 메움({int(new.sum())}px)')

    a[:, :, 3] = al
    if notes:
        Image.fromarray(a).save(path, 'WEBP', quality=92, method=6)
    return notes


if __name__ == '__main__':
    import sys
    if '--list' in sys.argv:                 # 구멍 후보만 출력 (고치지 않음)
        for p in sorted(glob.glob(os.path.join(CHARS, 'r*.webp'))):
            al = np.asarray(Image.open(p).convert('RGBA'))[:, :, 3]
            for k, x, y, bw, bh, area in hole_candidates(al):
                print(os.path.basename(p), f'x={x} y={y} {bw}x{bh} {area}px')
        raise SystemExit
    for p in sorted(glob.glob(os.path.join(CHARS, 'r*.webp'))):
        r = fix(p)
        print(os.path.basename(p), ', '.join(r) if r else '이상 없음')
