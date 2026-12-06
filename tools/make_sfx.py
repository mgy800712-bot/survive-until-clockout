# 퇴근까지 살아남기 — 효과음 8종을 직접 합성한다.
# Gemini 음악 생성기는 1초 안팎의 짧은 효과음을 만들지 못해서, numpy 로 소리를 만든다.
# 실행하면 바탕화면 '퇴근까지살아남기_새소재' 폴더에 효과음_*.wav 가 생긴다.
#   python tools/make_sfx.py
import os
import wave
import numpy as np

SR = 44100
OUT = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
rng = np.random.default_rng(7)          # 매번 같은 소리가 나오게 고정


# ── 재료 ──────────────────────────────────────────────────────────
def tt(d):
    return np.arange(int(SR * d)) / SR


def canvas(d):
    return np.zeros(int(SR * d))


def place(buf, y, at, head=.0015, tail=.02):
    """소리 조각을 붙인다. 조각마다 끝을 부드럽게 줄인다.
    (처음엔 이걸 안 해서 음이 끝나는 자리마다 '틱' 잡음이 났다)"""
    y = y.copy()
    a = min(len(y), int(head * SR))
    if a:
        y[:a] *= np.linspace(0, 1, a)
    b = min(len(y), int(tail * SR))
    if b:
        y[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    i = int(at * SR)
    n = min(len(y), len(buf) - i)
    buf[i:i + n] += y[:n]


def bell(f, d, tau=0.3, amp=1.0, parts=((1, 1), (2, .32), (3, .14), (4.2, .07), (5.4, .035))):
    """맑은 종소리. 높은 배음일수록 빨리 사라진다."""
    x = tt(d)
    y = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x / (tau / (1 + .7 * (m - 1))))
            for m, a in parts)
    return amp * y * np.minimum(1, x / .003)


def saw(f, d, top=7000):
    """배음을 직접 더한 톱니파(금관 소리 재료). 위쪽 배음을 잘라 거칠지 않게."""
    x = tt(d)
    K = max(1, int(top // f))
    return sum(np.sin(2 * np.pi * f * k * x) / k for k in range(1, K + 1))


def glide(f0, f1, d, curve=3.0):
    """f0 에서 f1 으로 미끄러지는 사인파 (북·팝 소리)."""
    x = tt(d)
    f = f1 + (f0 - f1) * np.exp(-curve * x / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def noise(d):
    return rng.standard_normal(int(SR * d))


def band(y, lo=None, hi=None, order=4):
    """주파수 영역에서 깎는 간단한 필터."""
    Y = np.fft.rfft(y)
    f = np.fft.rfftfreq(len(y), 1 / SR)
    H = np.ones_like(f)
    if hi:
        H /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        H /= np.sqrt(1 + (lo / np.maximum(f, 1)) ** (2 * order))
    return np.fft.irfft(Y * H, len(y))


def sweep_band(y, f_lo, f_hi, width=1.6, frame=1024):
    """시간에 따라 통과 대역이 f_lo → f_hi 로 올라가는 필터 (쉬익 소리)."""
    hop = frame // 2
    win = np.hanning(frame)
    out = np.zeros(len(y) + frame)
    n = (len(y) - frame) // hop + 1
    f = np.fft.rfftfreq(frame, 1 / SR)
    for i in range(n):
        p = i / max(1, n - 1)
        c = f_lo * (f_hi / f_lo) ** p
        H = np.exp(-0.5 * (np.log(np.maximum(f, 1) / c) / np.log(width)) ** 2)
        seg = y[i * hop:i * hop + frame] * win
        out[i * hop:i * hop + frame] += np.fft.irfft(np.fft.rfft(seg) * H, frame) * win
    return out[:len(y)]


def finish(y, peak_db, fade_out=.03):
    """시작·끝 딸깍임을 없애고 최대 음량을 맞춘다."""
    y = y - y.mean()
    a = min(len(y), int(.002 * SR))
    y[:a] *= np.linspace(0, 1, a)
    b = min(len(y), int(fade_out * SR))
    y[-b:] *= np.linspace(1, 0, b) ** 2
    return y / (np.abs(y).max() + 1e-12) * 10 ** (peak_db / 20)


# ── 효과음 8종 ────────────────────────────────────────────────────
def sfx_safe():
    """안전한 선택: 위로 4도 올라가는 맑은 두 음 '딩-딩'."""
    y = canvas(.75)
    place(y, bell(1318.5, .7, tau=.28), 0)          # E6
    place(y, bell(1760.0, .65, tau=.32), .085)      # A6
    return finish(y, -4)


def sfx_danger():
    """위험한 선택: 낮게 '툭' 떨어지는 소리 + 어긋난 두 음. 무섭지 않게 짧고 작게."""
    d = .55
    y = canvas(d)
    x = tt(d)
    place(y, glide(170, 70, d, 4) * np.exp(-x / .12), 0)
    buzz = (saw(233.1, d, 1500) + saw(329.6, d, 1500)) * np.exp(-x / .16)
    buzz *= 1 - .25 * (x / d)                        # 끝으로 갈수록 살짝 처짐
    place(y, band(buzz, hi=1100) * .35, .005)
    return finish(y, -8)


def sfx_rewind():
    """시간 되돌리기: 빨려 들어가는 역재생 쉬익 → 테이프 감기 → 끝에 반짝."""
    d = 1.55
    y = canvas(d)
    w = 1.1
    x = tt(w)
    swoosh = sweep_band(noise(w), 350, 6500, width=1.8) * (np.exp(3.2 * x / w) - 1) / (np.e ** 3.2 - 1)
    place(y, swoosh, 0)
    tape = glide(1100, 260, w, 1.6) * (.55 + .45 * np.sin(2 * np.pi * 17 * x)) * .18
    place(y, band(tape, hi=2500), 0)
    for i, f in enumerate((2093.0, 2637.0, 3136.0)):  # C7 E7 G7
        place(y, bell(f, .42, tau=.2, amp=.5), w + .01 + i * .055)
    return finish(y, -4)


def sfx_crew():
    """동료 합류: 짧은 '뽁' + 위로 올라가는 작은 반짝임."""
    y = canvas(.6)
    x = tt(.08)
    place(y, glide(1050, 360, .08, 5) * np.exp(-x / .035), 0)
    place(y, band(noise(.006), lo=1500) * .25, 0)
    for i, f in enumerate((1318.5, 1661.2, 1975.5)):  # E6 G#6 B6
        place(y, bell(f, .4, tau=.14, amp=.42), .055 + i * .055)
    return finish(y, -5)


def sfx_gear():
    """장비 획득: 빠르게 올라가는 두 음 (동전 줍는 느낌)."""
    y = canvas(.42)

    def tone(f, d, tau):
        x = tt(d)
        sq = np.sign(np.sin(2 * np.pi * f * x)) * .6 + np.sin(2 * np.pi * f * x) * .4
        return band(sq, hi=4200) * np.exp(-x / tau)

    place(y, tone(880.0, .09, .2), 0)                 # A5
    place(y, tone(1318.5, .33, .12), .075)            # E6
    return finish(y, -6)


def sfx_clear():
    """위험요인 해결: 묵직한 '퍽' 뒤에 맑게 '챙' 울림."""
    y = canvas(.85)
    x = tt(.25)
    place(y, glide(125, 45, .25, 4) * np.exp(-x / .11), 0)
    place(y, band(noise(.25), hi=2200) * np.exp(-x / .04) * .5, 0)
    place(y, bell(1760.0, .75, tau=.33, amp=.55), .055)     # A6
    place(y, bell(2637.0, .55, tau=.22, amp=.22), .055)     # E7
    return finish(y, -4)


def sfx_clock():
    """시각이 바뀔 때: 똑, 똑, 그리고 부드러운 '딩'. 자주 울리므로 가장 작게."""
    y = canvas(1.05)
    for at in (0, .16):
        x = tt(.03)
        tick = band(noise(.03), lo=1800, hi=6500) * np.exp(-x / .004)
        tick += np.sin(2 * np.pi * 3100 * x) * np.exp(-x / .006) * .4
        place(y, tick, at)
    place(y, bell(1318.5, .7, tau=.38, amp=.8), .33)       # E6
    return finish(y, -10, fade_out=.08)


def sfx_home():
    """18:00 퇴근: 금관이 '빠-바-밤' 올라간 뒤 따뜻한 화음으로 퍼지는 3초 팡파르."""
    d = 3.1
    y = canvas(d)

    def brass(f, dur, tau, amp):
        x = tt(dur)
        vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * x) * np.minimum(1, x / .3)
        tone = np.sin(2 * np.pi * np.cumsum(f * vib) / SR)
        K = max(1, int(6500 // f))
        tone = sum(np.sin(2 * np.pi * k * np.cumsum(f * vib) / SR) / k for k in range(1, K + 1))
        env = np.minimum(1, x / .03) * np.exp(-x / tau)
        return band(tone, hi=2600) * env * amp

    for i, f in enumerate((392.0, 523.25, 659.25)):           # G4 C5 E5
        place(y, brass(f, .3, .25, .55), i * .17)
    for f in (261.63, 329.63, 392.0, 523.25):                 # C4 E4 G4 C5 화음
        place(y, brass(f, d - .55, 1.1, .32), .55)
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):  # 위에 종소리 아르페지오
        place(y, bell(f, 1.6, tau=.55, amp=.35), .55 + i * .07)
    return finish(y, -2, fade_out=.6)


# ── 추가 효과음 (2026-12-03): 대응할 때 소리가 없어 실감이 안 난다는 의견 ──
# 발사·명중은 동료가 많으면 1초에 10번 넘게 울리므로 짧고 작게 만든다.
def sfx_fire():
    """발사: 짧게 '슝' 날아가는 소리."""
    d = .2
    y = canvas(d)
    x = tt(d)
    w = sweep_band(noise(d), 900, 2600, width=1.7) * np.exp(-x / .06)
    place(y, w, 0)
    place(y, glide(620, 980, .09, 3) * np.exp(-tt(.09) / .04) * .5, 0)   # 620 → 960Hz 로 올라감
    return finish(y, -6, fade_out=.02)


def sfx_hit():
    """명중: 짧고 단단한 '탁'."""
    y = canvas(.18)
    place(y, glide(190, 90, .1, 4) * np.exp(-tt(.1) / .035), 0)
    place(y, band(noise(.03), lo=1800, hi=6000) * np.exp(-tt(.03) / .006) * .7, 0)
    place(y, bell(1250, .16, tau=.05, amp=.35), .004)
    return finish(y, -6, fade_out=.02)


def sfx_alert():
    """위험 등장: '띠링 띠링' 두 번. 날카롭지 않게 위를 깎는다."""
    y = canvas(.72)

    def beep(f, d):
        x = tt(d)
        t = np.sign(np.sin(2 * np.pi * f * x)) * .5 + np.sin(2 * np.pi * f * x) * .5
        return band(t, hi=3200) * np.minimum(1, x / .006) * np.exp(-x / .09)

    for k in range(2):
        place(y, beep(880, .13), k * .3)
        place(y, beep(1174.7, .15), k * .3 + .12)
    return finish(y, -7, fade_out=.05)


def sfx_choice():
    """새 갈림길: 부드러운 '띵' (마림바 느낌)."""
    y = canvas(.5)
    x = tt(.45)
    tone = (np.sin(2 * np.pi * 659.3 * x) + .45 * np.sin(2 * np.pi * 987.8 * x)
            + .12 * np.sin(2 * np.pi * 659.3 * 4 * x) * np.exp(-x / .02))
    place(y, tone * np.exp(-x / .13), 0)
    return finish(y, -9, fade_out=.05)


def sfx_click():
    """버튼: 아주 짧은 '딸깍'."""
    y = canvas(.06)
    x = tt(.05)
    place(y, np.sin(2 * np.pi * 2100 * x) * np.exp(-x / .008), 0)
    place(y, band(noise(.01), lo=2500) * np.exp(-tt(.01) / .002) * .4, 0)
    return finish(y, -12, fade_out=.01)


def sfx_joa():
    """조아용 등장: 통통 튀는 '뿅!' 뒤에 「조·아·용·!」 글자마다 올라가는 반짝 종소리, 끝에 반짝 화음."""
    y = canvas(1.25)
    x = tt(.16)
    place(y, glide(380, 1150, .16, 2.2) * np.exp(-x / .07) * .9, 0)          # 뿅 (아래→위)
    for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)):                   # C6 E6 G6 C7 — 글자 튀는 박자(.2+.08i)
        place(y, bell(f, .45, tau=.16, amp=.55), .2 + .08 * i)
    for f, a in ((2093.0, .35), (2637.0, .25), (3136.0, .18)):                 # 반짝 화음
        place(y, bell(f, .8, tau=.3, amp=a), .55)
    place(y, sweep_band(noise(.5), 3000, 9000) * np.linspace(.0, .12, int(SR * .5)) [::-1], .55)   # 반짝이 쉬익
    return finish(y, -4)


def sfx_mud():
    """업무의 늪에 빠짐: 미끄러지듯 내려가는 '우웅~' 뒤 질척한 '철퍽'과 거품 '뽀글'."""
    y = canvas(1.0)
    x = tt(.45)
    place(y, glide(520, 120, .45, 1.6) * np.exp(-x / .3) * .6, 0)            # 미끄러져 내려감
    xs = tt(.22)
    place(y, band(noise(.22), lo=120, hi=1400) * np.exp(-xs / .05) * .9, .38)  # 철퍽
    place(y, glide(140, 60, .22, 3) * np.exp(-xs / .08) * .8, .38)
    for i, (f, at) in enumerate(((620, .62), (480, .72), (760, .8))):           # 뽀글
        xb = tt(.08)
        place(y, glide(f * .7, f * 1.4, .08, 1.5) * np.exp(-xb / .03) * .35, at)
    return finish(y, -6)



def sfx_thunder():
    """낙뢰: 가까운 '빠직' 균열음 뒤 낮게 굴러가는 '우르르릉'."""
    y = canvas(2.4)
    xc = tt(.12)
    place(y, band(noise(.12), lo=1500, hi=9000) * np.exp(-xc / .025) * .9, 0)      # 빠직
    xr = tt(2.3)
    env = (1 - np.exp(-xr / .08)) * np.exp(-xr / .75) * (1 + .45 * np.sin(2 * np.pi * 2.6 * xr) ** 2)   # 굴러가며 출렁
    place(y, band(noise(2.3), lo=30, hi=260) * env * 1.6, .05)                     # 우르르릉
    return finish(y, -4, fade_out=.3)


def sfx_heart():
    """오답 '아차' 순간: 쿵-쿵 심장 두 번. 폰 스피커는 100Hz 아래가 안 나와서 배음과 둔탁한 잡음을 섞는다."""
    y = canvas(1.05)
    def beat(at, amp):
        for k, (dt, a) in enumerate(((0, 1), (.17, .7))):                       # 쿵(lub) - 쿵(dub)
            x = tt(.2)
            env = np.exp(-x / .06) * a * amp
            place(y, (glide(95, 55, .2, 4) + .5 * glide(190, 110, .2, 4)) * env, at + dt)
            place(y, band(noise(.2), lo=90, hi=500) * env * .5, at + dt)
    beat(0, 1)
    beat(.55, .8)
    return finish(y, -3, fade_out=.1)


SFX = [
    ('효과음_1_안전', sfx_safe),
    ('효과음_2_위험', sfx_danger),
    ('효과음_3_되돌리기', sfx_rewind),
    ('효과음_4_동료', sfx_crew),
    ('효과음_5_장비', sfx_gear),
    ('효과음_6_해결', sfx_clear),
    ('효과음_7_시계', sfx_clock),
    ('효과음_8_퇴근', sfx_home),
    # 새 효과음은 뒤에 붙인다 — 앞에 넣으면 난수 순서가 바뀌어 기존 8개 소리까지 달라진다
    ('효과음_9_발사', sfx_fire),
    ('효과음_10_명중', sfx_hit),
    ('효과음_11_경고', sfx_alert),
    ('효과음_12_선택지', sfx_choice),
    ('효과음_13_버튼', sfx_click),
    ('효과음_14_조아용', sfx_joa),
    ('효과음_15_늪', sfx_mud),
    ('효과음_16_천둥', sfx_thunder),
    ('효과음_17_심장', sfx_heart),
]


def save_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SFX:
        y = fn()
        assert np.isfinite(y).all(), name
        assert np.abs(y).max() <= 1.0, name
        p = os.path.join(OUT, name + '.wav')
        save_wav(p, y)
        pk = 20 * np.log10(np.abs(y).max())
        print(f'{name:16} {len(y)/SR:4.2f}초  최대 {pk:5.1f}dB  {os.path.getsize(p)//1024:4d}KB')
