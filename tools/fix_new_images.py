# Gemini 가 새로 그린 그림 3장을 공공기관 교육자료로 쓸 수 있게 정리한다.
#   - 이수화면: 괘 없는 태극기(작게 보면 일장기처럼 보임) 천을 지우고 깃대만 남긴다
#   - 세 장 모두: 간판·라벨에 그려진 '가짜 한글' 획을 지워 빈 판으로 만든다
# 원본은 손대지 않고, 정리본을 새소재 폴더와 게임 bg/ 에 저장한다.
#   python tools/fix_new_images.py
import os

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
BG = os.path.join(HERE, '..', 'bg')


def strokes(img, box, darker=22):
    """box 안에서 판 바탕보다 어두운 획만 골라낸 마스크."""
    x0, y0, x1, y1 = box
    m = np.zeros(img.shape[:2], np.uint8)
    lum = img[y0:y1, x0:x1].astype(float).mean(2)
    m[y0:y1, x0:x1] = (lum < np.median(lum) - darker).astype(np.uint8)
    return cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=1)


def circles(img, box):
    """흰 깃발 천 안의 색깔 있는 원(빨강·파랑) 마스크."""
    x0, y0, x1, y1 = box
    m = np.zeros(img.shape[:2], np.uint8)
    p = img[y0:y1, x0:x1].astype(int)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    red = (r - g > 45) & (r - b > 30)
    blue = (b - r > 10) & (b > 90)
    m[y0:y1, x0:x1] = (red | blue).astype(np.uint8)
    return cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=1)


def flat(img, box, pad=2):
    """판 안쪽을 판 바탕색 하나로 칠한다 (글자 획을 지우면 번져서, 아예 빈 간판으로)."""
    x0, y0, x1, y1 = box
    region = img[y0:y1, x0:x1].reshape(-1, 3).astype(int)
    lum = region.mean(1)
    base = np.median(region[lum > np.percentile(lum, 60)], 0).astype(np.uint8)
    img[y0 + pad:y1 - pad, x0 + pad:x1 - pad] = base
    return np.zeros(img.shape[:2], np.uint8)          # 칠하기만 하고 메울 곳은 없음


def clean(name, masks):
    img = np.asarray(Image.open(os.path.join(SRC, name)).convert('RGB')).copy()
    m = np.zeros(img.shape[:2], np.uint8)
    for k in masks(img):
        m |= k
    out = cv2.inpaint(img, m, 3, cv2.INPAINT_TELEA)
    return Image.fromarray(out), int(m.sum())


def star(box):
    """제미나이 ✦ 표시: 마름모 모양으로 메운다."""
    def f(img):
        x0, y0, x1, y1 = box
        m = np.zeros(img.shape[:2], np.uint8)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        cv2.fillPoly(m, [np.array([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], np.int32)], 1)
        return cv2.dilate(m, np.ones((5, 5), np.uint8))
    return f


JOBS = [
    # 2026-12-03 깃발·간판 없이 다시 받은 그림. 오른쪽 아래 ✦ 만 지운다.
    ('Gemini_Generated_Image_aq4bm0aq4bm0aq4b.png', '그림_이수화면.png', 'edu_cert.webp',
     lambda im: [star((1228, 620, 1284, 676))(im)]),
    # (예전) 깃발 있는 그림 — 아래 이유로 흐리게만 썼다. 새 그림이 대신한다.
    ('Gemini_Generated_Image_h4wki5h4wki5h4wk.png', None, None,
     # 깃발·현판은 손으로 고치지 않는다. 세 번 시도해서 세 번 다 실패했다:
     #   천을 통째로 지우기 → 바로 옆 깃대까지 뭉개짐 / 원만 지우기 → 노을빛에 벽·깃대도 붉어서 같이 번짐
     #   현판을 한 색으로 칠하기 → 네모를 오려 붙인 티가 남
     # 대신 게임에서는 이 그림을 '흐리게 미리 처리한 배경'으로만 쓴다(BLUR 표). 깃발·간판은 알아볼 수 없고 노을만 남는다.
     lambda im: []),
    ('Gemini_Generated_Image_2inrrx2inrrx2inr.png', '그림_퀴즈배경.png', 'edu_quiz.webp',
     lambda im: [strokes(im, (432, 674, 457, 689), darker=30)]),                       # 휴지통 라벨
    ('Gemini_Generated_Image_9h6l4n9h6l4n9h6l.png', '그림_제안서표지.png', None,
     lambda im: [strokes(im, (393, 316, 428, 351))]),                                  # 청사 현판 획만 지움 (한 색 칠하기보다 자연스러웠다)
]

# 게임에 흐린 배경으로만 쓰는 그림: 절반 크기로 줄이고 흐림을 미리 입힌다.
# (화면에서 CSS blur 로 흐리게 하면 오래된 사무실 PC 에서 느려질 수 있다)
BLUR = {'edu_cert.webp': 2}   # 깃발 없는 새 그림이라 살짝만 (글자 뒤 배경이라 약간은 흐리게)

if __name__ == '__main__':
    from PIL import ImageFilter
    for src, out_name, game_name, masks in JOBS:
        im, n = clean(src, masks)
        if not out_name: continue
        if n:                    # 고친 게 없으면 '정리본'인 척 저장하지 않는다
            im.save(os.path.join(SRC, out_name))
        msg = f'{out_name:16} 지운 픽셀 {n}'
        if game_name:
            p = os.path.join(BG, game_name)
            if game_name in BLUR:
                im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(BLUR[game_name]))
            im.save(p, 'WEBP', quality=80, method=6)
            msg += f'  → bg/{game_name} {os.path.getsize(p)//1024}KB'
        print(msg)
