import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- CONFIGURASI HALAMAN ---
st.set_page_config(page_title="Gold Analytics Dashboard", layout="wide")

# --- LOAD DATA ---
@st.cache_data
def load_data():
    # Load advanced features (sudah mencakup data monthly dasar)
    df = pd.read_csv('gold_advanced_features.csv')
    df['date'] = pd.to_datetime(df['date'])
    return df

df = load_data()

# --- SIDEBAR: FILTER ---
st.sidebar.header("Filter & Pengaturan")
year_range = st.sidebar.slider(
    "Pilih Rentang Tahun",
    int(df['year'].min()), int(df['year'].max()),
    (2000, int(df['year'].max()))
)

# Filter data berdasarkan tahun
df_filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

# --- HEADER DASHBOARD ---
st.title("📈 Gold Advanced Analytics Dashboard")
st.markdown(f"Menganalisis pergerakan harga emas dari tahun **{year_range[0]}** hingga **{year_range[1]}**")

# --- BAGIAN 1: RINGKASAN (KPIs) ---
col1, col2, col3, col4 = st.columns(4)
latest_price = df_filtered['price'].iloc[-1]
ath_price = df_filtered['price'].max()
avg_volatility = df_filtered['volatility_3'].mean()
monthly_return = df_filtered['pct_change_1'].iloc[-1] * 100

col1.metric("Harga Terakhir", f"${latest_price:,.2f}")
col2.metric("All-Time High (Periode Ini)", f"${ath_price:,.2f}")
col3.metric("Rata-rata Volatilitas", f"{avg_volatility:.2f}")
col4.metric("Return Bulan Ini", f"{monthly_return:.2f}%")

# --- BAGIAN 2: DETEKSI ARAH TREN (Price & Indicators) ---
st.subheader("1. Analisis Tren & Indikator Teknikal")
show_ma = st.multiselect(
    "Tampilkan Indikator Moving Average:",
    ['roll_mean_3', 'roll_mean_6', 'roll_mean_12', 'ewm_6'],
    default=['roll_mean_12']
)

fig_trend = go.Figure()
# Garis Harga Utama
fig_trend.add_trace(go.Scatter(x=df_filtered['date'], y=df_filtered['price'], name='Price', line=dict(color='gold', width=2)))

# Menambahkan MA yang dipilih
for ma in show_ma:
    fig_trend.add_trace(go.Scatter(x=df_filtered['date'], y=df_filtered[ma], name=ma, line=dict(dash='dash')))

fig_trend.update_layout(title="Harga Emas vs Moving Averages", hovermode="x unified", template="plotly_dark")
st.plotly_chart(fig_trend, use_container_width=True)

# --- BAGIAN 3: MUSIMAN & MOMENTUM ---
c1, c2 = st.columns(2)

with c1:
    st.subheader("2. Analisis Musiman (Rata-rata per Bulan)")
    seasonality = df_filtered.groupby('month')['price'].mean().reset_index()
    fig_season = px.bar(seasonality, x='month', y='price', color='price', title="Rata-rata Harga per Bulan (Musiman)")
    st.plotly_chart(fig_season, use_container_width=True)

with c2:
    st.subheader("3. Momentum & Kecepatan Harga")
    fig_mom = px.line(df_filtered, x='date', y='momentum_3', title="Momentum (3 Bulan)")
    fig_mom.add_hline(y=0, line_dash="dash", line_color="white")
    st.plotly_chart(fig_mom, use_container_width=True)

# --- BAGIAN 4: VOLATILITAS & OVERBOUGHT/OVERSOLD ---
st.subheader("4. Risiko & Sinyal Pasar")
col_v1, col_v2 = st.columns([2, 1])

with col_v1:
    # Grafik Volatilitas
    fig_vol = px.area(df_filtered, x='date', y='volatility_3', title="Volatilitas Harga (Standard Deviation 3-Bulan)", color_discrete_sequence=['red'])
    st.plotly_chart(fig_vol, use_container_width=True)

with col_v2:
    # Price to Rolling Mean Ratio (Overbought/Oversold)
    st.write("Sinyal Overbought/Oversold (Price to SMA12)")
    fig_ratio = px.histogram(df_filtered, x='price_to_roll12', nbins=50, title="Distribusi Rasio Harga/SMA12")
    fig_ratio.add_vline(x=1.0, line_color="yellow", line_dash="dash")
    st.plotly_chart(fig_ratio, use_container_width=True)
    st.info("Jika rasio > 1.0 (garis kuning), harga cenderung di atas rata-rata tahunan (potensi overbought).")

# --- BAGIAN 5: TABEL PERBANDINGAN LAG ---
st.subheader("5. Tabel Perbandingan Historis (Lag Analysis)")
st.write("Membandingkan harga saat ini dengan periode sebelumnya")
st.dataframe(df_filtered[['date', 'price', 'lag_1', 'lag_6', 'lag_12', 'pct_change_1']].tail(10))