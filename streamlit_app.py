import html
import random
import re

import streamlit as st


st.set_page_config(
    page_title="CODE X | 비밀요원 암호 해독 프로젝트",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

LEVEL2_MULTIPLIER = 3
LEVEL2_OFFSET = 2
LEVEL2_REQUIRED_TRANSMISSIONS = 5
STAGES = ("briefing", "level1", "level2", "appointment", "level3", "complete")


def initialize_state():
    defaults = {
        "stage": "briefing",
        "agent_name": "",
        "level1_complete": False,
        "level1_explanation": "",
        "machine_records": [],
        "level2_rule_complete": False,
        "level2_challenge_input": None,
        "level2_challenge_complete": False,
        "custom_table": None,
        "custom_rule": None,
        "custom_inputs": None,
        "custom_table_verified": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_styles():
    st.markdown(
        """
        <style>
        :root {
            --bg: #07111b;
            --panel: #0e1c29;
            --panel-2: #122433;
            --line: #244253;
            --mint: #55f2c2;
            --cyan: #54d9f5;
            --text: #e8f4f4;
            --muted: #9ab0bd;
        }
        .stApp {
            background:
                radial-gradient(ellipse at 50% -15%, #163747 0, transparent 48%),
                linear-gradient(160deg, #07111b 0%, #091521 55%, #071018 100%);
            color: var(--text);
        }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stSidebar"] { background: #0b1823; }
        .block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 4rem; }
        h1, h2, h3 { color: var(--text); letter-spacing: -0.02em; }
        p, label, li { color: #d3e2e7; }
        .hero {
            position: relative;
            overflow: hidden;
            border: 1px solid #2b5b69;
            border-radius: 22px;
            padding: clamp(1.5rem, 5vw, 3.5rem);
            margin: 0.5rem 0 1.5rem;
            background:
                linear-gradient(115deg, rgba(13, 35, 48, .97), rgba(9, 22, 33, .95)),
                repeating-linear-gradient(0deg, transparent, transparent 3px, rgba(84,217,245,.03) 4px);
            box-shadow: 0 18px 70px rgba(0,0,0,.24), inset 0 0 36px rgba(84,217,245,.035);
            text-align: center;
        }
        .agent-sticker {
            position: absolute;
            top: 50%;
            right: clamp(14px, 5%, 60px);
            display: grid;
            place-items: center;
            width: 88px;
            height: 88px;
            border: 2px solid #55f2c2;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 30%, #1a3b49, #0a1823 72%);
            box-shadow: 0 0 0 5px rgba(85,242,194,.08), 0 0 24px rgba(85,242,194,.25);
            transform: translateY(-50%) rotate(5deg);
        }
        .agent-sticker svg { width: 58px; height: 58px; }
        .logo {
            color: var(--mint);
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: clamp(2.6rem, 8vw, 5.2rem);
            font-weight: 900;
            letter-spacing: .12em;
            text-shadow: 0 0 24px rgba(85,242,194,.35);
            line-height: 1.05;
        }
        .hero-subtitle { color: var(--cyan); font-size: 1.1rem; font-weight: 700; margin-top: .8rem; }
        .eyebrow {
            color: var(--mint);
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: .82rem;
            letter-spacing: .15em;
            font-weight: 800;
        }
        .terminal-card, .mission-card, .machine {
            background: linear-gradient(145deg, rgba(18,36,51,.96), rgba(12,27,39,.96));
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 1.15rem 1.3rem;
            margin: .55rem 0;
        }
        .mission-card { min-height: 125px; }
        .mission-card strong { display: block; color: var(--mint); margin: .25rem 0 .55rem; }
        .mission-card span { color: var(--muted); font-size: .95rem; }
        .redacted {
            border-left: 3px solid var(--mint);
            background: rgba(85,242,194,.07);
            padding: .8rem 1rem;
            border-radius: 0 10px 10px 0;
            color: #d9efed;
            margin: .8rem 0 1.2rem;
        }
        .machine {
            text-align: center;
            padding: 1.5rem;
            border-color: #347b82;
            box-shadow: inset 0 0 30px rgba(84,217,245,.06), 0 0 28px rgba(84,217,245,.05);
        }
        .machine-icon { font-size: 3.4rem; }
        .machine-title {
            color: var(--mint);
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: .1em;
        }
        .mission-table {
            width: 100%;
            border-collapse: collapse;
            margin: .7rem 0 1rem;
            overflow: hidden;
            border-radius: 10px;
        }
        .mission-table th, .mission-table td {
            border: 1px solid #294553;
            padding: .8rem;
            text-align: center;
        }
        .mission-table th { color: var(--mint); background: #122b38; }
        .mission-table td { color: var(--text); background: rgba(13,29,41,.9); }
        .table-secret { color: var(--cyan); font-weight: 800; font-size: 1.15rem; }
        .seal {
            display: inline-block;
            border: 2px solid var(--mint);
            border-radius: 50%;
            color: var(--mint);
            padding: 1.15rem 1.4rem;
            transform: rotate(-8deg);
            font-weight: 900;
            letter-spacing: .1em;
            margin: .5rem;
        }
        .incoming-signal {
            position: relative;
            overflow: hidden;
            border: 1px solid #e6a84d;
            border-left: 5px solid #ffbd59;
            border-radius: 14px;
            padding: 1.15rem 1.35rem;
            margin: 1rem 0;
            background: linear-gradient(110deg, #342615, #18212a 70%);
            box-shadow: 0 0 24px rgba(255,189,89,.1);
        }
        .incoming-signal-label {
            color: #ffcb70;
            font: 800 .78rem ui-monospace, SFMono-Regular, Menlo, monospace;
            letter-spacing: .13em;
        }
        .incoming-signal strong { color: #fff1d2; }
        .incoming-signal p { color: #f1e7d4; margin: .45rem 0 0; }
        .signal-dot {
            display: inline-block;
            width: .55rem;
            height: .55rem;
            margin-right: .4rem;
            border-radius: 50%;
            background: #ffbd59;
            box-shadow: 0 0 12px #ffbd59;
            animation: signal-pulse 1.5s ease-in-out infinite;
        }
        @keyframes signal-pulse {
            50% { opacity: .35; box-shadow: 0 0 3px #ffbd59; }
        }
        .stButton > button, .stDownloadButton > button {
            border: 1px solid #55dcb9;
            border-radius: 10px;
            background: linear-gradient(100deg, #31b995, #31a8bb);
            color: #041712;
            font-weight: 800;
            min-height: 2.8rem;
            transition: transform .15s ease, box-shadow .15s ease;
        }
        [class*="st-key-equation_symbol_"] button {
            min-height: 4.5rem;
            font-size: 2.5rem !important;
            font-weight: 900;
            border: 2px solid #55f2c2;
            background: linear-gradient(145deg, #d8fff2, #75e8cb);
            color: #000000 !important;
            box-shadow: 0 4px 0 #168d72;
        }
        [class*="st-key-equation_symbol_"] button *,
        [class*="st-key-equation_symbol_"] button p {
            color: #000000 !important;
            -webkit-text-fill-color: #000000 !important;
            opacity: 1 !important;
            font-size: 2.5rem !important;
            font-weight: 900 !important;
            line-height: 1 !important;
            margin: 0 !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            color: #041712;
            border-color: var(--mint);
            box-shadow: 0 0 20px rgba(85,242,194,.18);
            transform: translateY(-1px);
        }
        [class*="st-key-equation_symbol_"] button:hover {
            color: #000000 !important;
            background: #e8fff7;
            box-shadow: 0 4px 0 #168d72, 0 0 20px rgba(85,242,194,.28);
        }
        input, textarea, [data-baseweb="select"] > div {
            background-color: #0b1b27 !important;
            border-color: #315263 !important;
        }
        input, textarea, [data-baseweb="select"] input {
            color: #ffffff !important;
            -webkit-text-fill-color: #ffffff !important;
            caret-color: #55f2c2;
        }
        input::placeholder, textarea::placeholder {
            color: #9ab0bd !important;
            -webkit-text-fill-color: #9ab0bd !important;
            opacity: 1;
        }
        [data-testid="stMetric"] {
            background: #102330;
            border: 1px solid #244253;
            padding: .9rem;
            border-radius: 12px;
        }
        [data-testid="stAlert"] {
            background: #e4f7ef !important;
            border: 1px solid #55c99e !important;
            border-radius: 10px !important;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
            color: #101820 !important;
            opacity: 1 !important;
            font-weight: 600;
        }
        [data-testid="stProgressBar"] > div > div { background: var(--mint); }
        @media (max-width: 760px) {
            .block-container { padding: 1rem 1rem 3rem; }
            .mission-card { min-height: auto; }
            .agent-sticker { position: static; width: 72px; height: 72px; margin: 1rem auto 0; transform: rotate(5deg); }
            .agent-sticker svg { width: 48px; height: 48px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand():
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">◈ CODE X · SECRET INTELLIGENCE BUREAU ◈</div>
          <div class="logo">CODE X</div>
          <div class="hero-subtitle">비밀요원 암호 해독 프로젝트</div>
          <div class="agent-sticker">
            <svg viewBox="0 0 64 64" role="img" aria-label="탐정 스티커">
              <path d="M17 25c1-10 7-16 15-16s14 6 15 16H17Z" fill="#55f2c2"/>
              <path d="M12 25c12-4 28-4 40 0-1 5-9 8-20 8s-19-3-20-8Z" fill="#d8fff2"/>
              <path d="M19 34c0-2 2-4 4-4h18c3 0 5 2 5 5v8c0 8-6 14-14 14s-14-6-14-14v-9Z" fill="#1b4652" stroke="#55f2c2" stroke-width="2"/>
              <path d="M24 39h4m8 0h4" stroke="#e8f4f4" stroke-width="3" stroke-linecap="round"/>
              <circle cx="45" cy="45" r="9" fill="#0b1b27" stroke="#54d9f5" stroke-width="3"/>
              <path d="m51.5 51.5 6 6" stroke="#54d9f5" stroke-width="4" stroke-linecap="round"/>
            </svg>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_status():
    stage_order = {"briefing": 0, "level1": 1, "level2": 2, "appointment": 2, "level3": 3, "complete": 3}
    position = stage_order[st.session_state.stage]
    with st.sidebar:
        st.markdown("### 🛰️ 작전 현황")
        name = st.session_state.agent_name or "요원 후보"
        st.markdown(f"**요원:** {name}")
        st.progress(position / 3, text=f"미션 {min(position, 3)} / 3")
        for label, done in (
            ("LEVEL 1 · 규칙 찾기", st.session_state.level1_complete),
            ("LEVEL 2 · 기계 해독", st.session_state.level2_challenge_complete),
            ("LEVEL 3 · 나만의 암호", st.session_state.custom_table_verified),
        ):
            st.markdown(f"{'✅' if done else '⬜'} {label}")
        st.caption("진행 상황은 이 브라우저 세션에서 유지됩니다.")


def render_stage_heading(level, title, instruction):
    st.markdown(f'<div class="eyebrow">CLASSIFIED · {level}</div>', unsafe_allow_html=True)
    st.header(title)
    st.markdown(f'<div class="redacted">{instruction}</div>', unsafe_allow_html=True)


def render_briefing():
    render_brand()
    st.markdown(
        '<div class="eyebrow" style="text-align:center">최고 기밀: 비밀요원 모집</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center;font-size:1.08rem'>본부에서 전달된 암호를 해독하고 숨겨진 수학적 규칙을 찾아라!</p>",
        unsafe_allow_html=True,
    )
    cards = st.columns(3)
    missions = [
        ("LEVEL 1", "암호 기록의 규칙을 찾아라!", "표의 빈칸을 채우고 두 양의 대응 관계를 발견해요."),
        ("LEVEL 2", "암호기계의 원리를 밝혀라!", "기계에 숫자를 넣어 보고 규칙을 식으로 표현해요."),
        ("LEVEL 3", "나만의 암호를 설계하라!", "친구가 풀 수 있도록 나만의 암호표를 만들어요."),
    ]
    for column, (level, title, description) in zip(cards, missions):
        with column:
            st.markdown(
                f'<div class="mission-card"><div class="eyebrow">{level}</div><strong>{title}</strong><span>{description}</span></div>',
                unsafe_allow_html=True,
            )
    st.markdown("")
    with st.form("agent_registration"):
        name = st.text_input("요원 이름을 등록하세요", placeholder="예: 별빛 요원", max_chars=24)
        start = st.form_submit_button("🚀 작전 시작", use_container_width=True)
    if start:
        clean_name = name.strip()
        if not clean_name:
            st.warning("작전을 시작하려면 요원 이름을 입력해 주세요.")
        else:
            st.session_state.agent_name = clean_name
            st.session_state.stage = "level1"
            st.rerun()


def render_level1():
    render_stage_heading(
        "LEVEL 1 · 패턴 분석",
        "암호 기록의 규칙을 찾아라!",
        f"요원 {st.session_state.agent_name}, 본부 기록에서 비어 있는 출력값 두 개를 찾아주세요. "
        "표를 살펴보고 입력값이 바뀔 때 출력값이 어떻게 달라지는지 생각해 봅시다.",
    )
    st.markdown(
        """
        <table class="mission-table">
          <thead><tr><th>입력값 □</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th></tr></thead>
          <tbody><tr><th>출력값 △</th><td>3</td><td>6</td><td class="table-secret">?</td><td>12</td><td class="table-secret">?</td></tr></tbody>
        </table>
        """,
        unsafe_allow_html=True,
    )
    with st.form("level1_answer"):
        first, second = st.columns(2)
        with first:
            output_3 = st.text_input("입력값 3일 때의 출력값", key="level1_output_3", placeholder="숫자를 입력하세요")
        with second:
            output_5 = st.text_input("입력값 5일 때의 출력값", key="level1_output_5", placeholder="숫자를 입력하세요")
        explanation = st.text_input(
            "내가 발견한 규칙을 문장으로 설명해 보세요",
            key="level1_explanation_input",
            placeholder="예: 입력값에 같은 수를 곱하면 출력값이 돼요.",
        )
        submitted = st.form_submit_button("🔎 정답 확인", use_container_width=True)
    if submitted:
        try:
            values_are_correct = int(output_3.strip()) == 9 and int(output_5.strip()) == 15
        except ValueError:
            values_are_correct = False
        if not values_are_correct:
            st.error("아직 암호가 풀리지 않았어요. 정답은 공개하지 않을게요.")
            st.info("힌트: 입력값이 1씩 커질 때 출력값은 몇씩 커지나요? 이미 채워진 칸들의 차이를 비교해 보세요.")
        elif not explanation.strip():
            st.info("두 숫자는 정확해요! 발견한 규칙을 한 문장으로 적으면 미션을 완료할 수 있어요.")
        else:
            st.session_state.level1_complete = True
            st.session_state.level1_explanation = explanation.strip()
            st.success("기록표 해독 성공! 규칙을 찾고 설명까지 완료했어요.")
    if st.session_state.level1_complete:
        st.success(f"요원 기록: “{st.session_state.level1_explanation}”")
        if st.button("LEVEL 2로 이동 →", use_container_width=True):
            st.session_state.stage = "level2"
            st.rerun()


def add_machine_record(input_value):
    output_value = input_value * LEVEL2_MULTIPLIER + LEVEL2_OFFSET
    records = list(st.session_state.machine_records)
    records.append({"input": input_value, "output": output_value})
    st.session_state.machine_records = records
    return output_value


def parse_equation(equation):
    normalized = re.sub(r"\s+", "", equation)
    match = re.fullmatch(r"△=□(?:×|\*)([+-]?\d+)(?:([+-])(\d+))?", normalized)
    if not match:
        return None
    multiplier = int(match.group(1))
    operation = match.group(2)
    amount = int(match.group(3)) if match.group(3) else 0
    offset = -amount if operation == "-" else amount
    return multiplier, offset


def append_equation_token(token):
    st.session_state["machine_equation"] = st.session_state.get("machine_equation", "") + token


def machine_hint(equation):
    parsed = parse_equation(equation)
    if parsed is None:
        return "식의 모양을 확인해 보세요. 예: △ = □ × (수) + (수). 곱하기 기호는 × 또는 *로 쓸 수 있어요."
    multiplier, offset = parsed
    if multiplier != LEVEL2_MULTIPLIER:
        return "입력값이 1씩 커지는 두 기록을 골라 출력값의 차이를 비교해 보세요. 그 차이가 곱하는 수와 관련 있어요."
    if offset != LEVEL2_OFFSET:
        return "입력값을 0으로 했을 때의 출력값을 살펴보세요. 곱한 뒤 더하거나 빼는 수를 찾는 데 도움이 돼요."
    return "기계의 기록표에서 서로 다른 입력값을 두 개 골라, 식에 넣은 결과와 비교해 보세요."


def render_machine_records():
    records = st.session_state.machine_records
    if not records:
        st.caption("아직 전송 기록이 없어요. 서로 다른 숫자를 넣어 비교해 보세요.")
        return
    rows = "".join(
        f"<tr><td>{index}</td><td>{record['input']}</td><td>{record['output']}</td></tr>"
        for index, record in enumerate(records, start=1)
    )
    st.markdown(
        f'<table class="mission-table"><thead><tr><th>기록</th><th>입력값 □</th><th>출력값 △</th></tr></thead><tbody>{rows}</tbody></table>',
        unsafe_allow_html=True,
    )


def create_verification_challenge():
    if st.session_state.level2_challenge_input is None:
        used_inputs = {record["input"] for record in st.session_state.machine_records}
        candidates = [number for number in range(0, 51) if number not in used_inputs]
        if not candidates:
            candidates = list(range(51, 61))
        st.session_state.level2_challenge_input = random.choice(candidates)


def render_level2():
    render_stage_heading(
        "LEVEL 2 · 기계 분석",
        "암호기계의 원리를 밝혀라!",
        f"요원 {st.session_state.agent_name}, 여러 숫자를 기계에 입력하고 결과를 기록하세요. "
        "기록에서 규칙을 찾아 □와 △를 사용한 식으로 나타내 봅시다.",
    )
    st.markdown(
        """
        <div class="machine">
          <div class="machine-icon">⚙️</div>
          <div class="machine-title">CODE X · ENCRYPTION UNIT</div>
          <p>숫자를 보내면 기계가 암호화해 돌려줍니다.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    input_col, button_col = st.columns([3, 1], vertical_alignment="bottom")
    with input_col:
        machine_input = st.number_input(
            "기계에 보낼 입력값 (1~100 사이의 숫자)",
            min_value=1,
            max_value=100,
            step=1,
            value=1,
            key="machine_input",
            help="1부터 100까지의 정수를 입력할 수 있어요.",
        )
    with button_col:
        transmit = st.button("📡 암호 전송", use_container_width=True)
    if transmit:
        output = add_machine_record(int(machine_input))
        st.success(f"전송 완료 — 입력값 {int(machine_input)} → 출력값 {output}")

    st.subheader("암호 전송 기록")
    render_machine_records()
    st.divider()
    st.subheader("내가 발견한 규칙")
    transmission_count = len(st.session_state.machine_records)
    rule_entry_unlocked = transmission_count >= LEVEL2_REQUIRED_TRANSMISSIONS
    st.progress(
        min(transmission_count / LEVEL2_REQUIRED_TRANSMISSIONS, 1.0),
        text=f"규칙 입력 잠금 해제까지 {min(transmission_count, LEVEL2_REQUIRED_TRANSMISSIONS)} / {LEVEL2_REQUIRED_TRANSMISSIONS}회 전송",
    )
    if not rule_entry_unlocked:
        st.info("암호기계에 숫자를 5번 전송해 결과를 비교해 보세요. 5회 전송을 마치면 기호 버튼과 규칙 입력창이 열립니다.")
    else:
        st.success("5회 전송 완료! 이제 기호 버튼과 입력창으로 규칙을 표현해 보세요.")
    st.caption("기호 버튼을 누르면 식 입력칸 끝에 추가돼요. 숫자는 직접 입력해 주세요.")
    symbol_rows = (
        (("△", "triangle"), ("=", "equals"), ("□", "square")),
        (("×", "multiply"), ("+", "plus"), ("−", "minus")),
    )
    for symbols in symbol_rows:
        symbol_columns = st.columns(len(symbols))
        for column, (symbol, key_suffix) in zip(symbol_columns, symbols):
            with column:
                st.button(
                    symbol,
                    key=f"equation_symbol_{key_suffix}",
                    on_click=append_equation_token,
                    args=(symbol.replace("−", "-"),),
                    disabled=not rule_entry_unlocked,
                    use_container_width=True,
                )
    equation = st.text_input(
        "대응 관계를 식으로 입력하세요",
        key="machine_equation",
        placeholder="△ = □ × (수) + (수)",
        disabled=not rule_entry_unlocked,
    )
    if st.button(
        "🧩 규칙 확인",
        key="check_machine_rule",
        disabled=not rule_entry_unlocked,
        use_container_width=True,
    ):
        tried_inputs = {record["input"] for record in st.session_state.machine_records}
        if len(tried_inputs) < 2:
            st.warning("규칙을 확인하기 전에 서로 다른 입력값을 두 개 이상 기계에 넣어 기록을 비교해 보세요.")
        else:
            parsed = parse_equation(equation)
            if parsed == (LEVEL2_MULTIPLIER, LEVEL2_OFFSET):
                st.session_state.level2_rule_complete = True
                create_verification_challenge()
                st.success("정확해요! 식이 기계의 규칙과 일치합니다.")
            else:
                st.session_state.level2_rule_complete = False
                st.error("아직 기계의 규칙과 일치하지 않아요. 다시 기록을 살펴보세요.")
                st.info(machine_hint(equation))

    if st.session_state.level2_rule_complete:
        create_verification_challenge()
        challenge_input = st.session_state.level2_challenge_input
        st.markdown(
            f'<div class="redacted">마지막 검증! 아직 기계에 넣지 않은 입력값 <strong>{challenge_input}</strong>을(를) 식에 넣어 출력값을 예측해 보세요.</div>',
            unsafe_allow_html=True,
        )
        with st.form("machine_verification"):
            prediction = st.text_input("예상 출력값", key="machine_prediction", placeholder="예측한 숫자")
            verify = st.form_submit_button("✅ 새 입력값으로 검증", use_container_width=True)
        if verify:
            try:
                prediction_is_correct = int(prediction.strip()) == challenge_input * LEVEL2_MULTIPLIER + LEVEL2_OFFSET
            except ValueError:
                prediction_is_correct = False
            if prediction_is_correct:
                st.session_state.level2_challenge_complete = True
                add_machine_record(challenge_input)
                st.success(f"검증 성공! {challenge_input}을(를) 넣으면 {int(prediction.strip())}이(가) 나와요.")
                st.session_state.stage = "appointment"
                st.rerun()
            else:
                st.error("예측이 맞지 않아요. 발견한 식에 새 입력값을 대신 넣어 다시 계산해 보세요.")


def render_appointment():
    render_brand()
    st.balloons()
    st.markdown(
        f"""
        <div class="terminal-card" style="text-align:center;padding:2.5rem 1.5rem">
          <div class="eyebrow">◈ AGENT AUTHORIZATION COMPLETE ◈</div>
          <h1>정식 CODE X 비밀요원 임명!</h1>
          <p style="font-size:1.2rem">축하합니다, <strong style="color:#55f2c2">{html.escape(st.session_state.agent_name)}</strong> 요원!</p>
          <div class="seal">OFFICIAL<br>AGENT</div>
          <p>두 양 사이의 규칙을 찾아내고 식으로 표현하는 데 성공했어요.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="incoming-signal">
          <div class="incoming-signal-label"><span class="signal-dot"></span>마지막 작전 지령 · 암호 설계 임무</div>
          <p><strong>잠깐, 요원!</strong> 마지막 작전 지령입니다. <strong>짝꿍 요원과 서로 풀어 볼 암호를 만들어 보세요.</strong> 나만의 규칙으로 암호표를 완성한 뒤, 짝꿍과 암호표를 바꾸어 서로의 규칙을 찾아내면 작전 성공입니다!</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="redacted"><strong>최종 미션</strong><br>① 나만의 규칙을 정해 암호표를 만들어요. ② 짝꿍 요원과 암호표를 서로 바꿔요. ③ 짝꿍의 암호표를 보고 어떤 규칙인지 찾아 설명해요. 내 암호표의 규칙은 맞힐 때까지 비밀로 해 두세요!</div>',
        unsafe_allow_html=True,
    )
    if st.button("LEVEL 3 · 나만의 암호 설계 →", use_container_width=True):
        st.session_state.stage = "level3"
        st.rerun()


def calculate_custom_output(input_value, rule):
    operation = rule["operation"]
    first = rule["first"]
    second = rule["second"]
    if operation == "곱하기":
        return input_value * first
    if operation == "더하기":
        return input_value + first
    if operation == "빼기":
        return input_value - first
    if operation == "곱한 뒤 더하기":
        return input_value * first + second
    return input_value * first - second


def parse_input_list(raw_values):
    tokens = [token for token in re.split(r"[\s,，]+", raw_values.strip()) if token]
    if not 3 <= len(tokens) <= 10:
        raise ValueError("입력값은 3개 이상 10개 이하로 입력해 주세요.")
    try:
        values = [int(token) for token in tokens]
    except ValueError as error:
        raise ValueError("입력값은 쉼표로 구분한 정수로 적어 주세요.") from error
    if any(value < -20 or value > 20 for value in values):
        raise ValueError("입력값은 -20부터 20 사이로 제한해 주세요.")
    if len(set(values)) != len(values):
        raise ValueError("암호표에서 비교하기 쉽도록 서로 다른 입력값을 적어 주세요.")
    return values


def render_custom_table(records):
    rows = "".join(
        f"<tr><td>{record['input']}</td><td>{record['output']}</td></tr>"
        for record in records
    )
    st.markdown(
        f'<table class="mission-table"><thead><tr><th>입력값 □</th><th>암호 출력값 △</th></tr></thead><tbody>{rows}</tbody></table>',
        unsafe_allow_html=True,
    )


def build_table_svg(agent_name, records):
    safe_name = html.escape(agent_name)
    row_height = 48
    height = 172 + len(records) * row_height
    table_rows = "".join(
        f"""
        <g transform="translate(0 {142 + index * row_height})">
          <rect x="36" y="0" width="528" height="{row_height}" fill="{ '#102b37' if index % 2 == 0 else '#0b202c' }" />
          <text x="168" y="31" text-anchor="middle" class="cell">{record['input']}</text>
          <text x="432" y="31" text-anchor="middle" class="cell">{record['output']}</text>
        </g>"""
        for index, record in enumerate(records)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{height}" viewBox="0 0 600 {height}">
      <rect width="600" height="{height}" rx="20" fill="#07111b"/>
      <rect x="12" y="12" width="576" height="{height - 24}" rx="16" fill="#0e1c29" stroke="#55f2c2" stroke-width="2"/>
      <text x="36" y="55" class="title">CODE X · SECRET CODE TABLE</text>
      <text x="36" y="88" class="name">요원 {safe_name}의 암호표</text>
      <rect x="36" y="106" width="528" height="36" fill="#153442"/>
      <text x="168" y="131" text-anchor="middle" class="head">입력값 □</text>
      <text x="432" y="131" text-anchor="middle" class="head">암호 출력값 △</text>
      {table_rows}
      <style>
        .title {{ fill: #55f2c2; font: 800 17px ui-monospace, monospace; letter-spacing: 2px; }}
        .name {{ fill: #e8f4f4; font: 600 18px sans-serif; }}
        .head {{ fill: #54d9f5; font: 700 14px sans-serif; }}
        .cell {{ fill: #e8f4f4; font: 600 17px sans-serif; }}
      </style>
    </svg>"""


def custom_spec_from_widgets(operation, first, second, input_text):
    inputs = parse_input_list(input_text)
    rule = {"operation": operation, "first": int(first), "second": int(second)}
    records = [
        {"input": value, "output": calculate_custom_output(value, rule)}
        for value in inputs
    ]
    if any(abs(record["output"]) > 300 for record in records):
        raise ValueError("출력값이 너무 커요. 연산 수를 줄여 -300부터 300 사이로 맞춰 주세요.")
    return rule, inputs, records


def render_level3():
    render_stage_heading(
        "LEVEL 3 · 암호 설계",
        "나만의 암호를 설계하라!",
        f"요원 {st.session_state.agent_name}, 나만의 규칙으로 암호표를 만들어 짝꿍 요원과 바꿔 보세요. "
        "짝꿍의 암호표를 보고 규칙을 찾아 설명하고, 내 암호표의 규칙은 정답을 맞힐 때까지 비밀로 해 두세요!",
    )
    with st.form("custom_code_builder"):
        operation = st.selectbox(
            "암호 규칙의 연산",
            ("곱하기", "더하기", "빼기", "곱한 뒤 더하기", "곱한 뒤 빼기"),
            key="custom_operation",
        )
        first_col, second_col = st.columns(2)
        with first_col:
            first = st.number_input(
                "곱하거나 더하거나 뺄 수",
                min_value=-10,
                max_value=10,
                value=3,
                step=1,
                key="custom_first",
                help="정수 -10부터 10까지 사용할 수 있어요.",
            )
        with second_col:
            second = st.number_input(
                "두 번째 수 (조합 규칙에서 사용)",
                min_value=0,
                max_value=20,
                value=2,
                step=1,
                key="custom_second",
                help="곱한 뒤 더하기/빼기에서 사용할 정수예요.",
            )
        input_text = st.text_input(
            "암호표에 넣을 입력값 3~10개 (쉼표로 구분)",
            value="1, 2, 3, 4, 5",
            key="custom_input_values",
            help="각 입력값은 -20부터 20 사이의 서로 다른 정수여야 해요.",
        )
        build = st.form_submit_button("🛠️ 암호표 만들기", use_container_width=True)
    if build:
        try:
            rule, inputs, records = custom_spec_from_widgets(operation, first, second, input_text)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state.custom_rule = rule
            st.session_state.custom_inputs = inputs
            st.session_state.custom_table = records
            st.session_state.custom_table_verified = False
            st.success("암호표가 만들어졌어요. 표의 값이 규칙과 일치하는지 검증해 주세요.")

    if st.session_state.custom_table is not None:
        st.subheader("암호표 미리보기")
        render_custom_table(st.session_state.custom_table)
        if st.button("🔐 암호표 검증하기", use_container_width=True):
            expected = [
                {
                    "input": value,
                    "output": calculate_custom_output(value, st.session_state.custom_rule),
                }
                for value in st.session_state.custom_inputs
            ]
            if expected == st.session_state.custom_table:
                st.session_state.custom_table_verified = True
                st.success("검증 성공! 내가 정한 규칙과 암호표가 정확하게 일치합니다.")
            else:
                st.session_state.custom_table_verified = False
                st.error("표의 값과 규칙이 일치하지 않아요. 규칙을 확인하고 다시 만들어 보세요.")

    if st.session_state.custom_table_verified:
        st.subheader("친구에게 공유할 비밀 문서")
        st.markdown(
            f'<div class="redacted"><strong>CODE X 암호표</strong> · 제작 요원: {html.escape(st.session_state.agent_name)}<br>짝꿍 요원과 암호표를 서로 바꾸고, 상대의 표에 숨은 규칙을 찾아보세요. 암호를 만든 사람은 정답을 바로 공개하지 않도록 해요!</div>',
            unsafe_allow_html=True,
        )
        render_custom_table(st.session_state.custom_table)
        svg = build_table_svg(st.session_state.agent_name, st.session_state.custom_table)
        safe_filename = re.sub(r"[^A-Za-z0-9_-]+", "_", st.session_state.agent_name).strip("_") or "agent"
        st.download_button(
            "⬇️ 암호표 이미지(SVG) 저장",
            data=svg.encode("utf-8"),
            file_name=f"codex_code_table_{safe_filename}.svg",
            mime="image/svg+xml",
            use_container_width=True,
        )
        st.info("암호표를 저장하거나 화면에 보여 주고 짝꿍과 바꿔 풀어 보세요. SVG 파일은 브라우저에서 열거나 문서에 삽입할 수 있어요.")
        if st.button("🏁 최종 임무 완료", use_container_width=True):
            st.session_state.stage = "complete"
            st.rerun()


def render_complete():
    render_brand()
    st.balloons()
    st.markdown(
        f"""
        <div class="terminal-card" style="text-align:center;padding:2.5rem 1.5rem">
          <div class="eyebrow">ALL OPERATIONS COMPLETE</div>
          <h1 style="color:#55f2c2">MISSION COMPLETE!</h1>
          <p style="font-size:1.2rem">수고했어요, <strong>{html.escape(st.session_state.agent_name)}</strong> 요원!</p>
          <p>세 가지 미션을 모두 완료하고 나만의 암호를 설계했어요.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for title in (
        "LEVEL 1 · 암호 기록의 규칙 찾기",
        "LEVEL 2 · 암호기계의 원리 해독",
        "LEVEL 3 · 나만의 암호 설계 및 공유",
    ):
        st.markdown(f"✅ **{title}**")
    st.success("숫자 사이의 규칙을 찾고 설명하는 멋진 비밀요원이 되었어요. 다음 작전에서도 규칙을 찾아보세요!")
    if st.button("↻ 다시 도전하기", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        initialize_state()
        st.rerun()


def main():
    initialize_state()
    render_styles()
    render_top_status()
    stage = st.session_state.stage
    if stage not in STAGES:
        st.session_state.stage = "briefing"
        st.rerun()
    if stage == "briefing":
        render_briefing()
    elif stage == "level1":
        render_level1()
    elif stage == "level2":
        if not st.session_state.level1_complete:
            st.session_state.stage = "level1"
            st.rerun()
        render_level2()
    elif stage == "appointment":
        if not (st.session_state.level1_complete and st.session_state.level2_challenge_complete):
            st.session_state.stage = "level1" if not st.session_state.level1_complete else "level2"
            st.rerun()
        render_appointment()
    elif stage == "level3":
        if not (st.session_state.level1_complete and st.session_state.level2_challenge_complete):
            st.session_state.stage = "level1" if not st.session_state.level1_complete else "level2"
            st.rerun()
        render_level3()
    elif stage == "complete":
        if not (
            st.session_state.level1_complete
            and st.session_state.level2_challenge_complete
            and st.session_state.custom_table_verified
        ):
            st.session_state.stage = "level3"
            st.rerun()
        render_complete()


if __name__ == "__main__":
    main()
