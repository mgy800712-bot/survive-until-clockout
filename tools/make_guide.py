# 퇴근까지 살아남기 교육 활용 안내 1장 (A4) — HTML 생성
# 입력: 현재 작업 폴더의 k_start.png·k_accident.png·k_cert.png (교육용판 3배 캡처, 확인서는 390x1560 화면). 출력 HTML → Chrome으로 PDF·PNG
import base64, io
import qrcode
from PIL import Image
OUT = r'C:\Users\mgy80\Desktop\퇴근까지살아남기-교육활용안내\퇴근까지살아남기_교육활용안내.html'
def jpg(im, w=640):
    im = im.convert('RGB'); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
start = Image.open('k_start.png'); acc = Image.open('k_accident.png')
c = Image.open('k_cert.png'); S = 3; cert = c.crop((0, 188 * S, 390 * S, (188 + 844) * S))
q = qrcode.QRCode(border=1, box_size=10); q.add_data('https://mgy800712-bot.github.io/survive-until-clockout/edu/'); q.make(fit=True)
qimg = q.make_image(fill_color='#13284a', back_color='white').get_image()
b = io.BytesIO(); qimg.save(b, 'PNG'); QR = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
SH = [jpg(start), jpg(acc), jpg(cert)]
html = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>퇴근까지 살아남기 — 직원 재해예방 교육 활용 안내</title>
<style>
@page {{size:210mm 297mm;margin:0}}
* {{box-sizing:border-box}}
:root {{--bg:#F3F4F7;--card:#FFFFFF;--line:#DCE1EA;--navy:#13284A;--orange:#E8741C;--gold:#F2B630;--goldbg:#FFF4D6;--ink:#252A33;--muted:#5D6675;--soft:#E9EEF6}}
html,body {{margin:0;padding:0;background:var(--bg)}}
body {{font-family:'Malgun Gothic','맑은 고딕',sans-serif;color:var(--ink);word-break:keep-all}}
.page {{width:210mm;height:297mm;overflow:hidden;background:var(--bg);padding:11mm 11mm 8mm;display:flex;flex-direction:column;gap:3.8mm}}
h1 {{margin:0;font-size:29pt;line-height:1.05;color:var(--navy);font-weight:700;letter-spacing:-0.6pt}}
h1 small {{font-size:15pt;color:var(--ink);letter-spacing:-0.4pt;margin-left:1.5mm}}
.lead {{margin:3.4mm 0 0;padding:2.8mm 4mm;background:var(--card);border-left:2.2mm solid var(--orange);border-radius:0 3mm 3mm 0;font-size:12.4pt;font-weight:700;letter-spacing:-0.3pt}}
.basis {{background:var(--card);border:0.35mm solid var(--line);border-radius:3.5mm;padding:3.2mm 4.4mm 2.6mm;font-size:10.4pt;line-height:1.55;letter-spacing:-0.2pt}}
.basis b {{color:var(--navy)}}
.basis .k {{display:inline-block;background:var(--goldbg);color:#7A5200;font-weight:700;font-size:9pt;padding:0.2mm 2mm;border-radius:1.6mm;margin-right:1.6mm}}
.basis .chk {{color:var(--muted);font-size:9.4pt;white-space:nowrap}}
.main {{display:flex;gap:4.5mm}}
.shots {{flex:0 0 116mm;background:var(--card);border:0.35mm solid var(--line);border-radius:3.5mm;padding:3.4mm 3.4mm 2.4mm;display:flex;flex-wrap:wrap;gap:3mm}}
.shots .note {{flex:0 0 100%;margin:-0.6mm 0 0;font-size:7.9pt;line-height:1.35;color:var(--muted);text-align:center;letter-spacing:-0.3pt}}
.shot {{flex:1;display:flex;flex-direction:column;align-items:center}}
.shot img {{width:100%;display:block;border-radius:2.6mm;border:0.3mm solid var(--line)}}
.shot p {{margin:1.5mm 0 0;font-size:8.6pt;line-height:1.35;color:var(--muted);text-align:center;letter-spacing:-0.25pt}}
.shot p b {{color:var(--ink)}}
.scen {{flex:1;background:var(--card);border:0.35mm solid var(--line);border-radius:3.5mm;padding:3.6mm 3.6mm 3mm;display:flex;flex-direction:column}}
.scen h3 {{margin:0;font-size:11pt;color:var(--muted)}}
.scen .big {{margin:1.6mm 0 2.4mm;font-size:15pt;font-weight:700;color:var(--navy);letter-spacing:-0.4pt}}
.scen .big span {{color:var(--orange)}}
.row {{display:flex;align-items:baseline;justify-content:space-between;border-top:0.3mm dashed var(--line);padding:2mm 0;font-size:9.8pt;letter-spacing:-0.3pt}}
.row i {{font-style:normal;color:var(--orange);font-weight:700;margin-right:1.2mm}}
.row b {{color:var(--navy);white-space:nowrap}}
.scen .foot {{margin-top:auto;font-size:8.8pt;line-height:1.45;color:var(--muted);border-top:0.3mm solid var(--line);padding-top:2mm}}
.sec {{font-size:11pt;font-weight:700;color:var(--muted);margin:0 0 -2.2mm 1mm}}
table {{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:0.35mm solid var(--line);border-radius:3.5mm;overflow:hidden;font-size:9.8pt;line-height:1.45;letter-spacing:-0.25pt}}
th {{width:25mm;text-align:left;vertical-align:top;background:var(--soft);color:var(--navy);padding:2mm 3.2mm;font-weight:700}}
td {{padding:2mm 3.6mm;vertical-align:top}}
tr+tr th, tr+tr td {{border-top:0.3mm solid var(--line)}}
td .n {{display:inline-block;background:var(--navy);color:#fff;border-radius:50%;width:4.4mm;height:4.4mm;line-height:4.4mm;text-align:center;font-size:7.8pt;margin-right:1mm}}
td small {{color:var(--muted);font-size:8.8pt}}
.steps {{display:flex;gap:0;align-items:stretch}}
.step {{flex:1;background:var(--card);border:0.35mm solid var(--line);padding:2.6mm 3mm 2.4mm 5.5mm;position:relative;font-size:10.2pt;line-height:1.4}}
.step:first-child {{border-radius:3mm 0 0 3mm;padding-left:3.6mm}}
.step:last-child {{border-radius:0 3mm 3mm 0;background:var(--navy);color:#fff;border-color:var(--navy)}}
.step b {{display:block;font-size:10.8pt;color:var(--navy)}}
.step:last-child b {{color:#fff}}
.step span {{font-size:8.9pt;color:var(--muted)}}
.step:last-child span {{color:#C9D4E5}}
.arrow {{flex:0 0 5mm;display:flex;align-items:center;justify-content:center;color:var(--orange);font-weight:700;font-size:13pt}}
footer {{margin-top:auto;border-top:0.35mm solid var(--line);padding-top:3mm;display:flex;align-items:center;gap:4mm}}
footer .who {{flex:1;font-size:10.2pt;color:var(--muted);letter-spacing:-0.2pt;line-height:1.55}}
footer .who b {{color:var(--ink)}}
footer .qr {{display:flex;align-items:center;gap:2.4mm;font-size:8.4pt;color:var(--muted);line-height:1.4;text-align:right}}
footer .qr img {{width:21mm;height:21mm;display:block}}
</style></head><body><main class="page">
<header><h1>퇴근까지 살아남기<small>— 직원 재해예방 교육 활용 안내</small></h1>
<p class="lead">출근부터 퇴근까지, 위험한 순간을 직접 골라 보며 안전한 행동을 익히는 교육 게임</p></header>

<section class="basis">
<span class="k">근거</span>원작은 공무원연금공단 「AI 활용 공무원 재해예방 콘텐츠 공모전」 <b>최우수상</b>입니다<span style="white-space:nowrap">(출품작 399건 중 2위, 2026.12.4.).</span> 이 판은 원작을 바탕으로 <b>용인시 직원 교육용으로 다시 만든 것</b>입니다. <span class="chk">공단 담당자 확인(2026.12.10.)</span>
</section>

<section class="main">
  <div class="shots">
    <div class="shot"><img src="{SH[0]}" alt="시작 화면"><p><b>시작 화면</b><br>조작·규칙 안내</p></div>
    <div class="shot"><img src="{SH[1]}" alt="사고 3초 전"><p><b>사고 3초 전</b><br>올바른 행동 안내</p></div>
    <div class="shot"><img src="{SH[2]}" alt="이수 확인서"><p><b>이수 확인서</b><br>끝까지 하면 바로 생성</p></div>
    <p class="note">화면의 조아용 캐릭터는 시 사용 승인 전이며,<br>승인 뒤 공식 그림으로 바꾸거나 뺄 수 있습니다.</p>
  </div>
  <div class="scen">
    <h3>다루는 상황</h3>
    <div class="big">5단계 · 갈림길 <span>25</span>개</div>
    <div class="row"><span><i>1</i>출근·업무 시작</span><b>4개</b></div>
    <div class="row"><span><i>2</i>악성민원 대응</span><b>5개</b></div>
    <div class="row"><span><i>3</i>사계절 현장점검</span><b>8개</b></div>
    <div class="row"><span><i>4</i>동료의 위험 신호</span><b>4개</b></div>
    <div class="row"><span><i>5</i>퇴근 직전 재난</span><b>4개</b></div>
    <p class="foot">갈림길마다 두 행동 중 하나를 고릅니다. 끝나면 이해도 확인 O/X 10문항.</p>
  </div>
</section>

<p class="sec">운영 방법</p>
<table>
<tr><th>걸리는 시간</th><td><b>약 10분</b> <small>— 게임 약 5분 + 이해도 확인 10문항 + 확인서 작성</small></td></tr>
<tr><th>하는 방법</th><td><span class="n">1</span><b>폰</b>: 링크 또는 아래 QR로 열면 바로 실행<br>
<span class="n">2</span><b>행정망 PC</b>: 압축 파일(8.8MB)을 풀고 폴더 안 <b>index.html</b>을 열면 실행. 인터넷 불필요<br>
<small>　 2026.12.10. 사무실 PC에서 실행·인쇄 확인 · Chrome·Edge 권장</small></td></tr>
<tr><th>이수 확인</th><td>끝까지 마치면 <b>이수 확인서</b>가 나옵니다. 인쇄·PDF 저장(카카오톡 안에서는 화면 캡처)<br>
<small>항목: 성명·소속(직접 입력), 이수일시, 결과, 이해도, 이수 코드, 되짚은 위험 상황 · 이수 코드는 함께 주는 확인 도구(이수코드-확인.html)로 일괄 확인</small></td></tr>
<tr><th>부담</th><td>개인정보 수집 없음 · 설치 없음 · 사용료 없음</td></tr>
</table>

<p class="sec">운영 단계 제안</p>
<section class="steps">
  <div class="step"><b>① 희망 부서 시범</b><span>민원·현장 부서 먼저</span></div>
  <div class="arrow">›</div>
  <div class="step"><b>② 의견 반영</b><span>시범 부서 의견으로 내용·안내 보완</span></div>
  <div class="arrow">›</div>
  <div class="step"><b>③ 전 직원</b><span>링크·압축 파일로 배포</span></div>
</section>

<footer>
  <div class="who"><b>기흥구 상하동 행정복지센터 맹기영</b> · AI(Claude Code·Gemini)로 직접 제작 · 시연 가능</div>
  <div class="qr"><span>폰으로 열기<br>QR</span><img src="{QR}" alt="교육용 링크 QR"></div>
</footer>
</main></body></html>'''
io.open(OUT, 'w', encoding='utf-8').write(html); print('html', len(html) // 1024, 'KB')
