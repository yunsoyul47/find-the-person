import streamlit as st
import random
import json
import time
import hashlib
from datetime import datetime

# ============================================================
# SHERLOCK HOLMES - THE VARIABLE MYSTERY
# Streamlit single-file edition
# ============================================================

st.set_page_config(
    page_title="Sherlock Holmes | The Variable Mystery",
    page_icon="♜",
    layout="wide",
    initial_sidebar_state="expanded"
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Crimson+Text:wght@400;600;700&family=Noto+Serif+KR:wght@400;500;600;700&display=swap');
:root { --gold:#c7a66a; --gold2:#e3c98e; --ink:#11100e; --panel:#1b1916; --panel2:#24211c; --paper:#e8dcc0; --muted:#a99d87; --red:#8d3934; }
html, body, [class*="css"] { font-family:'Crimson Text','Noto Serif KR',serif; }
.stApp { background: radial-gradient(ellipse at 50% 0%, #30291f 0%, #171512 48%, #0d0c0a 100%); color:#e8dfce; }
header[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.5rem; padding-bottom:3rem; max-width:1500px; }
h1,h2,h3 { font-family:'Cinzel','Noto Serif KR',serif !important; color:var(--gold2) !important; letter-spacing:1px; }
p,li,label,span,div { color:inherit; }
.hero { min-height:340px; padding:58px 38px; border:1px solid #806b47; border-radius:5px; background:
linear-gradient(90deg,rgba(10,9,8,.96),rgba(15,12,9,.72),rgba(10,9,8,.88)),
repeating-linear-gradient(0deg,transparent 0 3px,rgba(255,255,255,.015) 4px 5px),
radial-gradient(circle at 70% 40%,#65513a,#17130f 62%);
box-shadow:0 20px 60px #0009; position:relative; overflow:hidden; }
.hero:after { content:""; position:absolute; inset:12px; border:1px solid #c7a66a55; pointer-events:none; }
.hero-kicker { color:#c7a66a; font:600 12px Cinzel,serif; letter-spacing:5px; }
.hero-title { color:#ead8b3; font:800 clamp(34px,5vw,66px) Cinzel,serif; line-height:1.05; margin:18px 0 8px; text-shadow:0 4px 18px #000; }
.hero-sub { color:#c6b99f; font:italic 22px 'Crimson Text',serif; letter-spacing:2px; }
.hero-copy { color:#b9ad98; max-width:650px; font-size:18px; line-height:1.65; margin-top:25px; }
.panel { background:linear-gradient(145deg,#26221c,#171512); border:1px solid #625139; border-radius:5px; padding:20px 22px; box-shadow:0 8px 25px #0005; margin-bottom:14px; }
.paper { background:#e5d8ba; color:#2b241b; padding:22px; border-radius:3px; box-shadow:0 8px 24px #0007; border:1px solid #a58c61; }
.paper * { color:#2b241b !important; }
.kicker { color:#b99b63; font:600 11px Cinzel,serif; letter-spacing:3px; text-transform:uppercase; }
.gold-line { height:1px; background:linear-gradient(90deg,transparent,#a88b59,transparent); margin:15px 0; }
.stat { background:#211e19; border:1px solid #554832; padding:13px; text-align:center; border-radius:4px; }
.stat-num { color:#e1c58b; font:700 27px Cinzel,serif; }
.stat-label { color:#a99d87; font-size:12px; letter-spacing:1px; }
.suspect { background:linear-gradient(135deg,#2a261f,#171512); border:1px solid #65543a; padding:15px; border-radius:4px; min-height:150px; }
.portrait { width:64px; height:76px; border:1px solid #a78a58; background:linear-gradient(145deg,#63513a,#191612); display:flex; align-items:center; justify-content:center; color:#e5cf9e; font:700 25px Cinzel,serif; float:left; margin-right:13px; }
.evidence { border-left:3px solid #b5965f; background:#25211b; padding:12px 15px; margin:8px 0; }
.muted { color:#a99d87; }
.scene { min-height:240px; padding:28px; border:1px solid #655238; border-radius:4px; background:
linear-gradient(0deg,rgba(10,9,8,.88),rgba(10,9,8,.25)),
radial-gradient(ellipse at 50% 120%,#8a6538 0%,#403020 28%,#171512 72%);
position:relative; overflow:hidden; }
.scene:before { content:""; position:absolute; width:180px;height:260px;right:9%;bottom:-80px;background:linear-gradient(90deg,#090807,#423323,#090807);opacity:.65;transform:skew(-8deg); }
.scene:after { content:""; position:absolute; width:240px;height:240px;right:5%;top:-120px;border-radius:50%;background:#d5a95a;filter:blur(65px);opacity:.15; }
.scene > * { position:relative; z-index:1; }
div.stButton > button { background:linear-gradient(180deg,#9b7b49,#705631) !important; color:#fff1d2 !important; border:1px solid #c5a66c !important; border-radius:3px !important; font-family:'Cinzel','Noto Serif KR',serif !important; letter-spacing:.5px; transition:all .2s ease; }
div.stButton > button:hover { background:linear-gradient(180deg,#b18e55,#87683b) !important; transform:translateY(-2px); box-shadow:0 5px 16px #0007; }
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"],.stNumberInput input { background:#171512 !important; color:#eee2cb !important; border:1px solid #67563b !important; }
.stProgress > div > div { background:linear-gradient(90deg,#80613b,#d6b775) !important; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#171511,#0e0d0b); border-right:1px solid #5a4930; }
[data-testid="stSidebar"] * { color:#d9cdb5; }
hr { border-color:#5a4930 !important; }
div[data-testid="stExpander"] { border:1px solid #5c4b33; background:#1c1915; }
small { color:#a99d87 !important; }
@keyframes fadein { from{opacity:0;transform:translateY(8px)} to{opacity:1;transform:translateY(0)} }
.fade { animation:fadein .7s ease both; }
.fog { position:absolute; left:-30%; width:160%; height:55px; background:#d8d2c5; opacity:.035; filter:blur(22px); animation:drift 18s linear infinite; }
@keyframes drift { from{transform:translateX(-10%)} to{transform:translateX(18%)} }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# -------------------- DATA --------------------
FIRST_NAMES = ["아서","에드먼드","헨리","빅터","찰스","프레더릭","토머스","알프레드","제임스","에드워드","마거릿","엘리너","빅토리아","클라라","베아트리스","샬럿","이사벨","아그네스"]
LAST_NAMES = ["애슈턴","블랙우드","휘트모어","페어팩스","애버리","몽고메리","그레이브스","애들러","해링턴","웰스","캐번디시","로웰"]
JOBS = ["저택의 집사","유명한 외과의사","골동품 수집가","가문의 변호사","사교계 명사","전직 군 장교","개인 비서","기차역 직원","화가","신문 기자","은행가","가정교사"]
PLACES = ["블랙우드 저택","베이커 스트리트의 하숙집","세인트 제임스 호텔","안개 낀 화이트채플 골목","대영박물관 인근 서재","워털루 기차역","메이페어의 골동품 상점","템스 강변의 별장"]
CASE_TYPES = ["의문의 사망 사건","고가 보석 도난","유언장 위조","기밀문서 실종","협박 편지","밀실 미스터리","역사적 유물 도난","저택 내부 절도"]
MOTIVES = ["오래된 상속 분쟁","숨겨진 채무를 감추기 위해","과거의 배신에 대한 복수","가문의 명예를 지키기 위해","위조 사실이 드러나는 것을 막기 위해","비밀 거래의 증거를 없애기 위해","오랫동안 감춰진 혈연관계를 지키기 위해"]
OBJECTS = ["멈춰버린 회중시계","찢어진 편지","황동 열쇠","젖은 발자국","가죽 장갑","반쯤 남은 잔","낡은 기차표","봉인된 서류","은제 담배 케이스","작은 유리병","암호가 적힌 메모","흙 묻은 손수건"]
SECRETS = ["피해자에게 큰 빚을 지고 있었다","사건 전날 몰래 저택을 방문했다","가문의 유언장 내용을 알고 있었다","피해자의 편지를 숨기고 있었다","사건 당일 자신의 행적 일부를 감췄다","오래전 피해자와 다툰 적이 있다","금지된 거래에 연루되어 있었다"]
RELATIONS = ["오랜 친구","사업 동업자","친척","고용인","주치의","법률 대리인","라이벌","비밀스러운 후원자"]
LOCATIONS = ["서재","응접실","온실","복도","정원","마차 대기실","주방","개인 침실"]
EVIDENCE_TEMPLATES = [
    ("찢어진 편지","서재 책상 아래에서 발견된 편지 조각에는 누군가의 서명이 남아 있다."),
    ("멈춘 회중시계","유리 표면에 미세한 흠집이 있으며 시곗바늘은 특정 시각을 가리킨다."),
    ("황동 열쇠","손잡이 부분에 희미한 푸른색 섬유가 끼어 있다."),
    ("젖은 발자국","창가에서 복도 방향으로 이어지는 발자국이 발견되었다."),
    ("기차표 조각","사건 당일 저녁 발행된 표로, 목적지 일부가 찢겨 있다."),
    ("암호 메모","짧은 알파벳 배열과 숫자가 적힌 종이 조각이다."),
    ("은제 담배 케이스","표면에 이니셜이 새겨져 있고 최근 닦아낸 흔적이 있다."),
    ("장갑 한 짝","손목 안쪽에 진흙과 작은 금속 가루가 묻어 있다.")
]
PUZZLE_NAMES = ["암호 해독", "시간표 추리", "문서 복원", "증거 연결"]

def unique_person(exclude):
    for _ in range(100):
        n = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
        if n not in exclude:
            return n
    return "알 수 없는 인물 " + str(random.randint(100,999))

def make_case():
    seed = random.randrange(10**8, 10**9)
    random.seed(seed)
    ctype = random.choice(CASE_TYPES)
    place = random.choice(PLACES)
    victim = unique_person(set())
    count = random.randint(4,7)
    suspects = []
    used = {victim}
    for i in range(count):
        name = unique_person(used); used.add(name)
        suspects.append({
            "id": f"s{i}", "name":name, "age":random.randint(25,68),
            "job":random.choice(JOBS), "relation":random.choice(RELATIONS),
            "personality":random.choice(["침착하고 신중함","말수가 적고 경계심이 강함","사교적이지만 계산적임","신경질적이고 예민함","자신감이 지나칠 정도로 강함","온화하지만 속내를 드러내지 않음"]),
            "secret":random.choice(SECRETS), "alibi":random.choice(LOCATIONS),
            "statement":random.choice(["그 시간에는 혼자 있었습니다.","피해자와 짧게 대화했을 뿐입니다.","정확한 시각은 기억나지 않습니다.","다른 사람에게 물어보면 알 수 있을 겁니다.","그곳에는 가지 않았습니다."]),
            "interviewed":False, "portrait":random.choice(["A","B","C","D","E","F"])
        })
    culprit = random.choice(suspects)
    motive = random.choice(MOTIVES)
    crime_time = random.choice(["19:10","19:20","19:30","19:40","19:50","20:00"])
    culprit["alibi"] = "서재"
