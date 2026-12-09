from dataclasses import dataclass, field
import random
from typing import Dict, List, Optional
import streamlit as st

st.set_page_config(
    page_title="SHERLOCK HOLMES - THE VARIABLE MYSTERY",
    page_icon="🕵️",
    layout="wide",
)

LOCATIONS = [
    {
        "id": "study",
        "name": "221B 베이커가 서재",
        "desc": "오래된 책들이 빽빽하게 꽂힌 서재에는 희미한 담배 냄새와 양초 잔향이 남아 있다. 창가와 책상 주변에 누군가 급하게 움직인 흔적이 보인다.",
    },
    {
        "id": "street",
        "name": "1890년대 런던 거리",
        "desc": "자갈길 위로 가스등 불빛이 길게 늘어서고 마차 소리가 안개 속으로 스며든다.",
    },
    {
        "id": "manor",
        "name": "벨그레이비아 귀족 저택",
        "desc": "무거운 벨벳 커튼과 묵직한 참나무 책상이 위엄을 자아내는 응접실이다.",
    },
    {
        "id": "alley",
        "name": "화이트채플 안개 골목",
        "desc": "젖은 벽돌 담벼락과 좁은 골목길 끝에 희미한 그림자가 스친다.",
    },
    {
        "id": "station",
        "name": "패딩턴 기차역",
        "desc": "증기 기관차의 굉음과 기적 소리가 승강장을 가득 채우고 승객들이 분주히 오간다.",
    },
    {
        "id": "police",
        "name": "스코틀랜드 야드 수사과",
        "desc": "서류철과 사건 기록부가 가득 쌓인 수사관의 집무실이다.",
    },
    {
        "id": "hotel",
        "name": "랭햄 올드 호텔",
        "desc": "고풍스러운 조명과 낡은 카펫이 깔린 빅토리아 시대 호텔 로비다.",
    },
    {
        "id": "antique",
        "name": "블룸즈버리 골동품 상점",
        "desc": "황동 나침반, 낡은 지도, 태엽 시계가 진열장마다 놓여 있다.",
    },
    {
        "id": "museum",
        "name": "대영박물관 주변 광장",
        "desc": "석조 기둥과 가로등 아래 학자들과 수집가들의 발걸음이 엇갈린다.",
    },
]

CASE_TYPES = [
    {
        "type": "의문의 사망 사건",
        "title_prefix": "안개 속의 마지막 만찬",
        "victim": "아서 펜더슨 경",
        "motive": "비밀 유언장과 재산 상속 분쟁",
        "method": "저녁 만찬 직후 서재에서 독살 및 현장 조작",
    },
    {
        "type": "고가 보석 도난",
        "title_prefix": "블루 다이아몬드 행방불명",
        "victim": "레이디 클라라 몬태규",
        "motive": "도박 빚 청산과 가문의 몰락 회피",
        "method": "보안 점검 틈을 탄 금고 복제 열쇠 절도",
    },
    {
        "type": "유언장 위조",
        "title_prefix": "두 개의 서명",
        "victim": "에드워드 쏜튼 노인",
        "motive": "전 재산 독식과 공동 상속인 배제",
        "method": "임종 직전 필적 모방을 통한 가짜 유언장 교체",
    },
    {
        "type": "기밀문서 실종",
        "title_prefix": "해군성 극비 서류 사건",
        "victim": "찰스 햄프턴 차관",
        "motive": "외국 정보원과의 비밀 거래",
        "method": "야간 집무실 침입 후 금고 문서 반출",
    },
    {
        "type": "역사적인 유물 도난",
        "title_prefix": "이집트 청동 인장 실종",
        "victim": "헨리 킹슬리 박사",
        "motive": "암시장 고액 매각 및 학술 경쟁 승리",
        "method": "전시실 폐관 직후 야간 반출 및 열차 도주 시도",
    },
]

SUSPECT_POOL = [
    {
        "name": "세바스찬 블랙우드",
        "age": 44,
        "role": "집사",
        "trait": "냉정하고 과묵함",
        "relation": "15년 모신 충직한 집사",
        "secret": "주인의 빚 문서를 몰래 보관 중",
    },
    {
        "name": "이블린 밴더빌트",
        "age": 31,
        "role": "사교계 인사",
        "trait": "날카롭고 계산적임",
        "relation": "피해자의 먼 친척이자 채권자",
        "secret": "위조 채권 발행 이력",
    },
    {
        "name": "줄리안 크로프트",
        "age": 38,
        "role": "기자",
        "trait": "집요하고 쾌활함",
        "relation": "사건 현장을 취재하던 언론인",
        "secret": "취재원 보호를 위한 허위 진술",
    },
    {
        "name": "마거릿 하딩",
        "age": 27,
        "role": "가정교사",
        "trait": "섬세하고 신중함",
        "relation": "가문 자녀의 교육을 담당",
        "secret": "밤늦게 서재에서 편지를 읽은 사실",
    },
    {
        "name": "빅터 애쉬튼",
        "age": 52,
        "role": "골동품 상인",
        "trait": "교활하고 변덕스러움",
        "relation": "피해자와 거래하던 감정사",
        "secret": "가짜 유물 감정서를 써준 전과",
    },
    {
        "name": "올리버 페어팩스",
        "age": 29,
        "role": "의사",
        "trait": "이성적이나 초조함",
        "relation": "주치의이자 지인",
        "secret": "진료 기록 일부 누락",
    },
]


@dataclass
class Suspect:
    id: str
    name: str
    age: int
    role: str
    trait: str
    relation: str
    secret: str
    alibi: str
    statement: str


@dataclass
class Evidence:
    id: str
    name: str
    ev_type: str
    is_decisive: bool
    location_id: str
    location_name: str
    observation: str
    analysis: str
    related_suspect: str
    discovered: bool = False


@dataclass
class TimelineEntry:
    time: str
    event: str
    location: str
    witness: str
    contradiction_suspect_id: Optional[str] = None


@dataclass
class Puzzle:
    id: str
    title: str
    difficulty: str
    prompt: str
    answer: str
    hints: List[str]
    solved: bool = False


@dataclass
class CaseData:
    seed: int
    case_number: str
    title: str
    case_type: str
    victim: str
    motive: str
    method: str
    crime_time: str
    current_location_id: str
    locations: List[dict]
    suspects: List[Suspect]
    evidences: List[Evidence]
    timeline: List[TimelineEntry]
    puzzles: List[Puzzle]
    prologue: str
    novel_ending: str
    culprit_id: str
    culprit_name: str
    decisive_evidence_id: str
    decisive_evidence_name: str
    interrogation_logs: Dict[str, List[Dict[str, str]]] = field(default_factory=dict)
    contradictions_found: List[str] = field(default_factory=list)
    board_links: List[Dict[str, str]] = field(default_factory=list)
    memo: str = ""
    hints_used: int = 0
    hint_level: int = 0


def caesar_shift(text: str, shift: int) -> str:
    result = []
    for ch in text:
        if "A" <= ch <= "Z":
            result.append(chr(((ord(ch) - 65 + shift + 26) % 26) + 65))
        else:
            result.append(ch)
    return "".join(result)


def ensure_session_state() -> None:
    if "screen" not in st.session_state:
        st.session_state.screen = "title"
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "사건 현장"
    if "current_case" not in st.session_state:
        st.session_state.current_case = None
    if "history" not in st.session_state:
        st.session_state.history = []
    if "recent_culprits" not in st.session_state:
        st.session_state.recent_culprits = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "status_banner" not in st.session_state:
        st.session_state.status_banner = ""


def generate_case(seed: Optional[int] = None) -> CaseData:
    if seed is None:
        seed = random.randint(100000, 999999)
    rng = random.Random(seed)

    case_obj = rng.choice(CASE_TYPES)
    locs = rng.sample(LOCATIONS, k=5)
    primary_loc = locs[0]

    suspect_count = rng.randint(4, 6)
    raw_suspects = rng.sample(SUSPECT_POOL, k=suspect_count)
    suspects: List[Suspect] = []
    for idx, s in enumerate(raw_suspects):
        alibi_loc = locs[(idx + 1) % len(locs)]["name"]
        suspects.append(
            Suspect(
                id=f"s_{idx + 1}",
                name=s["name"],
                age=s["age"],
                role=s["role"],
                trait=s["trait"],
                relation=s["relation"],
                secret=s["secret"],
                alibi=f"{alibi_loc}에서 20:30~21:30 사이에 있었다고 주장함.",
                statement=f"21:15 사건 시각에는 {alibi_loc}에 있었으며 현장 근처에 가지 않았습니다.",
            )
        )

    candidates = [s for s in suspects if s.name not in st.session_state.recent_culprits]
    culprit = rng.choice(candidates if candidates else suspects)
    other_suspect = next((s for s in suspects if s.id != culprit.id), culprit)

    crime_time = "21:15"
    evidences = [
        Evidence(
            id="ev_1",
            name="멈춰버린 회중시계",
            ev_type="주요 증거",
            is_decisive=True,
            location_id=primary_loc["id"],
            location_name=primary_loc["name"],
            observation="시곗바늘이 정확히 21:15에 멈춰 있으며 충격 흔적이 남아 있다.",
            analysis=f"범행 추정 시각(21:15)과 {culprit.name}의 현장 접근 정황이 겹친다.",
            related_suspect=culprit.name,
        ),
        Evidence(
            id="ev_2",
            name="찢어진 편지 조각",
            ev_type="주요 증거",
            is_decisive=False,
            location_id=locs[1]["id"],
            location_name=locs[1]["name"],
            observation=f"'{case_obj['motive']}'와 관련된 문구와 서명 일부가 보인다.",
            analysis=f"범행 동기를 뒷받침하며 {culprit.name}의 이해관계와 연결된다.",
            related_suspect=culprit.name,
        ),
        Evidence(
            id="ev_3",
            name="진흙 묻은 구두 자국",
            ev_type="보조 증거",
            is_decisive=False,
            location_id=locs[2]["id"],
            location_name=locs[2]["name"],
            observation="21:10경 내린 소나기 진흙이 굳어 있다.",
            analysis="비 오는 시간대 이동 경로를 대조하는 데 쓰인다.",
            related_suspect=other_suspect.name,
        ),
        Evidence(
            id="ev_4",
            name="황동 열쇠",
            ev_type="보조 증거",
            is_decisive=False,
            location_id=primary_loc["id"],
            location_name=primary_loc["name"],
            observation="오래된 황동 자물쇠용 열쇠로 기름때가 묻어 있다.",
            analysis="잠긴 서류함 및 출입문 접근 가능성을 보여준다.",
            related_suspect=suspects[0].name,
        ),
    ]

    for s in suspects:
        if s.id == culprit.id:
            s.alibi = f"{locs[2]['name']}에 21:00부터 21:40까지 머물렀다고 주장함."
            s.statement = f"21:15에는 {locs[2]['name']}에 있었으니 이 사건과 무관합니다."

    timeline = [
        TimelineEntry("20:30", f"{case_obj['victim']}이(가) {primary_loc['name']}에서 마지막으로 목격됨", primary_loc["name"], suspects[0].name, None),
        TimelineEntry("21:10", "런던 시내에 소나기가 내리고 거리가 젖음", "런던 전역", suspects[1].name, None),
        TimelineEntry("21:15", "사건 발생 추정 시각 - 회중시계가 21:15에 멈춤", primary_loc["name"], "현장 증거", culprit.id),
        TimelineEntry("21:45", "사건 현장 최초 발견 및 수사 의뢰", primary_loc["name"], suspects[0].name, None),
    ]

    plain_word = "TRAIN"
    cipher_word = caesar_shift(plain_word, 3)
    puzzles = [
        Puzzle(
            id="pz_1",
            title="전보 암호 해독 (시저 암호 -3)",
            difficulty="쉬움",
            prompt=f"암호문 '{cipher_word}'을(를) 알파벳 3칸 뒤로 이동해 해독한 영문 단어를 입력하세요.",
            answer=plain_word,
            hints=[
                "알파벳을 뒤로 3칸씩 이동해 보세요.",
                "T-R-A-I-N 형태의 5글자 단어입니다.",
                f"정답은 {plain_word} 입니다.",
            ],
        ),
        Puzzle(
            id="pz_2",
            title="알리바이 모순 지목",
            difficulty="보통",
            prompt="21:15 사건 시각에 현장 부재를 주장했으나 시간표와 어긋나는 용의자 이름을 입력하세요.",
            answer=culprit.name,
            hints=[
                "사건 시간표에서 21:15 항목을 먼저 확인하세요.",
                "회중시계가 멈춘 시각과 진술이 충돌하는 인물입니다.",
                f"정답은 {culprit.name} 입니다.",
            ],
        ),
        Puzzle(
            id="pz_3",
            title="결정적 증거 연결",
            difficulty="어려움",
            prompt="범행 추정 시각(21:15)을 직접 기록한 핵심 증거 이름을 입력하세요.",
            answer=evidences[0].name,
            hints=[
                "시각을 보여주는 물건을 찾으세요.",
                "21:15에 멈춘 단서입니다.",
                f"정답은 {evidences[0].name} 입니다.",
            ],
        ),
    ]

    prologue = (
        f"1894년 런던, 짙은 안개와 빗방울이 가스등 불빛을 적시던 밤이었다.\n"
        f"{primary_loc['name']}에서 [{case_obj['type']}]이 발생했고, 피해자 {case_obj['victim']}의 사건을 두고 "
        f"여러 인물의 진술과 알리바이가 엇갈리기 시작했다. 당신은 셜록 홈즈와 함께 사건의 진실을 밝혀야 한다."
    )

    novel_ending = (
        f"새벽 안개가 걷히며 {primary_loc['name']}의 창가로 희미한 빛이 스며들었다.\n"
        f"모든 단서와 시간표를 맞추자 범인은 {culprit.name}으로 드러났다.\n"
        f"{culprit.name}은(는) '{case_obj['motive']}'을(를) 이유로 {case_obj['method']} 방식으로 범행을 저질렀으나, "
        f"'{evidences[0].name}'과 21:15 시간표 모순 앞에서 진실이 밝혀졌다."
    )

    return CaseData(
        seed=seed,
        case_number=f"CASE #{(seed % 8999) + 1000}",
        title=f"{case_obj['title_prefix']} ({case_obj['type']})",
        case_type=case_obj["type"],
        victim=case_obj["victim"],
        motive=case_obj["motive"],
        method=case_obj["method"],
        crime_time=crime_time,
        current_location_id=primary_loc["id"],
        locations=locs,
        suspects=suspects,
        evidences=evidences,
        timeline=timeline,
        puzzles=puzzles,
        prologue=prologue,
        novel_ending=novel_ending,
        culprit_id=culprit.id,
        culprit_name=culprit.name,
        decisive_evidence_id=evidences[0].id,
        decisive_evidence_name=evidences[0].name,
    )


def answer_suspect_question(case: CaseData, suspect: Suspect, question: str) -> str:
    q = question.strip()
    has_contra = suspect.id in case.contradictions_found
    if "모순" in q:
        if has_contra:
            return f"\"{suspect.name}: 시간표와 대조해 보셨군요... 21:15 무렵 제 행적에 빈틈이 있었던 것은 사실입니다.\""
        return f"\"{suspect.name}: 제 진술 중 어느 부분이 모순된다는 말씀이신지 명확히 밝혀 주십시오.\""
    if "관계" in q:
        return f"\"{suspect.name}: 피해자와는 {suspect.relation} 사이입니다.\""
    if "비밀" in q or "숨기" in q:
        return f"\"{suspect.name}: 누구에게나 숨기고 싶은 사정({suspect.secret})쯤은 있습니다.\""
    if "어디" in q or "알리바이" in q:
        return f"\"{suspect.name}: {suspect.alibi}\""
    return f"\"{suspect.name}: {suspect.statement}\""


def render_title_screen() -> None:
    st.title("SHERLOCK HOLMES - THE VARIABLE MYSTERY")
    st.caption("VICTORIAN LONDON · 1894 | 순수 Python / Streamlit 추리 어드벤처")
    st.markdown("> *\"불가능한 것을 모두 제거하고 남는 것이 무엇이든, 그것이 아무리 그럴듯하지 않더라도 진실이다.\"*")

    if st.session_state.last_result:
        res = st.session_state.last_result
        with st.expander("직전 사건 최종 추리 결과 보기", expanded=True):
            st.write(f"**최종 점수:** {res['score']}점 · **등급:** {res['rank']}")
            st.write(f"**실제 범인:** {res['culprit_name']} · **범행 동기:** {res['motive']}")
            st.write(f"**결정적 증거:** {res['decisive_evidence_name']}")
            st.markdown(res["novel_ending"].replace("\n", "\n\n"))

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("새로운 사건 시작", type="primary", use_container_width=True):
            new_case = generate_case()
            if new_case.culprit_name not in st.session_state.recent_culprits:
                st.session_state.recent_culprits = ([new_case.culprit_name] + st.session_state.recent_culprits)[:4]
            st.session_state.current_case = new_case
            st.session_state.screen = "game"
            st.session_state.active_tab = "사건 현장"
            st.session_state.status_banner = "새 사건이 생성되었습니다. 프롤로그를 확인하고 조사를 시작하세요."
            st.rerun()

    with col2:
        if st.button("진행 중 사건 이어하기", use_container_width=True):
            if st.session_state.current_case is not None:
                st.session_state.screen = "game"
                st.rerun()
            else:
                st.warning("진행 중인 사건이 없습니다. 새로운 사건을 시작해 주세요.")

    with col3:
        if st.button("사건 기록 및 통계", use_container_width=True):
            st.session_state.screen = "records"
            st.rerun()


def render_records_screen() -> None:
    st.title("사건 기록 및 탐정 통계")
    if st.button("메인 화면으로 돌아가기"):
        st.session_state.screen = "title"
        st.rerun()

    history = st.session_state.history
    total = len(history)
    avg_score = round(sum(h["score"] for h in history) / total, 1) if total > 0 else 0.0

    c1, c2 = st.columns(2)
    c1.metric("해결한 사건 수", f"{total}건")
    c2.metric("평균 추리 점수", f"{avg_score}점")

    if not history:
        st.info("아직 완료된 사건 기록이 없습니다.")
    else:
        for item in history:
            st.write(
                f"- **{item['case_number']}** {item['title']} | "
                f"점수: **{item['score']}점** ({item['rank']}등급) | "
                f"범인: {item['culprit_name']} | SEED: {item['seed']}"
            )


def render_game_screen() -> None:
    case: Optional[CaseData] = st.session_state.current_case
    if case is None:
        st.session_state.screen = "title"
        st.rerun()
        return

    top_l, top_r = st.columns([3, 1])
    with top_l:
        st.subheader(f"{case.case_number} · {case.title}")
        st.caption(f"피해자: {case.victim} · SEED: {case.seed}")
    with top_r:
        if st.button("타이틀로 나가기", use_container_width=True):
            st.session_state.screen = "title"
            st.rerun()

    if st.session_state.status_banner:
        st.info(st.session_state.status_banner)

    nav_options = [
        "사건 현장",
        "장소 이동",
        "용의자 조사",
        "증거 보관함",
        "사건 시간표",
        "퍼즐 보관함",
        "추리 보드",
        "탐정의 수첩",
        "최종 추리 제출",
    ]
    selected_tab = st.radio(
        "INVESTIGATION 메뉴",
        nav_options,
        index=nav_options.index(st.session_state.active_tab),
        horizontal=True,
    )
    st.session_state.active_tab = selected_tab

    left_col, main_col, right_col = st.columns([1.1, 2.5, 1.2])

    with left_col:
        st.markdown("### 힌트 시스템 (3단계)")
        st.write(f"힌트 사용 횟수: **{case.hints_used}회**")
        if st.button("다음 힌트 열람", use_container_width=True):
            case.hint_level = min(3, case.hint_level + 1)
            case.hints_used += 1
            unsolved = next((p for p in case.puzzles if not p.solved), case.puzzles[0])
            st.session_state.status_banner = f"[{case.hint_level}단계 힌트] {unsolved.hints[case.hint_level - 1]}"
            st.rerun()

    with right_col:
        st.markdown("### CASE INFORMATION")
        discovered_cnt = sum(1 for e in case.evidences if e.discovered)
        solved_cnt = sum(1 for p in case.puzzles if p.solved)
        total_steps = len(case.evidences) + len(case.puzzles)
        progress_pct = round(((discovered_cnt + solved_cnt) / total_steps) * 100) if total_steps else 0

        st.metric("발견 증거", f"{discovered_cnt} / {len(case.evidences)}")
        st.metric("해결 퍼즐", f"{solved_cnt} / {len(case.puzzles)}")
        st.progress(progress_pct / 100.0, text=f"조사 진행률: {progress_pct}%")

    with main_col:
        if selected_tab == "사건 현장":
            loc = next((l for l in case.locations if l["id"] == case.current_location_id), case.locations[0])
            st.markdown(f"### 현재 위치: {loc['name']}")
            st.markdown(case.prologue.replace("\n", "\n\n"))
            st.divider()
            st.markdown(f"**장소 묘사:** {loc['desc']}")
            local_ev = [e for e in case.evidences if e.location_id == loc["id"]]
            for ev in local_ev:
                label = f"[조사완료] {ev.name}" if ev.discovered else f"단서 조사: {ev.name}"
                if st.button(label, key=f"ev_btn_{ev.id}"):
                    ev.discovered = True
                    st.session_state.status_banner = f"증거 '{ev.name}' 확보: {ev.observation}"
                    st.rerun()

        elif selected_tab == "장소 이동":
            st.markdown("### 런던 조사 장소 이동")
            for loc in case.locations:
                c_a, c_b = st.columns([3, 1])
                with c_a:
                    st.write(f"**{loc['name']}** — {loc['desc']}")
                with c_b:
                    btn_label = "현재 위치" if loc["id"] == case.current_location_id else "이동하기"
                    if st.button(btn_label, key=f"move_{loc['id']}", use_container_width=True):
                        case.current_location_id = loc["id"]
                        st.session_state.active_tab = "사건 현장"
                        st.session_state.status_banner = f"{loc['name']}(으)로 이동했습니다."
                        st.rerun()

        elif selected_tab == "용의자 조사":
            st.markdown("### 용의자 명단 및 심문")
            for s in case.suspects:
                with st.expander(f"{s.name} ({s.age}세 · {s.role}) — {s.trait}", expanded=False):
                    st.write(f"**피해자와의 관계:** {s.relation}")
                    st.write(f"**주장 알리바이:** {s.alibi}")
                    st.write(f"**진술:** {s.statement}")
                    q_choice = st.selectbox(
                        "질문 선택",
                        [
                            "사건 당일 어디에 있었습니까?",
                            "피해자와 어떤 관계였습니까?",
                            "숨기고 있는 사실이 있습니까?",
                            "이 진술에는 모순이 있습니다.",
                        ],
                        key=f"q_sel_{s.id}",
                    )
                    custom_q = st.text_input("직접 질문 입력", key=f"q_inp_{s.id}")
                    if st.button("질문하기", key=f"q_btn_{s.id}"):
                        final_q = custom_q.strip() if custom_q.strip() else q_choice
                        ans = answer_suspect_question(case, s, final_q)
                        case.interrogation_logs.setdefault(s.id, []).append({"q": final_q, "a": ans})
                        st.session_state.status_banner = ans
                        st.rerun()

                    for entry in case.interrogation_logs.get(s.id, []):
                        st.caption(f"Q: {entry['q']} → A: {entry['a']}")

        elif selected_tab == "증거 보관함":
            st.markdown("### 증거 보관함")
            found = [e for e in case.evidences if e.discovered]
            if not found:
                st.info("아직 발견한 증거가 없습니다. [사건 현장]에서 단서를 조사해 보세요.")
            for ev in found:
                with st.container(border=True):
                    st.write(f"**{ev.name}** ({ev.ev_type} · 발견 장소: {ev.location_name})")
                    st.write(f"- **관찰:** {ev.observation}")
                    st.write(f"- **정밀 분석:** {ev.analysis}")
                    st.write(f"- **관련 인물:** {ev.related_suspect}")

        elif selected_tab == "사건 시간표":
            st.markdown("### 사건 시간표 및 알리바이 검증")
            for idx, t in enumerate(case.timeline):
                col_t1, col_t2 = st.columns([3, 1])
                with col_t1:
                    st.write(f"**{t.time}** — {t.event} (장소: {t.location} / 목격: {t.witness})")
                with col_t2:
                    if st.button("모순 검증", key=f"tl_{idx}", use_container_width=True):
                        if t.contradiction_suspect_id:
                            sus = next(s for s in case.suspects if s.id == t.contradiction_suspect_id)
                            if sus.id not in case.contradictions_found:
                                case.contradictions_found.append(sus.id)
                            st.session_state.status_banner = (
                                f"모순 발견! {t.time} 기록과 {sus.name}의 진술('{sus.statement}')이 충돌합니다."
                            )
                        else:
                            st.session_state.status_banner = f"{t.time} 기록에서는 직접적인 알리바이 모순이 발견되지 않았습니다."
                        st.rerun()

        elif selected_tab == "퍼즐 보관함":
            st.markdown("### 논리 퍼즐 보관함")
            for pz in case.puzzles:
                with st.container(border=True):
                    st.write(f"**{pz.title} · 난이도: {pz.difficulty} · 상태: {'해결 완료' if pz.solved else '미해결'}")
                    st.write(pz.prompt)
                    ans_input = st.text_input("정답 입력", value=pz.answer if pz.solved else "", key=f"pz_in_{pz.id}")
                    if st.button("정답 확인", key=f"pz_btn_{pz.id}"):
                        if ans_input.strip().upper() == pz.answer.strip().upper():
                            pz.solved = True
                            st.session_state.status_banner = f"퍼즐 '{pz.title}'을(를) 해결했습니다!"
                        else:
                            st.session_state.status_banner = "정답이 일치하지 않습니다. 힌트를 확인해 보세요."
                        st.rerun()

        elif selected_tab == "추리 보드":
            st.markdown("### 탐정 추리 보드 (단서 연결)")
            node_labels = [f"용의자: {s.name}" for s in case.suspects] + [f"증거: {e.name}" for e in case.evidences]
            c_from, c_to = st.columns(2)
            src = c_from.selectbox("출발 카드", node_labels, key="board_src")
            dst = c_to.selectbox("도착 카드", node_labels, key="board_dst")
            note = st.text_input("연결 메모", placeholder="예: 21:15 현장 시각과 일치", key="board_note")
            if st.button("관계 연결 추가"):
                case.board_links.append({"from": src, "to": dst, "note": note.strip()})
                st.session_state.status_banner = f"연결 추가: {src} ↔ {dst}"
                st.rerun()

            for idx, link in enumerate(case.board_links):
                st.write(f"{idx + 1}.  ↔ ** ({link['note'] or '메모 없음'})")

        elif selected_tab == "탐정의 수첩":
            st.markdown("### 탐정의 수첩")
            st.write("**발견 증거:**", ", ".join(e.name for e in case.evidences if e.discovered) or "없음")
            st.write("**해결 퍼즐:**", ", ".join(p.title for p in case.puzzles if p.solved) or "없음")
            memo_val = st.text_area("개인 조사 메모", value=case.memo, height=150)
            if st.button("수첩 메모 저장"):
                case.memo = memo_val
                st.session_state.status_banner = "수첩 메모가 저장되었습니다."
                st.rerun()

        elif selected_tab == "최종 추리 제출":
            st.markdown("### 최종 추리 제출")
            suspect_map = {s.name: s.id for s in case.suspects}
            ev_map = {e.name: e.id for e in case.evidences}

            chosen_culprit_name = st.selectbox("실제 범인", list(suspect_map.keys()))
            chosen_motive = st.text_input("범행 동기", placeholder="예: 비밀 유언장과 재산 상속 분쟁")
            chosen_ev_name = st.selectbox("결정적 증거", list(ev_map.keys()))
            chosen_reasoning = st.text_area("추리 근거 및 시간표 분석", height=120)

            if st.button("최종 추리 확정 및 판정", type="primary"):
                score = 0
                if suspect_map[chosen_culprit_name] == case.culprit_id:
                    score += 35
                if chosen_motive.strip() == case.motive:
                    score += 20
                elif len(chosen_motive.strip()) >= 4:
                    score += 10
                if ev_map[chosen_ev_name] == case.decisive_evidence_id:
                    score += 20
                solved_cnt = sum(1 for p in case.puzzles if p.solved)
                score += round((solved_cnt / len(case.puzzles)) * 15) if case.puzzles else 0
                if len(chosen_reasoning.strip()) >= 15:
                    score += 10
                score = max(0, min(100, score - case.hints_used * 3))

                rank = "D"
                if score >= 90:
                    rank = "S"
                elif score >= 75:
                    rank = "A"
                elif score >= 60:
                    rank = "B"
                elif score >= 40:
                    rank = "C"

                st.session_state.history.insert(
                    0,
                    {
                        "case_number": case.case_number,
                        "title": case.title,
                        "seed": case.seed,
                        "score": score,
                        "rank": rank,
                        "culprit_name": case.culprit_name,
                    },
                )
                st.session_state.last_result = {
                    "score": score,
                    "rank": rank,
                    "culprit_name": case.culprit_name,
                    "motive": case.motive,
                    "decisive_evidence_name": case.decisive_evidence_name,
                    "novel_ending": case.novel_ending,
                }
                st.session_state.current_case = None
                st.session_state.status_banner = ""
                st.session_state.screen = "title"
                st.rerun()


def main() -> None:
    ensure_session_state()
    if st.session_state.screen == "title":
        render_title_screen()
    elif st.session_state.screen == "records":
        render_records_screen()
    else:
        render_game_screen()


if __name__ == "__main__":
    main()
