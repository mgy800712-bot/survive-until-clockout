# 선택 판 위·아래 조아용 얼굴 — 용인런 웃음 표정 줄그림(이미 투명 배경, 160px 칸 6개)에서 칸을 잘라 ui/joa_*.webp
#   joa_top : 01 이 하나 보이게 웃는 얼굴 (판 윗테에 턱을 걸침)
#   joa_bot : 04 입 크게 벌린 웃음 (판 아랫테 유리 속 작은 얼굴)
#   python tools/make_joa.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-laugh-atlas.png')

atlas = np.asarray(Image.open(SRC).convert('RGBA'))
for cell, out in ((0, 'joa_top.webp'), (3, 'joa_bot.webp')):
    a = atlas[:, cell * 160:(cell + 1) * 160]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                     # 칸 번호 글자 부스러기는 버리고 얼굴만
    x, y, w, h = st[i, :4]
    b = a[y:y + h, x:x + w].copy(); b[..., 3] *= lab[y:y + h, x:x + w] == i
    Image.fromarray(b).save(os.path.join(HERE, '..', 'ui', out), 'WEBP', quality=90, method=6)
    print(out, b.shape[1::-1])
