# 스테이지 배경 — Gemini 세로 그림 → bg/*.webp (768×1365)
#   게임은 모든 배경의 길이 '그림 높이 35.2% 지점(소실점)'에서 모이고 맨 아랫줄에서 가로를 꽉 채운다고 보고 길을 깐다(index.html hzf .352, ew .50).
#   Gemini 그림은 소실점이 더 아래(40~50%)에 있어서, 위를 잘라 소실점을 35.2%로 맞추고
#   늘리는 대신 양옆을 잘라 비율을 맞춘다(사람·건물이 길쭉해지지 않고, 길이 화면 폭을 더 채운다).
#   python tools/make_bg.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
HZF, OW, OH = 0.352, 768, 1365
# (그림, 출력, 그림 속 소실점 y(픽셀) — None 이면 자르지 않고 그대로, 지울 ✦ 상자, 소실점 x — 없으면 가운데)
#   소실점은 길 가장자리 선들의 교점 중앙값으로 쟀다 (Hough 직선).
STAR = (618, 1226, 678, 1286)
HZ_JOB = {'0_commute.webp': .55}   # 출근길: 지평선을 화면 55%로 내려 용인시청이 상태창·안내창 아래로 다 보이게 (게임 TH[0].hzf 와 같게)
JOBS = [('배경_출근길.png', '0_commute.webp', 561, STAR),
        ('배경_청사정문.png', '0b_gate_in.webp', 590, STAR),       # 광장 끝 유리문
        ('배경_사무실.png', '1_office.webp', 553, STAR),
        ('배경_민원실.png', '2_civil.webp', 548, STAR),
        ('배경_현장.png', '3_field.webp', 564, STAR),
        ('배경_동료신호.png', '4_peer.webp', 540, STAR, 405),     # ㉔ 유리 회의실 + 야근 사무실 (옛 휴게실 4_lounge 대체)
        ('배경_퇴근길.png', '6_home.webp', 680, STAR, 369),
        ('배경_대피.png', '5_evac.webp', 692, (618, 1226, 678, 1286)),
        ('배경_퇴근정문.png', '5b_gate_out.webp', 674, (618, 1226, 678, 1286)),
        ('배경_첫화면.png', 'title_bg.webp', None, None)]     # 첫 화면(글자 없는 배경, 768×1376). ✦가 다리 외곽선 위라 지우면 더 번져서 둔다

for src, out, vp, star, *vx in JOBS:
    p = os.path.join(SRC_DIR, src)
    if not os.path.exists(p):
        print('없음(건너뜀):', src); continue
    img = cv2.cvtColor(np.asarray(Image.open(p).convert('RGB')), cv2.COLOR_RGB2BGR)
    if star:                                              # ✦ 표시: 마름모로 메운다
        x0, y0, x1, y1 = star
        m = np.zeros(img.shape[:2], np.uint8)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        cv2.fillPoly(m, [np.array([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], np.int32)], 1)
        img = cv2.inpaint(img, cv2.dilate(m, np.ones((5, 5), np.uint8)), 3, cv2.INPAINT_TELEA)
    h, w = img.shape[:2]
    hzf = HZ_JOB.get(out, HZF)
    top = 0 if vp is None else max(0, round((vp - hzf * h) / (1 - hzf)))   # (vp-top)/(h-top) = hzf
    bot = h if vp is None or vp / h >= hzf else round(vp / hzf)            # 지평선을 더 내리려면 아래(가까운 길)를 잘라 낸다
    cw = min(w, round((bot - top) * OW / OH))                              # 남은 높이에 맞는 폭
    x0 = min(max(0, round((vx[0] if vx else w / 2) - cw / 2)), w - cw)     # 소실점을 가운데로
    im = Image.fromarray(cv2.cvtColor(img[top:bot, x0:x0 + cw], cv2.COLOR_BGR2RGB))
    if vp is not None: im = im.resize((OW, OH), Image.LANCZOS)
    path = os.path.join(HERE, '..', 'bg', out)
    im.save(path, 'WEBP', quality=86, method=6)
    print(out, '위', top, 'px · 양옆', w - cw, 'px 잘라냄', os.path.getsize(path) // 1024, 'KB')
