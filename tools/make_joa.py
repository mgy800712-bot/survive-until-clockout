# 선택 판 위 조아용 — 용인런 공식 3D 조아용 시트(투명 배경, 3줄×4칸)에서 서로 다른 자세 두 마리 → ui/joa_L.webp · joa_R.webp
#   joa_L : 3줄 3칸 — 정면, 두 팔 번쩍 반짝눈
#   joa_R : 2줄 3칸 — 한 팔 번쩍 뛰어오름, 좌우로 뒤집어 왼쪽(가운데)을 봄
#   python tools/make_joa.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET3D = np.asarray(Image.open(os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-3d-sprite-sheet-v1.png')).convert('RGBA'))
for (x0, y0, x1, y1), flip, out in (((724, 724, 1086, 1086), False, 'joa_L.webp'), ((724, 362, 1086, 724), True, 'joa_R.webp')):
    a = SHEET3D[y0:y1, x0:x1].copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                     # 몸만 (반짝이 별·먼지는 버림)
    a[..., 3] *= lab == i
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((200, round(im.height * 200 / im.width)), Image.LANCZOS)
    im.save(os.path.join(HERE, '..', 'ui', out), 'WEBP', quality=90, method=6)
    print(out, im.size)

# 보스 통과 축하 조아용 5종 — 설정화(용인런\Assets\joayong-character-turnaround.png) 「승리/축하」 줄 5칸 → ui/joa_s0~s4.webp
#   연한 배경은 바깥에서부터 지운다(굵은 외곽선이 안쪽을 막아 줌). 반짝이·하트 같은 떨어진 조각은 버린다.
#   ponytail: 원본이 한 마리 130px 남짓이라 크게 띄우면 살짝 흐림 — 엄지척 고해상 그림(⑳)을 받으면 이 파일들만 바꿀 것
sheet = np.asarray(Image.open(os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-character-turnaround.png')).convert('RGB'))
CELLS = [(32, 198), (203, 367), (372, 535), (540, 701), (706, 867)]    # 칸 테두리선 안쪽. 뿔 끝이 칸 위 테두리를 넘어가 y 998 부터(바닥 점선 위 1126 까지)
for k, (x0, x1) in enumerate(CELLS):
    c = sheet[998:1127, x0:x1].astype(np.int16)
    bg = np.median(c[:, -4:], 1)[:, None]                              # 줄마다 배경색(제목 띠·테두리선·칸 바탕이 다름) — 오른쪽 끝에서 잰다(01칸 왼쪽 위엔 제목 글자)
    fg = (np.abs(c - bg).sum(2) >= 45).astype(np.uint8)                # 연한 배경색은 어디 있든 지운다(뿔 사이 틈 포함). 뿔 베이지·배·눈은 남는다
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(fg, np.ones((3, 3), np.uint8)))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                        # 몸통(수염·뿔 포함)만, 반짝이·하트는 버림
    m = (lab == i) & fg.astype(bool)
    ys, xs = np.nonzero(m)
    y0, y1, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([sheet[998 + y0:998 + y1, x0 + xa:x0 + xb], m[y0:y1, xa:xb] * 255]).astype(np.uint8)
    Image.fromarray(rgba).save(os.path.join(HERE, '..', 'ui', f'joa_s{k}.webp'), 'WEBP', quality=92, method=6)
    print(f'joa_s{k}.webp', rgba.shape[1::-1])

# 조연 3종 — 용인런 3D 시트(투명, 4×3)에서 한 칸씩 → ui/ch_*.webp (반디·윤후는 3줄 3칸 '성공', 포은은 3줄 2칸 — '성공'은 손에 불꽃이라 화재 교육과 어긋남)
#   반디(반도체 용): 장비 강화 · 윤후 장군(처인성): 보스 직전 대응 안내 · 포은 선비: 이해도 퀴즈 진행
#   칸 가장자리에 걸친 옆 칸 조각·작은 반짝이는 버리고, 들고 있는 활·불꽃처럼 떨어진 큰 조각은 남긴다.
for name, col, out in (('bandi', 2, 'ch_bandi.webp'), ('yunhu-general', 2, 'ch_yunhu.webp'), ('poeun-scholar', 1, 'ch_poeun.webp')):
    im = np.asarray(Image.open(os.path.join(HERE, '..', '..', '용인런', 'Assets', f'{name}-3d-sprite-sheet-v1.png')).convert('RGBA'))
    ch, cw = im.shape[0] // 3, im.shape[1] // 4
    a = im[2 * ch:3 * ch, col * cw:(col + 1) * cw].copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8))
    big = st[1:, cv2.CC_STAT_AREA].max()
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= big * .03
            and (st[i, cv2.CC_STAT_AREA] == big or (st[i, 0] > 0 and st[i, 0] + st[i, 2] < cw))]
    a[..., 3] *= np.isin(lab, keep)
    c = Image.fromarray(a); c = c.crop(c.getbbox())
    c = c.resize((round(c.width * 260 / c.height), 260), Image.LANCZOS)
    c.save(os.path.join(HERE, '..', 'ui', out), 'WEBP', quality=90, method=6)
    print(out, c.size, '조각', len(keep))
