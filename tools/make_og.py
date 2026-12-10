# 카톡·문자 링크 미리보기 카드(1200×630 JPG): 왼쪽 로고·수상·소개, 오른쪽 첫 화면 그림(용인시청·직원들)
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(__file__), '..')
W, H = 1200, 630
F = lambda sz, b=True: ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf' if b else r'C:\Windows\Fonts\malgun.ttf', sz)
card = Image.new('RGB', (W, H), '#0b1830')
bg = Image.open(os.path.join(R, 'bg', 'title_bg.webp')).convert('RGB')
pw = 500; bg = bg.resize((pw, round(bg.height * pw / bg.width)), Image.LANCZOS)      # 768×1376 → 500×896
top = 250; card.paste(bg.crop((0, top, pw, top + H)), (W - pw, 0))                     # 시청 아래쪽 ~ 달리는 직원들
fade = Image.new('L', (W, H), 0); d = ImageDraw.Draw(fade)                              # 그림 왼쪽 끝을 남색으로 녹인다
for x in range(180): d.line([(W - pw + x, 0), (W - pw + x, H)], fill=255 - round(255 * x / 180))
d.rectangle([0, 0, W - pw, H], fill=255)
card.paste(Image.new('RGB', (W, H), '#0b1830'), (0, 0), fade)
dr = ImageDraw.Draw(card)
pill = '2026 공무원연금공단 AI 재해예방 공모전 최우수상 원작'; f = F(25)
tw = dr.textlength(pill, font=f); dr.rounded_rectangle([60, 70, 60 + tw + 44, 70 + 50], 25, fill='#ffd65a')
dr.text((82, 95), pill, font=f, fill='#3a2400', anchor='lm')
logo = Image.open(os.path.join(R, 'ui', 'logo.webp')).convert('RGBA'); lw = 640
logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS); card.paste(logo, (52, 165), logo)
dr.text((62, 340), '용인특례시 직원 안전교육 게임', font=F(46), fill='#ffffff')
dr.text((62, 410), '출근부터 퇴근까지, 위험한 순간을 직접 골라 봅니다', font=F(28, False), fill='#cfe9f7')
dr.text((62, 520), '설치 없이 폰에서 바로 · 약 10분 · 이수 확인서', font=F(28), fill='#7af0ff')
out = os.path.join(R, 'ui', 'og.jpg'); card.save(out, quality=86, optimize=True, progressive=True)
print(out, os.path.getsize(out) // 1024, 'KB')
