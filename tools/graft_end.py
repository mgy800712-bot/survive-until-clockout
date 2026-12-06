# 엔딩 그림의 조아용 머리를 진짜 용인시 조아용 머리(체크해용 그림)로 바꿔 붙인다 → ui/end_art.webp
#   Gemini 는 공식 조아용을 못 그려서(매번 자기 식으로 다시 그림) 몸만 쓰고 머리는 픽셀 그대로 옮긴다 (복사해용 graft-head.py 와 같은 방식)
#   1) 가짜 머리·뿔 자리를 지우고(뒤 하늘은 부드러운 그러데이션이라 메우기가 자연스럽다)
#   2) 몸의 연한 민트를 진짜 조아용 초록으로
#   3) 체크해용 머리(메모판·연필 걷어 냄)를 얹고 잘라 720px 로
#   python tools/graft_end.py
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
END = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재\엔딩_진짜조아용.png'
REAL = r'C:\Users\mgy80\Desktop\용인프로그램\CheckHaeyong\src\CheckHaeyong\Images\joayong-a.png'
CX, CHIN, FACE_W = 405, 458, 200          # 머리 가운데 x · 입선이 놓일 y · 귀 끝~귀 끝 폭 (엔딩 원본 좌표)
CROP = (205, 120, 1240, 748)              # 왼쪽 흐린 얼룩·✦ 잘라 내기 (전과 같음)

def real_head():
    a = np.array(Image.open(REAL).convert('RGBA'))[:500]
    h, w = a.shape[:2]
    a[400:, :175] = 0; a[400:, 718:] = 0                              # 연필·메모판 모서리
    for x in range(175, 718):                                         # 입선(메모판 윗줄) 아래 메모판 크림은 지운다 — 송곳니(흰색+외곽선)는 남는다
        col = a[:, x]
        dark = np.nonzero((col[380:, :3].sum(1) < 200) & (col[380:, 3] > 128))[0]
        if len(dark):
            y = 380 + dark[0] + 6
            cream = (np.abs(col[y:, :3].astype(int) - (252, 244, 234)).sum(1) < 30)
            col[y:, 3] = np.where(cream, 0, col[y:, 3])
    a[478:] = 0                                                       # 송곳니 아래는 전부
    im = Image.fromarray(a); return im.crop(im.getbbox())

end = np.array(Image.open(END).convert('RGB'))
# 1) 가짜 머리·뿔 지우기
m = np.zeros(end.shape[:2], np.uint8)
cv2.ellipse(m, (CX, 352), (118, 108), 0, 0, 360, 1, -1)
cv2.rectangle(m, (322, 248), (490, 340), 1, -1)
end = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(end, cv2.COLOR_RGB2BGR), m, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
# 2) 몸(팔·꼬리·다리) 민트 → 진짜 조아용 초록 (조아용 둘레 상자 안에서만)
box = end[250:715, 205:550].astype(int)
r, g, b = box[..., 0], box[..., 1], box[..., 2]
mint = (g > r + 25) & (g > b + 10) & (g > 120)
box[mint] += np.array([129 - 157, 195 - 208, 166 - 175])
end[250:715, 205:550] = box.clip(0, 255)
# 3) 진짜 머리 얹기
head = real_head()
k = FACE_W / 530                                                      # 체크해용 머리 귀 끝~귀 끝 ≈ 530px
head = head.resize((round(head.width * k), round(head.height * k)), Image.LANCZOS)
im = Image.fromarray(end).convert('RGBA')
im.alpha_composite(head, (CX - head.width // 2, CHIN - head.height + round(30 * k)))
out = im.convert('RGB').crop(CROP)
out = out.resize((720, round(out.height * 720 / out.width)), Image.LANCZOS)
out.save(os.path.join(HERE, '..', 'ui', 'end_art.webp'), 'WEBP', quality=88, method=6)
im.convert('RGB').save(os.path.join(os.environ.get('TEMP', '.'), 'end_graft_full.png'))
print('end_art', out.size)
