# 바탕화면 '퇴근까지살아남기_새소재' 폴더의 음악·효과음을 게임용으로 다듬어 audio/ 에 넣는다.
#   음악: 앞뒤 무음 자르기 → 끝과 처음을 1.5초 겹쳐 이음매 없는 반복 → 음량 맞춤 → mp3 128k
#   효과음: make_sfx.py 로 만든 wav → mp3 96k 모노
#   경고음: 'Before_The_Impact' 앞 3.2초를 잘라 짧은 경고로
# 어떤 곡을 어디에 쓸지는 MUSIC 표에서 바꾸면 된다.
#   python tools/build_audio.py
import os
import subprocess

import imageio_ffmpeg
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
DST = os.path.join(HERE, '..', 'audio')
SR = 44100
FF = imageio_ffmpeg.get_ffmpeg_exe()

# 게임 파일명 ← 새소재 파일명. 게임 코드(index.html)의 <audio> 가 이 이름을 부른다.
MUSIC = {
    'bgm_play.mp3': 'Clear_the_Board.mp3',   # 출근~재난 구간 (반복)
    'bgm_home.mp3': 'Home_by_Sunset.mp3',    # 18:00 퇴근길·엔딩 (반복)
}
ALARM = ('sfx_alarm.mp3', 'Before_The_Impact.mp3', 3.2)   # 사고 3초 전 화면
SFX = {
    'sfx_safe.mp3': '효과음_1_안전.wav',
    'sfx_danger.mp3': '효과음_2_위험.wav',
    'sfx_rewind.mp3': '효과음_3_되돌리기.wav',
    'sfx_crew.mp3': '효과음_4_동료.wav',
    'sfx_gear.mp3': '효과음_5_장비.wav',
    'sfx_clear.mp3': '효과음_6_해결.wav',
    'sfx_clock.mp3': '효과음_7_시계.wav',
    'sfx_home.mp3': '효과음_8_퇴근.wav',
    'sfx_fire.mp3': '효과음_9_발사.wav',
    'sfx_hit.mp3': '효과음_10_명중.wav',
    'sfx_alert.mp3': '효과음_11_경고.wav',
    'sfx_choice.mp3': '효과음_12_선택지.wav',
    'sfx_click.mp3': '효과음_13_버튼.wav',
    'sfx_joa.mp3': '효과음_14_조아용.wav',
    'sfx_mud.mp3': '효과음_15_늪.wav',
    'sfx_thunder.mp3': '효과음_16_천둥.wav',
    'sfx_heart.mp3': '효과음_17_심장.wav',
}


def load(path, ch=2):
    r = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR),
                        '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()


def save_mp3(path, y, kbps):
    ch = y.shape[1]
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-',
                    '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', path],
                   input=np.ascontiguousarray(y, np.float32).tobytes(), check=True)


def trim(y, db=-50):
    loud = np.abs(y).max(1) > 10 ** (db / 20)
    idx = np.nonzero(loud)[0]
    return y[idx[0]:idx[-1] + 1] if len(idx) else y


def seamless(y, sec=1.5):
    """끝 sec 초를 처음 sec 초 위에 겹쳐서, 반복할 때 이음매가 들리지 않게 한다."""
    n = int(sec * SR)
    fade = np.linspace(0, 1, n)[:, None]
    head = y[:n] * fade + y[-n:] * (1 - fade)
    return np.concatenate([head, y[n:-n]])


def level(y, rms_db=-17.0, peak_db=-1.0):
    rms = np.sqrt(np.mean(y ** 2)) + 1e-9
    y = y * (10 ** (rms_db / 20) / rms)
    pk = np.abs(y).max()
    lim = 10 ** (peak_db / 20)
    if pk > lim:                       # 넘치는 봉우리만 부드럽게 누른다
        y = np.tanh(y / lim) * lim
    return y


if __name__ == '__main__':
    os.makedirs(DST, exist_ok=True)
    for dst, src in MUSIC.items():
        y = level(seamless(trim(load(os.path.join(SRC, src)))))
        out = os.path.join(DST, dst)
        save_mp3(out, y, 128)
        print(f'음악  {dst:14} ← {src:24} {len(y)/SR:5.1f}초  {os.path.getsize(out)//1024}KB')

    dst, src, sec = ALARM
    y = trim(load(os.path.join(SRC, src)))[:int(sec * SR)]
    f = int(0.6 * SR)
    y[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    y = level(y, rms_db=-15)
    out = os.path.join(DST, dst)
    save_mp3(out, y, 128)
    print(f'경고  {dst:14} ← {src} 앞 {sec}초  {os.path.getsize(out)//1024}KB')

    for dst, src in SFX.items():
        y = load(os.path.join(SRC, src), ch=1)
        out = os.path.join(DST, dst)
        save_mp3(out, y, 96)
        print(f'효과음 {dst:14} ← {src:18} {len(y)/SR:4.2f}초  {os.path.getsize(out)//1024}KB')
