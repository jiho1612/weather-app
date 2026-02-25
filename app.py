import streamlit as st
import requests
import pandas as pd
from streamlit_js_eval import get_geolocation

# ================================
# 🔐 API KEY (반드시 secrets에서만 사용)
# ================================
API_KEY = st.secrets["WEATHER_API_KEY"]
BASE_URL = "http://api.weatherapi.com/v1"

# 페이지 설정 (기존 설정 유지)
st.set_page_config(page_title="🌍 Global Weather Explorer", layout="wide")

# CSS 스타일링 (기존 디자인 100% 유지)
st.markdown("""
    <style>
    .main { text-align: center; }
    .stButton>button { width: 100%; border-radius: 20px; }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
        color: #333;
    }
    .recommendation-box {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 20px;
        border-left: 5px solid #ff4b4b;
        margin-top: 20px;
        color: #333;
    }
    </style>
    """, unsafe_allow_html=True)

# ================================
# 🌈 날씨별 테마 + 이모지 (기존 기능 유지)
# ================================
def get_weather_theme(condition):
    c = condition.lower()
    if "sun" in c or "clear" in c:
        return "☀️", "#FFE066"
    elif "rain" in c:
        return "☔", "#A5D8FF"
    elif "snow" in c:
        return "☃️", "#E7F5FF"
    elif "cloud" in c:
        return "☁️", "#DEE2E6"
    else:
        return "🌤️", "#FFF3BF"

# ================================
# 🌍 API 호출 함수 (기존 기능 유지)
# ================================
def get_weather_data(q):
    url = f"{BASE_URL}/forecast.json?key={API_KEY}&q={q}&days=1&lang=ko"
    try:
        response = requests.get(url)
        return response.json()
    except:
        return {"error": "API 요청 실패"}

def get_astronomy_data(q):
    url = f"{BASE_URL}/astronomy.json?key={API_KEY}&q={q}"
    return requests.get(url).json()

# ================================
# 🧭 사이드바 및 검색 로직 (Sejong 삭제 적용)
# ================================
st.title("🌍 Global Weather Explorer (Route Edition)")

# 주요 도시 리스트 (요청에 따라 'Sejong' 삭제)
korean_cities = [
    "Seoul", "Busan", "Incheon", "Daegu", "Daejeon", "Gwangju", "Suwon", 
    "Ulsan", "Asan", "Cheonan", "Cheongju", "Jeonju", "Jeju"
]

# [수정된 핵심 함수] 드롭다운을 조작하면 강제로 GPS 모드를 해제합니다.
def reset_gps_mode():
    if "active_origin" in st.session_state:
        del st.session_state["active_origin"]

with st.sidebar:
    st.header("📍 경로 설정")
    
    # 드롭다운 메뉴 (on_change를 추가하여 조작 시 GPS 데이터 삭제)
    origin_city = st.selectbox("출발지 선택", korean_cities, index=0, on_change=reset_gps_mode)
    dest_city = st.selectbox("도착지 선택", korean_cities, index=8) # Asan이 index 8로 변경됨
    
    st.markdown("---")
    st.write("또는 현재 위치를 출발지로 사용:")
    geo_data = get_geolocation()
    if geo_data:
        st.session_state["gps_query"] = f"{geo_data['coords']['latitude']},{geo_data['coords']['longitude']}"
        if st.button("📍 내 위치를 출발지로 설정"):
            st.session_state["active_origin"] = st.session_state["gps_query"]
            st.success("현재 위치가 출발지로 설정되었습니다.")

# 최종 쿼리 결정 로직
final_origin = st.session_state.get("active_origin", f"{origin_city}, South Korea")
final_dest = f"{dest_city}, South Korea"

# ================================
# 🌦️ 날씨 데이터 가져오기 (기능 유지)
# ================================
weather_o = get_weather_data(final_origin)
weather_d = get_weather_data(final_dest)

if "error" not in weather_o and "error" not in weather_d:
    # --- 화면 분할 레이아웃 ---
    col_o, col_d = st.columns(2)

    # 🛫 출발지 정보 표시 (기존 상세 디자인 복구)
    with col_o:
        st.subheader("🛫 출발지: " + weather_o["location"]["name"])
        curr_o = weather_o["current"]
        emoji_o, bg_o = get_weather_theme(curr_o["condition"]["text"])
        
        st.markdown(f"""
            <div style="background-color:{bg_o};padding:25px;border-radius:20px;color:#333">
                <h4>{weather_o['location']['country']} {weather_o['location']['region']}</h4>
                <h1>{emoji_o} {curr_o['temp_c']}°C</h1>
                <h3>현재 상태: {curr_o['condition']['text']}</h3>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        o_c1, o_c2, o_c3 = st.columns(3)
        with o_c1: st.markdown(f"<div class='metric-card'>💧 습도<br><h3>{curr_o['humidity']}%</h3></div>", unsafe_allow_html=True)
        with o_c2: st.markdown(f"<div class='metric-card'>🌡️ 체감<br><h3>{curr_o['feelslike_c']}°C</h3></div>", unsafe_allow_html=True)
        with o_c3: st.markdown(f"<div class='metric-card'>☀️ UV<br><h3>{curr_o['uv']}</h3></div>", unsafe_allow_html=True)

    # 🛬 도착지 정보 표시 (기존 상세 디자인 복구)
    with col_d:
        st.subheader("🛬 도착지: " + weather_d["location"]["name"])
        curr_d = weather_d["current"]
        emoji_d, bg_d = get_weather_theme(curr_d["condition"]["text"])
        
        st.markdown(f"""
            <div style="background-color:{bg_d};padding:25px;border-radius:20px;color:#333">
                <h4>{weather_d['location']['country']} {weather_d['location']['region']}</h4>
                <h1>{emoji_d} {curr_d['temp_c']}°C</h1>
                <h3>현재 상태: {curr_d['condition']['text']}</h3>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        d_c1, d_c2, d_c3 = st.columns(3)
        with d_c1: st.markdown(f"<div class='metric-card'>💧 습도<br><h3>{curr_d['humidity']}%</h3></div>", unsafe_allow_html=True)
        with d_c2: st.markdown(f"<div class='metric-card'>🌡️ 체감<br><h3>{curr_d['feelslike_c']}°C</h3></div>", unsafe_allow_html=True)
        with d_c3: st.markdown(f"<div class='metric-card'>☀️ UV<br><h3>{curr_d['uv']}</h3></div>", unsafe_allow_html=True)

    st.markdown("---")

    # --- 기존 추천 로직 복구 ---
    st.subheader("🎒 이동 및 라이프스타일 추천")
    astro_d = get_astronomy_data(final_dest)
    moon = astro_d["astronomy"]["astro"]["moon_phase"]
    st.info(f"🌙 오늘 밤 도착지의 달 모양: **{moon}**")

    temp_d = curr_d['temp_c']
    cond_d = curr_d['condition']['text']
    
    rec_text = "도착지 날씨가 아주 좋아요! 가벼운 발걸음으로 출발하세요. 😊"
    if "비" in cond_d or "소나기" in cond_d:
        rec_text = "도착지에 비 소식이 있어요. 우산을 꼭 챙기시고 안전 운전하세요! ☔"
    elif temp_d >= 28:
        rec_text = "도착지가 덥습니다! 시원한 옷차림과 수분 보충을 잊지 마세요. ☀️"
    elif temp_d <= 5:
        rec_text = "도착지가 춥습니다! 따뜻한 외투를 준비하시기 바랍니다. 🧥"

    st.markdown(f"""
    <div class="recommendation-box">
        <h4>💡 오늘의 이동 팁</h4>
        <p>{rec_text}</p>
    </div>
    """, unsafe_allow_html=True)

    # --- 기존 그래프 기능 복구 ---
    st.subheader(f"📈 {weather_d['location']['name']} 시간별 날씨 변화")
    hours = weather_d["forecast"]["forecastday"][0]["hour"]
    df = pd.DataFrame({
        "Time": [h["time"][11:] for h in hours],
        "Temperature": [h["temp_c"] for h in hours],
        "Rain %": [h["chance_of_rain"] for h in hours]
    }).set_index("Time")
    
    st.line_chart(df["Temperature"])
    st.line_chart(df["Rain %"])

else:
    st.error("지역 정보를 불러올 수 없습니다. 도시 이름을 확인해 주세요.")

st.caption("Data provided by WeatherAPI.com | Built with Streamlit")