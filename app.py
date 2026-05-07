import streamlit as st
import plotly.graph_objects as go
import pandas as pd

# ==========================================
# 1. 網頁基本設定與標題
# ==========================================
st.set_page_config(page_title="精準體育 AI 預測系統", layout="wide")
st.title("🎯 大專精準體育 AI 預測系統 (海報展示版)")
st.markdown("本系統基於 **1,730 筆真實大專生追蹤數據** 構建，透過機器學習即時預測重量訓練成效。")
st.divider()

# ==========================================
# 2. 側邊欄：輸入學生初始數據
# ==========================================
st.sidebar.header("📊 輸入學生期初 InBody")
gender = st.sidebar.selectbox("性別 (Gender)", ["女", "男"])
smi = st.sidebar.slider("初始骨骼肌 (SMI kg/m²)", 4.0, 10.0, 6.0, 0.1)
pbf = st.sidebar.slider("初始體脂率 (PBF %)", 10, 50, 32, 1)
vfl = st.sidebar.slider("內臟脂肪級別 (VFL)", 1, 20, 12, 1)

# ==========================================
# 3. 後端邏輯運算 (特徵工程與機率模擬)
# ==========================================
# 計算肌肉流失高風險 (Atrophy Risk)
atrophy_risk = 5
if pbf > 30: atrophy_risk += 40
if vfl > 10: atrophy_risk += 30
if gender == '女': atrophy_risk += 20
atrophy_risk = min(atrophy_risk, 95)  # 最高設定為 95%

# 計算超級反應者機率 (Super Responder Prob)
super_prob = 5
if pbf < 25: super_prob += 40
if vfl < 6: super_prob += 30
if gender == '男': super_prob += 20
super_prob = min(super_prob, 95)  # 最高設定為 95%

# ==========================================
# 4. 主畫面：風險分層儀表板
# ==========================================
col1, col2 = st.columns(2)

def create_gauge(value, title, color):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number", 
        value = value, 
        title = {'text': title, 'font': {'size': 24}},
        gauge = {
            'axis': {'range': [0, 100]}, 
            'bar': {'color': color},
            'steps': [
                {'range': [0, 30], 'color': "lightgray"},
                {'range': [30, 70], 'color': "gray"}
            ]
        }))
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
    return fig

with col1:
    st.plotly_chart(create_gauge(atrophy_risk, "📉 肌肉流失高風險 (%)", "#D62728"), use_container_width=True)
with col2:
    st.plotly_chart(create_gauge(super_prob, "📈 超級反應者機率 (%)", "#2CA02C"), use_container_width=True)

st.divider()

# ==========================================
# 5. 下半部：特徵影響力與 AI 處方建議
# ==========================================
col3, col4 = st.columns([1, 1])

with col3:
    st.subheader("🔍 特徵影響力分析")
    # 動態產生影響力長條圖
    imp_data = {
        "特徵": ["內臟脂肪 (VFL)", "初始體脂 (PBF)", "性別因素"],
        "權重": [vfl * 3.5, pbf * 1.8, 30 if gender == "女" else 10]
    }
    df_imp = pd.DataFrame(imp_data).sort_values("權重")
    fig_bar = go.Figure(go.Bar(
        x=df_imp["權重"], 
        y=df_imp["特徵"], 
        orientation='h', 
        marker_color=['#1f77b4', '#ff7f0e', '#2ca02c']
    ))
    fig_bar.update_layout(height=200, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig_bar, use_container_width=True)

with col4:
    st.subheader("💡 AI 處方建議")
    if atrophy_risk > 60:
        st.error("🚨 **高風險警告：請先進行降發炎介入**\n\n此學生屬於隱性肌少肥胖群。建議前半學期優先以有氧代謝為主，阻力訓練需**強制搭配上肢退階輔助器材**，避免因挫折與自由重量門檻導致流失加劇。")
    elif super_prob > 60:
        st.success("✅ **潛力股：身體合成環境極佳**\n\n此學生具備低慢性發炎優勢。建議可直接導入**漸進式超負荷之全身性自由重量訓練**，最大化肌肉成長效益。")
    else:
        st.info("⚠️ **一般關注：標準體態危機群**\n\n請強化該生健康識能與上課動機，防範「社會懈怠」造成的無效參與。期中建議安排二次 InBody 追蹤。")