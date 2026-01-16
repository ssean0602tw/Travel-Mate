"""
Travel Mate - 旅遊規劃地圖
使用 Streamlit 和 Folium 建立的互動式地圖應用程式
"""

import streamlit as st
import folium
from streamlit_folium import st_folium
from datetime import datetime

# 頁面設定
st.set_page_config(
    page_title="Travel Mate - 旅遊規劃地圖",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化 session state
if 'locations' not in st.session_state:
    st.session_state.locations = [
        {'id': 1, 'name': '台北101', 'lat': 25.0330, 'lng': 121.5654},
        {'id': 2, 'name': '中正紀念堂', 'lat': 25.0364, 'lng': 121.5195},
        {'id': 3, 'name': '西門町', 'lat': 25.0420, 'lng': 121.5069},
    ]

if 'selected_location_id' not in st.session_state:
    st.session_state.selected_location_id = None

# 自訂 CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #2563eb 0%, #1d4ed8 100%);
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        color: white;
    }
    .location-card {
        padding: 1rem;
        border: 2px solid #e5e7eb;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
        transition: all 0.3s;
    }
    .location-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .location-card.selected {
        border-color: #2563eb;
        background-color: #eff6ff;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# 標題
st.markdown("""
    <div class="main-header">
        <h1 style="margin: 0; display: flex; align-items: center; gap: 0.5rem;">
            🗺️ Travel Mate - 旅遊規劃地圖
        </h1>
    </div>
""", unsafe_allow_html=True)

# 側邊欄：地點列表
with st.sidebar:
    st.header("📍 地點列表")
    
    # 搜尋框
    search_term = st.text_input("🔍 搜尋地點", key="search")
    
    # 過濾地點
    filtered_locations = [
        loc for loc in st.session_state.locations
        if search_term.lower() in loc['name'].lower()
    ]
    
    # 顯示地點列表
    if not filtered_locations:
        st.info("尚無地點，請新增地點" if not search_term else "找不到符合的地點")
    else:
        for location in filtered_locations:
            is_selected = st.session_state.selected_location_id == location['id']
            
            col1, col2 = st.columns([4, 1])
            
            with col1:
                if st.button(
                    f"📍 {location['name']}",
                    key=f"btn_{location['id']}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary"
                ):
                    st.session_state.selected_location_id = location['id']
                    st.rerun()
            
            with col2:
                if st.button("🗑️", key=f"del_{location['id']}", help="刪除"):
                    st.session_state.locations = [
                        loc for loc in st.session_state.locations
                        if loc['id'] != location['id']
                    ]
                    if st.session_state.selected_location_id == location['id']:
                        st.session_state.selected_location_id = None
                    st.rerun()
            
            st.caption(f"緯度: {location['lat']:.4f}, 經度: {location['lng']:.4f}")
            st.divider()
    
    # 新增地點表單
    st.header("➕ 新增地點")
    with st.form("add_location_form", clear_on_submit=True):
        new_name = st.text_input("地點名稱", placeholder="例如：台北101")
        col1, col2 = st.columns(2)
        with col1:
            new_lat = st.number_input("緯度", value=25.0330, format="%.6f", step=0.0001)
        with col2:
            new_lng = st.number_input("經度", value=121.5654, format="%.6f", step=0.0001)
        
        submitted = st.form_submit_button("✅ 新增地點", use_container_width=True)
        
        if submitted:
            if new_name.strip():
                new_location = {
                    'id': int(datetime.now().timestamp() * 1000),
                    'name': new_name.strip(),
                    'lat': float(new_lat),
                    'lng': float(new_lng)
                }
                st.session_state.locations.append(new_location)
                st.session_state.selected_location_id = new_location['id']
                st.success(f"已新增：{new_name}")
                st.rerun()
            else:
                st.error("請輸入地點名稱")

# 主內容區：地圖
st.header("🗺️ 地圖視圖")

# 計算地圖中心點
if st.session_state.selected_location_id:
    selected_location = next(
        (loc for loc in st.session_state.locations 
         if loc['id'] == st.session_state.selected_location_id),
        None
    )
    if selected_location:
        center = [selected_location['lat'], selected_location['lng']]
        zoom = 15
    else:
        center = [25.0330, 121.5654]
        zoom = 13
else:
    # 如果沒有選擇，計算所有地點的中心點
    if st.session_state.locations:
        avg_lat = sum(loc['lat'] for loc in st.session_state.locations) / len(st.session_state.locations)
        avg_lng = sum(loc['lng'] for loc in st.session_state.locations) / len(st.session_state.locations)
        center = [avg_lat, avg_lng]
        zoom = 13
    else:
        center = [25.0330, 121.5654]
        zoom = 13

# 建立地圖
m = folium.Map(
    location=center,
    zoom_start=zoom,
    tiles='OpenStreetMap'
)

# 新增標記
for location in st.session_state.locations:
    is_selected = st.session_state.selected_location_id == location['id']
    
    # 選擇不同的圖標顏色
    icon_color = 'red' if is_selected else 'blue'
    icon = folium.Icon(color=icon_color, icon='map-marker', prefix='fa')
    
    # 建立彈出視窗內容
    popup_html = f"""
    <div style="text-align: center; min-width: 150px;">
        <h4 style="margin: 0 0 8px 0; font-weight: 600;">{location['name']}</h4>
        <p style="margin: 0; font-size: 12px; color: #666;">
            緯度: {location['lat']:.4f}<br>
            經度: {location['lng']:.4f}
        </p>
    </div>
    """
    
    folium.Marker(
        [location['lat'], location['lng']],
        popup=folium.Popup(popup_html, max_width=200),
        tooltip=location['name'],
        icon=icon
    ).add_to(m)

# 如果有選擇的地點，畫一個圓圈標示
if st.session_state.selected_location_id:
    selected_location = next(
        (loc for loc in st.session_state.locations 
         if loc['id'] == st.session_state.selected_location_id),
        None
    )
    if selected_location:
        folium.CircleMarker(
            [selected_location['lat'], selected_location['lng']],
            radius=15,
            popup=selected_location['name'],
            color='red',
            fill=True,
            fillColor='red',
            fillOpacity=0.2
        ).add_to(m)

# 顯示地圖
map_data = st_folium(m, width=700, height=500, returned_objects=["last_clicked"])

# 地圖點擊事件處理
if map_data["last_clicked"]:
    clicked_lat = map_data["last_clicked"]["lat"]
    clicked_lng = map_data["last_clicked"]["lng"]
    
    # 檢查是否點擊到現有地點附近（容差 0.001 度，約 100 公尺）
    clicked_location = None
    for loc in st.session_state.locations:
        if abs(loc['lat'] - clicked_lat) < 0.001 and abs(loc['lng'] - clicked_lng) < 0.001:
            clicked_location = loc
            break
    
    if clicked_location:
        st.session_state.selected_location_id = clicked_location['id']
        st.rerun()
    else:
        st.info(f"點擊位置：緯度 {clicked_lat:.6f}, 經度 {clicked_lng:.6f}")

# 底部資訊
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("地點總數", len(st.session_state.locations))
with col2:
    if st.session_state.selected_location_id:
        selected = next(
            (loc for loc in st.session_state.locations 
             if loc['id'] == st.session_state.selected_location_id),
            None
        )
        if selected:
            st.metric("選擇的地點", selected['name'])
    else:
        st.metric("選擇的地點", "無")
with col3:
    if st.button("🔄 重新整理地圖"):
        st.rerun()
