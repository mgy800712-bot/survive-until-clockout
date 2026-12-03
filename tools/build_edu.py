# 용인시 직원 안전교육 배포본을 만든다. (게임 원본은 건드리지 않는다)
#   1) 기본 음소거   2) 관리자 모드 제거   3) QR·외부 공유 제거
#   4) 엔딩 → 이해도 확인 3문항 → 이수 확인서(인쇄·PDF, 저장·전송 없음)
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
ZIP = r'C:\Users\mgy80\Desktop\퇴근까지 살아남기 (용인시 교육용).zip'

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
rep("""const VOL=0.55; let cur=-1, muted=false;
try{ muted=localStorage.getItem('sm')==='1'; }catch(e){}""",
    """const VOL=0.55; let cur=-1, muted=true;            // 교육용: 사무실이라 소리 없이 시작
try{ const v=localStorage.getItem('sm'); if(v!==null) muted=(v==='1'); }catch(e){}""",
    '기본 음소거')

# ── 2) 관리자 모드 제거 / 3) QR 제거 ──────────────────────────────
cut('  <!-- 관리자 모드 -->', '  <!-- QR -->', '관리자 모드 마크업')
cut('/* ---------- 관리자 모드 ---------- */', "document.getElementById('btnStart').onclick",
    '관리자 모드 스크립트 (A키·시계 3탭)')
cut('  <!-- QR -->', '  <!-- 엔딩 -->', 'QR 창 마크업')
rep('  <button id="qr" aria-label="QR 코드 보기">▣ QR</button>\n', '', 'QR 버튼')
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
  <!-- 이해도 확인 (3문항) -->
  <div class="ov" id="quiz">
    <div id="quizBox">
      <div class="qhead"><span>이해도 확인</span><span id="qNum">1 / 3</span></div>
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
        <h2>안전교육 이수 확인서</h2>
        <p class="csub">「퇴근까지 살아남기」 · 공무원 재해예방 체험교육<br>2026 공무원연금공단 AI 재해예방 콘텐츠 공모전 최우수상 수상작</p>
      </div>
      <table class="cf">
        <tr><th>성명</th><td><input id="cName" type="text" maxlength="20" placeholder="직접 입력" autocomplete="off"><span class="pv" id="cNameP"></span></td></tr>
        <tr><th>소속</th><td><input id="cDept" type="text" maxlength="30" placeholder="직접 입력" autocomplete="off"><span class="pv" id="cDeptP"></span></td></tr>
        <tr><th>이수일시</th><td><span id="cWhen"></span></td></tr>
        <tr><th>결과</th><td><span id="cResult"></span></td></tr>
        <tr><th>이해도</th><td><span id="cQuiz"></span></td></tr>
      </table>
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
  .ctrow .ctv.empty{color:#7d8ea0;font-weight:400;letter-spacing:1px}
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
  #certPaper .ch{text-align:center;border-bottom:2px solid #1a1a1a;padding-bottom:12px;margin-bottom:16px}
  #certPaper h2{font-size:20px;margin:0 0 4px;color:#1a1a1a;letter-spacing:-.5px}
  #certPaper .csub{font-size:12px;margin:0;color:#555;opacity:1;line-height:1.55}
  #certPaper .cf{width:100%;border-collapse:collapse;font-size:13px;margin-bottom:16px}
  #certPaper .cf th{width:72px;text-align:left;padding:7px 0;color:#555;font-weight:700;vertical-align:top}
  #certPaper .cf td{padding:7px 0;border-bottom:1px solid #e3e3e3}
  #certPaper input{width:100%;max-width:220px;padding:5px 8px;border:1px solid #bbb;border-radius:6px;
    font-family:inherit;font-size:13px;color:#1a1a1a;background:#fff}
  #certPaper .pv{display:none}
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
    #certPaper .cl,#certPaper .cnote,#certPaper .cdate,#certPaper .csign{break-inside:avoid;page-break-inside:avoid}
    .noprint{display:none !important}
  }
  /* PC 가로 화면: 양옆 검은 여백 대신 게임 아트를 흐리게 깔아 준다 */
  @media (min-width:860px){
    body{background:#070b14}
    body::before{content:'';position:fixed;inset:-50px;z-index:0;
      background:url(bg/title_full.webp) center/cover no-repeat;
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
    const org=S(C.기관명); let empty=0;
    const rows=list.map(r=>{ r=(r&&typeof r==='object')?r:{};
      const v=[S(r.곳),S(r.번호)].filter(Boolean).join(' · '); if(!v) empty++;
      return `<div class="ctrow"><span class="ctl">${S(r.상황)}</span><span class="ctv${v?'':' empty'}">${v||'☐☐☐-☐☐☐☐'}</span></div>`;
    }).join('');
    if(!rows) return '';
    const hint=empty?`<div class="cthint">※ <code>우리기관-연락처.js</code> 파일을 열어 채우면 이 자리에 실제 연락처가 표시됩니다.</div>`:'';
    return `<div class="cth">${org?org+' ':''}도움을 받을 곳</div>${rows}${forPrint?'':hint}`;
  }catch(e){ return ''; }
}

/* ---------- 이해도 확인 3문항 → 이수 확인서 ---------- */
const QUIZ=[
  {q:'민원인이 폭언하며 위협하면, 내 민원이니 끝까지 혼자 응대해야 한다.', a:false,
   why:'안전거리를 두고 동료·관리자에게 도움을 요청합니다. 폭언·위협은 혼자 감당할 일이 아니며, 기록을 남기고 기관 보호조치를 요청할 수 있습니다.'},
  {q:'화재경보가 울리면 소지품은 두고 즉시 대피하며, 엘리베이터 대신 계단을 이용한다.', a:true,
   why:'화재 초기 1~2분이 생사를 가릅니다. 엘리베이터는 정전·연기 유입으로 갇힐 수 있습니다.'},
  {q:'동료가 "다 그만두고 싶다"고 말하면, "힘내" 한마디로 격려해 주면 충분하다.', a:false,
   why:'판단·조언 대신 끝까지 듣고, 혼자 두지 말고 EAP·마음건강 상담 등 지원제도로 연결합니다. 위기라고 느껴지면 자살예방 상담전화 109(24시간).'}
];
let quizDone=false, quizScore=0;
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
    else{ quizDone=true; openCert(); }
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
  document.getElementById('cQuiz').textContent=`${QUIZ.length}문항 중 ${quizScore}문항 정답`;
  document.getElementById('cLog').innerHTML=G.log.length
    ? G.log.map(l=>`<div class="cl"><b>${l.q}</b><br>선택: ${l.bad}<br><i>✔ ${l.good}</i></div>`).join('')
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
  document.getElementById('cClose').onclick=()=>{ hideOv(); show('ending'); resumeBgm(); };
})();

"""
rep("document.getElementById('btnAgain').onclick=()=>{",
    EDU_JS + "document.getElementById('btnAgain').onclick=()=>{", '교육용 스크립트(연락처·퀴즈·확인서)')

rep("  show('ending'); resumeBgm();",
    "  document.getElementById('endContacts').innerHTML=contactsHTML(false);\n"
    "  quizDone=false;                                     // 새 판이면 이해도 확인도 새로\n"
    "  show('ending'); resumeBgm();",
    '엔딩에 연락처 + 퀴즈 초기화')

# ── 5) 시작 화면 안내 (QR 자리) ──────────────────────────────────
a = s.index('  /* QR: 그림 속 가짜 QR을 지운 자리에 진짜 QR을 얹는다 */')
b = s.index('  #start .tile.gd b', a)
s = s[:a] + """  /* 그림 속 QR 자리에 안내 문구를 얹는다 */
  #startNote{position:absolute;left:7%;top:88.2%;width:86%;text-align:center;
    font-size:min(2.5vh,12.5px);line-height:1.5;color:#dfe9f5;
    background:#0a1322d9;border:1px solid #ffffff26;border-radius:.16em;padding:.7em .6em;
    text-shadow:0 1px 3px #000}
  #startNote b{color:#8fe3a4}
""" + s[b:]
print('  수정: 시작 화면 안내 CSS')
rep('      <button id="btnStart">출근하기 <span>›</span></button>\n',
    '      <button id="btnStart">출근하기 <span>›</span></button>\n'
    '      <div id="startNote">개인정보를 수집하지 않으며, <b>인터넷 연결 없이</b> 동작합니다 ·'
    ' 한 판 약 3분 · 끝까지 하면 <b>이수 확인서</b>를 인쇄할 수 있습니다</div>\n',
    '시작 화면 안내 문구')

# ── 6) 우리 기관 연락처 파일 ─────────────────────────────────────
CONTACTS_FILE = '''/* ─────────────────────────────────────────────────────────────
   우리 기관 연락처 — 이 파일만 고치면 게임 안 표시가 바뀝니다.

   · 메모장으로 열어서 따옴표("") 안의 내용만 채우세요.
   · 따옴표와 쉼표(,)는 지우지 마세요.
   · 비워 두면 게임 화면에 빈 칸(☐)으로 표시됩니다.
   · 고친 뒤 저장하고 게임을 새로고침하면 바로 반영됩니다.
   ───────────────────────────────────────────────────────────── */
window.OUR_CONTACTS = {

  기관명: "",          // 예: "용인시청"

  목록: [
    { 상황: "민원인 폭언·위협",   곳: "", 번호: "" },
    { 상황: "마음건강 상담",      곳: "", 번호: "" },
    { 상황: "현장점검·보호구",    곳: "", 번호: "" },
    { 상황: "청사 화재·대피",     곳: "", 번호: "" },
    { 상황: "공무상 재해 신청",   곳: "", 번호: "" }
  ]
};
'''
rep('<script>', '<script src="우리기관-연락처.js"></script>\n<script>', '연락처 파일 불러오기')

# ── 7) 길 색을 빌드 때 미리 뽑아 둔다 (file:// 로 열면 getImageData 가 막힌다) ──
BGS = ['0_commute', '1_office', '2_civil', '3_field', '4_lounge', '5_evac', '6_home', '0b_gate_in', '5b_gate_out']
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

assert not re.search(r'https?://', s), '외부 주소가 남아 있다'

# ── 내보내기 ─────────────────────────────────────────────────────
if os.path.isdir(DST):
    shutil.rmtree(DST)
os.makedirs(DST)
io.open(os.path.join(DST, 'index.html'), 'w', encoding='utf-8').write(s)
io.open(os.path.join(DST, '우리기관-연락처.js'), 'w', encoding='utf-8').write(CONTACTS_FILE)
SKIP = {'qr.webp'}                                        # 교육용은 QR 을 쓰지 않는다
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
