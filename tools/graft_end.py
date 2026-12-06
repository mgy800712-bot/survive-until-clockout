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
END = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재\엔딩_진짜조아용.png'
SHEET = os.path.join(HERE, '..', '..', '용인런', 'Assets', 'joayong-3d-sprite-sheet-v1.png')
CELL = (740, 730, 1010, 1040)             # 시트 3줄 3칸: 두 팔 번쩍, 반짝이는 눈
FEET, CX, HGT = 700, 372, 380             # 발이 닿을 y · 가운데 x · 키 (엔딩 원본 좌표, 사람 키와 비슷하게)
CROP = (205, 120, 1240, 748)              # 왼쪽 흐린 얼룩·✦ 잘라 내기 (전과 같음)


def joayong():
    a = np.array(Image.open(SHEET).convert('RGBA'))[CELL[1]:CELL[3], CELL[0]:CELL[2]]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8))
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])                      # 몸만 (둘레 반짝이 별은 엔딩 그림에 이미 있음)
    a[..., 3] = np.where(lab == i, a[..., 3], 0)
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    im = im.transpose(Image.FLIP_LEFT_RIGHT)                         # 꼬리를 왼쪽으로 → 지운 가짜 꼬리 자리를 덮는다
    return im.resize((round(im.width * HGT / im.height), HGT), Image.LANCZOS)


end = np.array(Image.open(END).convert('RGB'))
# 1) 가짜 조아용 지우기: 초록·연노랑 배·베이지 뿔·외곽선이 있는 자리를 찾아 넓힌 뒤 둘레 색으로 메운다
box = (slice(240, 712), slice(208, 548))
s = end[box].astype(int); r, g, b = s[..., 0], s[..., 1], s[..., 2]
fake = ((g > r + 12) | ((r > 225) & (g > 215) & (b > 150) & (r - b < 75)) | (s.sum(2) < 200))
m = np.zeros(end.shape[:2], np.uint8); m[box] = fake
m[240:712, 528:548] = (g > r + 12)[:, 320:340]                       # 옆 사람(정장 여성 손) 쪽은 초록(가짜 손)만
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)))
m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
m = cv2.dilate(cv2.drawContours(np.zeros_like(m), cnt, -1, 1, -1), np.ones((13, 13), np.uint8))
end = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(end, cv2.COLOR_RGB2BGR), m, 12, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
# 2) 진짜 조아용 + 발밑 그림자
im = Image.fromarray(end).convert('RGBA')
jy = joayong()
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sm = np.zeros((im.height, im.width), np.uint8)
cv2.ellipse(sm, (CX, FEET - 4), (round(jy.width * .42), 16), 0, 0, 360, 110, -1)
sh.putalpha(Image.fromarray(sm).filter(ImageFilter.GaussianBlur(7)))
im.alpha_composite(sh)
im.alpha_composite(jy, (CX - jy.width // 2, FEET - jy.height))
im.convert('RGB').save(os.path.join(os.environ.get('TEMP', '.'), 'end_graft_full.png'))
out = im.convert('RGB').crop(CROP)
out = out.resize((720, round(out.height * 720 / out.width)), Image.LANCZOS)
out.save(os.path.join(HERE, '..', 'ui', 'end_art.webp'), 'WEBP', quality=88, method=6)
print('end_art', out.size, '조아용', jy.size)
