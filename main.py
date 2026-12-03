#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SHERLOCK HOLMES - THE VARIABLE MYSTERY (Terminal Edition)
외부 라이브러리 없이 Python 3 표준 라이브러리만으로 실행되는 무한 사건 생성 추리 어드벤처 게임
"""

import json
import os
import random
import sys
import time
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Tuple

SAVE_FILE = "sherlock_save.json"


# ==============================================================================
# 1. 콘솔 연출 및 UI 유틸리티
# ==============================================================================
class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    GOLD = "\033[38;5;220m"
    IVORY = "\033[38;5;230m"
    CRIMSON = "\033[38;5;196m"
    EMERALD = "\033[38;5;42m"
    CYAN = "\033[38;5;81m"
    BROWN = "\033[38;5;130m"


def slow_print(text: str, delay: float = 0.012, color: str = Color.IVORY):
    """타자기 효과로 텍스트를 출력합니다."""
    sys.stdout.write(color)
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        if delay > 0:
            time.sleep(delay)
    sys.stdout.write(Color.RESET + "\n")


def print_banner(title: str, subtitle: str = ""):
    width = 74
    print(f"\n{Color.GOLD}{'=' * width}")
    print(f"{title.center(width)}")
    if subtitle:
        print(f"{Color.DIM}{Color.IVORY}{subtitle.center(width)}")
    print(f"{Color.GOLD}{'=' * width}{Color.RESET}")


def print_box(title: str, lines: List[str], border_color: str = Color.BROWN):
    width = 74
    print(f"\n{border_color}┌─[ {Color.GOLD}{title}{border_color} ]" + "─" * max(0, width - len(title) - 6) + "┐")
    for line in lines:
        print(f"{border_color}│ {Color.IVORY}{line}{Color.RESET}")
    print(f"{border_color}└" + "─" * (width - 2) + f"┘{Color.RESET}")


def get_input(prompt_text: str = "선택 > ") -> str:
    try:
        return input(f"\n{Color.GOLD}{prompt_text}{Color.RESET}").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n게임을 종료합니다.")
        sys.exit(0)


# ==============================================================================
# 2. 데이터 모델 정의
# ==============================================================================
@dataclass
class Clue:
    id: str
    name: str
    location: str
    object_type: str
    initial_desc: str
    detailed_desc: str
    category: str  # "DECISIVE" (결정적), "INDIRECT" (간접), "RED_HERRING" (오해 유발)
    related_suspect_id: str
    truth_connection: str
    discovered: bool = False
    inspected_deeply: bool = False


@dataclass
class Suspect:
    id: str
    name: str
    age: int
    job: str
    personality: str  # "냉정한", "불안한", "교활한", "자신감 넘치는", "비밀이 있는"
    speech_style: str
    relation_to_victim: str
    other_relations: Dict[str, str]
    actual_timeline: Dict[str, str]
    stated_alibi: Dict[str, str]
    secret: str
    knowledge: str
    is_culprit: bool
    is_lying: bool
    motive: str
    emotion_pressure: int = 0
    interrogated_topics: List[str] = field(default_factory=list)
    secret_revealed: bool = False


@dataclass
class DeductionLink:
    clue1_id: str
    clue2_id: str
    unlocked_insight: str
    is_correct: bool


@dataclass
class CaseData:
    seed: int
    difficulty: str
    title: str
    case_type: str
    crime_scene_name: str
    incident_time: str
    victim_name: str
    victim_desc: str
    culprit_id: str
    motive_summary: str
    method_summary: str
    alibi_contradiction: str
    decisive_clue_id: str
    truth_narrative: str
    master_timeline: Dict[str, str]
    suspects: List[Suspect]
    clues: List[Clue]
    valid_links: List[DeductionLink]


# ==============================================================================
# 3. 세계관 데이터 풀 (19세기 말 빅토리아 런던)
# ==============================================================================
CASE_TEMPLATES = [
    {
        "type": "살인 사건",
        "title_prefix": "적갈색 서재의",
        "victim_role": "저명한 골동품 수집가",
        "methods": [
            "희귀 식물 추출 독극물을 와인 잔에 희석하여 투여",
            "서재 벽난로의 묵직한 황동 부지깽이로 후두부 가격",
            "서재의 커튼 끈을 이용한 교살 후 사고사로 위장"
        ],
        "motives": [
            "피해자가 수년간 숨겨온 파산 및 횡령 장부를 폭로하려 했기 때문",
            "유언장 개정을 통해 막대한 상속 지분을 박탈하려 했기 때문",
            "10년 전 식민지 원정 당시의 배신 행위를 고발하려 했기 때문"
        ]
    },
    {
        "type": "보석 도난",
        "title_prefix": "푸른 카벙클과",
        "victim_role": "왕실 보석 감정사",
        "methods": [
            "저녁 만찬 중 정전을 틈타 금고 다이얼의 분필 가루 흔적을 읽고 개방",
            "복제 열쇠로 진열장을 열고 모조품과 바꿔치기",
            "서재 굴뚝의 환기구를 통해 미리 숨겨둔 갈고리로 보석함을 인양"
        ],
        "motives": [
            "이스트엔드 도박장에서 진 막대한 빚을 청산하기 위해",
            "자신의 가문에서 빼앗긴 유산을 되찾겠다는 집착 때문에",
            "해외로 도피하기 위한 도주 자금을 마련하기 위해"
        ]
    },
    {
        "type": "기밀문서 탈취",
        "title_prefix": "외무성 특사의",
        "victim_role": "외무성 극비 조약 담당관",
        "methods": [
            "홍차에 수면제를 탄 뒤 암호 해독표와 조약 초안을 필사",
            "서재 발코니의 외벽 담쟁이덩굴을 타고 침입하여 금고 문서 탈취",
            "잉크 압지(Blotting paper)를 거울에 비춰 기밀 내용을 복제 후 원본 소각"
        ],
        "motives": [
            "적대국 첩보원에게 거액의 보수를 받고 기밀을 넘기기 위해",
            "정적의 정치적 생명을 끊어 내각의 요직을 차지하기 위해",
            "자신의 과거 반역 혐의가 담긴 수사 기록을 인멸하기 위해"
        ]
    },
    {
        "type": "유언장 위조",
        "title_prefix": "블랙우드 저택의",
        "victim_role": "병석에 누운 철도 대부호",
        "methods": [
            "특수 화학 용액으로 기존 잉크를 지우고 동일한 필체로 수혜자명을 변조",
            "공증인이 잠시 자리를 비운 사이 미리 준비한 위조 서류와 바꿔치기",
            "피해자가 의식을 잃은 틈을 타 인장 반지를 빼내어 백지 위임장에 날인"
        ],
        "motives": [
            "자선 단체로 넘어갈 전 재산을 가로채기 위해",
            "사생아라는 이유로 배제된 상속권을 강제로 되찾기 위해",
            "파산 직전인 자신의 해운 회사를 살릴 자금이 필요했기 때문"
        ]
    },
    {
        "type": "밀실 사건",
        "title_prefix": "잠긴 시계탑의",
        "victim_role": "왕립 천문대 수석 연구원",
        "methods": [
            "문틈으로 낚싯줄을 연결해 안쪽 빗장을 당겨 외부에서 밀실을 조작",
            "미리 얼음 기둥 위에 흉기를 고정해 녹으면서 자연스럽게 작동하도록 설계",
            "채광창의 좁은 틈을 이용해 바람총으로 독침을 발사"
        ],
        "motives": [
            "피해자가 자신의 획기적인 천문 관측 논문을 가로채 발표하려 했기 때문",
            "비밀 결사의 내부 규율을 어긴 피해자를 처단하기 위해",
            "과거 실험실 화재 사고의 진범이 피해자였음을 알게 된 복수심 때문에"
        ]
    }
]

LOCATIONS = {
    "221B": ("베이커가 221B", "벽난로 불빛이 일렁이는 홈즈의 하숙집. 왓슨의 수첩과 화학 실험 도구가 놓여 있습니다."),
    "CRIME_SCENE": ("사건 현장 (저택 서재)", "사건이 발생한 핵심 장소입니다. 모든 물리적 흔적이 이곳에 남아 있습니다."),
    "STATION": ("채링 크로스 기차역", "증기 기관차의 매캐한 연기와 함께 런던 전역의 이동 시간표와 승차 기록을 확인할 수 있습니다."),
    "YARD": ("런던 경찰청 (스코틀랜드 야드)", "레스트레이드 경감이 수집한 용의자들의 전과 기록과 검시 보고서를 열람할 수 있습니다."),
    "ALLEY": ("화이트채플 뒷골목", "정보원들과 마부들이 오가는 어두운 골목. 사건 당일 밤의 은밀한 목격담을 들을 수 있습니다."),
    "LIBRARY": ("대영 박물관 열람실", "낡은 신문 스크랩과 가문 족보, 희귀 약초 및 문서 감정 기록을 조사할 수 있습니다."),
    "PUB": ("크라운 앤 앵커 선술집", "하인들과 역무원들이 술잔을 기울이며 저택 내부의 소문과 인물 관계를 떠드는 곳입니다.")
}

FIRST_NAMES = ["아서", "엘리너", "세바스찬", "빅토리아", "줄리안", "클라라", "헨리", "마거릿", "에드워드", "베아트리체"]
LAST_NAMES = ["블랙우드", "애쉬워스", "모티머", "크로프트", "펜윅", "스털링", "레밍턴", "하그리브스", "카벤디시", "싱클레어"]
JOBS = ["개인 비서", "가문 주치의", "저택 집사", "사업 파트너", "조카이자 상속인", "골동품 감정사", "가정교사", "변호사"]

PERSONALITY_SPECS = {
    "냉정한": {
        "style": "감정을 배제한 건조하고 단답형의 논리적 어조",
        "greeting": "무슨 용건입니까, 홈즈 씨. 핵심만 말씀하시죠.",
        "deflect": "그건 제 소관이 아닙니다. 추측이 아닌 증거로 말씀하십시오.",
        "crack": "흥... 논리적으로는 반박하기 어렵군요. 인정하겠습니다."
    },
    "불안한": {
        "style": "말을 더듬고 시선을 피하며 과민하게 반응하는 어조",
        "greeting": "아, 아뇨! 전 아무것도 모릅니다! 왜 저를 의심하시는 거죠?",
        "deflect": "제, 제가 왜 그런 짓을 합니까! 전 그저 평범한 사람일 뿐이에요!",
        "crack": "그만하세요! 제발 그만! 다 말씀드리겠습니다, 숨기려던 게 아니었어요!"
    },
    "교활한": {
        "style": "질문을 비틀어 회피하고 다른 용의자에게 의심을 돌리는 능글맞은 어조",
        "greeting": "오, 명탐정 홈즈 납시오. 하지만 엉뚱한 나무를 쫓고 계신 것 같군요.",
        "deflect": "글쎄요, 저보다는 그 시간대에 서재 근처를 서성이던 다른 분께 물어보시는 게 어떨까요?",
        "crack": "허허, 역시 명탐정의 눈은 속일 수 없군요. 카드가 모두 읽혔습니다."
    },
    "자신감 넘치는": {
        "style": "거만하고 당당하며 자신의 알리바이를 확신하는 귀족적 어조",
        "greeting": "내 시간을 낭비하지 마시오, 탐정. 내 결백은 이미 명백하니까.",
        "deflect": "터무니없는 소리! 내 지위와 명예를 걸고 그런 비열한 짓은 하지 않았소.",
        "crack": "말도 안 돼... 그 흔적까지 찾아냈단 말이오? 완벽하다고 생각했는데..."
    },
    "비밀이 있는": {
        "style": "겉으로는 협조적이나 특정 시간대만 언급하면 조심스럽게 말을 아끼는 어조",
        "greeting": "도와드릴 수 있다면 기꺼이 협조하겠습니다, 홈즈 선생님.",
        "deflect": "죄송하지만 그 부분만은 말씀드리기 어렵습니다. 사건과는 무관한 개인적인 사정입니다.",
        "crack": "사실대로 말씀드리죠... 사건과는 무관하지만 그 시간엔 개인적인 비밀이 있었습니다."
    }
}


# ==============================================================================
# 4. 무한 사건 생성 엔진 (Truth-First Reverse Generator & Validator)
# ==============================================================================
class CaseGenerator:
    def __init__(self, seed: Optional[int] = None, difficulty: str = "NORMAL"):
        self.seed = seed if seed is not None else random.randint(100000, 999999)
        self.difficulty = difficulty.upper()
        self.rng = random.Random(self.seed)

    def generate(self) -> CaseData:
        """논리 검증을 통과할 때까지 사건을 생성합니다."""
        attempts = 0
        while True:
            attempts += 1
            case = self._build_raw_case()
            if self._validate_case(case):
                return case
            self.seed += 1
            self.rng = random.Random(self.seed)
            if attempts > 50:
                raise RuntimeError("사건 생성 검증 한도 초과")

    def _build_raw_case(self) -> CaseData:
        template = self.rng.choice(CASE_TEMPLATES)
        case_type = template["type"]
        method = self.rng.choice(template["methods"])
        motive = self.rng.choice(template["motives"])

        # 용의자 수 결정 (난이도별 4~6명)
        num_suspects = {"EASY": 4, "NORMAL": 5, "MASTER": 6}.get(self.difficulty, 5)
        used_names = set()
        suspects: List[Suspect] = []

        # 피해자 생성
        victim_name = f"{self.rng.choice(FIRST_NAMES)} {self.rng.choice(LAST_NAMES)} 경"
        used_names.add(victim_name)
        victim_desc = f"{victim_name} ({template['victim_role']}). 냉철하지만 주변인들과 깊은 갈등을 빚어왔습니다."

        # 사건 시간표 구성
        master_timeline = {
            "19:00": f"{victim_name}이(가) 저택 서재에 도착해 손님들을 맞이함.",
            "19:30": "저녁 만찬이 시작되고 모든 인물이 응접실에 모임.",
            "20:00": "만찬이 끝나고 각자 휴식을 위해 흩어짐.",
            "20:15": f"[사건 발생 추정 시각] 서재에서 {case_type} 발생.",
            "20:30": "집사가 서재 문을 열고 사건 현장을 최초로 발견함."
        }

        # 범인 인덱스 결정 (진실 우선 설계)
        culprit_idx = self.rng.randint(0, num_suspects - 1)
        secret_innocent_idx = (culprit_idx + 1) % num_suspects

        jobs_pool = self.rng.sample(JOBS, num_suspects)
        personalities_pool = list(PERSONALITY_SPECS.keys())

        for i in range(num_suspects):
            while True:
                full_name = f"{self.rng.choice(FIRST_NAMES)} {self.rng.choice(LAST_NAMES)}"
                if full_name not in used_names:
                    used_names.add(full_name)
                    break

            is_culprit = (i == culprit_idx)
            is_secret_innocent = (i == secret_innocent_idx)

            if is_culprit:
                personality = self.rng.choice(["냉정한", "교활한", "자신감 넘치는", "불안한"])
                actual_2015 = f"서재에 몰래 잠입하여 {method} 방식으로 범행을 실행함."
                stated_2015 = self.rng.choice([
                    "정원 온실에서 혼자 산책하며 파이프를 피우고 있었다.",
                    "2층 도서실에서 희귀 서적을 읽으며 한 발짝도 나오지 않았다.",
                    "객실에서 두통 때문에 20:00부터 계속 잠들어 있었다."
                ])
                s_motive = motive
                s_secret = f"사실 {victim_name}에게 약점을 잡혀 협박당하고 있었으며, 범행 직후 흉기 흔적을 닦아냈다."
                is_lying = True
            elif is_secret_innocent:
                personality = "비밀이 있는"
                actual_2015 = "하인 전용 계단을 통해 몰래 뒷골목 정보원과 밀회하며 빚 문서를 회수함."
                stated_2015 = "응접실 벽난로 앞에서 혼자 차를 마시고 있었다."
                s_motive = "개인적인 채무 관계가 있었으나 범행과는 무관함."
                s_secret = "사건 시각에 뒷골목 사채업자를 만나 빚을 갚느라 알리바이를 숨겼을 뿐, 저택 서재에는 가지 않았다."
                is_lying = True
            else:
                personality = self.rng.choice([p for p in personalities_pool if p != "비밀이 있는"])
                safe_spots = [
                    "응접실에서 다른 하인들과 함께 은식기를 정리하고 있었다.",
                    "마구간에서 마부와 함께 다음 날 아침 마차 출발 시간을 조율했다.",
                    "1층 복도에서 전보를 확인하며 집사와 대화를 나누었다.",
                    "음악실에서 피아노를 연주하고 있었다 (복도 끝까지 소리가 들림)."
                ]
                spot = safe_spots[i % len(safe_spots)]
                actual_2015 = spot
                stated_2015 = spot
                s_motive = "표면적인 언쟁은 있었으나 결정적 살해/범행 동기는 없음."
                s_secret = "특별히 숨기는 범죄 사실은 없으나 피해자의 오만한 태도를 싫어했다."
                is_lying = False

            suspect = Suspect(
                id=f"SUS_{i+1}",
                name=full_name,
                age=self.rng.randint(26, 62),
                job=jobs_pool[i],
                personality=personality,
                speech_style=PERSONALITY_SPECS[personality]["style"],
                relation_to_victim=f"{victim_name}의 {jobs_pool[i]}",
                other_relations={},
                actual_timeline={
                    "19:30": "응접실 만찬에 참석함.",
                    "20:00": "만찬 종료 후 자리를 이동함.",
                    "20:15": actual_2015,
                    "20:30": "비명 소리를 듣고 서재 복도로 모여듦."
                },
                stated_alibi={
                    "19:30": "만찬 자리에 있었습니다.",
                    "20:00": "자리에서 일어났습니다.",
                    "20:15": stated_2015,
                    "20:30": "소란을 듣고 달려왔습니다."
                },
                secret=s_secret,
                knowledge=f"20:10경 {suspects[0].name if suspects else '누군가'}가 서재 쪽 복도로 급히 걸어가는 발소리를 들었다.",
                is_culprit=is_culprit,
                is_lying=is_lying,
                motive=s_motive
            )
            suspects.append(suspect)

        # 용의자 간 상호 관계 생성
        for idx, s in enumerate(suspects):
            other = suspects[(idx + 1) % len(suspects)]
            s.other_relations[other.name] = f"{other.name}이(가) 최근 {victim_name}과 크게 다투는 것을 목격함."

        culprit = suspects[culprit_idx]
        innocent_secret = suspects[secret_innocent_idx]
        bystander = suspects[(culprit_idx + 2) % len(suspects)]

        # 진실 기반 8개 이상의 단서 생성 (결정적 / 간접 / 오해 유발)
        clues: List[Clue] = [
            Clue(
                id="CLUE_1",
                name="서재 카펫의 진흙과 특수 약품 얼룩",
                location="CRIME_SCENE",
                object_type="바닥",
                initial_desc="서재 책상 앞 페르시아 카펫에 젖은 진흙과 푸른 화학 얼룩이 묻어 있다.",
                detailed_desc=f"현미경으로 확대하자 {culprit.job} 업무에 쓰이는 특수 잉크/약품 성분과 서재 발코니 화단의 붉은 점토가 검출되었다.",
                category="DECISIVE",
                related_suspect_id=culprit.id,
                truth_connection=f"{culprit.name}이(가) 20:15에 서재에 침입했음을 입증하는 결정적 물증"
            ),
            Clue(
                id="CLUE_2",
                name="깨진 회중시계 (20:16 정지)",
                location="CRIME_SCENE",
                object_type="시계",
                initial_desc="바닥에 떨어져 유리가 깨진 은제 회중시계. 시침과 분침이 20:16에 멈춰 있다.",
                detailed_desc="시계 뒷면에 희미한 이니셜 각인이 긁혀 있으며, 몸싸움 도중 바닥에 부딪혀 정확히 20:16에 작동이 멈췄다.",
                category="INDIRECT",
                related_suspect_id=culprit.id,
                truth_connection="사건 발생 시각이 20:15~20:16 사이임을 확정하며 범인의 20:15 알리바이를 무너뜨림"
            ),
            Clue(
                id="CLUE_3",
                name="벽난로 속 불타다 남은 협박 편지 조각",
                location="CRIME_SCENE",
                object_type="편지",
                initial_desc="벽난로 재 속에서 절반쯤 타버린 고급 양피지 편지가 발견되었다.",
                detailed_desc=f"남은 문구: '...{culprit.name}, 네가 저지른 비밀을 내일 아침 모두 폭로하겠다. - {victim_name}'",
                category="DECISIVE",
                related_suspect_id=culprit.id,
                truth_connection=f"{culprit.name}의 명확한 범행 동기({motive})를 입증하는 서류"
            ),
            Clue(
                id="CLUE_4",
                name="서재 문손잡이의 긁힌 자국과 수단 흔적",
                location="CRIME_SCENE",
                object_type="문",
                initial_desc="서재 문 안쪽 잠금장치 주변에 미세한 금속 긁힘과 섬유 조각이 걸려 있다.",
                detailed_desc=f"범행 수단({method})을 사용하는 과정에서 범인의 소매 단추 실밥이 뜯겨 나간 흔적이다.",
                category="INDIRECT",
                related_suspect_id=culprit.id,
                truth_connection=f"범행 수단({method})과 범인의 소매 손상이 일치함"
            ),
            Clue(
                id="CLUE_5",
                name="뒷골목 전당포의 빚 상환 영수증",
                location="ALLEY",
                object_type="목격자의 진술",
                initial_desc=f"화이트채플 뒷골목 전당포 주인이 {innocent_secret.name}을(를) 20:15에 보았다고 증언했다.",
                detailed_desc=f"20:15에 작성된 영수증 기록이 확인되었다. {innocent_secret.name}은(는) 그 시각 저택 서재에 물리적으로 있을 수 없었다!",
                category="RED_HERRING",
                related_suspect_id=innocent_secret.id,
                truth_connection=f"{innocent_secret.name}의 거짓 알리바이가 범행이 아닌 빚 청산 때문이었음을 증명"
            ),
            Clue(
                id="CLUE_6",
                name="응접실 벽난로 앞 찻잔 (손대지 않음)",
                location="CRIME_SCENE",
                object_type="책상",
                initial_desc=f"{innocent_secret.name}이(가) 20:15에 마셨다고 주장한 홍차 잔이 식은 채 그대로 남아 있다.",
                detailed_desc="찻잔 테두리에 입술 자국이 전혀 없다. 즉, 응접실에 있었다는 진술은 거짓이다.",
                category="RED_HERRING",
                related_suspect_id=innocent_secret.id,
                truth_connection="무고한 용의자도 거짓말을 하고 있음을 보여주는 함정 단서"
            ),
            Clue(
                id="CLUE_7",
                name="역무원과 마부의 야간 순찰 일지",
                location="STATION",
                object_type="주변 환경",
                initial_desc="채링 크로스 역무원과 저택 마부의 야간 순찰 기록부.",
                detailed_desc=f"{culprit.name}이(가) 20:15에 있었다고 주장한 장소에는 순찰 인원이 배치되어 있었으나, {culprit.name}을(를) 본 사람은 아무도 없었다.",
                category="DECISIVE",
                related_suspect_id=culprit.id,
                truth_connection=f"{culprit.name}의 알리바이('{culprit.stated_alibi['20:15']}')가 거짓임을 입증"
            ),
            Clue(
                id="CLUE_8",
                name="스코틀랜드 야드 검시 및 신원 조회서",
                location="YARD",
                object_type="서랍",
                initial_desc="레스트레이드 경감이 넘겨준 사건 당일 정밀 감식 보고서.",
                detailed_desc=f"사건 추정 시각은 20:15이며, {bystander.name}의 알리바이는 복수의 하인들에 의해 완벽히 검증되었다.",
                category="INDIRECT",
                related_suspect_id=bystander.id,
                truth_connection="사건 발생 시각 확정 및 무고한 용의자 배제"
            ),
            Clue(
                id="CLUE_9",
                name="대영 박물관의 가문 및 약품 기록",
                location="LIBRARY",
                object_type="편지",
                initial_desc="오래된 신문 스크랩과 특수 약품/문서 감정 기록철.",
                detailed_desc=f"{culprit.job} 직책을 가진 자만이 접근 가능한 특수 물품이 이번 범행({method})에 사용되었음이 기록되어 있다.",
                category="INDIRECT",
                related_suspect_id=culprit.id,
                truth_connection="범인의 직업적 특성과 범행 수법의 일치"
            )
        ]

        # 증거 연결 조합 (추리 수첩에서 두 증거를 연결하면 새로운 통찰 해금)
        valid_links = [
            DeductionLink(
                clue1_id="CLUE_1",
                clue2_id="CLUE_7",
                unlocked_insight=f"[모순 포착!] {culprit.name}은(는) 20:15에 다른 곳에 있었다고 주장했지만, 순찰 일지에는 목격자가 없으며 서재 카펫에 {culprit.name}의 흔적이 남아 있습니다!",
                is_correct=True
            ),
            DeductionLink(
                clue1_id="CLUE_2",
                clue2_id="CLUE_3",
                unlocked_insight=f"[동기 및 시각 확정!] 20:16에 멈춘 회중시계와 불탄 협박 편지를 종합하면, {victim_name}의 폭로를 막기 위해 {culprit.name}이(가) 20:15에 범행을 저질렀습니다.",
                is_correct=True
            ),
            DeductionLink(
                clue1_id="CLUE_5",
                clue2_id="CLUE_6",
                unlocked_insight=f"[오해 해소!] {innocent_secret.name}이(가) 찻잔에 손을 대지 않고 거짓 알리바이를 댄 이유는 범행 때문이 아니라 20:15에 뒷골목에서 빚을 갚았기 때문입니다.",
                is_correct=True
            ),
            DeductionLink(
                clue1_id="CLUE_4",
                clue2_id="CLUE_9",
                unlocked_insight=f"[수법 입증!] 서재 문의 흔적과 박물관 기록이 일치합니다. 범행 수법({method})은 {culprit.name}만이 실행할 수 있습니다.",
                is_correct=True
            )
        ]

        alibi_contradiction = f"{culprit.name}은(는) 20:15에 '{culprit.stated_alibi['20:15']}'라고 주장했으나, 순찰 일지에 목격자가 전혀 없고 서재 카펫에 진흙과 약품 흔적이 남았다."
        truth_narrative = (
            f"사건 당일 20:15, {culprit.name}({culprit.job})은(는) '{motive}'라는 동기로 서재에 잠입했습니다. "
            f"범인은 '{method}' 수법으로 범행을 저질렀고, 몸싸움 중 20:16에 시계가 멈췄으며 카펫에 흔적을 남겼습니다. "
            f"이후 '{culprit.stated_alibi['20:15']}'라는 거짓 알리바이를 꾸몄으나 모든 단서가 진실을 가리키고 있습니다."
        )

        return CaseData(
            seed=self.seed,
            difficulty=self.difficulty,
            title=f"{template['title_prefix']} {case_type}",
            case_type=case_type,
            crime_scene_name="저택 서재",
            incident_time="20:15",
            victim_name=victim_name,
            victim_desc=victim_desc,
            culprit_id=culprit.id,
            motive_summary=motive,
            method_summary=method,
            alibi_contradiction=alibi_contradiction,
            decisive_clue_id="CLUE_1",
            truth_narrative=truth_narrative,
            master_timeline=master_timeline,
            suspects=suspects,
            clues=clues,
            valid_links=valid_links
        )

    def _validate_case(self, case: CaseData) -> bool:
        """사건이 논리적으로 모순 없이 해결 가능한지 검증합니다."""
        culprits = [s for s in case.suspects if s.is_culprit]
        if len(culprits) != 1:
            return False
        culprit = culprits[0]
        if culprit.id != case.culprit_id or not culprit.is_lying:
            return False
        if len(case.clues) < 8:
            return False
        decisive = [c for c in case.clues if c.category == "DECISIVE" and c.related_suspect_id == culprit.id]
        if len(decisive) < 2:
            return False
        if culprit.stated_alibi["20:15"] == culprit.actual_timeline["20:15"]:
            return False
        return True


# ==============================================================================
# 5. 메인 게임 엔진 (조사, 동적 대화, 수첩/단서 연결, 최종 추리, 저장/로드)
# ==============================================================================
class SherlockGameEngine:
    def __init__(self):
        self.case: Optional[CaseData] = None
        self.current_location: str = "221B"
        self.unlocked_insights: List[str] = []
        self.player_notes: List[str] = []
        self.dialogue_history: List[str] = []
        self.move_history: List[str] = ["221B"]
        self.deduction_attempts: int = 0
        self.score_penalty: int = 0
        self.solved: bool = False

    def start_new_case(self, difficulty: str = "NORMAL", seed: Optional[int] = None):
        gen = CaseGenerator(seed=seed, difficulty=difficulty)
        self.case = gen.generate()
        self.current_location = "221B"
        self.unlocked_insights = []
        self.player_notes = []
        self.dialogue_history = []
        self.move_history = ["221B"]
        self.deduction_attempts = 0
        self.score_penalty = 0
        self.solved = False
        self.save_game()

        print_banner(
            f"사건 파일 #{self.case.seed}: {self.case.title}",
            f"난이도: {self.case.difficulty} | 사건 유형: {self.case.case_type} | 발생 시각: {self.case.incident_time}"
        )
        slow_print(
            f"\"자, 왓슨. 코트와 모자를 챙기게. 흥미로운 의뢰가 들어왔어.\"\n"
            f"피해자: {self.case.victim_desc}\n"
            f"용의자는 총 {len(self.case.suspects)}명입니다. 단서를 수집하고 심문하여 진실을 밝히십시오.",
            delay=0.01
        )

    def get_progress_percent(self) -> int:
        if not self.case:
            return 0
        found_clues = sum(1 for c in self.case.clues if c.discovered)
        deep_clues = sum(1 for c in self.case.clues if c.inspected_deeply)
        interrogated = sum(1 for s in self.case.suspects if len(s.interrogated_topics) > 0)
        links = len(self.unlocked_insights)
        total_points = len(self.case.clues) * 2 + len(self.case.suspects) + len(self.case.valid_links)
        earned = found_clues + deep_clues + interrogated + links
        return min(100, int((earned / max(1, total_points)) * 100))

    # --------------------------------------------------------------------------
    # 장소 이동
    # --------------------------------------------------------------------------
    def move_location(self):
        print_box("런던 지도 — 이동할 장소를 선택하십시오", [
            f"[{idx}] {LOCATIONS[key][0]} {'(현재 위치)' if key == self.current_location else ''}"
            for idx, key in enumerate(LOCATIONS.keys(), 1)
        ])
        choice = get_input("장소 번호 (0: 취소) > ")
        if not choice.isdigit() or int(choice) == 0:
            return
        keys = list(LOCATIONS.keys())
        idx = int(choice) - 1
        if 0 <= idx < len(keys):
            self.current_location = keys[idx]
            self.move_history.append(self.current_location)
            loc_name, loc_desc = LOCATIONS[self.current_location]
            slow_print(f"\n[마차 이동] {loc_name}에 도착했습니다.", color=Color.CYAN)
            slow_print(loc_desc, delay=0.008)
            self.save_game()

    # --------------------------------------------------------------------------
    # 현장 조사 (단서 발견 및 정밀 감식)
    # --------------------------------------------------------------------------
    def investigate_location(self):
        assert self.case is not None
        loc_name, loc_desc = LOCATIONS[self.current_location]
        local_clues = [c for c in self.case.clues if c.location == self.current_location]

        if self.current_location == "221B":
            print_box("베이커가 221B — 사건 브리핑 및 왓슨의 조언", [
                f"사건명: {self.case.title} (시드: {self.case.seed})",
                f"피해자: {self.case.victim_desc}",
                "--- 사건 당일 시간표 ---",
                *[f"  {t}: {desc}" for t, desc in self.case.master_timeline.items()],
                "--- 왓슨의 한마디 ---",
                f"  \"홈즈, 현재까지 {sum(1 for c in self.case.clues if c.discovered)}/{len(self.case.clues)}개의 단서를 확보했네. 현장을 꼼꼼히 살펴보세!\""
            ])
            return

        if self.current_location == "PUB":
            rumors = [
                f"바텐더: \"저택 하인들 말로는, {s.name}({s.job}) 쪽에서 최근 돈 문제나 다툼이 잦았다더군요.\""
                for s in self.case.suspects[:3]
            ]
            print_box("크라운 앤 앵커 선술집 — 소문 청취", rumors)
            return

        if not local_clues:
            slow_print("이곳에서는 더 이상 특별한 단서가 보이지 않습니다.", color=Color.DIM)
            return

        lines = []
        for idx, c in enumerate(local_clues, 1):
            status = f"{Color.EMERALD}[정밀 감식 완료]" if c.inspected_deeply else (
                f"{Color.GOLD}[발견됨 - 추가 감식 가능]" if c.discovered else f"{Color.DIM}[미조사: {c.object_type}]"
            )
            lines.append(f"[{idx}] {c.object_type} 주변 살펴보기 -> {status}{Color.IVORY}")

        print_box(f"{loc_name} — 조사 가능한 항목", lines)
        choice = get_input("조사할 항목 번호 (0: 취소) > ")
        if not choice.isdigit() or int(choice) == 0:
            return
        idx = int(choice) - 1
        if 0 <= idx < len(local_clues):
            clue = local_clues[idx]
            if not clue.discovered:
                clue.discovered = True
                slow_print(f"\n[단서 발견!] '{clue.name}'", color=Color.GOLD)
                slow_print(f"초기 관찰: {clue.initial_desc}", delay=0.01)
                slow_print("※ 같은 항목을 한 번 더 조사하면 돋보기와 화학 시약으로 정밀 감식할 수 있습니다.", color=Color.DIM)
            elif not clue.inspected_deeply:
                clue.inspected_deeply = True
                slow_print(f"\n[정밀 감식 성공!] '{clue.name}'의 숨겨진 세부 사항을 밝혀냈습니다!", color=Color.EMERALD)
                slow_print(f"감식 결과: {clue.detailed_desc}", delay=0.01)
            else:
                slow_print(f"\n[이미 감식 완료된 단서] {clue.name}: {clue.detailed_desc}", color=Color.CYAN)
            self.save_game()

    # --------------------------------------------------------------------------
    # 동적 심문 시스템 (키워드/의미 분류 + 증거 제시 + 성격 반응)
    # --------------------------------------------------------------------------
    def interrogate_suspect(self):
        assert self.case is not None
        lines = [
            f"[{idx}] {s.name} ({s.age}세, {s.job}) | 성격: {s.personality} | 압박도: {s.emotion_pressure}%"
            for idx, s in enumerate(self.case.suspects, 1)
        ]
        print_box("심문할 용의자 선택", lines)
        choice = get_input("용의자 번호 (0: 취소) > ")
        if not choice.isdigit() or int(choice) == 0:
            return
        idx = int(choice) - 1
        if not (0 <= idx < len(self.case.suspects)):
            return

        suspect = self.case.suspects[idx]
        spec = PERSONALITY_SPECS[suspect.personality]
        slow_print(f"\n[{suspect.name} 심문 시작] ({suspect.speech_style})", color=Color.GOLD)
        slow_print(f"{suspect.name}: \"{spec['greeting']}\"", delay=0.01)

        while True:
            print(f"\n{Color.BROWN}--- 질문 방식 선택 (자유 입력 또는 번호 선택) ---{Color.RESET}")
            print("  [1] 사건 당일 20:15 알리바이를 묻는다")
            print("  [2] 피해자와의 관계 및 동기를 추궁한다")
            print("  [3] 다른 용의자에 대해 목격한 것을 묻는다")
            print("  [4] 확보한 증거를 들이밀며 모순을 압박한다")
            print("  [직접 입력] 자유롭게 질문 입력 (예: '왜 거짓말을 했소?', '비밀이 무엇이오?')")
            print("  [0] 심문 종료")

            q = get_input("홈즈의 질문 > ")
            if q == "0" or q.lower() in ["종료", "나가기", "exit"]:
                break

            response = self._generate_dynamic_reply(suspect, q)
            slow_print(f"\n{suspect.name}: \"{response}\"", delay=0.01, color=Color.IVORY)
            self.dialogue_history.append(f"[{suspect.name}] Q: {q} -> A: {response}")
            self.save_game()

    def _generate_dynamic_reply(self, suspect: Suspect, query: str) -> str:
        assert self.case is not None
        spec = PERSONALITY_SPECS[suspect.personality]
        q_lower = query.lower()

        # 증거 제시 모드 (번호 4 또는 '증거', '모순', '거짓' 키워드)
        if query == "4" or any(k in q_lower for k in ["증거", "모순", "거짓", "흔적", "단서", "왜"]):
            matching_clues = [
                c for c in self.case.clues
                if c.discovered and c.related_suspect_id == suspect.id
            ]
            if not matching_clues:
                suspect.emotion_pressure = min(100, suspect.emotion_pressure + 10)
                return f"{spec['deflect']} (아직 저와 직접 연관된 결정적 증거를 제시하지 못하셨군요.)"

            # 증거 제시 성공 -> 압박도 대폭 상승
            suspect.emotion_pressure = min(100, suspect.emotion_pressure + 45)
            suspect.interrogated_topics.append("EVIDENCE_CONFRONTED")
            clue_names = ", ".join(c.name for c in matching_clues)

            if suspect.emotion_pressure >= 70:
                if suspect.is_culprit:
                    return (
                        f"{spec['crack']} ({clue_names} 앞에서 동요하며) "
                        f"그, 그건 우연의 일치일 뿐입니다! 제가 서재에 갔다는 증거는 어디에도... 아니, 말실수를 했군요!"
                    )
                else:
                    suspect.secret_revealed = True
                    return (
                        f"{spec['crack']} ({clue_names}을 보고 한숨을 쉬며) "
                        f"좋습니다, 솔직히 말하죠. {suspect.secret}"
                    )
            else:
                return (
                    f"({clue_names}을 보고 표정이 굳어지며) {spec['deflect']} "
                    f"그 물건이 왜 거기 있는지 저도 설명할 수 없습니다!"
                )

        # 1. 알리바이 질문
        if query == "1" or any(k in q_lower for k in ["어디", "알리바이", "시간", "20:15", "행적", "어젯밤"]):
            suspect.interrogated_topics.append("ALIBI")
            suspect.emotion_pressure = min(100, suspect.emotion_pressure + 15)
            if suspect.secret_revealed:
                return f"이미 말씀드렸듯이, 20:15에는 {suspect.actual_timeline['20:15']}"
            return (
                f"20:00에 만찬을 마친 뒤, 20:15에는 분명히 '{suspect.stated_alibi['20:15']}' "
                f"그리고 20:30에 소란을 듣고 달려갔습니다."
            )

        # 2. 피해자와의 관계 / 동기
        if query == "2" or any(k in q_lower for k in ["관계", "피해자", "동기", "원한", "돈", "유산"]):
            suspect.interrogated_topics.append("RELATION")
            suspect.emotion_pressure = min(100, suspect.emotion_pressure + 15)
            return (
                f"저는 {suspect.relation_to_victim}였습니다. "
                f"솔직히 의견 충돌이 없었던 건 아니지만, 그런 끔찍한 일을 저지를 이유는 없습니다."
            )

        # 3. 다른 용의자 목격담
        if query == "3" or any(k in q_lower for k in ["누구", "다른", "목격", "용의자", "소문"]):
            suspect.interrogated_topics.append("OTHERS")
            rel_info = " ".join(suspect.other_relations.values())
            return f"글쎄요... 제가 본 바로는 {rel_info} 그리고 {suspect.knowledge}"

        # 일반 자유 질문 처리
        suspect.emotion_pressure = min(100, suspect.emotion_pressure + 10)
        return f"{spec['deflect']} 제 알리바이('{suspect.stated_alibi['20:15']}')에는 변함이 없습니다."

    # --------------------------------------------------------------------------
    # 추리 수첩 및 증거 연결 시스템
    # --------------------------------------------------------------------------
    def open_notebook(self):
        assert self.case is not None
        while True:
            discovered_clues = [c for c in self.case.clues if c.discovered]
            print_banner("셜록 홈즈의 추리 수첩", f"사건 진행률: {self.get_progress_percent()}% | 해금된 연결 통찰: {len(self.unlocked_insights)}/{len(self.case.valid_links)}")

            print(f"{Color.GOLD}[1] 확보한 단서 목록 ({len(discovered_clues)}/{len(self.case.clues)}){Color.RESET}")
            for c in discovered_clues:
                tag = "[감식완료]" if c.inspected_deeply else "[초기발견]"
                detail = c.detailed_desc if c.inspected_deeply else c.initial_desc
                print(f"  - ({c.id}) {c.name} {tag}: {detail}")

            print(f"\n{Color.GOLD}[2] 용의자 알리바이 및 심문 요약{Color.RESET}")
            for s in self.case.suspects:
                secret_txt = f" | [비밀 해금: {s.secret}]" if s.secret_revealed else ""
                print(f"  - {s.name} ({s.job}, {s.personality}): 20:15 진술='{s.stated_alibi['20:15']}'{secret_txt}")

            print(f"\n{Color.GOLD}[3] 해금된 증거 연결 통찰{Color.RESET}")
            if not self.unlocked_insights:
                print("  (아직 연결된 증거가 없습니다. 아래 메뉴에서 두 증거를 연결해 보십시오.)")
            for ins in self.unlocked_insights:
                print(f"  {Color.EMERALD}* {ins}{Color.RESET}")

            print(f"\n{Color.GOLD}[4] 탐정 개인 메모{Color.RESET}")
            for m in self.player_notes:
                print(f"  - {m}")

            print("\n메뉴: [L] 두 증거 연결하기  |  [N] 개인 메모 추가  |  [0] 수첩 닫기")
            cmd = get_input("수첩 선택 > ").upper()
            if cmd == "0":
                break
            elif cmd == "L":
                self._link_clues()
            elif cmd == "N":
                note = get_input("기록할 메모 내용 > ")
                if note:
                    self.player_notes.append(note)
                    self.save_game()

    def _link_clues(self):
        assert self.case is not None
        discovered = [c for c in self.case.clues if c.discovered]
        if len(discovered) < 2:
            slow_print("연결하려면 최소 2개 이상의 단서를 발견해야 합니다.", color=Color.CRIMSON)
            return

        print("\n연결할 두 단서의 번호를 선택하십시오:")
        for idx, c in enumerate(discovered, 1):
            print(f"  [{idx}] {c.name}")

        c1_in = get_input("첫 번째 단서 번호 > ")
        c2_in = get_input("두 번째 단서 번호 > ")
        if not (c1_in.isdigit() and c2_in.isdigit()):
            return
        i1, i2 = int(c1_in) - 1, int(c2_in) - 1
        if not (0 <= i1 < len(discovered) and 0 <= i2 < len(discovered)) or i1 == i2:
            slow_print("올바른 서로 다른 두 단서를 선택하십시오.", color=Color.CRIMSON)
            return

        id1, id2 = discovered[i1].id, discovered[i2].id
        pair = {id1, id2}

        for link in self.case.valid_links:
            if {link.clue1_id, link.clue2_id} == pair:
                if link.unlocked_insight not in self.unlocked_insights:
                    self.unlocked_insights.append(link.unlocked_insight)
                    slow_print(f"\n[논리 연결 성공!] {link.unlocked_insight}", color=Color.EMERALD)
                    self.save_game()
                else:
                    slow_print("이미 연결하여 통찰을 얻은 단서 조합입니다.", color=Color.CYAN)
                return

        slow_print("\n두 단서 사이에는 직접적인 논리적 연결고리가 보이지 않습니다.", color=Color.DIM)

    # --------------------------------------------------------------------------
    # 최종 추리 제출 및 S~D 등급 판정
    # --------------------------------------------------------------------------
    def final_deduction(self):
        assert self.case is not None
        print_banner("최종 추리 — 사건의 전말 고발", "모든 용의자와 레스트레이드 경감이 베이커가 221B에 모였습니다.")

        # 1. 범인 지목
        print(f"\n{Color.GOLD}1. 진범은 누구입니까?{Color.RESET}")
        for idx, s in enumerate(self.case.suspects, 1):
            print(f"  [{idx}] {s.name} ({s.job})")
        s_choice = get_input("범인 번호 > ")
        if not s_choice.isdigit() or not (1 <= int(s_choice) <= len(self.case.suspects)):
            return
        chosen_suspect = self.case.suspects[int(s_choice) - 1]

        # 2. 범행 동기 선택
        motives_options = list({self.case.motive_summary, "우발적인 말다툼 끝의 충동적 범행", "피해자의 골동품 컬렉션을 노린 단순 강도"})
        self.rng_shuffle_safe(motives_options)
        print(f"\n{Color.GOLD}2. 범행 동기는 무엇입니까?{Color.RESET}")
        for idx, m in enumerate(motives_options, 1):
            print(f"  [{idx}] {m}")
        m_choice = get_input("동기 번호 > ")
        chosen_motive = motives_options[int(m_choice) - 1] if m_choice.isdigit() and 1 <= int(m_choice) <= len(motives_options) else ""

        # 3. 범행 수단 선택
        methods_options = list({self.case.method_summary, "서재 발코니에서 엽총으로 저격", "독이 묻은 편지 칼로 찔러 살해"})
        self.rng_shuffle_safe(methods_options)
        print(f"\n{Color.GOLD}3. 사건은 어떤 수법으로 발생했습니까?{Color.RESET}")
        for idx, mt in enumerate(methods_options, 1):
            print(f"  [{idx}] {mt}")
        mt_choice = get_input("수법 번호 > ")
        chosen_method = methods_options[int(mt_choice) - 1] if mt_choice.isdigit() and 1 <= int(mt_choice) <= len(methods_options) else ""

        # 4. 결정적 증거 선택
        discovered = [c for c in self.case.clues if c.discovered]
        if not discovered:
            slow_print("단서를 하나도 확보하지 않은 상태에서는 추리를 입증할 수 없습니다!", color=Color.CRIMSON)
            return
        print(f"\n{Color.GOLD}4. 범인을 입증할 결정적인 물증은 무엇입니까?{Color.RESET}")
        for idx, c in enumerate(discovered, 1):
            print(f"  [{idx}] {c.name}")
        c_choice = get_input("결정적 증거 번호 > ")
        chosen_clue = discovered[int(c_choice) - 1] if c_choice.isdigit() and 1 <= int(c_choice) <= len(discovered) else None

        # 채점 로직
        self.deduction_attempts += 1
        culprit_correct = (chosen_suspect.id == self.case.culprit_id)

        if not culprit_correct:
            self.score_penalty += 15
            slow_print(
                f"\n[추리 반박] {chosen_suspect.name}이(가) 반론을 제기합니다!\n"
                f"왓슨: \"홈즈, 이 사람은 범인이 아닌 것 같네. 추리 수첩과 알리바이를 다시 검토해 보세!\" (점수 -15점)",
                color=Color.CRIMSON
            )
            self.save_game()
            return

        # 범인을 맞힌 경우 세부 항목 채점 (100점 만점)
        score = 40  # 범인 식별 기본 40점
        if chosen_motive == self.case.motive_summary:
            score += 20
        if chosen_method == self.case.method_summary:
            score += 20
        if chosen_clue and chosen_clue.category == "DECISIVE" and chosen_clue.related_suspect_id == self.case.culprit_id:
            score += 20
        score = max(0, score - self.score_penalty)

        if score >= 95:
            grade, title = "S", "완벽한 추리 — 대영제국 최고의 명탐정"
        elif score >= 80:
            grade, title = "A", "거의 완벽한 추리 — 스코틀랜드 야드의 경탄"
        elif score >= 60:
            grade, title = "B", "사건의 핵심을 파악한 훌륭한 해결"
        elif score >= 40:
            grade, title = "C", "범인은 검거했으나 논리적 입증이 부족함"
        else:
            grade, title = "D", "사건 해결 미흡"

        self.solved = True
        self.save_game()

        print_banner(f"사건 종결! 최종 등급: [ {grade} ] ({score}점)", title)
        print_box("사건의 전체 진실", [
            f"진범: {chosen_suspect.name} ({chosen_suspect.job})",
            f"범행 동기: {self.case.motive_summary}",
            f"범행 수단: {self.case.method_summary}",
            f"알리바이 모순: {self.case.alibi_contradiction}",
            f"전말: {self.case.truth_narrative}"
        ], border_color=Color.EMERALD)

    @staticmethod
    def rng_shuffle_safe(items: List[str]):
        random.shuffle(items)

    # --------------------------------------------------------------------------
    # LocalStorage 대응 JSON 자동 저장 및 불러오기
    # --------------------------------------------------------------------------
    def save_game(self):
        if not self.case:
            return
        data = {
            "case": asdict(self.case),
            "current_location": self.current_location,
            "unlocked_insights": self.unlocked_insights,
            "player_notes": self.player_notes,
            "dialogue_history": self.dialogue_history,
            "move_history": self.move_history,
            "deduction_attempts": self.deduction_attempts,
            "score_penalty": self.score_penalty,
            "solved": self.solved
        }
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_game(self) -> bool:
        if not os.path.exists(SAVE_FILE):
            return False
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            c_raw = data["case"]
            suspects = [Suspect(**s) for s in c_raw["suspects"]]
            clues = [Clue(**c) for c in c_raw["clues"]]
            links = [DeductionLink(**l) for l in c_raw["valid_links"]]
            c_raw["suspects"] = suspects
            c_raw["clues"] = clues
            c_raw["valid_links"] = links
            self.case = CaseData(**c_raw)
            self.current_location = data["current_location"]
            self.unlocked_insights = data["unlocked_insights"]
            self.player_notes = data["player_notes"]
            self.dialogue_history = data["dialogue_history"]
            self.move_history = data["move_history"]
            self.deduction_attempts = data["deduction_attempts"]
            self.score_penalty = data["score_penalty"]
            self.solved = data["solved"]
            return True
        except Exception:
            return False

    # --------------------------------------------------------------------------
    # 메인 게임 루프
    # --------------------------------------------------------------------------
    def run(self):
        print_banner(
            "SHERLOCK HOLMES - THE VARIABLE MYSTERY",
            "1895 Victorian London | Procedural Detective Simulation"
        )

        while True:
            print("\n[메인 메뉴]")
            print("  [1] 새 사건 시작 (무한 사건 생성)")
            print("  [2] 시드(Seed) 번호로 특정 사건 재현")
            if os.path.exists(SAVE_FILE):
                print("  [3] 저장된 사건 이어하기")
            print("  [0] 종료")

            menu = get_input("선택 > ")
            if menu == "1":
                diff = get_input("난이도 선택 (1: EASY / 2: NORMAL / 3: MASTER) > ")
                diff_map = {"1": "EASY", "2": "NORMAL", "3": "MASTER"}
                self.start_new_case(difficulty=diff_map.get(diff, "NORMAL"))
                self._play_loop()
            elif menu == "2":
                s_in = get_input("사건 시드 숫자 입력 (예: 482910) > ")
                if s_in.isdigit():
                    self.start_new_case(difficulty="NORMAL", seed=int(s_in))
                    self._play_loop()
            elif menu == "3" and os.path.exists(SAVE_FILE):
                if self.load_game() and self.case:
                    slow_print(f"\n[불러오기 완료] 사건 #{self.case.seed}: {self.case.title}", color=Color.EMERALD)
                    self._play_loop()
            elif menu == "0":
                print("베이커가 221B의 불이 꺼집니다. 안녕히 가십시오.")
                break

    def _play_loop(self):
        assert self.case is not None
        while not self.solved:
            loc_name = LOCATIONS[self.current_location][0]
            prog = self.get_progress_percent()
            print(f"\n{Color.BROWN}{'=' * 74}")
            print(f"{Color.GOLD}사건: {self.case.title} (#{self.case.seed}) | 현재 위치: {loc_name} | 진행률: {prog}%{Color.RESET}")
            print(f"{Color.BROWN}{'=' * 74}{Color.RESET}")
            print("  [1] 현장 조사 (단서 탐색 및 정밀 감식)")
            print("  [2] 용의자 심문 (동적 대화 및 증거 제시)")
            print("  [3] 장소 이동 (런던 7개 구역 이동)")
            print("  [4] 탐정 수첩 (단서 연결, 알리바이 대조, 메모)")
            print("  [5] 최종 추리 (범인 지목 및 사건 해결)")
            print("  [0] 메인 메뉴로 돌아가기 (자동 저장됨)")

            action = get_input("행동 선택 > ")
            if action == "1":
                self.investigate_location()
            elif action == "2":
                self.interrogate_suspect()
            elif action == "3":
                self.move_location()
            elif action == "4":
                self.open_notebook()
            elif action == "5":
                self.final_deduction()
            elif action == "0":
                self.save_game()
                break


if __name__ == "__main__":
    game = SherlockGameEngine()
    game.run()
