# 용인시 직원 안전교육 배포본을 만든다. (게임 원본은 건드리지 않는다)
#   1) 기본 음소거   2) 관리자 모드 제거   3) QR·외부 공유 제거
#   4) 엔딩 → 이해도 확인 10문항 → 이수 확인서 + 이수 코드(인쇄·PDF, 저장·전송 없음)
#      이수 코드: 직원이 성명과 함께 설문·게시판에 적으면 담당자가 '이수코드-확인.html'로 검사
#   5) 시작 화면에 개인정보·오프라인 안내   6) 우리 기관 연락처를 별도 파일로
#   7) 길 색 미리 계산(file:// 대비)   8) PC 가로 화면 배경
# 결과: 용인시게임\퇴근까지살아남기-교육용\ + 바탕화면 zip
#   python tools/build_edu.py
# (이 스크립트는 임시폴더에 두었다가 두 번 잃어버려서 게임 폴더 안에 둔다)
import io
import os
import re
import shutil
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..'))
DST = r'C:\Users\mgy80\Desktop\용인시게임\퇴근까지살아남기-교육용'
ZIP = r'C:\Users\mgy80\Desktop\퇴근까지 살아남기 (용인시 교육용) v1.0.zip'

s = io.open(os.path.join(SRC, 'index.html'), encoding='utf-8').read()


def cut(start, end, label):
    global s
    a = s.index(start)
    b = s.index(end, a)
    s = s[:a] + s[b:]
    print('  삭제:', label)


def rep(a, b, label):
    global s
    assert s.count(a) == 1, (label, s.count(a))
    s = s.replace(a, b)
    print('  수정:', label)


print('교육용 배포본 생성')

# ── 1) 기본 음소거 ────────────────────────────────────────────────
rep("""const VOL=0.55; let cur=-1, slot=0, muted=false;
try{ muted=localStorage.getItem('sm')==='1'; }catch(e){}""",
    """const VOL=0.55; let cur=-1, slot=0, muted=true;            // 교육용: 사무실이라 소리 없이 시작
try{ const v=localStorage.getItem('sm'); if(v!==null) muted=(v==='1'); }catch(e){}""",
    '기본 음소거')

# ── 2) 관리자 모드 제거 / 3) QR 제거 ──────────────────────────────
cut('  <!-- 관리자 모드 -->', '  <!-- QR -->', '관리자 모드 마크업')
cut('/* ---------- 관리자 모드 ---------- */', "document.getElementById('btnStart').onclick",
    '관리자 모드 스크립트 (A키·시계 3탭)')
cut('  <!-- QR -->', '  <!-- 엔딩 -->', 'QR 창 마크업')
rep('  <button id="qr" aria-label="QR 코드 보기">▣ QR</button>\n', '', 'QR 버튼')
# 카톡·문자로 링크를 보내면 뜨는 미리보기 카드 (그림은 tools/make_og.py 로 만든 ui/og.jpg)
OG_URL = 'https://mgy800712-bot.github.io/survive-until-clockout/edu/'
OG_DESC = '출근부터 퇴근까지, 위험한 순간을 직접 골라 보는 안전교육 게임. 설치 없이 폰에서 바로 · 약 10분 · 2026 공무원연금공단 AI 재해예방 공모전 최우수상 원작'
rep('<title>퇴근까지 살아남기</title>\n', f'''<title>퇴근까지 살아남기</title>
<meta name="description" content="{OG_DESC}" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="ko_KR" />
<meta property="og:site_name" content="퇴근까지 살아남기" />
<meta property="og:title" content="퇴근까지 살아남기 — 용인시 직원 교육용으로 다시 만든 판" />
<meta property="og:description" content="{OG_DESC}" />
<meta property="og:url" content="{OG_URL}" />
<meta property="og:image" content="{OG_URL}ui/og.jpg?v=57" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta name="twitter:card" content="summary_large_image" />
''', '링크 미리보기(og)')
rep('      <img id="startQr" src="ui/qr.webp" alt="게임 링크 QR 코드">\n', '', '시작화면 QR 이미지')
cut('  #qr{position:absolute', '  #admin{background:', 'QR 버튼 CSS')
cut('  #admin{background:', '  #qrBox{gap:14px}', '관리자 모드 CSS')
cut('  #qrBox{gap:14px}', '  #snd{position:absolute', 'QR 창 CSS')
cut("document.getElementById('btnShare').onclick=async()=>{",
    "document.getElementById('btnAgain').onclick=()=>{", '결과 공유(외부 공유)')
cut('/* QR: 링크를 띄워 다른 사람도 바로 들어올 수 있게 */',
    '/* 화면을 벗어나면(탭 전환·잠금) 음악을 멈춘다 */', 'QR 스크립트와 주소')
assert 'QR_URL' not in s and 'qrBox' not in s and "getElementById('qr')" not in s, 'QR 잔재'

# ── 4) 엔딩: 이해도 확인 → 이수 확인서 ────────────────────────────
rep('      <button class="btn share" id="btnShare">결과 공유하기</button>\n',
    '      <button class="btn share" id="btnCert">이수 확인서</button>\n', '엔딩 버튼 → 이수 확인서')

QUIZ_CERT_HTML = """
  <!-- 이해도 확인 (10문항) -->
  <div class="ov" id="quiz">
    <div id="quizBox">
      <div class="qhead"><span>이해도 확인</span><span id="qNum">1 / 10</span></div>
      <p id="qText"></p>
      <div class="qbtns" id="qBtns">
        <button class="btn qo" id="qO" aria-label="맞다">O</button>
        <button class="btn qx" id="qX" aria-label="틀리다">X</button>
      </div>
      <div id="qFeed" hidden>
        <div id="qRes"></div>
        <p id="qWhy"></p>
        <button class="btn" id="qNext">다음</button>
      </div>
    </div>
  </div>

  <!-- 이수 확인서 (인쇄·PDF 저장용. 입력값은 저장도 전송도 하지 않는다) -->
  <div class="ov" id="cert">
    <div id="certPaper">
      <div class="ch">
        <p class="corg" id="cOrg" hidden></p>
        <h2>안전교육 이수 확인서</h2>
        <p class="csub">재해예방 교육 「퇴근까지 살아남기」<br>원작: 2026 공무원연금공단 AI 재해예방 콘텐츠 공모전 최우수상</p>
      </div>
      <table class="cf">
        <tr><th>성명</th><td><input id="cName" type="text" maxlength="20" placeholder="직접 입력" autocomplete="off"><span class="pv" id="cNameP"></span></td></tr>
        <tr><th>소속</th><td><input id="cDept" type="text" maxlength="30" placeholder="직접 입력" autocomplete="off"><span class="pv" id="cDeptP"></span></td></tr>
        <tr><th>이수일시</th><td><span id="cWhen"></span></td></tr>
        <tr><th>결과</th><td><span id="cResult"></span></td></tr>
        <tr><th>이해도</th><td><span id="cQuiz"></span></td></tr>
        <tr><th>이수 코드</th><td><span id="cCode" class="ccode"></span></td></tr>
      </table>
      <p class="ccodehint">이수 코드를 <b>성명과 함께</b> 교육 담당자가 안내한 곳(설문·게시판)에 적어 주세요.</p>
      <div class="clab">되짚은 위험 상황</div>
      <div id="cLog"></div>
      <div id="certContacts"></div>
      <p class="cnote">위 사람은 「퇴근까지 살아남기」 체험교육을 끝까지 수행하였음을 확인합니다.</p>
      <p class="cdate" id="cDate"></p>
      <div class="csign"><span>확인자</span><span class="cline"></span><span>(서명)</span></div>
      <p class="cfoot">이 확인서는 플레이 기록으로 화면에서 바로 만들어집니다.
        입력한 성명·소속을 포함해 <b>어떤 정보도 저장되거나 전송되지 않습니다.</b></p>
    </div>
    <div class="noprint" style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center">
      <button class="btn" id="cPrint">인쇄 · PDF로 저장</button>
      <button class="btn ghost2" id="cClose">닫기</button>
      <p class="cprhint">인쇄가 안 되면(카카오톡 안에서 열었을 때 등) 이 화면을 캡처해 두세요.<br>이수 코드만 있으면 이수가 확인됩니다.</p>
    </div>
  </div>
"""
rep('  <!-- 엔딩 -->', QUIZ_CERT_HTML + '\n  <!-- 엔딩 -->', '이해도 확인·이수 확인서 마크업')
rep('    <div id="review"></div>\n', '    <div id="review"></div>\n    <div id="endContacts"></div>\n',
    '엔딩에 연락처 자리')

EDU_CSS = """  /* ---------- 우리 기관 연락처 ---------- */
  #endContacts{width:min(100%,420px);margin:16px auto 0;text-align:left;
    background:#0d1726cc;border:1px solid #ffffff1f;border-radius:12px;padding:12px 14px}
  #endContacts:empty{display:none}
  #endContacts .cth{font-size:13px;font-weight:900;color:#ffd79b;margin-bottom:8px;text-align:center}
  .ctrow{display:flex;justify-content:space-between;gap:10px;font-size:12.5px;line-height:1.7;
    padding:3px 0;border-bottom:1px dashed #ffffff14}
  .ctrow:last-child{border-bottom:0}
  .ctrow .ctl{color:#cfe0ee}
  .ctrow .ctv{color:#fff;font-weight:700;white-space:nowrap}
  .ctrow .ctv.empty{color:#8fa3b8;font-weight:400}
  .cthint{font-size:11px;color:#8aa0b4;line-height:1.5;margin-top:9px;text-align:center}
  .cthint code{background:#ffffff14;padding:1px 5px;border-radius:4px;font-size:10.5px}
  /* ---------- 이해도 확인 ---------- */
  #quiz{background:linear-gradient(#060a12d9,#060a12e6),url(bg/edu_quiz.webp) center/cover no-repeat #0b1424}
  #quizBox{width:min(100%,420px);background:#0f1a2cf2;border:1px solid #ffffff26;border-radius:16px;padding:20px 18px;text-align:left}
  .qhead{display:flex;justify-content:space-between;font-size:13px;font-weight:900;color:#ffd79b;margin-bottom:12px}
  #qText{font-size:clamp(16px,4.6vw,19px);font-weight:800;line-height:1.55;max-width:none;opacity:1;margin:0 0 6px}
  .qbtns{display:flex;gap:12px;margin-top:8px}
  #quiz [hidden]{display:none !important}         /* display:flex 가 hidden 을 이기지 않게 */
  .qbtns .btn{flex:1;margin-top:8px;font-size:30px;font-weight:900;padding:12px 0;border-radius:14px}
  #btnCert:disabled{opacity:.55;filter:grayscale(.6);cursor:default}
  .btn.qo{background:linear-gradient(180deg,#3fa9ff,#1f6fd1)}
  .btn.qx{background:linear-gradient(180deg,#ff7a6b,#d6433a);box-shadow:0 6px 18px #d6433a55}
  #qRes{margin-top:14px;font-size:16px;font-weight:900}
  #qRes.ok{color:#8fe3a4} #qRes.no{color:#ffb19a}
  #qWhy{font-size:13.5px;line-height:1.65;max-width:none;opacity:.92;margin:6px 0 0}
  #qFeed .btn{width:100%;margin-top:14px}
  /* ---------- 이수 확인서 ---------- */
  #cert{background:linear-gradient(#060a12cc,#060a12e0),url(bg/edu_cert.webp) center/cover no-repeat #0b1424}
  #certPaper{background:#fff;color:#1a1a1a;width:min(100%,460px);border-radius:10px;
    padding:22px 20px;text-align:left;box-shadow:0 14px 40px #0009}
  #certPaper p{max-width:none}                    /* 게임 공통 p 의 폭 제한 때문에 가운데 정렬이 왼쪽으로 쏠렸다 */
  #certPaper .ch{text-align:center;border-bottom:2px solid #1a1a1a;padding-bottom:12px;margin-bottom:16px}
  #certPaper .corg{font-size:13px;font-weight:800;letter-spacing:4px;margin:0 0 4px;color:#1a1a1a;opacity:1}
  #certPaper h2{font-size:20px;margin:0 0 4px;color:#1a1a1a;letter-spacing:-.5px}
  #certPaper .csub{font-size:12px;margin:0;color:#555;opacity:1;line-height:1.55}
  #certPaper .cf{width:100%;border-collapse:collapse;font-size:13px;margin-bottom:16px}
  #certPaper .cf th{width:72px;text-align:left;padding:7px 0;color:#555;font-weight:700;vertical-align:top}
  #certPaper .cf td{padding:7px 0;border-bottom:1px solid #e3e3e3}
  #certPaper input{width:100%;max-width:220px;padding:5px 8px;border:1px solid #bbb;border-radius:6px;
    font-family:inherit;font-size:13px;color:#1a1a1a;background:#fff}
  #certPaper .pv{display:none}
  #certPaper .ccode{font-size:17px;font-weight:900;letter-spacing:1px;font-variant-numeric:tabular-nums}
  #certPaper .ccodehint{font-size:12px;margin:-8px 0 14px;color:#1a1a1a;opacity:1;background:#fff6d6;border-radius:6px;padding:7px 9px;line-height:1.5}
  #certPaper .clab{font-size:12px;font-weight:800;color:#555;margin-bottom:6px}
  #certPaper .cl{font-size:12.5px;line-height:1.55;padding:7px 0;border-bottom:1px dashed #ddd}
  #certPaper .cl b{color:#1a1a1a}
  #certPaper .cl i{font-style:normal;color:#1f7a3d}
  #certContacts{margin-top:16px}
  #certContacts .cth{font-size:12px;font-weight:800;color:#555;margin-bottom:6px}
  #certContacts .ctrow{border-bottom:1px dotted #ddd;font-size:12px;padding:4px 0}
  #certContacts .ctrow .ctl{color:#444}
  #certContacts .ctrow .ctv{color:#1a1a1a}
  #certContacts .ctrow .ctv.empty{color:#999}
  #certPaper .cnote{font-size:12.5px;margin:16px 0 0;color:#1a1a1a;text-align:center;opacity:1}
  #certPaper .cdate{font-size:12.5px;margin:14px 0 0;color:#1a1a1a;text-align:center;opacity:1}
  #certPaper .csign{display:flex;align-items:flex-end;justify-content:flex-end;gap:8px;
    margin-top:14px;font-size:12.5px;color:#1a1a1a}
  #certPaper .csign .cline{display:inline-block;width:110px;border-bottom:1px solid #777;height:1em}
  #certPaper .cfoot{font-size:10.5px;margin:14px 0 0;color:#666;line-height:1.5;text-align:center;opacity:1}
  .cprhint{flex-basis:100%;max-width:none;margin:2px 0 64px;font-size:12px;line-height:1.5;color:#cfe0ee;text-align:center}   /* 아래 여백: 오른쪽 아래 소리 버튼에 마지막 줄이 가리지 않게 */
  @media print{
    @page{margin:16mm}
    html,body{height:auto;overflow:visible;background:#fff}
    body::before{display:none !important}
    #wrap{max-width:none;height:auto;overflow:visible;background:#fff;box-shadow:none}
    #wrap > *{display:none !important}
    #cert{display:block !important;position:static;padding:0;background:#fff;backdrop-filter:none;overflow:visible}
    #certPaper{width:100%;max-width:168mm;margin:0 auto;box-shadow:none;border:0;padding:0}
    #certPaper input{display:none}
    #certPaper .pv{display:inline;font-size:13px}
    #certPaper .cf th,#certPaper .cf td,#certPaper .cl{padding:5px 0}   /* 기록이 길어도 A4 한 장 */
    #certPaper .cl,#certPaper .cnote,#certPaper .cdate,#certPaper .csign{break-inside:avoid;page-break-inside:avoid}
    .noprint{display:none !important}
  }
  /* PC 가로 화면: 양옆 검은 여백 대신 게임 아트를 흐리게 깔아 준다 */
  @media (min-width:860px){
    body{background:#070b14}
    body::before{content:'';position:fixed;inset:-50px;z-index:0;
      background:url(bg/title_bg.webp) center/cover no-repeat;
      filter:blur(24px) brightness(.34) saturate(.8)}
    #wrap{z-index:1;box-shadow:0 0 70px #000c}
  }
"""
rep('  /* ---------- 엔딩 화면 ---------- */', EDU_CSS + '  /* ---------- 엔딩 화면 ---------- */', '교육용 CSS')

EDU_JS = r"""
/* ---------- 우리 기관 연락처 (별도 파일에서 읽는다) ----------
   담당자가 메모장으로 고치는 파일이라, 따옴표를 빠뜨리는 실수가 나와도 게임은 멈추면 안 된다. */
function contactsHTML(forPrint){
  try{
    const C=(window.OUR_CONTACTS&&typeof window.OUR_CONTACTS==='object')?window.OUR_CONTACTS:{};
    const S=v=>(v==null?'':String(v)).trim().replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const list=Array.isArray(C.목록)?C.목록:[];
    const rows=list.map(r=>{ r=(r&&typeof r==='object')?r:{};
      const v=[S(r.곳),S(r.번호)].filter(Boolean).join(' · ');
      return v?`<div class="ctrow"><span class="ctl">${S(r.상황)}</span><span class="ctv">${v}</span></div>`:'';   // 비워 둔 줄은 숨긴다
    }).join('');
    if(!rows) return '';
    return `<div class="cth">도움을 받을 곳</div>${rows}`;
  }catch(e){ return ''; }
}

/* ---------- 이해도 확인 10문항 → 이수 확인서 ---------- */
const QUIZ=[   // 게임 속 상황과 1:1. O 4개 · X 6개
  {q:'민원인이 폭언하며 위협하면, 내 민원이니 끝까지 혼자 응대해야 한다.', a:false,
   why:'안전거리를 두고 동료·관리자에게 도움을 요청합니다. 폭언·위협은 혼자 감당할 일이 아니며, 기록을 남기고 기관 보호조치를 요청할 수 있습니다.'},
  {q:'욕설·폭언이 계속되는 전화는, 경고 안내 후에도 멈추지 않으면 통화를 끝내고 보고할 수 있다.', a:true,
   why:'2024년 민원처리법 시행령 개정으로 욕설·협박·성희롱 등 폭언 시 통화를 끝낼 근거가 생겼습니다. 먼저 종료 가능성을 안내하고, 계속되면 끝낸 뒤 관리자에게 보고합니다.'},
  {q:'계단을 내려가면서 짧은 메시지를 확인하는 정도는 괜찮다.', a:false,
   why:'화면을 보며 걸으면 발밑을 보지 못합니다. 계단에서는 휴대폰을 넣고 난간을 잡고, 확인은 멈춰 서서 합니다.'},
  {q:'현장에 잠깐 들어가는 것이라면 안전모·안전화는 생략해도 된다.', a:false,
   why:'낙하물·전도 사고는 "잠깐" 사이에 일어납니다. 보호구 착용은 선택이 아니라 출입 조건입니다.'},
  {q:'폭염경보 때는 무더위 시간대(14~17시)의 야외 작업을 멈추고, 물·그늘·휴식을 지킨다.', a:true,
   why:'고용노동부 기준: 체감온도 33℃ 이상이면 2시간마다 20분 이상 휴식, 폭염경보(체감 35℃ 이상) 때는 14~17시 옥외작업 중지입니다.'},
  {q:'맨홀 같은 밀폐공간에서 사람이 쓰러지면, 즉시 들어가 구조하는 것이 원칙이다.', a:false,
   why:'밀폐공간 재해자 중 상당수는 보호구 없이 구하러 들어간 사람입니다. 들어가지 말고 119에 신고하고, 구조는 공기호흡기·송기마스크를 갖춘 사람이 합니다.'},
  {q:'직장 내 괴롭힘을 당하면 날짜별로 기록을 남기고 고충상담 창구에 상담할 수 있다.', a:true,
   why:'혼자 참으면 마음건강이 무너집니다. 날짜별 기록은 이후 조사·보호조치의 근거가 되고, 고충상담 내용은 본인 동의 없이 알려지지 않습니다.'},
  {q:'동료가 "다 그만두고 싶다"고 말하면, "힘내" 한마디로 격려해 주면 충분하다.', a:false,
   why:'판단·조언 대신 끝까지 듣고, 혼자 두지 말고 EAP·마음건강 상담 등 지원제도로 연결합니다. 위기라고 느껴지면 자살예방 상담전화 109(24시간).'},
  {q:'지진으로 건물이 흔들리는 동안에는 바로 밖으로 뛰어나가야 한다.', a:false,
   why:'흔들리는 동안 움직이면 떨어지는 물건·유리에 다칩니다. 책상 아래에서 머리를 보호하고, 멈추면 계단으로 대피합니다.'},
  {q:'화재경보가 울리면 소지품은 두고 즉시 대피하며, 엘리베이터 대신 계단을 이용한다.', a:true,
   why:'연기·유독가스는 몇 분 만에 복도를 채웁니다. 엘리베이터는 정전·연기 유입으로 갇힐 수 있습니다.'}
];
let quizDone=false, quizScore=0, eduCode='';
/* 이수 코드: 날짜(YYMMDD)-점수(2자리)-무작위 4자-검사 1자. 검사 글자가 맞아야 유효 → 손으로 지어낸 코드는 대부분 걸러진다.
   ponytail: 서버 없이 만드는 코드라 마음먹고 위조하면 막을 수 없다. 출결이 법적 효력을 가져야 하면 내부 교육 시스템 연동으로. */
const CODE_AB='ACDEFGHJKLMNPQRTUVWXY34679';
function codeCheck(body){ let h=0; for(const c of body) h=(h*31+c.charCodeAt(0))%9973; return CODE_AB[h%CODE_AB.length]; }
function makeCode(score){
  const d=new Date(), p=n=>String(n).padStart(2,'0');
  let r=''; for(let i=0;i<4;i++) r+=CODE_AB[Math.floor(Math.random()*CODE_AB.length)];
  const body=`${String(d.getFullYear()).slice(2)}${p(d.getMonth()+1)}${p(d.getDate())}-${p(score)}-${r}`;
  return body+'-'+codeCheck(body);
}
(function(){
  let qi=0;
  const $=id=>document.getElementById(id);
  function showQ(){
    const q=QUIZ[qi];
    $('qNum').textContent=`${qi+1} / ${QUIZ.length}`;
    $('qText').textContent=q.q;
    $('qBtns').hidden=false; $('qFeed').hidden=true;
  }
  function answer(v){
    const q=QUIZ[qi], ok=(v===q.a);
    if(ok) quizScore++;
    sfx(ok?'safe':'danger');
    const r=$('qRes'); r.className=ok?'ok':'no';
    r.textContent=(ok?'✔ 정답입니다':'✖ 다시 생각해 볼까요')+` — 정답은 ${q.a?'O':'X'}`;
    $('qWhy').textContent=q.why;
    $('qBtns').hidden=true; $('qFeed').hidden=false;
    $('qNext').textContent=qi<QUIZ.length-1?'다음 문항':'이수 확인서 보기';
  }
  $('qO').onclick=()=>answer(true);
  $('qX').onclick=()=>answer(false);
  $('qNext').onclick=()=>{
    if(qi<QUIZ.length-1){ qi++; showQ(); }
    else{ quizDone=true; eduCode=makeCode(quizScore); openCert(); }
  };
  window.startQuiz=function(){ qi=0; quizScore=0; showQ(); stopBgm(); show('quiz'); };
})();

function openCert(){
  const d=new Date(), p=n=>String(n).padStart(2,'0');
  document.getElementById('cWhen').textContent=`${d.getFullYear()}. ${p(d.getMonth()+1)}. ${p(d.getDate())}. ${p(d.getHours())}:${p(d.getMinutes())}`;
  document.getElementById('cDate').textContent=`${d.getFullYear()}년 ${d.getMonth()+1}월 ${d.getDate()}일`;
  // 공문서로 출력되므로 결과에서 이모지는 뺀다 (흑백 인쇄에서 깨진다)
  const t=document.getElementById('endTitle').textContent.replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE0F}\u{200D}]/gu,'').trim();
  document.getElementById('cResult').textContent=`${t} · 되돌린 횟수 ${G.rewinds}회 · 함께한 동료 ${G.crew}명`;
  { const h=String(((window.OUR_CONTACTS||{}).확인서_머리글)||'').trim(), e=document.getElementById('cOrg'); e.textContent=h; e.hidden=!h; }   // 시 채택 전이라 기본은 비움
  document.getElementById('cQuiz').textContent=`${QUIZ.length}문항 중 ${quizScore}문항 정답`;
  document.getElementById('cCode').textContent=eduCode;
  document.getElementById('cLog').innerHTML=G.log.length
    ? G.log.slice(-3).map(l=>`<div class="cl"><b>${l.q}</b><br>선택: ${l.bad}<br><i>✔ ${l.good}</i></div>`).join('')   // A4 한 장에 들어가게 최근 3건만
      + (G.log.length>3?`<div class="cl">외 ${G.log.length-3}건은 게임 끝 화면의 되짚기에서 확인할 수 있습니다.</div>`:'')
    : '<div class="cl">위험한 선택 없이 하루를 마쳤습니다.</div>';
  document.getElementById('certContacts').innerHTML=contactsHTML(true);
  stopBgm(); show('cert');
}
(function(){
  const nm=document.getElementById('cName'), dp=document.getElementById('cDept');
  const sync=()=>{ document.getElementById('cNameP').textContent=nm.value||'　　　　　';
                   document.getElementById('cDeptP').textContent=dp.value||'　　　　　'; };
  nm.addEventListener('input',sync); dp.addEventListener('input',sync); sync();
  document.getElementById('btnCert').onclick=()=>{ quizDone?openCert():startQuiz(); };
  document.getElementById('cPrint').onclick=()=>window.print();
  const TT=document.title;                              // PDF로 저장할 때 파일 이름 = 「안전교육 이수확인서_성명」 (담당자가 모으기 쉽게)
  addEventListener('beforeprint',()=>{ document.title='안전교육 이수확인서_'+(nm.value.trim()||'성명'); });
  addEventListener('afterprint',()=>{ document.title=TT; });
  document.getElementById('cClose').onclick=()=>{ hideOv(); show('ending'); resumeBgm(); };
})();

"""
rep("document.getElementById('btnAgain').onclick=()=>{",
    EDU_JS + "document.getElementById('btnAgain').onclick=()=>{", '교육용 스크립트(연락처·퀴즈·확인서)')

rep("  show('ending'); kind==='fail'?resumeBgm():playBgm(6);",
    "  document.getElementById('endContacts').innerHTML=contactsHTML(false);\n"
    "  quizDone=false;                                     // 새 판이면 이해도 확인도 새로\n"
    "  { const fin=G.stage>=STAGES.length, bc=document.getElementById('btnCert');   // 이수는 18:00 퇴근까지 해낸 판만\n"
    "    bc.disabled=!fin; bc.textContent=fin?'이해도 확인 · 이수':'끝까지 퇴근해야 이수됩니다'; }\n"
    "  show('ending'); kind==='fail'?resumeBgm():playBgm(6);",
    '엔딩에 연락처 + 퀴즈 초기화')

# ── 5) 시작 화면 안내 (QR 자리) ──────────────────────────────────
a = s.index('  /* QR(원본만): 오른쪽 아래 구석 */')
b = s.index('  .endbtns{display:flex', a)
s = s[:a] + """  /* QR 대신 맨 아래에 안내 문구 (그림 기준: 1em = 그림 100px → 글자 18px, 폭은 카드와 같은 가운데 648px) */
  #startNote{position:absolute;left:7.81%;bottom:.5%;width:84.38%;box-sizing:border-box;text-align:center;
    font-size:.18em;line-height:1.45;color:#dfe9f5;word-break:keep-all;
    background:#0a1322e0;border:.06em solid #ffffff26;border-radius:.7em;padding:.5em .7em .45em;
    text-shadow:0 1px 3px #000}
  #startNote b{color:#8fe3a4}
  body:has(#start.on) #snd{bottom:calc(env(safe-area-inset-bottom) + 92px)}   /* 첫 화면에선 소리 버튼을 안내 상자 위로 */
  /* 용인시 교육용 표시 — 안내 상자 맨 아래 작은 줄(따로 띄우면 상자와 겹쳤다) · 버전(오른쪽 위 구석) */
  #yiFoot{display:block;margin-top:.35em;padding-top:.35em;border-top:1px solid #ffffff1f;font-size:.88em;line-height:1.4;color:#d6e2ee;opacity:1}
  #yiVer{position:absolute;right:8.6%;top:.3%;font-size:.13em;color:#ffffffb8;text-shadow:0 1px 2px #000}
""" + s[b:]
print('  수정: 시작 화면 안내 CSS')
rep('      <div class="siro"><img src="ui/siro.webp" alt=""><b>시러용</b></div>\n      <div class="alerthead">⚠ 사고 3초 전</div>\n',
    '      <div class="acSign" aria-hidden="true">⚠</div>\n      <div class="alerthead">사고 3초 전</div>\n', '사고 3초 전: 시러용 대신 ⚠ 표지')
rep("charPop(ART.siro.src,'시러용!','아쉬운 선택은 시러용','💢','bad')", "charPop('data:,','아쉬운 선택','더 안전한 방법이 있었어요','⚠','bad noimg')", '아쉬운 선택: 캐릭터 없이 글자만')
rep("'joa_L','joa_R','siro',", "'joa_L','joa_R',", '시러용 그림 미리 받기 제외')
rep('  #acBox .siro{', '  #acBox .acSign{font:900 min(13vh,96px)/1 sans-serif;color:#ffcf3a;text-shadow:0 0 18px #ff3b2f99,0 4px 0 #8a1c14;margin:0 0 2px;animation:joaWig .45s 3 ease-in-out}\n  #joaPop.noimg img{display:none}\n  #acBox .siro{', '⚠ 표지 모양')
rep('<div id="awardTag"><b>🏆 2026 공무원연금공단 공모전 최우수상</b><span>AI 활용 재해예방 콘텐츠 · 제작 맹기영(용인시)</span></div>',
    '<div id="awardTag"><b>🏆 공무원연금공단 공모전 최우수상 원작</b><span>용인시 직원 교육용으로 다시 만든 판 · 제작 맹기영</span></div>',
    '수상 띠: 이 판은 원작 기반')
rep('      <button id="btnStart">출근하기 <span>›</span></button>\n',
    '      <button id="btnStart">출근하기 <span>›</span></button>\n'
    '      <div id="startNote">개인정보 수집 없음 · <b>인터넷 없이</b> 동작 · 약 10분<br>'
    '끝까지 하면 <b>이수 코드</b>와 확인서가 나옵니다'
    '<small id="yiFoot">직원 재해예방 교육<br>원작: 2026 공무원연금공단 AI 활용 재해예방 콘텐츠 공모전 최우수상</small></div>\n'
    '      <div id="yiVer">용인시 교육용 v1.0 (2026.12.)</div>\n',
    '시작 화면 안내 문구')

# ── 6) 우리 기관 연락처 파일 ─────────────────────────────────────
CONTACTS_FILE = '''/* ─────────────────────────────────────────────────────────────
   메모장으로 열어 따옴표 안만 고치세요.

   예시)  { 상황: "마음건강 상담",  곳: "인사관리과 복지팀",  번호: "031-000-0000" },

   우리 기관 연락처 — 이 파일만 고치면 게임 안 표시가 바뀝니다.
   · 따옴표("") 안의 내용만 채우세요.
   · 따옴표와 쉼표(,)는 지우지 마세요.
   · 처음에는 전국 공통 번호가 들어 있습니다. 우리 기관 담당 부서·번호로 바꾸세요.
   · 곳·번호를 비워 둔 줄은 게임 화면에 나오지 않습니다. 줄을 더 넣어도 됩니다.
   · 확인서_머리글: 이수 확인서 맨 위에 나올 기관·부서명. 비워 두면 나오지 않습니다.
   · 고친 뒤 저장하고 게임을 새로고침하면 바로 반영됩니다.
   ───────────────────────────────────────────────────────────── */
window.OUR_CONTACTS = {

  확인서_머리글: "",

  목록: [
    { 상황: "민원인 폭언·위협",   곳: "위급하면 경찰",   번호: "112" },
    { 상황: "마음건강 상담",      곳: "정신건강 상담",   번호: "1577-0199" },
    { 상황: "청사 화재·대피",     곳: "화재 신고",       번호: "119" },
    { 상황: "공무상 재해 신청",   곳: "공무원연금공단",  번호: "1588-4321" }
  ]
};
'''
rep('<script>', '<script src="우리기관-연락처.js"></script>\n<script>', '연락처 파일 불러오기')

# ── 7) 길 색을 빌드 때 미리 뽑아 둔다 (file:// 로 열면 getImageData 가 막힌다) ──
BGS = ['0_commute', '1_office', '2_civil', '3_field', '4_peer', '5_evac', '6_home', '0b_gate_in', '5b_gate_out']
HZF = 0.352


def median_block(im, yf, wf, hf):
    iw, ih = im.size
    w, h = max(4, round(iw * wf)), max(4, round(ih * hf))
    x0, y0 = round(iw / 2 - w / 2), round(ih * yf - h / 2)
    px = np.asarray(im.crop((x0, y0, x0 + w, y0 + h))).reshape(-1, 3)
    return 'rgb(%d,%d,%d)' % tuple(int(np.sort(px[:, c])[len(px) // 2]) for c in range(3))


tones = []
for n in BGS:
    im = Image.open(os.path.join(SRC, 'bg', n + '.webp')).convert('RGB')
    tones.append([median_block(im, HZF + (1 - HZF) * .10, .035, .012),
                  median_block(im, HZF + (1 - HZF) * .45, .10, .02),
                  median_block(im, .97, .26, .03)])
rep("const bgOk=T=>T.im&&T.im.complete&&T.im.naturalWidth>0;",
    '\n/* 길 색: 빌드 때 배경 그림에서 미리 뽑아 둔다 — 파일을 그냥 열어도 같은 색이 나오게 */\n['
    + ',\n '.join('[' + ','.join("'%s'" % c for c in t) + ']' for t in tones)
    + '].forEach((t,i)=>{ TH[i].tone=t; });\n'
    + "const bgOk=T=>T.im&&T.im.complete&&T.im.naturalWidth>0;", '길 색 미리 계산')

assert not re.search(r'https?://', re.sub(r'<meta property="og:(url|image)"[^>]*>', '', s)), '외부 주소가 남아 있다'   # og 미리보기 주소는 요청을 만들지 않는다

# ── 담당자용 이수 코드 확인 도구 (게임과 같은 검사식) ─────────────────
_ab = re.search(r"const CODE_AB='([^']+)'", s).group(1)
_chk = re.search(r"function codeCheck\(body\)\{.*?\}\n", s, re.S).group(0)
CHECKER = '''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>이수 코드 확인 — 퇴근까지 살아남기</title>
<style>body{font-family:system-ui,"Malgun Gothic",sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#1a1a1a}
h1{font-size:20px}textarea{width:100%;height:180px;font:14px/1.5 monospace;box-sizing:border-box}
button{margin:10px 0;padding:8px 18px;font-size:15px}table{border-collapse:collapse;width:100%;font-size:14px}
td,th{border-bottom:1px solid #ddd;padding:6px;text-align:left}.ok{color:#1f7a3d;font-weight:700}.no{color:#c0392b;font-weight:700}
p.s{color:#555;font-size:13px;line-height:1.6}</style></head><body>
<h1>이수 코드 확인</h1>
<p class="s">설문·게시판에서 모은 내용을 그대로 붙여 넣으세요(한 줄에 한 명, 예: <code>홍길동 261204-09-K7QF-M</code>).
코드가 게임에서 만들어진 형식인지, 날짜와 이해도 점수가 무엇인지 보여 주고, 같은 코드가 여러 번 나오면(남의 코드를 베낀 경우 등) 알려 줍니다.
인터넷 없이 동작하며 아무것도 저장·전송하지 않습니다.</p>
<textarea id="in" placeholder="홍길동 261204-09-K7QF-M"></textarea>
<button id="go">확인하기</button> <span id="sum"></span>
<table id="out"></table>
<script>
const CODE_AB='@AB@';
@CHK@
const esc=t=>t.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const norm=t=>t.toUpperCase().replace(/[\\u2010-\\u2015\\u2212\\uFF0D]/g,'-').replace(/\\s*-\\s*/g,'-');   // 휴대폰이 바꾼 긴 줄표·띄어쓰기도 받아 준다
document.getElementById('go').onclick=()=>{
  let ok=0,no=0,dup=0; const rows=[], cnt={};
  const lines=document.getElementById('in').value.split(/\\n/).filter(l=>l.trim());
  const ms=lines.map(l=>norm(l).match(/(\\d{6})-(\\d{2})-([A-Z0-9]{4})-([A-Z0-9])/));
  ms.forEach(m=>{ if(m) cnt[m[0]]=(cnt[m[0]]||0)+1; });
  lines.forEach((line,i)=>{ const m=ms[i];
    const valid=!!m && codeCheck(m[1]+'-'+m[2]+'-'+m[3])===m[4], twice=valid&&cnt[m[0]]>1;
    valid?ok++:no++; if(twice) dup++;
    const info=valid?`20${m[1].slice(0,2)}.${m[1].slice(2,4)}.${m[1].slice(4)} · 이해도 ${+m[2]}/10`+(twice?` · <b class="no">같은 코드 ${cnt[m[0]]}번</b>`:''):'형식이 다르거나 잘못 적힌 코드';
    rows.push(`<tr><td>${esc(line.trim())}</td><td class="${valid?'ok':'no'}">${valid?'유효':'확인 필요'}</td><td>${info}</td></tr>`);
  });
  document.getElementById('out').innerHTML='<tr><th>입력</th><th>결과</th><th>내용</th></tr>'+rows.join('');
  document.getElementById('sum').textContent=`유효 ${ok}건 · 확인 필요 ${no}건`+(dup?` · 같은 코드 ${dup}건`:'');
};
</script></body></html>
'''.replace('@AB@', _ab).replace('@CHK@', _chk)

GUIDE = '''퇴근까지 살아남기 — 용인시 직원 교육용으로 다시 만든 판
(용인시 교육용 v1.0, 2026.12.)
원작: 2026 공무원연금공단 AI 활용 재해예방 콘텐츠 공모전 최우수상(출품 399건 중 2위)
이 판은 원작을 바탕으로 용인시 직원 교육용으로 다시 만든 것입니다.

■ 나눠 주는 법 (편한 것 하나)
  1. 링크 보내기: @URL@
     카카오톡·문자·메일로 보내면 휴대폰·PC에서 바로 열립니다. 설치·회원가입이 없습니다.
  2. 이 압축 파일 쓰기: 인터넷이 안 되는 업무망 PC에서는 아래 '여는 법'대로 엽니다.
  3. 기관 서버에 올리기: 풀린 폴더를 통째로 시 누리집·교육 시스템 서버에 올리면
     그 주소로 똑같이 동작합니다(그림·소리·HTML 파일뿐이라 서버 프로그램이 필요 없습니다).

■ 여는 법 (압축 파일)
  1. 압축 파일을 마우스 오른쪽 → [압축 풀기]로 폴더에 풉니다.
     (압축 파일 안에서 바로 열면 그림이 나오지 않을 수 있습니다)
  2. 풀린 폴더의 index.html 을 더블클릭합니다.
  3. 브라우저는 Chrome 또는 Edge 를 권장합니다.
  - 인터넷 연결이 필요 없습니다. 설치도 필요 없습니다.
  - 처음에는 소리가 꺼져 있습니다. 오른쪽 아래 스피커 버튼으로 켤 수 있습니다.

■ 교육 진행
  - 한 판 약 10분 (게임 약 5~7분 + 이해도 확인 O/X 10문항 + 이수 확인서)
  - 18:00 퇴근까지 해낸 판만 이수됩니다. 중간에 사고로 끝나면 다시 출근해 끝까지 하면 됩니다.
  - 끝나면 이수 코드(예: 261204-09-K7QF-M)와 이수 확인서가 나옵니다.
    · 이수 코드: 성명과 함께 담당자가 안내한 설문·게시판에 적게 하세요.
    · 이수 확인서: [인쇄 · PDF로 저장] 버튼으로 A4 한 장에 인쇄됩니다.
      PDF 파일 이름은 '안전교육 이수확인서_성명'으로 저장됩니다.

■ 담당자가 할 일
  1. 우리기관-연락처.js 를 메모장으로 열어 곳·번호를 따옴표 안에 채웁니다.
     (민원인 폭언·위협 / 마음건강 상담 / 청사 화재·대피 / 공무상 재해 신청, 필요하면 줄 추가)
     확인서_머리글 칸에 기관·부서명을 적으면 이수 확인서 맨 위에 나옵니다(비워 두면 안 나옴).
     처음에는 전국 공통 번호(112 / 정신건강 상담 1577-0199 / 119 / 공무원연금공단 1588-4321)가
     들어 있습니다. 우리 기관 담당 부서로 바꿔 저장한 뒤 게임을 새로 열면 반영됩니다.
     곳·번호를 비워 둔 줄은 화면에 나오지 않습니다.
     (링크로 나눠 주는 판의 연락처를 바꾸려면 아래 문의처로 알려 주세요)
  2. 모은 이수 코드는 이수코드-확인.html 을 열어 붙여 넣으면
     유효 여부·이수 날짜·이해도 점수를 한 번에 확인할 수 있습니다.
     같은 코드가 두 번 이상 나오면 '같은 코드'로 표시합니다(남의 코드를 베낀 경우 등).

■ 자주 묻는 질문
  - 소리가 안 나요 → 오른쪽 아래 스피커 버튼을 누르세요(처음엔 꺼져 있습니다).
    휴대폰 미디어 음량도 확인하세요.
  - 인쇄·PDF 저장이 안 돼요 → 카카오톡 안에서 열면 인쇄가 안 될 수 있습니다.
    확인서 화면을 캡처해 두면 됩니다(이수 코드만 있으면 이수 확인이 됩니다).
    인쇄가 꼭 필요하면 링크를 Chrome·삼성 인터넷·사파리에서 여세요.
  - 중간에 나가면 이어서 할 수 있나요 → 기록을 저장하지 않으므로 처음부터 다시 합니다.
  - PC에서도 되나요 → 됩니다. 마우스로 좌우로 끌거나 키보드 ← → 로 고릅니다.

■ 개인정보
  - 어떤 개인정보도 수집·저장·전송하지 않습니다.
  - 확인서에 입력한 성명·소속도 화면과 인쇄물에만 쓰이고 저장되지 않습니다.
  - 이 기기에 기억하는 것은 '소리 켜기/끄기' 설정 하나뿐입니다.

■ 제작 정보
  - 조아용: 용인특례시 캐릭터 (시 사용 승인 전 — 승인 뒤 공식 그림으로 바꾸거나 뺄 예정)
  - 그림·배경음악: 생성형 AI(Google Gemini)로 만들어 다듬었습니다. 효과음은 프로그램으로 직접 합성했습니다.
  - 안전수칙 해설: 고용노동부·행정안전부·소방청·보건복지부 등의 공개 기준을 따랐습니다(2026.12. 기준).

■ 문의
  기흥구 상하동 행정복지센터 맹기영 주무관
'''.replace('@URL@', OG_URL)

# ── 내보내기 ─────────────────────────────────────────────────────
if os.path.isdir(DST):
    # 빌드 폴더는 통째로 지우고 새로 만든다 → 사람이 넣어 둔 그림(제미나이 저장 등 png·jpg, 빌드 결과물은 전부 webp)은 새소재 폴더로 옮겨 살린다
    KEEP_DIR = r'C:\Users\mgy80\Desktop\퇴근까지살아남기_새소재'
    for dp, _, fns in os.walk(DST):
        for fn in fns:
            if fn.lower().endswith(('.png', '.jpg', '.jpeg')) and fn != 'og.jpg' and os.path.isdir(KEEP_DIR):   # og.jpg 는 빌드 결과물
                shutil.move(os.path.join(dp, fn), os.path.join(KEEP_DIR, fn))
                print('  옮김(빌드 폴더에 있던 그림 → 새소재):', fn)
    shutil.rmtree(DST)
os.makedirs(DST)
io.open(os.path.join(DST, 'index.html'), 'w', encoding='utf-8').write(s)
io.open(os.path.join(DST, '우리기관-연락처.js'), 'w', encoding='utf-8').write(CONTACTS_FILE)
io.open(os.path.join(DST, '이수코드-확인.html'), 'w', encoding='utf-8').write(CHECKER)
io.open(os.path.join(DST, '사용 안내.txt'), 'w', encoding='utf-8-sig', newline='\r\n').write(GUIDE)   # 메모장 호환: BOM + CRLF
SKIP = {'qr.webp', 'title_full.webp', 'title.webp', 'siro.webp'}   # siro: 교육판은 시러용을 쓰지 않는다(보관_캐릭터\ 에 보관)       # 교육용은 QR 을 쓰지 않는다 · 옛 첫 화면 그림은 안 쓴다
for d in ('bg', 'ui', 'chars', 'audio'):
    os.makedirs(os.path.join(DST, d))
    for fn in os.listdir(os.path.join(SRC, d)):
        if fn in SKIP or (d == 'chars' and fn.startswith('j')):   # 점프 그림은 더 이상 안 쓴다
            continue
        shutil.copy2(os.path.join(SRC, d, fn), os.path.join(DST, d, fn))

if os.path.exists(ZIP):
    os.remove(ZIP)
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _d, files in os.walk(DST):
        for fn in files:
            full = os.path.join(root, fn)
            z.write(full, os.path.join('퇴근까지 살아남기 (교육용)', os.path.relpath(full, DST)))

n = sum(len(f) for _r, _d, f in os.walk(DST))
size = sum(os.path.getsize(os.path.join(r, f)) for r, _d, fs in os.walk(DST) for f in fs)
print(f'\n폴더 : {DST}  ({n}개 / {size/1024/1024:.2f} MB)')
print(f'압축 : {ZIP}  ({os.path.getsize(ZIP)/1024/1024:.2f} MB)')
