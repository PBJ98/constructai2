import streamlit as st
import plotly.graph_objects as go
import json
import time
import os

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="서울과학기술대학교 S3PARC | Intelligent Safety Engine",
    page_icon="🛡️",
    layout="centered"
)

# --- LOAD KNOWLEDGE BASE ---
KNOWLEDGE_PATH = "entities.json"
def load_knowledge():
    if os.path.exists(KNOWLEDGE_PATH):
        with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

knowledge_base = load_knowledge()

# --- ANALYSIS ENGINE ---
def analyze_risk(work_desc, weather_condition):
    # Base risk score
    score = 35
    matched_cases = []
    
    # 1. Advanced Keyword Matching (Token-based)
    # Split input by spaces and commas, filter out short particles
    input_tokens = [t.strip() for t in work_desc.replace(",", " ").split() if len(t.strip()) > 1]
    
    # Define Core Monitoring Keywords (for specific score boosts and card triggers)
    monitor_keywords = ["굴착", "거푸집", "인양", "사다리", "추락", "협착", "붕괴", "낙하", "해체", "형틀", "청소", "동바리"]
    found_monitor_keys = [k for k in monitor_keywords if k in work_desc]
    
    for case in knowledge_base:
        obs_text = " ".join(case.get("observations", []))
        case_name = case.get("name", "")
        
        # Match against all input tokens or monitor keywords
        is_match = False
        for token in input_tokens:
            if token in obs_text or token in case_name:
                is_match = True
                break
        
        if is_match:
            matched_cases.append(case)
            score += 7  # Add 7pt per matching case
    
    # 2. Weather/Season weighting
    if weather_condition == "해빙기 (2월~3월)":
        score += 20
        
    # Cap score at 98
    score = min(98, score)
    
    # Determine Status
    if score <= 30: color, label = "#007AFF", "안전"
    elif score <= 70: color, label = "#FF9500", "주의"
    else: color, label = "#FF3B30", "위험"
    
    # Determine Recommendations based on keywords
    cards = []
    
    # Specialized Card Logic
    if any(k in work_desc for k in ["굴착", "토공"]):
        cards.append({
            "category": "Legal Compliance", "title": "산안법 제38조 (굴착)", "icon": "🛡️",
            "description": "5m 이상 굴착 시 유해위험방지계획서 제출 및 지반 붕괴 방지 조치 필수.", "delay": "0.1s"
        })
    
    if any(k in work_desc for k in ["거푸집", "형틀", "해체"]):
        cards.append({
            "category": "Legal Compliance", "title": "산안법 제332조 (거푸집/형틀)", "icon": "🛡️",
            "description": "거푸집 및 형틀 해체 작업 시 보호구 착용 및 하부 통제구역 설정 필수.", "delay": "0.1s"
        })
        cards.append({
            "category": "Engineering", "title": "KOSHA C-01-2012", "icon": "⚙️",
            "description": "해체 공정 전 안전고리 체결부 점검 및 2인 1조 작업 원칙을 고수하십시오.", "delay": "0.3s"
        })

    if any(k in work_desc for k in ["청소", "정리", "낙하"]):
        cards.append({
            "category": "Environment", "title": "현장 정리정돈", "icon": "🧹",
            "description": "작업 후 잔여물 청소 시 층간 개구부 덮개 확인 및 고소 작업 시 추락 방지망 점검 필요.", "delay": "0.3s"
        })
    
    # Default Card if needed
    if not cards:
        cards.append({
            "category": "General Safety", "title": "기본 안전 수칙", "icon": "🛡️",
            "description": "작업 전 TBM(Tool Box Meeting) 실시 및 개인보호구 착용 상태를 점검하십시오.", "delay": "0.1s"
        })

    # Add Data Insight always
    cards.append({
        "category": "Data Insight", "title": "CSI 유사 사고 분석", "icon": "📊",
        "description": f"지식 베이스 내 총 {len(matched_cases)}건의 유사 과거 사례가 감지되었습니다.", "delay": "0.5s"
    })

    return score, color, label, cards, matched_cases

# --- APPLE DESIGN CSS ---
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    .stApp {{
        background-color: #F5F5F7;
        font-family: 'Inter', sans-serif;
    }}
    
    .apple-card {{
        background-color: #FFFFFF;
        border-radius: 25px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.03);
        border: 1px solid #E5E5E7;
    }}
    
    .main-header {{
        font-size: 2.2rem;
        font-weight: 800;
        text-align: center;
        color: #1D1D1F;
        padding: 3rem 0 1rem 0;
    }}
    
    .sub-header {{
        font-size: 1rem;
        text-align: center;
        color: #86868B;
        margin-bottom: 3rem;
    }}
    
    /* Input Styling */
    div[data-baseweb="select"] > div, div[data-baseweb="textarea"] > div {{
        border-radius: 12px !important;
        border: 1px solid #E5E5E7 !important;
        background-color: #FFFFFF !important;
    }}
    
    .stButton > button {{
        background-color: #007AFF !important;
        color: white !important;
        border-radius: 50px !important;
        padding: 0.6rem 2.5rem !important;
        font-weight: 600 !important;
        border: none !important;
        width: 100% !important;
        margin-top: 1rem;
    }}

    .watch-alert {{
        background-color: #000000;
        color: #FFFFFF;
        padding: 0.8rem 1.5rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.85rem;
        text-align: center;
        width: fit-content;
        margin: 1.5rem auto;
    }}

    /* Lab Branding Styles */
    .lab-branding {{
        text-align: center;
        padding: 2rem 0 0 0;
    }}

    .university-name {{
        font-size: 0.85rem;
        font-weight: 600;
        color: #007AFF;
        letter-spacing: 0.12em;
        margin-bottom: 0.4rem;
        text-transform: uppercase;
    }}

    .lab-name {{
        font-size: 1.25rem;
        font-weight: 700;
        color: #1D1D1F;
    }}
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False
if "results" not in st.session_state:
    st.session_state.results = {}

# --- [UI] APP FLOW ---
st.markdown("""
<div class='lab-branding'>
    <div class='university-name'>SEOUL NATIONAL UNIVERSITY OF SCIENCE AND TECHNOLOGY</div>
    <div class='lab-name'>정재욱 교수님 연구실 (S3PARC)</div>
</div>
""", unsafe_allow_html=True)

if not st.session_state.analyzed:
    # --- STEP 1: INPUT FORM ---
    st.markdown("<div class='main-header'>지능형 안전 진단 엔진</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>데이터 기반의 사고 예측 및 법규/기술 대응 가이드를 제공합니다.</div>", unsafe_allow_html=True)
    
    with st.container():
        st.markdown("<div class='apple-card'>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            facility = st.selectbox("시설물 분류", ["건축물", "토목 구조물", "플랜트", "기타"])
        with col2:
            budget = st.text_input("공사 규모 (예: 50억)", "10억 이상")
            
        weather = st.selectbox("기상 및 환경 조건", 
                               ["정상 (맑음/흐림)", "우천/강풍 예보", "해빙기 (2월~3월)", "혹서기/혹한기"])
        
        work_desc = st.text_area("작업 상세 내용 (예: 5m 깊이 굴착 작업 및 흙막이 설치)", 
                                 placeholder="구체적인 작업 내용을 입력하면 지식 베이스와 연동하여 리스크를 분석합니다.")
        
        if st.button("실시간 리스크 진단하기"):
            with st.spinner("S3PARC 지능형 엔진이 지식 베이스를 탐색 중입니다..."):
                time.sleep(1.5)
                score, color, label, cards, matched = analyze_risk(work_desc, weather)
                st.session_state.results = {
                    "score": score, "color": color, "label": label, 
                    "cards": cards, "matched": matched, "work_desc": work_desc
                }
                st.session_state.analyzed = True
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

else:
    # --- STEP 2: RESULT DASHBOARD ---
    res = st.session_state.results
    
    st.markdown(f"<div class='main-header'>{res['work_desc'][:20]}... 분석 결과</div>", unsafe_allow_html=True)
    
    # Gauge
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = res['score'],
        number = {'font': {'size': 80, 'color': '#1D1D1F', 'weight': 'bold'}, 'suffix': " pt"},
        gauge = {
            'axis': {'range': [0, 100], 'tickcolor': "#E5E5E7"},
            'bar': {'color': res['color']},
            'bgcolor': "rgba(0,0,0,0.03)",
            'threshold': {'line': {'color': res['color'], 'width': 4}, 'thickness': 0.8, 'value': res['score']}
        }
    ))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=300, margin=dict(t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown(f"<div style='text-align:center; color:{res['color']}; font-weight:700; font-size:1.5rem; margin-top:-50px;'>위험 수준: {res['label']}</div>", unsafe_allow_html=True)
    
    # Watch Alert
    st.markdown(f"<div class='watch-alert'>⌚&nbsp; {res['work_desc'][:10]} 리스크 {res['label']}! 안전 조치 요망</div>", unsafe_allow_html=True)
    
    # Cards
    for card in res['cards']:
        st.markdown(f"""
        <div class="apple-card">
            <div style="color:#86868B; font-size:0.8rem; font-weight:700; letter-spacing:0.1em;">{card['category']}</div>
            <div style="color:#1D1D1F; font-size:1.4rem; font-weight:700; margin:0.5rem 0;">{card['icon']} &nbsp;{card['title']}</div>
            <div style="color:#1D1D1F; font-size:1rem; line-height:1.6;">{card['description']}</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Academic Note
    with st.expander("📍 S3PARC 지식 베이스 연동 근거"):
        st.write(f"분석 결과 총 {len(res['matched'])}건의 유사 과거 사고 사례가 탐지되었습니다.")
        for m in res['matched'][:3]:
            st.info(f"유사 사례: {m['name']}")
            
    if st.button("새로운 진단 시작하기"):
        st.session_state.analyzed = False
        st.rerun()

st.markdown("<div style='text-align: center; color: #86868B; font-size: 0.8rem; padding: 3rem;'>© 2026 서울과학기술대학교 정재욱 교수님 연구실. All rights reserved.</div>", unsafe_allow_html=True)
