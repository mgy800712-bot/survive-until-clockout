# 선택 판 위 조아용 얼굴 — 용인런 웃음 표정 줄그림(이미 투명 배경, 160px 칸 6개)에서 칸을 잘라 ui/joa_*.webp
#   joa_top : 01 이 하나 보이게 웃는 얼굴 (판 윗테에 턱을 걸침)
#   python tools/make_joa.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-laugh-atlas.png')

atlas = np.asarray(Image.open(SRC).convert('RGBA'))
for cell, out in ((0, 'joa_top.webp'),):
    a = atlas[:, cell * 160:(cell + 1) * 160]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                     # 칸 번호 글자 부스러기는 버리고 얼굴만
    x, y, w, h = st[i, :4]
    b = a[y:y + h, x:x + w].copy(); b[..., 3] *= lab[y:y + h, x:x + w] == i
    Image.fromarray(b).save(os.path.join(HERE, '..', 'ui', out), 'WEBP', quality=90, method=6)
    print(out, b.shape[1::-1])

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
