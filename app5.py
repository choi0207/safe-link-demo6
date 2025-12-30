import streamlit as st
import numpy as np
import pandas as pd
import time
from datetime import datetime
import plotly.express as px

# 1. 앱 페이지 및 디자인 설정
st.set_page_config(page_title="Safe-Link Pro | 박종수 님 케어", page_icon="🛡️", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .status-alert { padding: 20px; border-radius: 15px; background-color: #fff4f4; border-left: 5px solid #ff4b4b; margin-bottom: 20px; }
    .info-box { padding: 20px; border-radius: 15px; background-color: white; border-left: 5px solid #007bff; margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# 2. 사이드바 - 환자 프로필 및 메뉴
with st.sidebar:
    try:
        # GitHub에 업로드한 이미지 파일 연동
        st.image("park_photo.png", caption="관리 대상: 박종수 님 (78세)")
    except:
        st.image("https://i.ibb.co/L6vV9S8/persona-image.jpg", caption="박종수 님 (사진 로딩 대기 중)")
    
    st.title("🛡️ Safe-Link 메뉴")
    menu = st.radio("이동할 페이지", [
        "🏠 대시보드", 
        "📡 실시간 모니터링", 
        "📊 활동 패턴 분석", 
        "✅ 데일리 체크리스트",
        "🚑 응급 대처 매뉴얼"
    ])
    st.divider()
    st.info("**기기 상태:** ✅ 정상 연결\n**배터리:** 🔋 92%\n**보안:** AES-128 암호화 적용")

# 3. 데이터 시뮬레이션 함수 (활동 패턴용)
def get_historical_data():
    hours = list(range(24))
    # 박종수 님의 택시기사 경력을 반영한 새벽(03-05시) 피크 데이터
    activity = [15, 25, 65, 98, 85, 45, 20, 10, 5, 8, 12, 18, 25, 30, 22, 15, 12, 25, 45, 55, 48, 35, 20, 10]
    return pd.DataFrame({"시간(시)": hours, "활동 빈도": activity})

# 4. 페이지별 기능 구현

# --- [페이지 1: 대시보드 & 사전 경고] ---
if menu == "🏠 대시보드":
    st.header(f"👋 안녕하세요, 보호자님.")
    st.subheader("박종수 님은 현재 '안전 구역' 내에 있습니다.")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("현재 거리", "0.6 m", "안전")
    col2.metric("최근 활동", "12분 전", "-2분")
    col3.metric("오늘의 경고", "1회", "정상")

    st.divider()
    
    # 사전 인식(Proactive) 기반 AI 경고 시스템
    st.subheader("⚠️ AI 사전 경고 시스템")
    current_hour = datetime.now().hour
    if 2 <= current_hour <= 5:
        st.markdown(f"""
        <div class="status-alert">
            <h4>🚨 집중 관리 시간 경고 (현재 {current_hour}시)</h4>
            <p>데이터 분석 결과, 현재 시간대는 박종수 님의 <b>움직임 발생률이 85% 이상</b>인 위험 구간입니다.</p>
            <p>환자가 깨어날 가능성이 매우 높으므로 보호자님의 집중 관찰이 필요합니다.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.success(f"현재 시간({current_hour}시)은 통계적으로 환자가 안정을 취하는 시간대입니다.")

# --- [페이지 2: 실시간 모니터링 & 정밀 설정] ---
elif menu == "📡 실시간 모니터링":
    st.header("📡 정밀 거리 모니터링 (Kalman Filter)")
    
    # 10cm 단위 정밀 안전 거리 설정 (최대 3m)
    st.subheader("📍 정밀 안전 거리 설정")
    safe_dist_cm = st.select_slider(
        "알람이 울릴 거리를 10cm 단위로 설정하세요",
        options=[i for i in range(10, 310, 10)],
        value=150,
        help="칼만 필터 보정을 통해 10cm 단위의 정밀한 측정이 가능합니다."
    )
    safe_dist_m = safe_dist_cm / 100

    col_view, col_stat = st.columns([3, 1])
    with col_view:
        chart_placeholder = st.empty()
        status_text = st.empty()
    
    with col_stat:
        st.write(f"**설정 거리:** {safe_dist_cm}cm")
        if st.button("모니터링 시작"):
            data = pd.DataFrame(columns=["거리"])
            for i in range(100):
                # 환자 이동 시나리오 시뮬레이션
                curr = 0.4 + (i * 0.04) + np.random.normal(0, 0.1)
                data = pd.concat([data, pd.DataFrame({"거리": [curr]})], ignore_index=True)
                chart_placeholder.line_chart(data)
                
                if curr > safe_dist_m:
                    status_text.error(f"🚨 이탈 감지! ({curr:.2f}m)")
                    st.toast(f"경고! {safe_dist_cm}cm 범위를 벗어났습니다.", icon="⚠️")
                else:
                    status_text.success(f"✅ 안전 ({curr:.2f}m)")
                time.sleep(0.1)

# --- [페이지 3: 활동 패턴 분석] ---
elif menu == "📊 활동 패턴 분석":
    st.header("📊 활동 패턴 및 위험 시간대 예측")
    st.write("누적된 로그 데이터를 바탕으로 박종수 님의 행동 패턴을 분석합니다.")
    
    df_hist = get_historical_data()
    fig = px.bar(df_hist, x="시간(시)", y="활동 빈도", color="활동 빈도", 
                 color_continuous_scale="Reds", title="24시간 활동 로그 빈도 분석")
    st.plotly_chart(fig, use_container_width=True)
    
    st.warning("⚠️ **분석 결과:** 새벽 3시~5시는 박종수 님의 집중 경계 시간대입니다!")
    st.info("전직 택시기사 경력이 있으신 환자분의 경우, 특정 야간 시간대에 무의식적으로 움직이려는 경향이 강할 수 있습니다.")

# --- [페이지 4: 데일리 체크리스트] ---
elif menu == "✅ 데일리 체크리스트":
    st.header("✅ 오늘의 낙상 예방 점검")
    st.write("간병 시작 전 다음 항목들을 반드시 확인해 주세요.")
    
    c1 = st.checkbox("침대 바퀴 고정 확인")
    c2 = st.checkbox("침대 난간(사이드레일) 확인")
    c3 = st.checkbox("바닥 물기 및 장애물(전선 등) 제거")
    c4 = st.checkbox("미끄럼 방지 신발(실내화) 착용 확인")
    c5 = st.checkbox("환자복 바지 길이 적정 여부")
    c6 = st.checkbox("야간 조명 및 호출벨 위치 확인")
    
    if st.button("점검 완료 저장"):
        if all([c1, c2, c3, c4, c5, c6]):
            st.balloons()
            st.success("모든 항목이 정상 점검되었습니다. 안전한 케어를 시작합니다!")
        else:
            st.warning("체크되지 않은 항목이 있습니다. 다시 확인해 주세요.")

# --- [페이지 5: 응급 대처 매뉴얼] ---
elif menu == "🚑 응급 대처 매뉴얼":
    st.header("🚑 낙상 사고 발생 시 응급 대처 매뉴얼")
    st.error("🚨 **절대 서둘러 일으키지 마세요!** 이는 골절이나 뇌출혈을 악화시킬 수 있습니다.")
    
    st.markdown("""
    1. **안정시키기:** "괜찮으세요? 움직이지 마세요"라고 환자를 안심시킵니다.
    2. **의식 확인:** 이름이나 현재 장소를 물어보며 의식을 확인합니다.
    3. **부상 파악:** 통증 부위나 출혈, 골절 의심 부위가 있는지 확인합니다.
    4. **도움 요청:** 병원 내라면 즉시 호출벨을, 가정이라면 119에 연락하세요.
    5. **추후 관찰:** 사고 직후 괜찮아 보여도 72시간 이내에 구토, 두통 증상이 나타나는지 관찰해야 합니다.
    """)