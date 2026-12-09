import hashlib
import html
import json
import math
import os
import random
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st

# =====================================================================
# 0. 페이지 설정 및 전역 상수
# =====================================================================
st.set_page_config(
    page_title="셜록 홈즈: 안개 속의 진실 — 빅토리아 추리 시뮬레이션",
    page_icon="🕵️‍♂️",
    layout="wide",
    initial_sidebar_state="expanded",
)

SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".sherlock_saves")
HISTORY_FILE = os.path.join(SAVE_DIR, "case_history.json")
ACTIVE_SAVE_FILE = os.path.join(SAVE_DIR, "active_case.json")

LOCATIONS: List[Dict[str, str]] = [
    {
        "id": "baker_street",
        "name": "221B 베이커가 서재",
        "subtitle": "밀랍 촛불과 서류, 현미경이 놓인 추리의 거점",
        "era": "빅토리아 시대 · 1889년 밤",
        "atmosphere": "타오르는 벽난로 잔불과 은은한 밀랍 촛불, 낡은 가죽 장정 서적과 확대경의 향기",
        "palette": "warm_candle",
    },
    {
        "id": "victorian_street",
        "name": "안개 낀 런던 자갈길",
        "subtitle": "가스등 불빛과 젖은 돌바닥, 짙은 템스 강 안개",
        "era": "18세기 말~빅토리아 런던 외곽",
        "atmosphere": "코끝을 스치는 석탄 매연과 젖은 돌냄새, 멀리서 울리는 마차 바퀴와 종소리",
        "palette": "fog_gaslamp",
    },
    {
        "id": "belgravia_manor",
        "name": "벨그레이비아 귀족 저택",
        "subtitle": "벨벳 커튼과 초상화, 은은한 샹들리에 그림자",
        "era": "상류층 살롱 · 심야",
        "atmosphere": "묵직한 호두나무 패널과 촛대, 비싼 향수와 와인 잔이 남긴 은밀한 긴장",
        "palette": "burgundy_velvet",
    },
    {
        "id": "whitechapel_alley",
        "name": "화이트채플 뒷골목",
        "subtitle": "공장 굴뚝 연기와 벽돌 골목, 스산한 가스등",
        "era": "동부 산업지구 · 자정 무렵",
        "atmosphere": "공장 굴뚝에서 피어오르는 짙은 연기와 쇠 냄새, 낮게 깔린 회색 안개",
        "palette": "industrial_fog",
    },
    {
        "id": "paddington_station",
        "name": "패딩턴 증기 기차역",
        "subtitle": "철골 아치 천장과 뿜어져 나오는 백색 증기",
        "era": "증기기관차 승강장 · 새벽",
        "atmosphere": "거친 증기 분출음과 석탄 그을음, 황동 시계와 여행 가방들의 분주한 그림자",
        "palette": "steam_brass",
    },
    {
        "id": "scotland_yard",
        "name": "스코틀랜드 야드 수사과",
        "subtitle": "사건 파일 철과 청동 램프, 취조석의 긴장감",
        "era": "런던 경시청 본부 · 야간 당직",
        "atmosphere": "잉크 냄새와 서류 묶음, 녹색 차양 램프 아래 펼쳐진 수사 보고서",
        "palette": "emerald_archive",
    },
    {
        "id": "langham_hotel",
        "name": "랭햄 올드 호텔",
        "subtitle": "고풍스러운 로비와 대리석 기둥, 붉은 카펫",
        "era": "명문 호텔 · 심야 객실 라인",
        "atmosphere": "조용한 발걸음과 촛불 스탠드, 비밀스러운 약속과 묵직한 목재 도어",
        "palette": "gilded_lobby",
    },
    {
        "id": "bloomsbury_antiques",
        "name": "블룸즈버리 골동품 상점",
        "subtitle": "황동 나침반·고지도·밀랍 인장이 쌓인 진열장",
        "era": "학술·고서 지구 · 박명",
        "atmosphere": "오래된 양피지와 송진 향, 유리 진열장 너머로 반사되는 황금빛 램프",
        "palette": "antique_gold",
    },
    {
        "id": "british_museum_square",
        "name": "대영박물관 주변 광장",
        "subtitle": "석조 열주와 안개 낀 가로등, 차가운 밤공기",
        "era": "블룸즈버리 광장 · 안개 자욱한 밤",
        "atmosphere": "거대한 석조 기둥과 그림자, 바람에 실려 오는 안개와 희미한 가로등 불빛",
        "palette": "stone_mist",
    },
]

CASE_TEMPLATES: List[Dict[str, Any]] = [
    {
        "case_type": "밀실 독살 및 유언장 위조 사건",
        "title": "황금 회중시계와 붉은 밀랍의 만찬",
        "crime_time": "22:45",
        "time_window": "22:30 ~ 23:00 사이",
        "victim_name": "에드워드 밴더빌트 경",
        "victim_role": "퇴역 해군 제독이자 대지주",
        "motive": "새로 작성된 유언장에서 상속권이 박탈될 위기와 과거 해군 군수품 비리 은폐",
        "method": "비상용 아몬드향 독극물(시안화물 결정)을 브랜디 잔 테두리에 소량 도포하여 심장마비로 위장",
        "culprit_key_clue": "clue_brandy_phial",
        "culprit_contradiction": "22:40경 서재 복도에서 촛불을 들고 나가는 모습이 목격되었으나 정원에 있었다고 주장",
        "prologue": (
            "짙은 템스 강 안개가 벨그레이비아 저택의 창문을 핥던 밤, 퇴역 제독 에드워드 밴더빌트 경이 "
            "서재 안락의자에서 숨진 채 발견되었습니다. 테이블 위에는 멎어버린 황금 회중시계와 반쯤 남은 "
            "브랜디 잔, 그리고 찢어진 밀랍 봉인 편지가 놓여 있었습니다. 겉보기엔 고령의 심장마비였으나, "
            "잔 가장자리의 미세한 결정과 어긋난 시계 바늘, 그리고 방문객들의 엇갈린 진술이 피비린내 나는 "
            "음모를 가리키고 있습니다. 촛불이 흔들리는 어둠 속에서 진실의 조각을 맞춰야 합니다."
        ),
        "ending_culprit": (
            "모든 단서와 시간표의 모순이 하나로 맞물리자 범인의 표정이 굳어집니다. 브랜디 잔에서 검출된 "
            "독극물 잔여물, 찢어진 유언장 초안의 필적, 그리고 22:40경 서재 복도를 지나간 목격 증언은 "
            "우연이 아니었습니다. 범인은 상속과 비리 은폐를 위해 치밀하게 죽음을 연출했으나, 멈춘 회중시계와 "
            "밀랍 흔적이라는 작은 허점을 남겼습니다. 셜록 홈즈의 차분한 추궁 끝에 범행의 전말이 드러나고, "
            "안개 걷힌 새벽빛과 함께 런던의 또 다른 밤이 막을 내립니다."
        ),
        "ending_innocent": (
            "논리의 실마리가 끝내 완전히 엮이지 못한 채 수사가 마무리됩니다. 일부 정황은 포착되었으나 "
            "결정적 증거와 알리바이 모순의 연결고리가 흐릿해, 범인은 안개 속 그림자처럼 법망의 틈을 노립니다. "
            "베이커가의 촛불은 여전히 꺼지지 않은 채, 놓친 단서와 뒤틀린 시간표의 교훈을 남깁니다."
        ),
    },
    {
        "case_type": "증기기관차 급행열차 밀서 절도 및 살인",
        "title": "패딩턴 증기의 잔영과 암호화된 밀서",
        "crime_time": "01:15",
        "time_window": "01:00 ~ 01:30 사이",
        "victim_name": "아서 펜들턴",
        "victim_role": "왕실 조약 문서 운반 특사",
        "motive": "극비 외교 밀서를 가로채 대륙 세력에 넘기고 거액의 밀약금을 챙기려는 배신",
        "method": "열차 승강장 대기실의 가스등이 꺼진 틈을 노려 둔기로 급소를 가격한 뒤 여행 가방으로 위장",
        "culprit_key_clue": "clue_cipher_dispatch",
        "culprit_contradiction": "01:10경 기차표 검표 기록이 남아 있음에도 내내 호텔 객실에 머물렀다고 진술",
        "prologue": (
            "새벽 안개가 패딩턴 기차역의 철골 아치 아래로 낮게 깔린 시각, 왕실 특사 아서 펜들턴이 "
            "대기실 벤치 옆에서 의식을 잃은 채 쓰러진 뒤 숨졌습니다. 그가 품고 있던 암호화 밀서와 "
            "황동 열쇠가 사라졌고, 주변에는 젖은 석탄재와 찢어진 전보지가 흩어져 있었습니다. "
            "증기 기관차의 굉음과 가스등의 떨림 속에서 용의자들은 저마다 완벽한 알리바이를 내세우지만, "
            "검표 시각과 암호문 조각이 거짓말을 폭로하려 하고 있습니다."
        ),
        "ending_culprit": (
            "해독된 암호 밀서와 승강장 검표 기록, 그리고 현장 단서가 교차하며 범인의 알리바이가 무너집니다. "
            "새벽 1시 10분경 기차역에 모습을 드러낸 흔적과 숨겨둔 밀서의 단서는 범인이 특사의 동선을 "
            "미리 파악하고 있었음을 증명합니다. 진실이 밝혀지자 패딩턴의 거친 증기 소리 위로 차가운 정의의 "
            "추론이 울려 퍼집니다."
        ),
        "ending_innocent": (
            "몇몇 단서를 손에 넣었으나 핵심 증거와 진술의 모순을 끝까지 봉합하지 못했습니다. 범인은 "
            "짙은 기차역 증기와 안개 속으로 몸을 숨길 기회를 얻었고, 암호화된 밀서의 진실은 미완의 "
            "과제로 남습니다."
        ),
    },
    {
        "case_type": "골동품 상점 저주받은 유물 밀매 살인",
        "title": "블룸즈버리의 황동 나침반과 검은 잉크",
        "crime_time": "21:50",
        "time_window": "21:40 ~ 22:05 사이",
        "victim_name": "클라라 몽고메리",
        "victim_role": "고고학 유물 감정사 겸 수집가",
        "motive": "위조 골동품 감정 사실이 폭로되는 것을 막고 희귀 유물 독점권을 차지하려는 탐욕",
        "method": "진열장 뒤 어둠 속에서 무거운 황동 촛대로 가격한 뒤 사고사로 꾸미려 함",
        "culprit_key_clue": "clue_antique_ledger",
        "culprit_contradiction": "21:45경 골동품점 뒷문 골목에서 목격되었으나 대영박물관 광장에 있었다고 주장",
        "prologue": (
            "블룸즈버리 골동품 상점의 유리 진열장 사이로 촛불 그림자가 길게 늘어진 밤, 감정사 클라라 "
            "몽고메리가 진열장 바닥에서 숨진 채 발견되었습니다. 깨진 황동 나침반과 검은 잉크가 쏟아진 "
            "감정 장부, 그리고 낯선 밀랍 인장이 찍힌 봉투가 현장을 지키고 있습니다. '저주받은 유물'이라는 "
            "소문이 돌고 있지만, 셜록 홈즈의 눈에는 두려움보다 계산된 범행의 흔적이 선명합니다."
        ),
        "ending_culprit": (
            "감정 장부의 위조 기록과 현장 단서, 그리고 21:45경 뒷골목 목격 진술이 완벽하게 맞물립니다. "
            "범인은 감정 결과가 공개되기 직전 유물을 탈취하려다 치명적인 실수를 저질렀습니다. "
            "황동 나침반의 바늘이 멈춘 자리에서 진실이 드러나며 사건은 결정적인 매듭을 짓습니다."
        ),
        "ending_innocent": (
            "단서의 일부가 드러났음에도 결정적 추론의 고리가 완전히 이어지지 않았습니다. 범인의 거짓 "
            "알리바이를 파고들 결정적 한 수가 부족해, 사건은 어두운 골동품 상점의 그림자 속에 머뭅니다."
        ),
    },
    {
        "case_type": "화이트채플 공장가 비밀 결사 협박 살인",
        "title": "화이트채플의 굴뚝 연기와 밀서",
        "crime_time": "00:20",
        "time_window": "00:05 ~ 00:35 사이",
        "victim_name": "토머스 블랙우드",
        "victim_role": "철강 공장 감사관이자 탐사 기자",
        "motive": "공장 안전 은폐와 불법 자금 세탁 폭로 기사를 막기 위한 입막음 살인",
        "method": "자정 무렵 어두운 골목에서 기습 공격 후 젖은 자갈길로 흔적을 지우려 시도",
        "culprit_key_clue": "clue_factory_manifest",
        "culprit_contradiction": "00:15경 공장 골목 가스등 아래에서 포착되었으나 랭햄 호텔에 있었다고 진술",
        "prologue": (
            "굴뚝 연기와 짙은 안개가 화이트채플의 젖은 자갈길을 뒤덮은 자정, 탐사 기자 토머스 블랙우드가 "
            "어두운 벽돌 골목에서 습격을 당해 쓰러졌습니다. 그의 외투 안주머니에는 공장 장부 사본과 "
            "피 묻은 경고장이 남아 있었고, 가스등 불빛 아래 낯선 발자국과 단서가 희미하게 빛나고 있습니다. "
            "침묵을 강요하는 거대한 그림자 속에서 진실을 밝혀내야 합니다."
        ),
        "ending_culprit": (
            "공장 장부 단서와 현장 흔적, 그리고 00:15경 골목 목격 진술의 모순이 드러나며 범인의 변명이 "
            "산산조각 납니다. 진실을 파헤치려던 기자의 기록은 헛되지 않았고, 화이트채플의 안개 위로 "
            "명쾌한 추리의 결말이 내려집니다."
        ),
        "ending_innocent": (
            "현장의 단서를 일부 확보했으나 결정적 연결고리를 완성하지 못해 범인을 특정하는 데 이르지 "
            "못했습니다. 차가운 안개와 굴뚝 연기 속에 진실의 단편이 흩어진 채 남습니다."
        ),
    },
]

SUSPECT_POOL: List[Dict[str, str]] = [
    {
        "id": "suspect_1",
        "name": "줄리안 크로프트",
        "role": "가문 법률 고문 겸 집행인",
        "appearance": "회색 정장과 얇은 안경, 차분하지만 날카로운 눈빛의 중년 신사",
        "alibi_base": "사건 시각 무렵에는 랭햄 올드 호텔 로비에서 서류를 검토하고 있었다고 주장합니다.",
        "secret": "막대한 도박 빚을 졌으며, 피해자의 재산 관리 장부에서 수상한 자금 이체 흔적이 있습니다.",
        "avatar_style": "lawyer",
    },
    {
        "id": "suspect_2",
        "name": "엘리노어 바스케스",
        "role": "예술품 중개인 겸 사교계 인사",
        "appearance": "짙은 에메랄드빛 드레스와 진주 목걸이, 침착한 미소 뒤의 긴장감",
        "alibi_base": "그 시각 대영박물관 주변 광장을 산책하며 밤공기를 쐬고 있었다고 말합니다.",
        "secret": "피해자와 비밀리에 거래하던 희귀 문서의 행방을 알고 있으며, 현장 근처에서 목격되었습니다.",
        "avatar_style": "aristocrat",
    },
    {
        "id": "suspect_3",
        "name": "마커스 쏜튼",
        "role": "수석 기사 겸 야간 감독관",
        "appearance": "기름때 묻은 작업 조끼와 거친 손마디, 묵묵하고 경계심 가득한 표정",
        "alibi_base": "범행 시간 내내 자신의 숙소나 대기실에서 쉬고 있었기 때문에 현장에 갈 일이 없었다고 주장합니다.",
        "secret": "사건 시각 직전 핵심 현장 인근에서 목격되었으며, 특정 물품의 반출 경위를 숨기고 있습니다.",
        "avatar_style": "engineer",
    },
    {
        "id": "suspect_4",
        "name": "빅터 하딩",
        "role": "전직 정보원 겸 골동품 거래상",
        "appearance": "낡은 트렌치코트와 짙은 그림자 진 눈매, 능청스러운 말투의 사내",
        "alibi_base": "사건 시각에는 221B 인근 거리나 역 승강장 근처에 없었고 완전히 다른 곳에 있었다고 주장합니다.",
        "secret": "암호문과 밀랍 인장 제작에 능숙하며, 피해자와 금전적 갈등을 겪었습니다.",
        "avatar_style": "broker",
    },
]

# =====================================================================
# 1. 저장소 및 세션 상태 유틸리티 (단서 열기 오류 방지 핵심)
# =====================================================================
def ensure_storage_dir() -> None:
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
    except OSError:
        pass


def load_json_safe(path: str, default: Any) -> Any:
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if data is not None else default
    except Exception:
        return default


def save_json_safe(path: str, payload: Any) -> None:
    ensure_storage_dir()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_recent_culprits() -> List[str]:
    history = load_json_safe(HISTORY_FILE, [])
    if not isinstance(history, list):
        return []
    culprits = [item.get("culprit_name", "") for item in history if isinstance(item, dict) and item.get("culprit_name")]
    return culprits[-3:]


def record_completed_case(case_data: Dict[str, Any], verdict: Dict[str, Any]) -> None:
    history = load_json_safe(HISTORY_FILE, [])
    if not isinstance(history, list):
        history = []

    seed_val = case_data.get("seed", "")
    existing_ids = {h.get("seed") for h in history if isinstance(h, dict)}
    if seed_val in existing_ids:
        return

    entry = {
        "seed": seed_val,
        "case_number": case_data.get("case_number", "CASE-000"),
        "title": case_data.get("title", "무제 사건"),
        "case_type": case_data.get("case_type", "추리 사건"),
        "culprit_id": case_data.get("culprit_id", ""),
        "culprit_name": case_data.get("culprit_name", ""),
        "selected_suspect_name": verdict.get("selected_suspect_name", ""),
        "score": verdict.get("score", 0),
        "grade": verdict.get("grade", "C"),
        "solved": bool(verdict.get("solved", False)),
        "discovered_clues": sum(1 for c in case_data.get("clues", []) if c.get("discovered")),
        "total_clues": len(case_data.get("clues", [])),
        "solved_puzzles": sum(1 for p in case_data.get("puzzles", []) if p.get("solved")),
        "total_puzzles": len(case_data.get("puzzles", [])),
        "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    history.append(entry)
    save_json_safe(HISTORY_FILE, history)


def save_active_case_to_disk() -> None:
    case_data = st.session_state.get("case_data")
    if isinstance(case_data, dict) and case_data:
        snapshot = {
            "case_data": case_data,
            "current_location": st.session_state.get("current_location", "baker_street"),
            "active_tab": st.session_state.get("active_tab", "현장 조사"),
            "selected_clue_id": st.session_state.get("selected_clue_id"),
            "selected_suspect_id": st.session_state.get("selected_suspect_id"),
            "notebook_notes": st.session_state.get("notebook_notes", ""),
            "board_links": st.session_state.get("board_links", []),
            "board_notes": st.session_state.get("board_notes", ""),
            "hint_level": st.session_state.get("hint_level", 0),
            "interrogation_log": st.session_state.get("interrogation_log", []),
            "verdict_result": st.session_state.get("verdict_result"),
            "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        save_json_safe(ACTIVE_SAVE_FILE, snapshot)


def clear_active_case_disk() -> None:
    if os.path.exists(ACTIVE_SAVE_FILE):
        try:
            os.remove(ACTIVE_SAVE_FILE)
        except OSError:
            pass


# =====================================================================
# 2. 무작위 사건 생성기 (정답 분리, 논리 일관성, 중복 범인 방지)
# =====================================================================
def generate_case(seed: Optional[int] = None) -> Dict[str, Any]:
    if seed is None:
        seed = random.randint(100000, 999999)
    rng = random.Random(seed)

    recent_culprits = get_recent_culprits()
    template = rng.choice(CASE_TEMPLATES)

    # 용의자 4명 선택 및 셔플
    suspects_raw = rng.sample(SUSPECT_POOL, k=4)
    suspects: List[Dict[str, Any]] = []
    for idx, s in enumerate(suspects_raw):
        s_copy = dict(s)
        s_copy["index"] = idx
        s_copy["interrogated"] = False
        s_copy["contradiction_exposed"] = False
        s_copy["questions_asked"] = []
        suspects.append(s_copy)

    # 직전 사건 범인과 중복되지 않도록 범인 선정
    candidate_suspects = [s for s in suspects if s["name"] not in recent_culprits]
    if not candidate_suspects:
        candidate_suspects = suspects
    culprit = rng.choice(candidate_suspects)
    culprit_id = culprit["id"]

    # 장소 배정
    loc_ids = [loc["id"] for loc in LOCATIONS]
    rng.shuffle(loc_ids)

    clues: List[Dict[str, Any]] = [
        {
            "id": template["culprit_key_clue"],
            "title": "결정적 물증 및 흔적",
            "category": "물증",
            "is_letter": False,
            "seal_label": "",
            "location_id": loc_ids[0],
            "discovered": False,
            "inspected_deep": False,
            "summary": "현장에서 확보된 핵심 물증으로 범행 수법과 시각을 직접 가리킵니다.",
            "observation": (
                f"세밀한 관찰 결과, {template['method']}의 흔적과 {template['crime_time']} 전후의 "
                f"정황이 선명하게 남아 있습니다. {culprit['name']}의 진술과 대조할 결정적 단서입니다."
            ),
            "deep_analysis": (
                f"[정밀 감식 보고] 물증의 성분과 잔류 흔적은 {template['crime_time']} 무렵의 범행 시각과 일치하며, "
                f"현장 동선상 {culprit['name']}의 알리바이와 정면으로 충돌합니다. 범행 동기({template['motive']})와도 "
                "직접적인 접점이 확인되었습니다."
            ),
            "notebook_entry": f"[결정적 물증] {template['title']} 관련 핵심 물증 확보 — {culprit['name']}의 동선과 연결됨.",
        },
        {
            "id": "clue_secret_letter",
            "title": "밀랍 봉인된 비밀 편지",
            "category": "편지·밀서",
            "is_letter": True,
            "seal_label": "붉은 밀랍 인장 · 비밀 서신",
            "location_id": loc_ids[1],
            "discovered": False,
            "inspected_deep": False,
            "summary": "짙은 붉은 밀랍으로 봉인된 양피지 편지입니다. 봉인을 뜯으면 은밀한 거래 내역이 드러납니다.",
            "observation": (
                f"봉인을 조심스레 열자 굵은 세리프 필체로 적힌 밀서가 펼쳐집니다. '{template['crime_time']} 이전 "
                f"약속을 어기면 모든 장부와 비밀을 폭로하겠다'는 경고와 함께 {culprit['name']}의 이해관계가 "
                "암시되어 있습니다."
            ),
            "deep_analysis": (
                f"[문서·필적 분석] 종이의 섬유질과 잉크 건조 시점을 분석한 결과, 사건 당일 밤 작성된 서신입니다. "
                f"범행 동기인 '{template['motive']}'를 뒷받침하며, {culprit['name']}가 사건 현장에 개입할 "
                "충분한 이유가 있었음을 보여줍니다."
            ),
            "notebook_entry": f"[비밀 편지] 밀랍 봉인 해제 완료 — {culprit['name']}의 이해관계와 범행 동기 암시.",
        },
        {
            "id": "clue_stopped_clock",
            "title": "멈춘 회중시계와 현장 시각표",
            "category": "시간 단서",
            "is_letter": False,
            "seal_label": "",
            "location_id": loc_ids[2],
            "discovered": False,
            "inspected_deep": False,
            "summary": "충격으로 바늘이 멈춰 선 회중시계와 현장 메모입니다.",
            "observation": (
                f"시계 바늘은 {template['crime_time']} 직후에 멈춰 있습니다. 주변 발자국과 촛불의 녹아내린 "
                f"길이를 따져보면 실제 범행 시각은 {template['time_window']} 사이로 좁혀집니다."
            ),
            "deep_analysis": (
                f"[시간 역산 분석] 촛농의 응고 상태와 시계 내부 기어의 손상 각도를 역산한 결과, "
                f"{template['crime_time']} 전후에 급격한 충돌이 있었음이 확실합니다."
            ),
            "notebook_entry": f"[시간 단서] 범행 추정 시각 {template['crime_time']} ({template['time_window']}) 확인.",
        },
        {
            "id": "clue_witness_receipt",
            "title": "구겨진 통행 영수증과 메모",
            "category": "기록 단서",
            "is_letter": True,
            "seal_label": "접힌 관청·역무 기록",
            "location_id": loc_ids[3],
            "discovered": False,
            "inspected_deep": False,
            "summary": "접힌 종이를 펼치면 시각이 찍힌 통행·역무 기록이 나타납니다.",
            "observation": (
                f"종이를 펼치자 {template['crime_time']} 무렵 인근 동선을 통과한 기록과 "
                f"'{template['culprit_contradiction']}'라는 메모 조각이 확인됩니다."
            ),
            "deep_analysis": (
                f"[기록 대조] 해당 기록의 발행 시각과 서명은 위조 흔적이 없으며, "
                f"{culprit['name']}가 주장한 알리바이와 명백히 어긋납니다."
            ),
            "notebook_entry": f"[기록 단서] {culprit['name']}의 알리바이 모순을 뒷받침하는 통행 기록 발견.",
        },
        {
            "id": "clue_residue_sample",
            "title": "미세한 분말 및 잉크 흔적",
            "category": "보조 단서",
            "is_letter": False,
            "seal_label": "",
            "location_id": loc_ids[4],
            "discovered": False,
            "inspected_deep": False,
            "summary": "손수건과 책상 모서리에 묻어 있던 특이한 분말과 잉크 얼룩입니다.",
            "observation": (
                f"확대경으로 살펴보니 {template['method']}과 연관된 물질의 미세한 흔적이 묻어 있습니다. "
                "범인이 서둘러 현장을 빠져나가며 남긴 부주의한 흔적입니다."
            ),
            "deep_analysis": (
                "[감식 보충] 분말 입자의 크기와 성분은 일반적인 생활 먼지와 다릅니다. "
                "현장 출입자의 동선을 좁히는 데 유용한 보조 증거입니다."
            ),
            "notebook_entry": "[보조 단서] 현장 잔류 분말·잉크 흔적 확보 — 범행 수법과 연관.",
        },
        {
            "id": "clue_torn_ledger",
            "title": "찢어진 장부 페이지",
            "category": "보조 단서",
            "is_letter": True,
            "seal_label": "봉인된 문서 조각",
            "location_id": loc_ids[5],
            "discovered": False,
            "inspected_deep": False,
            "summary": "반으로 찢어진 장부 조각으로, 금전 흐름과 비밀 약속의 단서가 적혀 있습니다.",
            "observation": (
                f"문서를 펼쳐 읽자 피해자와 관계자들의 금전 거래 내역이 드러납니다. "
                f"'{template['motive']}'와 맞물리는 결정적 배경 설명이 포함되어 있습니다."
            ),
            "deep_analysis": (
                "[장부 대조] 숫자 기입 방식과 필체를 대조한 결과, 범행 동기를 입증하는 중요한 정황입니다."
            ),
            "notebook_entry": "[보조 단서] 찢어진 장부 페이지 확보 — 금전적·권력적 범행 동기 확인.",
        },
    ]

    # 사건 시간표 (알리바이 모순 포함)
    timeline: List[Dict[str, Any]] = [
        {
            "time": "21:30",
            "event": "사건 전야 모임 및 서신 전달",
            "detail": "관련 인물들이 사건 전후 동선과 서류 전달을 두고 엇갈린 움직임을 보이기 시작합니다.",
            "is_contradiction": False,
            "suspect_id": suspects[0]["id"],
            "verified": False,
        },
        {
            "time": template["crime_time"],
            "event": f"추정 범행 시각 ({template['time_window']})",
            "detail": (
                f"{culprit['name']}은(는) 자신의 알리바이를 주장하지만, "
                f"{template['culprit_contradiction']} 정황이 포착되었습니다."
            ),
            "is_contradiction": True,
            "suspect_id": culprit_id,
            "verified": False,
        },
        {
            "time": "01:45",
            "event": "현장 발견 및 초기 통보",
            "detail": "멈춘 시계와 현장 단서가 보존된 채 사건이 접수되었고, 용의자들의 진술이 기록되기 시작합니다.",
            "is_contradiction": False,
            "suspect_id": suspects[1]["id"],
            "verified": False,
        },
    ]

    # 논리 퍼즐 3종 (암호 해독, 알리바이 추리, 증거 연결)
    cipher_word = rng.choice(["TRUTH", "ALIBI", "CANDLE", "SHADOW"])
    shifted_cipher = "".join(chr(((ord(ch) - 65 + 3) % 26) + 65) for ch in cipher_word)

    puzzles: List[Dict[str, Any]] = [
        {
            "id": "puzzle_cipher",
            "title": "카이사르 암호 해독 (+3 역이동)",
            "kind": "암호 해독",
            "prompt": (
                f"밀서 여백에 적힌 암호문은 알파벳을 3칸 밀어 만든 암호입니다. "
                f"암호문 '{shifted_cipher}'을 원래 영문 단어로 해독하세요 (대문자 입력)."
            ),
            "hint": "예: 'D'는 3칸 뒤로 가면 'A'가 됩니다. 각 글자를 알파벳 순서로 3칸씩 앞으로 당겨보세요.",
            "answer": cipher_word,
            "solved": False,
        },
        {
            "id": "puzzle_alibi",
            "title": "시간표와 알리바이 모순 추리",
            "kind": "알리바이 추리",
            "prompt": (
                f"추정 범행 시각({template['crime_time']})과 목격·기록 단서를 대조할 때, "
                f"알리바이가 무너지는 핵심 용의자의 이름은 무엇입니까?"
            ),
            "hint": f"사건 시간표에서 '모순'으로 표시된 시각과 {template['culprit_contradiction']} 대목을 확인하세요.",
            "answer": culprit["name"],
            "solved": False,
        },
        {
            "id": "puzzle_evidence",
            "title": "범행 수법과 동기 연결",
            "kind": "증거 연결",
            "prompt": (
                f"이 사건({template['case_type']})에서 범인이 택한 범행 수법의 핵심 키워드 한 단어를 입력하세요 "
                f"(힌트: '{template['method']}' 중 핵심 단어)."
            ),
            "hint": "범행 수법 설명에서 독극물·둔기·기습 등 핵심 행위 단어를 찾아 입력하세요.",
            "answer_options": ["독극물", "둔기", "기습", "시안화물", "가스등"],
            "answer": "독극물" if "독극물" in template["method"] else ("둔기" if "둔기" in template["method"] else "기습"),
            "solved": False,
        },
    ]

    case_number = f"CASE-{seed}"
    return {
        "seed": seed,
        "case_number": case_number,
        "title": template["title"],
        "case_type": template["case_type"],
        "crime_time": template["crime_time"],
        "time_window": template["time_window"],
        "victim_name": template["victim_name"],
        "victim_role": template["victim_role"],
        "motive": template["motive"],
        "method": template["method"],
        "culprit_id": culprit_id,
        "culprit_name": culprit["name"],
        "culprit_contradiction": template["culprit_contradiction"],
        "prologue": template["prologue"],
        "ending_culprit": template["ending_culprit"],
        "ending_innocent": template["ending_innocent"],
        "suspects": suspects,
        "clues": clues,
        "timeline": timeline,
        "puzzles": puzzles,
    }


# =====================================================================
# 3. 타이핑 효과 및 애니메이션 CSS 스타일시트
# =====================================================================
def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700;800&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Noto+Serif+KR:wght@400;500;600;700&display=swap');

        :root {
            --bg-abyss: #070504;
            --bg-walnut-dark: #120c09;
            --bg-walnut: #24150e;
            --bg-walnut-mid: #382115;
            --bg-emerald: #0f2e25;
            --bg-burgundy: #4a1418;
            --gold-bright: #f4d06f;
            --gold-main: #d4af37;
            --gold-muted: #9e7b27;
            --parchment-bg: #1d130d;
            --parchment-cream: #efe2c6;
            --text-main: #e8dec8;
            --text-muted: #b5a488;
        }

        /* 전체 배경: 짙은 안개·먹색·호두나무 톤 + 은은한 가스등·촛불 광원 */
        .stApp {
            background:
                radial-gradient(circle at 18% 12%, rgba(212, 175, 55, 0.08), transparent 36%),
                radial-gradient(circle at 82% 18%, rgba(74, 20, 24, 0.22), transparent 42%),
                radial-gradient(circle at 50% 88%, rgba(15, 46, 37, 0.22), transparent 45%),
                linear-gradient(180deg, #070504 0%, #120c09 45%, #19100b 100%);
            color: var(--text-main);
            font-family: 'Noto Serif KR', 'Cormorant Garamond', Georgia, serif;
        }

        /* 부유하는 안개·먼지 입자 오버레이 */
        .stApp::before {
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            background-image:
                radial-gradient(2px 2px at 12% 28%, rgba(244, 208, 111, 0.25), transparent),
                radial-gradient(2px 2px at 38% 64%, rgba(239, 226, 198, 0.16), transparent),
                radial-gradient(3px 3px at 74% 35%, rgba(212, 175, 55, 0.2), transparent),
                radial-gradient(2px 2px at 88% 72%, rgba(239, 226, 198, 0.14), transparent);
            animation: dustDrift 18s ease-in-out infinite alternate;
        }

        @keyframes dustDrift {
            0% { transform: translate3d(0px, 0px, 0px); opacity: 0.65; }
            50% { transform: translate3d(-12px, -8px, 0px); opacity: 0.95; }
            100% { transform: translate3d(10px, 6px, 0px); opacity: 0.7; }
        }

        /* 황금색 메탈릭 타이틀 & 세리프 타이포그래피 */
        .gold-title {
            font-family: 'Cinzel', 'Noto Serif KR', Georgia, serif;
            background: linear-gradient(135deg, #fff0b8 0%, #f4d06f 35%, #d4af37 68%, #8f6b1c 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 2px 18px rgba(212, 175, 55, 0.24);
            letter-spacing: 0.04em;
            font-weight: 700;
        }

        .gold-badge {
            display: inline-block;
            padding: 3px 10px;
            border: 1px solid rgba(212, 175, 55, 0.55);
            border-radius: 4px;
            background: linear-gradient(180deg, rgba(56, 33, 21, 0.9), rgba(18, 12, 9, 0.95));
            color: var(--gold-bright);
            font-family: 'Cinzel', 'Noto Serif KR', serif;
            font-size: 0.78rem;
            letter-spacing: 0.08em;
            box-shadow: 0 0 12px rgba(212, 175, 55, 0.15);
        }

        /* 시뮬레이션 패널 & 비주얼 노벨 대화창 */
        .vn-panel {
            background: linear-gradient(165deg, rgba(36, 21, 14, 0.92) 0%, rgba(18, 12, 9, 0.96) 100%);
            border: 1px solid rgba(212, 175, 55, 0.36);
            border-radius: 10px;
            padding: 18px 22px;
            box-shadow:
                0 12px 32px rgba(0, 0, 0, 0.65),
                inset 0 1px 0 rgba(244, 208, 111, 0.18);
            animation: panelFadeIn 0.45s cubic-bezier(0.22, 1, 0.36, 1);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        }

        .vn-panel:hover {
            border-color: rgba(244, 208, 111, 0.62);
            box-shadow:
                0 14px 36px rgba(0, 0, 0, 0.75),
                0 0 18px rgba(212, 175, 55, 0.14);
        }

        .dialogue-box {
            background: linear-gradient(180deg, rgba(15, 46, 37, 0.38) 0%, rgba(18, 12, 9, 0.96) 26%, rgba(7, 5, 4, 0.98) 100%);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-left: 4px solid var(--gold-main);
            border-radius: 8px;
            padding: 18px 22px;
            margin-top: 8px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.7), inset 0 0 24px rgba(212, 175, 55, 0.06);
            animation: panelFadeIn 0.38s ease-out;
        }

        .dialogue-speaker {
            font-family: 'Cinzel', 'Noto Serif KR', serif;
            color: var(--gold-bright);
            font-size: 0.95rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            margin-bottom: 8px;
        }

        .dialogue-body {
            color: var(--parchment-cream);
            font-size: 1.02rem;
            line-height: 1.78;
        }

        /* 1. 책 페이지 넘기기 (Page Flip) 애니메이션 */
        .page-flip-card {
            background: linear-gradient(135deg, #2a1910 0%, #190f0a 55%, #23140d 100%);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-radius: 8px;
            padding: 20px 24px;
            transform-origin: left center;
            perspective: 1200px;
            animation: pageFlipIn 0.58s cubic-bezier(0.2, 0.85, 0.25, 1);
            box-shadow: -6px 10px 26px rgba(0, 0, 0, 0.75), inset 12px 0 22px -14px rgba(0, 0, 0, 0.85);
        }

        @keyframes pageFlipIn {
            0% {
                opacity: 0.15;
                transform: perspective(1200px) rotateY(-38deg) scale(0.97);
            }
            60% {
                opacity: 0.95;
                transform: perspective(1200px) rotateY(6deg) scale(1);
            }
            100% {
                opacity: 1;
                transform: perspective(1200px) rotateY(0deg) scale(1);
            }
        }

        /* 2. 편지 뜯기 / 문서 펼치기 (Letter Unfold) 애니메이션 */
        .letter-unfold-card {
            background: linear-gradient(170deg, #2b1a11 0%, #1c110b 100%);
            border: 1px solid rgba(212, 175, 55, 0.55);
            border-top: 3px solid #8b1e24;
            border-radius: 8px;
            padding: 20px 24px;
            transform-origin: top center;
            animation: letterUnfold 0.62s cubic-bezier(0.19, 1, 0.22, 1);
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.75), 0 0 20px rgba(139, 30, 36, 0.22);
        }

        .wax-seal-pill {
            display: inline-block;
            background: radial-gradient(circle at 30% 30%, #9e242b, #4a1418 75%);
            color: #f4d06f;
            border: 1px solid rgba(244, 208, 111, 0.5);
            border-radius: 999px;
            padding: 3px 12px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 10px;
            animation: sealBreak 0.5s ease-out;
        }

        @keyframes sealBreak {
            0% { transform: scale(1.22) rotate(-8deg); opacity: 0.4; }
            100% { transform: scale(1) rotate(0deg); opacity: 1; }
        }

        @keyframes letterUnfold {
            0% {
                opacity: 0;
                transform: perspective(900px) rotateX(-55deg) scaleY(0.75);
            }
            100% {
                opacity: 1;
                transform: perspective(900px) rotateX(0deg) scaleY(1);
            }
        }

        @keyframes panelFadeIn {
            0% { opacity: 0; transform: translateY(8px); }
            100% { opacity: 1; transform: translateY(0); }
        }

        /* 3. 촛불·가스등 은은한 흔들림 애니메이션 */
        .candle-flicker {
            animation: candlePulse 3.6s ease-in-out infinite;
        }

        @keyframes candlePulse {
            0%, 100% { opacity: 0.85; filter: drop-shadow(0 0 6px rgba(244, 208, 111, 0.45)); }
            50% { opacity: 1.0; filter: drop-shadow(0 0 14px rgba(244, 208, 111, 0.78)); }
        }

        /* 버튼 호버 하이라이트 */
        div.stButton > button {
            background: linear-gradient(180deg, rgba(44, 26, 17, 0.95) 0%, rgba(22, 13, 9, 0.98) 100%);
            color: var(--gold-bright);
            border: 1px solid rgba(212, 175, 55, 0.42);
            border-radius: 6px;
            font-family: 'Noto Serif KR', Georgia, serif;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        div.stButton > button:hover {
            border-color: var(--gold-bright);
            color: #fff2c2;
            background: linear-gradient(180deg, rgba(74, 20, 24, 0.72) 0%, rgba(36, 21, 14, 0.98) 100%);
            box-shadow: 0 0 16px rgba(212, 175, 55, 0.25);
            transform: translateY(-1px);
        }

        .metric-card {
            background: linear-gradient(180deg, rgba(36, 21, 14, 0.88), rgba(15, 10, 7, 0.95));
            border: 1px solid rgba(212, 175, 55, 0.35);
            border-radius: 8px;
            padding: 12px 14px;
            text-align: center;
        }

        .metric-label {
            font-size: 0.78rem;
            color: var(--text-muted);
            margin-bottom: 4px;
        }

        .metric-value {
            font-family: 'Cinzel', 'Noto Serif KR', serif;
            font-size: 1.35rem;
            font-weight: 700;
            color: var(--gold-bright);
        }

        .cursor-blink {
            display: inline-block;
            color: var(--gold-bright);
            animation: blinkCursor 0.85s infinite;
        }

        @keyframes blinkCursor {
            0%, 49% { opacity: 1; }
            50%, 100% { opacity: 0; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# =====================================================================
# 4. 타이핑 엔진 (타자기 효과, 속도 제어, 즉시 스킵, 반복 재생 방지)
# =====================================================================
def render_typed_text(
    block_key: str,
    speaker: str,
    text: str,
    style_class: str = "dialogue-box",
    extra_badge_html: str = "",
) -> None:
    """
    시뮬레이션 게임처럼 한 글자씩 타이핑되며 출력합니다.
    - 이미 타이핑이 완료된 block_key는 즉시 전체 텍스트를 표시하여 읽기 방해를 막습니다.
    - 사용자가 '타이핑 즉시 완성'을 누르거나 속도를 '즉시'로 설정하면 바로 완성됩니다.
    - 타이핑 진행 중에는 st.rerun()으로 한 프레임씩 진행하되, 중첩/무한루프를 방지합니다.
    """
    if not text:
        text = ""

    completed_map: Dict[str, bool] = st.session_state.setdefault("typed_completed", {})
    speed_mode: str = st.session_state.get("typing_speed", "보통")
    skip_requested: bool = bool(st.session_state.get("skip_typing_once", False))

    if skip_requested or speed_mode == "즉시":
        completed_map[block_key] = True
        st.session_state["skip_typing_once"] = False

    is_done = bool(completed_map.get(block_key, False))

    if is_done:
        safe_speaker = html.escape(speaker)
        safe_body = html.escape(text).replace("\n", "<br>")
        st.markdown(
            f"""
            <div class="{style_class}">
                {extra_badge_html}
                <div class="dialogue-speaker">{safe_speaker}</div>
                <div class="dialogue-body">{safe_body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # 아직 완료되지 않은 블록: 진행 글자 수 계산
    progress_map: Dict[str, int] = st.session_state.setdefault("typed_progress", {})
    step_map = {"느림": 2, "보통": 5, "빠름": 11}
    delay_map = {"느림": 0.035, "보통": 0.025, "빠름": 0.018}
    step = step_map.get(speed_mode, 5)
    delay = delay_map.get(speed_mode, 0.025)

    current_len = int(progress_map.get(block_key, 0))
    next_len = min(len(text), current_len + step)
    progress_map[block_key] = next_len

    partial = text[:next_len]
    safe_speaker = html.escape(speaker)
    safe_partial = html.escape(partial).replace("\n", "<br>")

    if next_len >= len(text):
        completed_map[block_key] = True
        st.markdown(
            f"""
            <div class="{style_class}">
                {extra_badge_html}
                <div class="dialogue-speaker">{safe_speaker}</div>
                <div class="dialogue-body">{safe_partial}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="{style_class}">
                {extra_badge_html}
                <div class="dialogue-speaker">{safe_speaker}</div>
                <div class="dialogue-body">{safe_partial}<span class="cursor-blink">▌</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        time.sleep(delay)
        st.rerun()


def reset_typing_for_key(block_key: str) -> None:
    completed_map = st.session_state.setdefault("typed_completed", {})
    progress_map = st.session_state.setdefault("typed_progress", {})
    completed_map[block_key] = False
    progress_map[block_key] = 0


# =====================================================================
# 5. 다층 SVG 장면 & 용의자 초상화 렌더링
# =====================================================================
def render_location_svg(location_id: str, case_title: str) -> None:
    """각 장소별 18세기~빅토리아 런던 분위기와 가스등·촛불·안개가 살아 있는 고품질 SVG"""
    loc = next((x for x in LOCATIONS if x["id"] == location_id), LOCATIONS[0])
    safe_name = html.escape(loc["name"])
    safe_era = html.escape(loc["era"])
    safe_case = html.escape(case_title)

    svg_html = f"""
    <div class="vn-panel" style="padding: 10px; margin-bottom: 12px;">
      <svg viewBox="0 0 960 290" width="100%" style="border-radius: 7px; display: block; background: #090605;">
        <defs>
          <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#070504"/>
            <stop offset="55%" stop-color="#1b110c"/>
            <stop offset="100%" stop-color="#291810"/>
          </linearGradient>
          <radialGradient id="lampGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="#fff0b8" stop-opacity="0.85"/>
            <stop offset="45%" stop-color="#f4d06f" stop-opacity="0.28"/>
            <stop offset="100%" stop-color="#d4af37" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="fogLayer" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="#cfc6b8" stop-opacity="0.04"/>
            <stop offset="50%" stop-color="#dfd6c7" stop-opacity="0.16"/>
            <stop offset="100%" stop-color="#cfc6b8" stop-opacity="0.04"/>
          </linearGradient>
        </defs>

        <!-- 배경 하늘/실내 그라데이션 -->
        <rect x="0" y="0" width="960" height="290" fill="url(#skyGrad)"/>

        <!-- 빅토리아 건축 실루엣 & 굴뚝 -->
        <polygon points="40,210 40,95 110,55 180,95 180,210" fill="#120b08" stroke="#382115" stroke-width="1.5"/>
        <rect x="65" y="25" width="18" height="45" fill="#0d0806" stroke="#382115" stroke-width="1"/>
        <rect x="210" y="80" width="130" height="130" fill="#100a07" stroke="#2e1b12" stroke-width="1.5"/>
        <rect x="245" y="32" width="22" height="48" fill="#0c0705" stroke="#2e1b12" stroke-width="1"/>
        <rect x="690" y="70" width="160" height="140" fill="#100a07" stroke="#2e1b12" stroke-width="1.5"/>
        <rect x="780" y="22" width="24" height="48" fill="#0c0705" stroke="#2e1b12" stroke-width="1"/>

        <!-- 아치형 창문 / 고딕 프레임 -->
        <path d="M 85 155 L 85 115 Q 110 92 135 115 L 135 155 Z" fill="#1d120c" stroke="#9e7b27" stroke-width="1.2"/>
        <path d="M 730 150 L 730 105 Q 765 78 800 105 L 800 150 Z" fill="#1d120c" stroke="#9e7b27" stroke-width="1.2"/>

        <!-- 가스등 & 촛불 광원 -->
        <circle cx="480" cy="115" r="115" fill="url(#lampGlow)" class="candle-flicker"/>
        <line x1="480" y1="115" x2="480" y2="215" stroke="#5c4318" stroke-width="4"/>
        <polygon points="466,115 494,115 488,92 472,92" fill="#f4d06f" stroke="#d4af37" stroke-width="1.5" class="candle-flicker"/>

        <!-- 젖은 자갈길 바닥 -->
        <polygon points="0,210 960,210 960,290 0,290" fill="#0c0806"/>
        <line x1="0" y1="210" x2="960" y2="210" stroke="#d4af37" stroke-opacity="0.35" stroke-width="1.5"/>
        <line x1="220" y1="215" x2="110" y2="290" stroke="#382115" stroke-width="1.5"/>
        <line x1="480" y1="215" x2="480" y2="290" stroke="#382115" stroke-width="1.5"/>
        <line x1="740" y1="215" x2="850" y2="290" stroke="#382115" stroke-width="1.5"/>

        <!-- 흐르는 런던 안개 밴드 -->
        <rect x="0" y="155" width="960" height="58" fill="url(#fogLayer)">
          <animate attributeName="x" values="-40;40;-40" dur="14s" repeatCount="indefinite"/>
        </rect>

        <!-- 상단/하단 골드 캡션 -->
        <rect x="18" y="16" width="275" height="28" rx="4" fill="#0b0705" fill-opacity="0.82" stroke="#d4af37" stroke-opacity="0.5"/>
        <text x="30" y="35" fill="#f4d06f" font-family="Cinzel, serif" font-size="13" font-weight="700">{safe_name}</text>

        <text x="942" y="35" text-anchor="end" fill="#d4af37" font-family="Noto Serif KR, serif" font-size="12">{safe_era}</text>
        <text x="480" y="268" text-anchor="middle" fill="#efe2c6" fill-opacity="0.88" font-family="Noto Serif KR, serif" font-size="13">{safe_case} — {html.escape(loc["subtitle"])}</text>
      </svg>
    </div>
    """
    st.markdown(svg_html, unsafe_allow_html=True)


def render_suspect_portrait_svg(suspect: Dict[str, Any]) -> None:
    name = html.escape(suspect.get("name", "용의자"))
    role = html.escape(suspect.get("role", ""))
    style_kind = suspect.get("avatar_style", "lawyer")
    accent = {"lawyer": "#d4af37", "aristocrat": "#50c878", "engineer": "#e07a5f", "broker": "#c9a227"}.get(
        style_kind, "#d4af37"
    )

    svg = f"""
    <div style="background: linear-gradient(180deg, #24150e 0%, #100a07 100%); border: 1px solid rgba(212,175,55,0.45); border-radius: 8px; padding: 10px; text-align: center;">
      <svg viewBox="0 0 180 175" width="100%" style="max-width: 170px; display: block; margin: 0 auto;">
        <defs>
          <radialGradient id="portGlow_{html.escape(suspect.get('id','s'))}" cx="50%" cy="40%" r="55%">
            <stop offset="0%" stop-color="{accent}" stop-opacity="0.28"/>
            <stop offset="100%" stop-color="#0b0705" stop-opacity="0"/>
          </radialGradient>
        </defs>
        <rect x="4" y="4" width="172" height="167" rx="8" fill="#0d0806" stroke="#d4af37" stroke-opacity="0.45"/>
        <circle cx="90" cy="78" r="65" fill="url(#portGlow_{html.escape(suspect.get('id','s'))})"/>
        <!-- 실루엣 어깨 및 머리 -->
        <path d="M 35 162 Q 42 118 90 116 Q 138 118 145 162 Z" fill="#1e120c" stroke="{accent}" stroke-width="1.3"/>
        <circle cx="90" cy="74" r="27" fill="#2c1b12" stroke="#efe2c6" stroke-opacity="0.7" stroke-width="1.2"/>
        <!-- 빅토리아 스타일 모자/칼라 디테일 -->
        <path d="M 60 56 Q 90 36 120 56" fill="none" stroke="#f4d06f" stroke-width="1.8"/>
        <polygon points="75,118 90,145 105,118" fill="#4a1418" stroke="#d4af37" stroke-width="1"/>
      </svg>
      <div style="color: #f4d06f; font-weight: 700; font-size: 1rem; margin-top: 6px;">{name}</div>
      <div style="color: #b5a488; font-size: 0.82rem;">{role}</div>
    </div>
    """
    st.markdown(svg, unsafe_allow_html=True)


# =====================================================================
# 6. 단서 열기 및 조사 헬퍼 (오류 없는 상태 갱신 보장)
# =====================================================================
def open_and_discover_clue(clue_id: str, deep: bool = False) -> Optional[Dict[str, Any]]:
    case_data = st.session_state.get("case_data")
    if not isinstance(case_data, dict):
        return None
    clues = case_data.get("clues")
    if not isinstance(clues, list):
        return None

    target_clue: Optional[Dict[str, Any]] = None
    for c in clues:
        if isinstance(c, dict) and c.get("id") == clue_id:
            target_clue = c
            break

    if target_clue is None:
        return None

    was_discovered = bool(target_clue.get("discovered", False))
    was_deep = bool(target_clue.get("inspected_deep", False))

    target_clue["discovered"] = True
    if deep:
        target_clue["inspected_deep"] = True

    # 수첩에 단서 기록 자동 추가 (중복 방지)
    note_line = target_clue.get("notebook_entry", "")
    current_notes = st.session_state.get("notebook_notes", "")
    if note_line and note_line not in current_notes:
        st.session_state["notebook_notes"] = (current_notes + "\n" + note_line).strip()

    st.session_state["selected_clue_id"] = clue_id
    st.session_state["clue_view_mode"] = "deep" if deep else "observe"

    # 새로 발견되거나 정밀 분석이 처음 실행될 때만 타이핑 효과 재생
    if (not was_discovered) or (deep and not was_deep):
        reset_typing_for_key(f"clue_{clue_id}_{'deep' if deep else 'obs'}")

    save_active_case_to_disk()
    return target_clue


# =====================================================================
# 7. 채점 및 소설형 결말 판정
# =====================================================================
def evaluate_case_verdict(
    case_data: Dict[str, Any],
    accused_id: str,
    motive_answer: str,
    method_answer: str,
) -> Dict[str, Any]:
    culprit_id = case_data.get("culprit_id", "")
    culprit_name = case_data.get("culprit_name", "")
    suspects = case_data.get("suspects", [])
    accused_name = next((s.get("name", "") for s in suspects if s.get("id") == accused_id), "미선택")

    clues = case_data.get("clues", [])
    puzzles = case_data.get("puzzles", [])
    discovered_count = sum(1 for c in clues if c.get("discovered"))
    solved_puzzle_count = sum(1 for p in puzzles if p.get("solved"))

    score = 0
    is_culprit_correct = accused_id == culprit_id
    if is_culprit_correct:
        score += 45

    # 동기 키워드 매칭
    motive_tokens = [tok for tok in re.split(r"[\s,·()]+", case_data.get("motive", "")) if len(tok) >= 2]
    motive_clean = (motive_answer or "").strip()
    if motive_clean and any(tok in motive_clean for tok in motive_tokens[:5]):
        score += 15
    elif len(motive_clean) >= 6:
        score += 8

    # 수법 키워드 매칭
    method_tokens = [tok for tok in re.split(r"[\s,·()]+", case_data.get("method", "")) if len(tok) >= 2]
    method_clean = (method_answer or "").strip()
    if method_clean and any(tok in method_clean for tok in method_tokens[:5]):
        score += 15
    elif len(method_clean) >= 5:
        score += 8

    # 단서 및 퍼즐 보너스
    score += int(round((discovered_count / max(1, len(clues))) * 15))
    score += int(round((solved_puzzle_count / max(1, len(puzzles))) * 10))
    score = min(100, max(0, score))

    if score >= 85 and is_culprit_correct:
        grade = "S · 명탐정(Master Detective)"
    elif score >= 65 and is_culprit_correct:
        grade = "A · 수석 수사관"
    elif is_culprit_correct:
        grade = "B · 현장 추리관"
    else:
        grade = "C · 안개 속의 재조사 필요"

    solved = bool(is_culprit_correct and score >= 60)
    novel_ending = case_data.get("ending_culprit", "") if solved else case_data.get("ending_innocent", "")

    return {
        "score": score,
        "grade": grade,
        "solved": solved,
        "is_culprit_correct": is_culprit_correct,
        "culprit_name": culprit_name,
        "selected_suspect_name": accused_name,
        "discovered_count": discovered_count,
        "total_clues": len(clues),
        "solved_puzzle_count": solved_puzzle_count,
        "total_puzzles": len(puzzles),
        "novel_ending": novel_ending,
    }


# =====================================================================
# 8. 각 화면 & 탭 렌더링 함수들
# =====================================================================
def render_header_metrics(case_data: Dict[str, Any]) -> None:
    clues = case_data.get("clues", [])
    puzzles = case_data.get("puzzles", [])
    disc_clues = sum(1 for c in clues if c.get("discovered"))
    solved_puz = sum(1 for p in puzzles if p.get("solved"))
    progress_pct = int(round(((disc_clues + solved_puz) / max(1, len(clues) + len(puzzles))) * 100))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">사건 번호 · 시드</div><div class="metric-value">{html.escape(case_data.get("case_number",""))}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">발견 단서</div><div class="metric-value">{disc_clues} / {len(clues)}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">해결 퍼즐</div><div class="metric-value">{solved_puz} / {len(puzzles)}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">수사 진척도</div><div class="metric-value">{progress_pct}%</div></div>',
            unsafe_allow_html=True,
        )


def render_title_screen() -> None:
    st.markdown(
        """
        <div class="vn-panel" style="text-align: center; padding: 34px 24px; margin-bottom: 18px;">
            <div class="gold-badge" style="margin-bottom: 10px;">VICTORIAN DETECTIVE SIMULATION · 1889</div>
            <h1 class="gold-title" style="font-size: 2.35rem; margin: 6px 0 10px 0;">셜록 홈즈: 안개 속의 진실</h1>
            <p style="color: #efe2c6; font-size: 1.05rem; max-width: 720px; margin: 0 auto 18px auto; line-height: 1.7;">
                짙은 템스 강 안개와 가스등 불빛, 밀랍 봉인된 편지와 멈춘 회중시계 사이에서 진실을 엮어내십시오.<br>
                매 사건마다 무작위로 생성되는 미스터리, 심문 모순 추궁, 암호 해독, 추리 보드와 소설형 결말이 기다립니다.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_location_svg("baker_street", "221B 베이커가 — 촛불과 사건 서류")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.button("🕯️ 새 사건 시작", use_container_width=True, key="btn_start_new_case"):
            new_case = generate_case()
            st.session_state["case_data"] = new_case
            st.session_state["screen"] = "game"
            st.session_state["active_tab"] = "현장 조사"
            st.session_state["current_location"] = "baker_street"
            st.session_state["selected_clue_id"] = None
            st.session_state["selected_suspect_id"] = new_case["suspects"][0]["id"]
            st.session_state["notebook_notes"] = f"[{new_case['case_number']}] {new_case['title']} 수사 개시.\n"
            st.session_state["board_links"] = []
            st.session_state["board_notes"] = ""
            st.session_state["hint_level"] = 0
            st.session_state["interrogation_log"] = []
            st.session_state["verdict_result"] = None
            st.session_state["typed_completed"] = {}
            st.session_state["typed_progress"] = {}
            reset_typing_for_key("prologue_main")
            save_active_case_to_disk()
            st.rerun()

    with col_b:
        saved_snapshot = load_json_safe(ACTIVE_SAVE_FILE, None)
        has_active = isinstance(saved_snapshot, dict) and isinstance(saved_snapshot.get("case_data"), dict)
        if st.button("📂 진행 중 사건 이어하기", disabled=not has_active, use_container_width=True, key="btn_continue_case"):
            if has_active:
                st.session_state["case_data"] = saved_snapshot["case_data"]
                st.session_state["current_location"] = saved_snapshot.get("current_location", "baker_street")
                st.session_state["active_tab"] = saved_snapshot.get("active_tab", "현장 조사")
                st.session_state["selected_clue_id"] = saved_snapshot.get("selected_clue_id")
                st.session_state["selected_suspect_id"] = saved_snapshot.get(
                    "selected_suspect_id", saved_snapshot["case_data"]["suspects"][0]["id"]
                )
                st.session_state["notebook_notes"] = saved_snapshot.get("notebook_notes", "")
                st.session_state["board_links"] = saved_snapshot.get("board_links", [])
                st.session_state["board_notes"] = saved_snapshot.get("board_notes", "")
                st.session_state["hint_level"] = saved_snapshot.get("hint_level", 0)
                st.session_state["interrogation_log"] = saved_snapshot.get("interrogation_log", [])
                st.session_state["verdict_result"] = saved_snapshot.get("verdict_result")
                st.session_state["screen"] = "game"
                st.rerun()

    with col_c:
        if st.button("📜 사건 기록 및 통계", use_container_width=True, key="btn_go_records"):
            st.session_state["screen"] = "records"
            st.rerun()


def render_records_screen() -> None:
    st.markdown('<div class="page-flip-card" style="margin-bottom: 16px;">', unsafe_allow_html=True)
    st.markdown('<div class="gold-badge">CASE ARCHIVE & STATISTICS</div>', unsafe_allow_html=True)
    st.markdown('<h2 class="gold-title" style="margin: 6px 0 4px 0;">사건 기록 및 추리 통계</h2>', unsafe_allow_html=True)
    st.markdown("완료된 사건 기록, 평균 점수, 해결률 및 최근 범인 이력을 확인합니다.")
    st.markdown("</div>", unsafe_allow_html=True)

    history = load_json_safe(HISTORY_FILE, [])
    if not isinstance(history, list):
        history = []

    total_cases = len(history)
    solved_cases = sum(1 for h in history if isinstance(h, dict) and h.get("solved"))
    avg_score = round(sum(h.get("score", 0) for h in history if isinstance(h, dict)) / total_cases, 1) if total_cases else 0.0
    solve_rate = int(round((solved_cases / total_cases) * 100)) if total_cases else 0

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="metric-card"><div class="metric-label">완료 사건 수</div><div class="metric-value">{total_cases}</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card"><div class="metric-label">해결 사건 수</div><div class="metric-value">{solved_cases}</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><div class="metric-label">사건 해결률</div><div class="metric-value">{solve_rate}%</div></div>', unsafe_allow_html=True)
    with m4:
        st.markdown(f'<div class="metric-card"><div class="metric-label">평균 추리 점수</div><div class="metric-value">{avg_score}</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    if not history:
        st.info("아직 기록된 완료 사건이 없습니다. 새 사건을 시작하고 최종 추리를 제출해 보세요.")
    else:
        for idx, item in enumerate(reversed(history)):
            if not isinstance(item, dict):
                continue
            status_str = "✅ 해결 완료" if item.get("solved") else "⚠️ 미해결/재조사"
            st.markdown(
                f"""
                <div class="vn-panel" style="margin-bottom: 10px; padding: 14px 18px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="color: #f4d06f; font-weight: 700;">{html.escape(str(item.get("case_number","")))} · {html.escape(str(item.get("title","")))}</span>
                        <span class="gold-badge">{html.escape(str(item.get("grade","")))} · {item.get("score",0)}점</span>
                    </div>
                    <div style="color: #efe2c6; font-size: 0.9rem; margin-top: 6px;">
                        유형: {html.escape(str(item.get("case_type","")))} | 판정: {status_str} |
                        단서: {item.get("discovered_clues",0)}/{item.get("total_clues",0)} |
                        퍼즐: {item.get("solved_puzzles",0)}/{item.get("total_puzzles",0)} |
                        완료 시각: {html.escape(str(item.get("completed_at","")))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if st.button("⬅️ 타이틀 화면으로 돌아가기", key="btn_back_title_from_records"):
        st.session_state["screen"] = "title"
        st.rerun()


def render_tab_scene_and_clues(case_data: Dict[str, Any]) -> None:
    current_loc_id = st.session_state.get("current_location", "baker_street")
    loc = next((x for x in LOCATIONS if x["id"] == current_loc_id), LOCATIONS[0])

    # 장소 이동 바
    st.markdown("### 🗺️ 런던 현장 이동")
    loc_options = {x["id"]: f"{x['name']}" for x in LOCATIONS}
    chosen_loc = st.selectbox(
        "이동할 장소를 선택하세요",
        options=list(loc_options.keys()),
        index=list(loc_options.keys()).index(current_loc_id),
        format_func=lambda lid: loc_options[lid],
        key="select_location_box",
    )
    if chosen_loc != current_loc_id:
        st.session_state["current_location"] = chosen_loc
        reset_typing_for_key(f"loc_desc_{chosen_loc}")
        save_active_case_to_disk()
        st.rerun()

    render_location_svg(chosen_loc, case_data.get("title", ""))

    # 프롤로그 & 현장 묘사 타이핑 출력
    render_typed_text(
        block_key=f"prologue_{case_data.get('seed')}",
        speaker=f"사건 기록 · {case_data.get('case_number')} ({case_data.get('case_type')})",
        text=f"피해자: {case_data.get('victim_name')} ({case_data.get('victim_role')})\n\n{case_data.get('prologue', '')}",
        style_class="vn-panel",
    )

    render_typed_text(
        block_key=f"loc_desc_{chosen_loc}",
        speaker=f"현장 묘사 · {loc['name']}",
        text=f"{loc['atmosphere']} — {loc['subtitle']}",
        style_class="dialogue-box",
    )

    st.markdown("---")
    st.markdown("### 🔍 현장의 단서 조사 및 열기")

    clues = case_data.get("clues", [])
    here_clues = [c for c in clues if c.get("location_id") == chosen_loc]
    other_clues = [c for c in clues if c.get("location_id") != chosen_loc]

    if here_clues:
        st.markdown("**이 장소에서 발견 가능한 단서:**")
        for c in here_clues:
            cid = c["id"]
            is_disc = bool(c.get("discovered", False))
            badge = "편지·밀서" if c.get("is_letter") else c.get("category", "단서")
            status_tag = "[발견됨]" if is_disc else "[미조사]"
            col_btn1, col_btn2 = st.columns([3, 1])
            with col_btn1:
                if st.button(
                    f"{status_tag} {c['title']} ({badge}) 열기",
                    key=f"open_clue_here_{cid}",
                    use_container_width=True,
                ):
                    open_and_discover_clue(cid, deep=False)
                    st.rerun()
            with col_btn2:
                if st.button(
                    "정밀 분석",
                    key=f"deep_clue_here_{cid}",
                    use_container_width=True,
                ):
                    open_and_discover_clue(cid, deep=True)
                    st.rerun()
    else:
        st.caption("이 장소에는 새로운 단서가 보이지 않습니다. 아래 다른 장소의 단서를 확인하거나 다른 장소로 이동해 보세요.")

    with st.expander("전체 사건 단서 바로 열기 (어느 곳에서든 단서 확인 가능)", expanded=False):
        for c in clues:
            cid = c["id"]
            loc_title = next((x["name"] for x in LOCATIONS if x["id"] == c.get("location_id")), "")
            status_tag = "✅ 발견" if c.get("discovered") else "🕯️ 열기"
            if st.button(f"{status_tag} · {c['title']} ({loc_title})", key=f"quick_open_{cid}", use_container_width=True):
                open_and_discover_clue(cid, deep=False)
                st.rerun()

    # 선택된 단서 상세 표시 (편지 뜯기/문서 펼치기 애니메이션 + 타이핑 효과)
    sel_id = st.session_state.get("selected_clue_id")
    active_clue = next((c for c in clues if c.get("id") == sel_id), None)
    if active_clue is not None:
        st.markdown("---")
        view_mode = st.session_state.get("clue_view_mode", "observe")
        is_letter = bool(active_clue.get("is_letter", False))
        card_cls = "letter-unfold-card" if is_letter else "vn-panel"
        seal_html = (
            f'<div class="wax-seal-pill">✉️ 봉인 해제 · {html.escape(active_clue.get("seal_label", "밀랍 봉인 문서"))}</div>'
            if is_letter
            else ""
        )

        col_act1, col_act2 = st.columns(2)
        with col_act1:
            if st.button("🔎 관찰 내용 보기", key="btn_mode_observe", use_container_width=True):
                open_and_discover_clue(active_clue["id"], deep=False)
                st.rerun()
        with col_act2:
            if st.button("🔬 정밀 분석 보기", key="btn_mode_deep", use_container_width=True):
                open_and_discover_clue(active_clue["id"], deep=True)
                st.rerun()

        if view_mode == "deep":
            render_typed_text(
                block_key=f"clue_{active_clue['id']}_deep",
                speaker=f"정밀 감식 · {active_clue['title']}",
                text=active_clue.get("deep_analysis", ""),
                style_class=card_cls,
                extra_badge_html=seal_html,
            )
        else:
            render_typed_text(
                block_key=f"clue_{active_clue['id']}_obs",
                speaker=f"단서 관찰 · {active_clue['title']}",
                text=f"{active_clue.get('summary', '')}\n\n{active_clue.get('observation', '')}",
                style_class=card_cls,
                extra_badge_html=seal_html,
            )


def render_tab_suspects(case_data: Dict[str, Any]) -> None:
    st.markdown("### 🎭 용의자 심문 및 모순 추궁")
    suspects = case_data.get("suspects", [])
    if not suspects:
        st.warning("용의자 정보가 없습니다.")
        return

    sel_sus_id = st.session_state.get("selected_suspect_id", suspects[0]["id"])
    suspect = next((s for s in suspects if s.get("id") == sel_sus_id), suspects[0])

    cols = st.columns(len(suspects))
    for i, s in enumerate(suspects):
        with cols[i]:
            tag = " [모순 노출]" if s.get("contradiction_exposed") else ""
            if st.button(f"{s['name']}{tag}", key=f"pick_suspect_{s['id']}", use_container_width=True):
                st.session_state["selected_suspect_id"] = s["id"]
                reset_typing_for_key(f"suspect_intro_{s['id']}")
                save_active_case_to_disk()
                st.rerun()

    st.markdown("---")
    p_col, d_col = st.columns([1, 2.3])
    with p_col:
        render_suspect_portrait_svg(suspect)
    with d_col:
        render_typed_text(
            block_key=f"suspect_intro_{suspect['id']}",
            speaker=f"용의자 조서 · {suspect['name']} ({suspect['role']})",
            text=f"인상착의: {suspect['appearance']}\n주장 알리바이: {suspect['alibi_base']}",
            style_class="vn-panel",
        )

    st.markdown("#### 선택 질문")
    q_cols = st.columns(3)
    preset_questions = [
        ("사건 시각 행적", f"{case_data.get('crime_time')} 무렵 정확히 어디에 있었습니까?"),
        ("피해자와의 관계", f"{case_data.get('victim_name')}과는 어떤 사이였습니까?"),
        ("의심스러운 흔적", "현장 근처에서 발견된 물증과 기록에 대해 설명해 보십시오."),
    ]
    for idx, (q_label, q_prompt) in enumerate(preset_questions):
        with q_cols[idx]:
            if st.button(q_label, key=f"preset_q_{suspect['id']}_{idx}", use_container_width=True):
                suspect["interrogated"] = True
                is_culprit = suspect["id"] == case_data.get("culprit_id")
                if is_culprit:
                    ans = (
                        f"'{suspect['name']}'은(는) 순간 당황한 기색을 보이며 말을 고릅니다. "
                        f"\"{q_prompt}\"라는 질문에 두루뭉술하게 답하지만, {case_data.get('culprit_contradiction')} "
                        "대목에서 시선을 피합니다."
                    )
                else:
                    ans = (
                        f"\"{q_prompt}\"에 대해 {suspect['name']}은(는) {suspect['alibi_base']} "
                        f"또한 {suspect['secret']}라는 점을 조심스레 덧붙입니다."
                    )
                reply_key = f"q_reply_{suspect['id']}_{len(st.session_state.get('interrogation_log', []))}"
                st.session_state.setdefault("interrogation_log", []).append(
                    {"speaker": suspect["name"], "question": q_prompt, "answer": ans, "key": reply_key}
                )
                reset_typing_for_key(reply_key)
                save_active_case_to_disk()
                st.rerun()

    st.markdown("#### 직접 질문하기")
    custom_q = st.text_input("용의자에게 직접 물을 질문을 입력하세요", key=f"custom_q_input_{suspect['id']}")
    if st.button("질문 던지기", key=f"btn_custom_q_{suspect['id']}"):
        q_text = (custom_q or "").strip() or "당신이 숨기고 있는 진실은 무엇입니까?"
        suspect["interrogated"] = True
        is_culprit = suspect["id"] == case_data.get("culprit_id")
        if is_culprit:
            ans = (
                f"질문 \"{q_text}\"을(를) 들은 {suspect['name']}의 턱 근육이 미세하게 떨립니다. "
                f"표면적으로는 침착을 유지하려 하나, {case_data.get('culprit_contradiction')} 정황과 "
                "맞물려 흔들리는 내면을 감추지 못합니다."
            )
        else:
            ans = (
                f"질문 \"{q_text}\"에 {suspect['name']}은(는) 담담히 답합니다. "
                f"\"{suspect['alibi_base']} 다만 {suspect['secret']}라는 사실만큼은 조심스럽군요.\""
            )
        reply_key = f"cq_reply_{suspect['id']}_{len(st.session_state.get('interrogation_log', []))}"
        st.session_state.setdefault("interrogation_log", []).append(
            {"speaker": suspect["name"], "question": q_text, "answer": ans, "key": reply_key}
        )
        reset_typing_for_key(reply_key)
        save_active_case_to_disk()
        st.rerun()

    st.markdown("#### 진술 모순 추궁")
    discovered_clues = [c for c in case_data.get("clues", []) if c.get("discovered")]
    if discovered_clues:
        clue_map = {c["id"]: c["title"] for c in discovered_clues}
        chosen_clue_id = st.selectbox(
            "모순을 입증할 발견 단서를 선택하세요",
            options=list(clue_map.keys()),
            format_func=lambda cid: clue_map[cid],
            key=f"confront_clue_{suspect['id']}",
        )
        if st.button("⚡ 단서를 들이대며 모순 추궁", key=f"btn_confront_{suspect['id']}"):
            is_culprit = suspect["id"] == case_data.get("culprit_id")
            chosen_clue = next((c for c in discovered_clues if c["id"] == chosen_clue_id), discovered_clues[0])
            if is_culprit:
                suspect["contradiction_exposed"] = True
                msg = (
                    f"'{chosen_clue['title']}'을(를) 제시하자 {suspect['name']}의 안색이 창백해집니다! "
                    f"{case_data.get('culprit_contradiction')} 사실이 드러나며 알리바이에 결정적 균열이 생겼습니다."
                )
            else:
                msg = (
                    f"'{chosen_clue['title']}'을(를) 제시했으나 {suspect['name']}의 알리바이와는 직접적인 "
                    "충돌이 크지 않습니다. 다른 용의자나 다른 단서를 다시 대조해 보십시오."
                )
            c_key = f"conf_reply_{suspect['id']}_{len(st.session_state.get('interrogation_log', []))}"
            st.session_state.setdefault("interrogation_log", []).append(
                {"speaker": f"추궁 결과 · {suspect['name']}", "question": f"증거 제시: {chosen_clue['title']}", "answer": msg, "key": c_key}
            )
            reset_typing_for_key(c_key)
            save_active_case_to_disk()
            st.rerun()
    else:
        st.info("아직 발견한 단서가 없습니다. '현장 조사' 탭에서 단서를 먼저 열어보세요.")

    log_items = st.session_state.get("interrogation_log", [])
    if log_items:
        st.markdown("---")
        st.markdown("#### 심문 기록")
        for entry in reversed(log_items[-5:]):
            render_typed_text(
                block_key=entry["key"],
                speaker=f"{entry['speaker']} — [질문: {entry['question']}]",
                text=entry["answer"],
                style_class="dialogue-box",
            )


def render_tab_evidence_vault(case_data: Dict[str, Any]) -> None:
    st.markdown("### 🗄️ 증거 보관함")
    clues = case_data.get("clues", [])
    discovered = [c for c in clues if c.get("discovered")]

    if not discovered:
        st.info("아직 확보된 증거가 없습니다. 현장에서 단서를 클릭해 열어보세요.")
        if st.button("첫 번째 단서 즉시 열기", key="btn_open_first_clue_vault"):
            open_and_discover_clue(clues[0]["id"], deep=False)
            st.rerun()
        return

    for c in discovered:
        cid = c["id"]
        is_letter = bool(c.get("is_letter", False))
        card_cls = "letter-unfold-card" if is_letter else "vn-panel"
        loc_name = next((x["name"] for x in LOCATIONS if x["id"] == c.get("location_id")), "")
        st.markdown(
            f"""
            <div class="{card_cls}" style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #f4d06f; font-weight: 700; font-size: 1.05rem;">{html.escape(c['title'])}</span>
                    <span class="gold-badge">{html.escape(c.get('category','단서'))} · {html.escape(loc_name)}</span>
                </div>
                <p style="color: #efe2c6; margin-top: 8px; line-height: 1.65;">{html.escape(c.get('observation',''))}</p>
                <p style="color: #d4af37; font-size: 0.92rem; margin-top: 6px;">{html.escape(c.get('deep_analysis',''))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not c.get("inspected_deep"):
            if st.button(f"🔬 '{c['title']}' 정밀 분석 실행", key=f"vault_deep_{cid}"):
                open_and_discover_clue(cid, deep=True)
                st.rerun()


def render_tab_timeline(case_data: Dict[str, Any]) -> None:
    st.markdown("### 🕰️ 사건 시간표 및 알리바이 모순 검증")
    timeline = case_data.get("timeline", [])
    for idx, ev in enumerate(timeline):
        st.markdown(
            f"""
            <div class="vn-panel" style="margin-bottom: 10px;">
                <span class="gold-badge">{html.escape(ev.get('time',''))}</span>
                <strong style="color: #f4d06f; margin-left: 8px; font-size: 1.04rem;">{html.escape(ev.get('event',''))}</strong>
                <p style="color: #efe2c6; margin-top: 8px; line-height: 1.65;">{html.escape(ev.get('detail',''))}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(f"시각 {ev.get('time')} 알리바이 모순 검증", key=f"verify_tl_{idx}"):
            ev["verified"] = True
            v_key = f"tl_verify_{idx}"
            reset_typing_for_key(v_key)
            st.session_state["last_tl_key"] = v_key
            st.session_state["last_tl_msg"] = (
                f"[{ev.get('time')} 검증 결과] 모순 감지! {ev.get('detail')}"
                if ev.get("is_contradiction")
                else f"[{ev.get('time')} 검증 결과] 해당 시각의 진술은 큰 모순 없이 일치합니다."
            )
            save_active_case_to_disk()
            st.rerun()

    if st.session_state.get("last_tl_key"):
        render_typed_text(
            block_key=st.session_state["last_tl_key"],
            speaker="시간표 검증 보고",
            text=st.session_state.get("last_tl_msg", ""),
            style_class="dialogue-box",
        )


def render_tab_puzzles(case_data: Dict[str, Any]) -> None:
    st.markdown("### 🧩 퍼즐 보관함 (암호 해독 · 알리바이 추리 · 증거 연결)")
    puzzles = case_data.get("puzzles", [])
    for p in puzzles:
        pid = p["id"]
        solved_badge = "✅ 해결됨" if p.get("solved") else "🔓 미해결"
        st.markdown(
            f"""
            <div class="vn-panel" style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: #f4d06f; font-weight: 700; font-size: 1.05rem;">{html.escape(p['title'])}</span>
                    <span class="gold-badge">{html.escape(p['kind'])} · {solved_badge}</span>
                </div>
                <p style="color: #efe2c6; margin-top: 8px; line-height: 1.65;">{html.escape(p['prompt'])}</p>
                <p style="color: #b5a488; font-size: 0.88rem;">힌트: {html.escape(p['hint'])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not p.get("solved"):
            if p.get("answer_options"):
                user_ans = st.selectbox("정답 선택", options=p["answer_options"], key=f"puz_sel_{pid}")
            else:
                user_ans = st.text_input("해답 입력", key=f"puz_inp_{pid}")

            if st.button(f"'{p['title']}' 정답 제출", key=f"puz_sub_{pid}"):
                if (user_ans or "").strip().upper() == str(p["answer"]).strip().upper():
                    p["solved"] = True
                    note = f"[퍼즐 해결] {p['title']} -> 정답: {p['answer']}"
                    if note not in st.session_state.get("notebook_notes", ""):
                        st.session_state["notebook_notes"] = (st.session_state.get("notebook_notes", "") + "\n" + note).strip()
                    save_active_case_to_disk()
                    st.success(f"정답입니다! '{p['answer']}' 해독이 수첩에 기록되었습니다.")
                    st.rerun()
                else:
                    st.error("아직 일치하지 않습니다. 단서와 힌트를 다시 확인해 보세요.")


def render_tab_board_and_notebook(case_data: Dict[str, Any]) -> None:
    st.markdown("### 📌 추리 보드 & 탐정의 수첩")
    st.markdown('<div class="page-flip-card" style="margin-bottom: 14px;">', unsafe_allow_html=True)
    st.markdown("**카드 간 관계 연결 (단서 ↔ 용의자)**")

    clues = case_data.get("clues", [])
    suspects = case_data.get("suspects", [])
    clue_opts = {c["id"]: c["title"] for c in clues}
    sus_opts = {s["id"]: s["name"] for s in suspects}

    c1, c2, c3 = st.columns([2, 2, 1.2])
    with c1:
        sel_c = st.selectbox("단서 카드", options=list(clue_opts.keys()), format_func=lambda x: clue_opts[x], key="board_clue_sel")
    with c2:
        sel_s = st.selectbox("용의자 카드", options=list(sus_opts.keys()), format_func=lambda x: sus_opts[x], key="board_sus_sel")
    with c3:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🔗 관계 연결", key="btn_add_board_link", use_container_width=True):
            pair = f"{clue_opts[sel_c]}  ──▶  {sus_opts[sel_s]}"
            links = st.session_state.setdefault("board_links", [])
            if pair not in links:
                links.append(pair)
                save_active_case_to_disk()
                st.rerun()

    for idx, lk in enumerate(st.session_state.get("board_links", [])):
        st.markdown(f"- **{html.escape(lk)}**")

    board_note_val = st.text_area(
        "추리 보드 메모",
        value=st.session_state.get("board_notes", ""),
        height=90,
        key="board_notes_area",
    )
    if board_note_val != st.session_state.get("board_notes", ""):
        st.session_state["board_notes"] = board_note_val
        save_active_case_to_disk()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="page-flip-card">', unsafe_allow_html=True)
    st.markdown("**📖 탐정의 수첩 (자동 기록 + 개인 메모)**")
    nb_val = st.text_area(
        "수첩 내용",
        value=st.session_state.get("notebook_notes", ""),
        height=170,
        key="notebook_notes_area",
    )
    if nb_val != st.session_state.get("notebook_notes", ""):
        st.session_state["notebook_notes"] = nb_val
        save_active_case_to_disk()
    st.markdown("</div>", unsafe_allow_html=True)


def render_tab_hints_and_verdict(case_data: Dict[str, Any]) -> None:
    st.markdown("### 💡 3단계 힌트 시스템")
    h_level = int(st.session_state.get("hint_level", 0))
    hints = [
        f"1단계 힌트 (시각·현장): 범행은 {case_data.get('crime_time')} ({case_data.get('time_window')}) 무렵 발생했으며, 시간표의 모순과 멈춘 시계를 확인하세요.",
        f"2단계 힌트 (동기·수법): 범행 동기는 '{case_data.get('motive')}'와 연결되고, 수법은 '{case_data.get('method')}'입니다.",
        f"3단계 힌트 (결정적 모순): '{case_data.get('culprit_contradiction')}' 진술의 허점을 찌르는 용의자를 주목하세요.",
    ]

    if st.button(f"다음 힌트 보기 (현재 {h_level}/3 단계)", key="btn_next_hint"):
        if h_level < 3:
            st.session_state["hint_level"] = h_level + 1
            save_active_case_to_disk()
            st.rerun()

    for i in range(h_level):
        st.info(hints[i])

    st.markdown("---")
    st.markdown("### ⚖️ 최종 추리 제출 및 결말 판정")
    suspects = case_data.get("suspects", [])
    sus_map = {s["id"]: f"{s['name']} ({s['role']})" for s in suspects}

    accused_id = st.selectbox("최종 범인 지목", options=list(sus_map.keys()), format_func=lambda x: sus_map[x], key="verdict_accused")
    motive_inp = st.text_input("범행 동기 요약", key="verdict_motive")
    method_inp = st.text_input("범행 수법 요약", key="verdict_method")

    if st.button("🕯️ 최종 추리 제출 및 결말 판정", key="btn_submit_verdict", use_container_width=True):
        verdict = evaluate_case_verdict(case_data, accused_id, motive_inp, method_inp)
        st.session_state["verdict_result"] = verdict
        reset_typing_for_key(f"novel_ending_{case_data.get('seed')}")
        record_completed_case(case_data, verdict)
        clear_active_case_disk()
        st.rerun()

    verdict = st.session_state.get("verdict_result")
    if isinstance(verdict, dict):
        st.markdown("---")
        st.markdown(
            f"""
            <div class="vn-panel" style="margin-bottom: 12px;">
                <div class="gold-badge">FINAL VERDICT · {html.escape(verdict.get('grade',''))}</div>
                <h3 class="gold-title" style="margin-top: 8px;">최종 점수: {verdict.get('score', 0)}점</h3>
                <p style="color: #efe2c6;">
                    지목한 용의자: <strong>{html.escape(verdict.get('selected_suspect_name',''))}</strong> |
                    단서: {verdict.get('discovered_count',0)}/{verdict.get('total_clues',0)} |
                    퍼즐: {verdict.get('solved_puzzle_count',0)}/{verdict.get('total_puzzles',0)}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_typed_text(
            block_key=f"novel_ending_{case_data.get('seed')}",
            speaker="사건 결말 · 소설형 판정",
            text=verdict.get("novel_ending", ""),
            style_class="dialogue-box",
        )


def render_game_screen() -> None:
    case_data = st.session_state.get("case_data")
    if not isinstance(case_data, dict):
        st.session_state["screen"] = "title"
        st.rerun()
        return

    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div>
                <span class="gold-badge">{html.escape(case_data.get('case_number',''))} · SEED {case_data.get('seed','')}</span>
                <h2 class="gold-title" style="margin: 4px 0 0 0; font-size: 1.65rem;">{html.escape(case_data.get('title',''))}</h2>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_header_metrics(case_data)
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    tab_names = [
        "현장 조사",
        "용의자 심문",
        "증거 보관함",
        "사건 시간표",
        "퍼즐 보관함",
        "추리 보드·수첩",
        "힌트·최종 추리",
    ]
    current_tab = st.session_state.get("active_tab", "현장 조사")
    if current_tab not in tab_names:
        current_tab = "현장 조사"

    chosen_tab = st.radio(
        "수사 메뉴",
        options=tab_names,
        index=tab_names.index(current_tab),
        horizontal=True,
        key="main_nav_radio",
        label_visibility="collapsed",
    )
    if chosen_tab != current_tab:
        st.session_state["active_tab"] = chosen_tab
        save_active_case_to_disk()
        st.rerun()

    st.markdown("---")

    if chosen_tab == "현장 조사":
        render_tab_scene_and_clues(case_data)
    elif chosen_tab == "용의자 심문":
        render_tab_suspects(case_data)
    elif chosen_tab == "증거 보관함":
        render_tab_evidence_vault(case_data)
    elif chosen_tab == "사건 시간표":
        render_tab_timeline(case_data)
    elif chosen_tab == "퍼즐 보관함":
        render_tab_puzzles(case_data)
    elif chosen_tab == "추리 보드·수첩":
        render_tab_board_and_notebook(case_data)
    elif chosen_tab == "힌트·최종 추리":
        render_tab_hints_and_verdict(case_data)


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown('<div class="gold-badge">SHERLOCK CONSOLE</div>', unsafe_allow_html=True)
        st.markdown('<h3 class="gold-title" style="font-size: 1.2rem; margin: 6px 0;">타이핑 & 제어판</h3>', unsafe_allow_html=True)

        speed_opts = ["느림", "보통", "빠름", "즉시"]
        cur_speed = st.session_state.get("typing_speed", "보통")
        new_speed = st.select_slider(
            "타이핑 속도",
            options=speed_opts,
            value=cur_speed if cur_speed in speed_opts else "보통",
            key="sidebar_typing_speed",
        )
        st.session_state["typing_speed"] = new_speed

        if st.button("⏩ 타이핑 즉시 완성 (스킵)", key="sidebar_skip_typing", use_container_width=True):
            st.session_state["skip_typing_once"] = True
            st.rerun()

        st.markdown("---")
        if st.button("🏠 타이틀 화면", key="sidebar_go_title", use_container_width=True):
            save_active_case_to_disk()
            st.session_state["screen"] = "title"
            st.rerun()

        if st.button("📜 사건 기록 및 통계", key="sidebar_go_records", use_container_width=True):
            save_active_case_to_disk()
            st.session_state["screen"] = "records"
            st.rerun()

        if st.button("🔄 새 사건 즉시 생성", key="sidebar_new_case", use_container_width=True):
            fresh = generate_case()
            st.session_state["case_data"] = fresh
            st.session_state["screen"] = "game"
            st.session_state["active_tab"] = "현장 조사"
            st.session_state["current_location"] = "baker_street"
            st.session_state["selected_clue_id"] = None
            st.session_state["selected_suspect_id"] = fresh["suspects"][0]["id"]
            st.session_state["notebook_notes"] = f"[{fresh['case_number']}] {fresh['title']} 수사 개시.\n"
            st.session_state["board_links"] = []
            st.session_state["board_notes"] = ""
            st.session_state["hint_level"] = 0
            st.session_state["interrogation_log"] = []
            st.session_state["verdict_result"] = None
            st.session_state["typed_completed"] = {}
            st.session_state["typed_progress"] = {}
            save_active_case_to_disk()
            st.rerun()


# =====================================================================
# 9. 메인 엔트리포인트
# =====================================================================
def main() -> None:
    inject_styles()
    st.session_state.setdefault("screen", "title")
    st.session_state.setdefault("typing_speed", "보통")
    st.session_state.setdefault("skip_typing_once", False)
    st.session_state.setdefault("typed_completed", {})
    st.session_state.setdefault("typed_progress", {})

    render_sidebar()

    screen = st.session_state.get("screen", "title")
    if screen == "records":
        render_records_screen()
    elif screen == "game":
        render_game_screen()
    else:
        render_title_screen()


if __name__ == "__main__":
    main()
