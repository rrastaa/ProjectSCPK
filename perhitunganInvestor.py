import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

#config
st.set_page_config(
    page_title="SPK Pemilihan Startup - Metode SAW",
    layout="wide",
    initial_sidebar_state="expanded",
)

#CSS
st.markdown("""
<style>
    .metric-box {
        background-color: #f0f2f6;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        margin: 4px;
    }
    .metric-label { font-size: 13px; color: #555; margin-bottom: 4px; }
    .metric-value { font-size: 26px; font-weight: bold; color: #1f4e79; }
    .section-title {
        font-size: 18px;
        font-weight: bold;
        color: #1f4e79;
        border-bottom: 2px solid #1f4e79;
        padding-bottom: 4px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

#load data
@st.cache_data
def load_data():
    df = pd.read_csv("DataStartup.csv")
    return df

df_raw = load_data()

KRITERIA = ["Revenue_Growth", "User_Growth", "Market_Size", "Burn_Rate", "Team_Experience"]
TIPE     = {"Revenue_Growth": "benefit", "User_Growth": "benefit",
             "Market_Size": "benefit", "Burn_Rate": "cost", "Team_Experience": "benefit"}

NAMA_KRITERIA = {
    "Revenue_Growth" : "Pertumbuhan Pendapatan (%)",
    "User_Growth"    : "Pertumbuhan Pengguna",
    "Market_Size"    : "Ukuran Pasar",
    "Burn_Rate"      : "Burn Rate",
    "Team_Experience": "Pengalaman Tim (tahun)",
}

#sidebar
st.sidebar.title("SPK Pemilihan Startup")
st.sidebar.markdown("---")
halaman = st.sidebar.radio(
    "Navigasi Halaman",
    ["Beranda", "Dataset", "Hitung SPK", "Visualisasi Analitik", "Profil Kelompok"],
)
st.sidebar.markdown("---")
st.sidebar.caption("Metode: Simple Additive Weighting (SAW)")
st.sidebar.caption("Mata Kuliah: Sistem Pendukung Keputusan")

#beranda
if halaman == "Beranda":
    st.title("Sistem Pendukung Keputusan Pemilihan Startup")
    st.subheader("Metode Simple Additive Weighting (SAW)")
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Total Startup</div>
            <div class="metric-value">{len(df_raw)}</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Jumlah Kriteria</div>
            <div class="metric-value">{len(KRITERIA)}</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Rata-rata Revenue Growth</div>
            <div class="metric-value">{df_raw["Revenue_Growth"].mean():.1f}%</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Rata-rata Pengalaman Tim</div>
            <div class="metric-value">{df_raw["Team_Experience"].mean():.1f} thn</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-title">Tentang Aplikasi Ini</div>', unsafe_allow_html=True)
    st.markdown("""
    Aplikasi ini merupakan **Sistem Pendukung Keputusan (SPK)** yang dirancang untuk membantu investor
    dalam memilih startup terbaik yang layak mendapatkan pendanaan.

    **Metode yang digunakan:** Simple Additive Weighting (SAW)

    SAW bekerja dengan cara menormalisasi setiap nilai kriteria terhadap nilai terbaik pada kriteria tersebut,
    kemudian mengalikan hasil normalisasi dengan bobot yang diberikan oleh investor, dan menjumlahkan
    seluruh nilai untuk mendapatkan skor akhir.
    """)

    st.markdown('<div class="section-title">Kriteria Penilaian</div>', unsafe_allow_html=True)
    tabel_kriteria = pd.DataFrame({
        "Nama Kriteria"  : [NAMA_KRITERIA[k] for k in KRITERIA],
        "Kode"           : KRITERIA,
        "Tipe"           : [TIPE[k].capitalize() for k in KRITERIA],
        "Keterangan"     : [
            "Persentase pertumbuhan pendapatan startup (semakin tinggi semakin baik)",
            "Jumlah pertumbuhan pengguna aktif (semakin tinggi semakin baik)",
            "Potensi ukuran pasar yang dapat dijangkau (semakin besar semakin baik)",
            "Tingkat pengeluaran operasional per bulan (semakin rendah semakin baik)",
            "Rata-rata tahun pengalaman anggota tim (semakin tinggi semakin baik)",
        ],
    })
    st.dataframe(tabel_kriteria, use_container_width=True, hide_index=True)

    st.markdown('<div class="section-title">Langkah Penggunaan</div>', unsafe_allow_html=True)
    st.markdown("""
    1. Buka halaman **Dataset** untuk melihat data mentah seluruh startup.
    2. Buka halaman **Hitung SPK** untuk mengatur bobot kriteria dan menjalankan perhitungan SAW.
    3. Buka halaman **Visualisasi Analitik** untuk melihat grafik analitik data startup.
    """)


#dataset
elif halaman == "Dataset":
    st.title("Dataset Startup")
    st.markdown("---")

    st.markdown('<div class="section-title">Filter & Pencarian Data</div>', unsafe_allow_html=True)

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        cari_nama = st.text_input("Cari Nama Startup", placeholder="Contoh: Gojek")
    with col_f2:
        min_rev, max_rev = int(df_raw["Revenue_Growth"].min()), int(df_raw["Revenue_Growth"].max())
        rev_range = st.slider("Filter Revenue Growth (%)", min_rev, max_rev, (min_rev, max_rev))
    with col_f3:
        min_exp, max_exp = int(df_raw["Team_Experience"].min()), int(df_raw["Team_Experience"].max())
        exp_range = st.slider("Filter Pengalaman Tim (tahun)", min_exp, max_exp, (min_exp, max_exp))

    df_filtered = df_raw.copy()
    if cari_nama:
        df_filtered = df_filtered[df_filtered["Startup"].str.lower().str.contains(cari_nama.lower())]
    df_filtered = df_filtered[
        (df_filtered["Revenue_Growth"] >= rev_range[0]) & (df_filtered["Revenue_Growth"] <= rev_range[1]) &
        (df_filtered["Team_Experience"] >= exp_range[0]) & (df_filtered["Team_Experience"] <= exp_range[1])
    ]

    st.markdown(f"Menampilkan **{len(df_filtered)}** dari **{len(df_raw)}** data startup")
    st.markdown("---")

    st.markdown('<div class="section-title">Tabel Dataset Mentah</div>', unsafe_allow_html=True)
    df_tampil = df_filtered.copy()
    df_tampil.columns = ["Startup", "Pertumbuhan Pendapatan (%)", "Pertumbuhan Pengguna",
                         "Ukuran Pasar", "Burn Rate", "Pengalaman Tim (thn)"]
    st.dataframe(df_tampil, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown('<div class="section-title">Statistik Deskriptif</div>', unsafe_allow_html=True)
    st.dataframe(df_raw[KRITERIA].describe().round(2), use_container_width=True)

#hitung spk
elif halaman == "Hitung SPK":
    st.title("Perhitungan SPK - Metode SAW")
    st.markdown("---")

    # ── Pengaturan Bobot ──────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Pengaturan Bobot Kriteria</div>', unsafe_allow_html=True)
    st.info("Atur bobot untuk setiap kriteria. Total bobot akan dinormalisasi secara otomatis.")

    col_w1, col_w2, col_w3 = st.columns(3)
    col_w4, col_w5, _ = st.columns(3)

    with col_w1:
        w1 = st.number_input("Bobot Pertumbuhan Pendapatan", min_value=0.0, max_value=100.0,
                              value=25.0, step=1.0, help="Revenue Growth (Benefit)")
    with col_w2:
        w2 = st.number_input("Bobot Pertumbuhan Pengguna", min_value=0.0, max_value=100.0,
                              value=20.0, step=1.0, help="User Growth (Benefit)")
    with col_w3:
        w3 = st.number_input("Bobot Ukuran Pasar", min_value=0.0, max_value=100.0,
                              value=20.0, step=1.0, help="Market Size (Benefit)")
    with col_w4:
        w4 = st.number_input("Bobot Burn Rate", min_value=0.0, max_value=100.0,
                              value=15.0, step=1.0, help="Burn Rate (Cost - semakin rendah semakin baik)")
    with col_w5:
        w5 = st.number_input("Bobot Pengalaman Tim", min_value=0.0, max_value=100.0,
                              value=20.0, step=1.0, help="Team Experience (Benefit)")

    bobot_raw = np.array([w1, w2, w3, w4, w5])
    total_bobot = bobot_raw.sum()

    if total_bobot == 0:
        st.error("Total bobot tidak boleh 0. Silakan isi setidaknya satu bobot.")
        st.stop()

    bobot = bobot_raw / total_bobot

    col_info1, col_info2 = st.columns(2)
    with col_info1:
        df_bobot = pd.DataFrame({
            "Kriteria"         : [NAMA_KRITERIA[k] for k in KRITERIA],
            "Tipe"             : [TIPE[k].capitalize() for k in KRITERIA],
            "Bobot Input"      : bobot_raw,
            "Bobot Ternormalisasi": [f"{b:.4f} ({b*100:.1f}%)" for b in bobot],
        })
        st.dataframe(df_bobot, use_container_width=True, hide_index=True)

    with col_info2:
        fig_w, ax_w = plt.subplots(figsize=(4, 3))
        ax_w.pie(bobot, labels=[NAMA_KRITERIA[k].split(" ")[0] for k in KRITERIA],
                 autopct="%1.1f%%", startangle=90, textprops={"fontsize": 8})
        ax_w.set_title("Distribusi Bobot Kriteria", fontsize=10)
        st.pyplot(fig_w)
        plt.close(fig_w)

    st.markdown("---")

    #pemilihan alternatif
    st.markdown('<div class="section-title">Pemilihan Alternatif Startup</div>', unsafe_allow_html=True)

    pilihan_mode = st.selectbox(
        "Mode Pemilihan Startup",
        ["Gunakan Semua Startup", "Pilih Startup Secara Manual"],
    )

    if pilihan_mode == "Pilih Startup Secara Manual":
        startup_dipilih = st.multiselect(
            "Pilih Startup yang akan dievaluasi",
            options=df_raw["Startup"].tolist(),
            default=df_raw["Startup"].tolist()[:10],
        )
        if len(startup_dipilih) < 2:
            st.warning("Pilih minimal 2 startup untuk melakukan perbandingan.")
            st.stop()
        df_hitung = df_raw[df_raw["Startup"].isin(startup_dipilih)].reset_index(drop=True)
    else:
        df_hitung = df_raw.copy().reset_index(drop=True)

    top_n = st.slider("Tampilkan Top N Startup Terbaik", min_value=5, max_value=min(50, len(df_hitung)),
                       value=min(10, len(df_hitung)), step=1)

    st.markdown("---")

    #tombol eksekusi
    st.markdown('<div class="section-title">Eksekusi Perhitungan SAW</div>', unsafe_allow_html=True)

    if st.button("Hitung SAW Sekarang", type="primary", use_container_width=True):
        with st.spinner("Sedang menghitung... harap tunggu."):

            matriks = df_hitung[KRITERIA].values.astype(float)

            # Normalisasi SAW
            matriks_norm = np.zeros_like(matriks)
            for j, k in enumerate(KRITERIA):
                if TIPE[k] == "benefit":
                    max_val = matriks[:, j].max()
                    matriks_norm[:, j] = matriks[:, j] / max_val if max_val != 0 else 0
                else:  # cost
                    min_val = matriks[:, j].min()
                    matriks_norm[:, j] = min_val / matriks[:, j] if min_val != 0 else 0

            # Skor SAW
            skor = matriks_norm.dot(bobot)

            df_hasil = df_hitung[["Startup"]].copy()
            for j, k in enumerate(KRITERIA):
                df_hasil[k + "_norm"] = matriks_norm[:, j].round(4)
            df_hasil["Skor_SAW"] = skor.round(4)
            df_hasil = df_hasil.sort_values("Skor_SAW", ascending=False).reset_index(drop=True)
            df_hasil.insert(0, "Peringkat", range(1, len(df_hasil) + 1))

        #tampil hasil
        st.success("Perhitungan SAW selesai!")
        st.markdown("---")

        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Startup Terbaik (Peringkat 1)</div>
                <div class="metric-value">{df_hasil.iloc[0]["Startup"]}</div>
            </div>""", unsafe_allow_html=True)
        with col_r2:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Skor Tertinggi</div>
                <div class="metric-value">{df_hasil.iloc[0]["Skor_SAW"]:.4f}</div>
            </div>""", unsafe_allow_html=True)
        with col_r3:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Total Startup Dievaluasi</div>
                <div class="metric-value">{len(df_hasil)}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown(f'<div class="section-title">Peringkat Top {top_n} Startup Terbaik</div>',
                    unsafe_allow_html=True)

        df_top = df_hasil.head(top_n)
        kolom_tampil = ["Peringkat", "Startup",
                        "Revenue_Growth_norm", "User_Growth_norm",
                        "Market_Size_norm", "Burn_Rate_norm",
                        "Team_Experience_norm", "Skor_SAW"]
        rename_map = {
            "Revenue_Growth_norm"  : "Rev.Growth (N)",
            "User_Growth_norm"     : "User.Growth (N)",
            "Market_Size_norm"     : "Market.Size (N)",
            "Burn_Rate_norm"       : "Burn.Rate (N)",
            "Team_Experience_norm" : "Team.Exp (N)",
            "Skor_SAW"             : "Skor SAW",
        }

        # Highlight baris peringkat 1-3
        def warnai(row):
            if row["Peringkat"] == 1:
                return ["background-color: #d4edda; color: black; font-weight: bold;"] * len(row)
            elif row["Peringkat"] == 2:
                return ["background-color: #d1ecf1; color: black; font-weight: bold;"] * len(row)
            elif row["Peringkat"] == 3:
                return ["background-color: #fff3cd; color: black; font-weight: bold;"] * len(row)
            return [""] * len(row)

        df_tampil_top = df_top[kolom_tampil].rename(columns=rename_map)
        
        #menampilkan dataframe dengan style
        st.dataframe(
            df_tampil_top.style.apply(warnai, axis=1),
            width='stretch', hide_index=True,
        )

        st.markdown("---")
        st.markdown(f'<div class="section-title">Grafik Peringkat Top {top_n} Startup</div>',
                    unsafe_allow_html=True)

        fig_bar, ax_bar = plt.subplots(figsize=(12, 5))
        colors = ["#1f4e79" if i == 0 else "#2e75b6" if i == 1 else "#70ad47" if i == 2
                  else "#9dc3e6" for i in range(len(df_top))]
        bars = ax_bar.bar(df_top["Startup"], df_top["Skor_SAW"], color=colors, edgecolor="white", linewidth=0.5)
        ax_bar.set_title(f"Skor SAW Top {top_n} Startup", fontsize=14, fontweight="bold")
        ax_bar.set_xlabel("Startup", fontsize=11)
        ax_bar.set_ylabel("Skor SAW", fontsize=11)
        ax_bar.tick_params(axis="x", rotation=45)
        for bar, val in zip(bars, df_top["Skor_SAW"]):
            ax_bar.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.002,
                        f"{val:.3f}", ha="center", va="bottom", fontsize=8)
        ax_bar.set_ylim(0, df_top["Skor_SAW"].max() * 1.12)
        plt.tight_layout()
        st.pyplot(fig_bar)
        plt.close(fig_bar)

        st.markdown("---")
        st.markdown('<div class="section-title">Tabel Lengkap Semua Peringkat</div>',
                    unsafe_allow_html=True)
        # Menampilkan tabel hasil lengkap
        st.dataframe(df_hasil[["Peringkat", "Startup", "Skor_SAW"]], width='stretch', hide_index=True)

        # Simpan ke session state untuk dipakai di halaman lain
        st.session_state["df_hasil"] = df_hasil
        st.session_state["df_top"] = df_top
        st.session_state["top_n"] = top_n

    else:
        st.info("Klik tombol di atas untuk menjalankan perhitungan SAW.")


#visualisasi analitik
elif halaman == "Visualisasi Analitik":
    st.title("Visualisasi Analitik Data Startup")
    st.markdown("---")

    # Grafik 1: Distribusi Revenue Growth
    st.markdown('<div class="section-title">1. Distribusi Pertumbuhan Pendapatan (Revenue Growth)</div>',
                unsafe_allow_html=True)

    fig1, axes1 = plt.subplots(1, 2, figsize=(14, 5))

    sns.histplot(df_raw["Revenue_Growth"], bins=20, kde=True, color="#2e75b6",
                 ax=axes1[0], edgecolor="white")
    axes1[0].set_title("Histogram Revenue Growth", fontweight="bold")
    axes1[0].set_xlabel("Revenue Growth (%)")
    axes1[0].set_ylabel("Jumlah Startup")
    axes1[0].axvline(df_raw["Revenue_Growth"].mean(), color="red", linestyle="--",
                     label=f"Rata-rata: {df_raw['Revenue_Growth'].mean():.1f}%")
    axes1[0].axvline(df_raw["Revenue_Growth"].median(), color="orange", linestyle="-.",
                     label=f"Median: {df_raw['Revenue_Growth'].median():.1f}%")
    axes1[0].legend()

    sns.boxplot(data=df_raw[KRITERIA], ax=axes1[1], palette="Blues")
    axes1[1].set_title("Boxplot Semua Kriteria (Nilai Asli)", fontweight="bold")
    axes1[1].set_xticklabels([NAMA_KRITERIA[k].split(" ")[0] for k in KRITERIA], rotation=20, ha="right")
    axes1[1].set_ylabel("Nilai")

    plt.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

    st.markdown("Grafik di atas menunjukkan distribusi Revenue Growth seluruh startup beserta persebaran nilai tiap kriteria.")
    st.markdown("---")

    # Grafik 2: Heatmap Korelasi
    st.markdown('<div class="section-title">2. Heatmap Korelasi Antar Kriteria</div>', unsafe_allow_html=True)

    fig2, ax2 = plt.subplots(figsize=(8, 6))
    corr = df_raw[KRITERIA].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
                mask=mask, ax=ax2, linewidths=0.5, square=True,
                xticklabels=[NAMA_KRITERIA[k].split(" ")[0] for k in KRITERIA],
                yticklabels=[NAMA_KRITERIA[k].split(" ")[0] for k in KRITERIA])
    ax2.set_title("Matriks Korelasi Antar Kriteria", fontweight="bold", fontsize=13)
    plt.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)

    st.markdown("Heatmap menunjukkan kekuatan hubungan antar kriteria. Nilai mendekati 1 atau -1 menandakan korelasi kuat.")
    st.markdown("---")

    # Grafik 3: Scatter Plot Revenue Growth vs User Growth
    st.markdown('<div class="section-title">3. Scatter Plot: Revenue Growth vs User Growth</div>',
                unsafe_allow_html=True)

    pilih_x = st.selectbox("Pilih Sumbu X", KRITERIA, index=0)
    pilih_y = st.selectbox("Pilih Sumbu Y", KRITERIA, index=1)
    pilih_warna = st.selectbox("Warna berdasarkan", KRITERIA, index=4)

    fig3, ax3 = plt.subplots(figsize=(12, 6))
    sc = ax3.scatter(df_raw[pilih_x], df_raw[pilih_y],
                     c=df_raw[pilih_warna], cmap="viridis", alpha=0.7, s=80, edgecolors="white", linewidth=0.5)
    plt.colorbar(sc, ax=ax3, label=NAMA_KRITERIA[pilih_warna])
    ax3.set_xlabel(NAMA_KRITERIA[pilih_x], fontsize=11)
    ax3.set_ylabel(NAMA_KRITERIA[pilih_y], fontsize=11)
    ax3.set_title(f"Scatter: {NAMA_KRITERIA[pilih_x]} vs {NAMA_KRITERIA[pilih_y]}", fontweight="bold")

    # Tambahkan label untuk beberapa startup dengan nilai ekstrem
    threshold_x = df_raw[pilih_x].quantile(0.95)
    threshold_y = df_raw[pilih_y].quantile(0.95)
    for _, row in df_raw.iterrows():
        if row[pilih_x] >= threshold_x or row[pilih_y] >= threshold_y:
            ax3.annotate(row["Startup"], (row[pilih_x], row[pilih_y]),
                         textcoords="offset points", xytext=(5, 5), fontsize=7, color="#1f4e79")

    plt.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)

    st.markdown("---")

    # Grafik 4: Bar Chart Top 15 Startup per Kriteria
    st.markdown('<div class="section-title">4. Top 15 Startup per Kriteria</div>', unsafe_allow_html=True)

    pilih_kriteria = st.selectbox("Pilih Kriteria untuk Ditampilkan", KRITERIA,
                                   format_func=lambda x: NAMA_KRITERIA[x])
    ascending = TIPE[pilih_kriteria] == "cost"
    df_top15 = df_raw.nlargest(15, pilih_kriteria) if not ascending else df_raw.nsmallest(15, pilih_kriteria)
    df_top15 = df_top15.sort_values(pilih_kriteria, ascending=ascending)

    fig4, ax4 = plt.subplots(figsize=(12, 6))
    colors4 = plt.cm.Blues(np.linspace(0.4, 0.9, len(df_top15)))
    if not ascending:
        colors4 = plt.cm.Blues(np.linspace(0.9, 0.4, len(df_top15)))

    bars4 = ax4.barh(df_top15["Startup"], df_top15[pilih_kriteria], color=colors4, edgecolor="white")
    ax4.set_title(f"Top 15 Startup - {NAMA_KRITERIA[pilih_kriteria]}", fontweight="bold", fontsize=13)
    ax4.set_xlabel(NAMA_KRITERIA[pilih_kriteria], fontsize=11)

    for bar, val in zip(bars4, df_top15[pilih_kriteria]):
        ax4.text(bar.get_width() + bar.get_width() * 0.01, bar.get_y() + bar.get_height() / 2,
                 f"{val:,.0f}", va="center", fontsize=9)

    ax4.invert_yaxis()
    plt.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

    st.markdown("---")

    # Grafik 5: Radar Chart Top 5 Startup (dari hasil SAW jika ada)
    st.markdown('<div class="section-title">5. Radar Chart Perbandingan Startup</div>', unsafe_allow_html=True)

    if "df_hasil" in st.session_state:
        df_radar_base = st.session_state["df_hasil"].merge(df_raw, on="Startup")
        startup_pilih_radar = df_radar_base["Startup"].head(5).tolist()
    else:
        startup_pilih_radar = df_raw["Startup"].head(5).tolist()
        df_radar_base = df_raw.copy()

    startup_radar = st.multiselect("Pilih Startup untuk Radar Chart (maks 6)",
                                   df_raw["Startup"].tolist(),
                                   default=startup_pilih_radar[:5],
                                   key="radar_ms")

    if len(startup_radar) < 2:
        st.warning("Pilih minimal 2 startup untuk radar chart.")
    else:
        df_norm_all = df_raw.copy()
        for k in KRITERIA:
            if TIPE[k] == "benefit":
                df_norm_all[k] = df_raw[k] / df_raw[k].max()
            else:
                df_norm_all[k] = df_raw[k].min() / df_raw[k]

        df_radar_plot = df_norm_all[df_norm_all["Startup"].isin(startup_radar)]
        kategoris = [NAMA_KRITERIA[k].split(" ")[0] for k in KRITERIA]
        N = len(kategoris)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]

        fig5, ax5 = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
        palette = plt.cm.tab10.colors

        for idx, (_, row) in enumerate(df_radar_plot.iterrows()):
            values = [row[k] for k in KRITERIA]
            values += values[:1]
            color = palette[idx % 10]
            ax5.plot(angles, values, color=color, linewidth=2, label=row["Startup"])
            ax5.fill(angles, values, color=color, alpha=0.15)

        ax5.set_xticks(angles[:-1])
        ax5.set_xticklabels(kategoris, fontsize=11)
        ax5.set_ylim(0, 1.05)
        ax5.set_title("Radar Chart Perbandingan Startup (Nilai Ternormalisasi)", fontweight="bold",
                      fontsize=12, pad=20)
        ax5.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=10)
        plt.tight_layout()
        st.pyplot(fig5)
        plt.close(fig5)

    st.markdown("---")

    # Grafik 6: Distribusi Kategori Burn Rate
    st.markdown('<div class="section-title">6. Segmentasi Startup Berdasarkan Burn Rate dan Revenue Growth</div>',
                unsafe_allow_html=True)

    df_seg = df_raw.copy()
    df_seg["Segmen"] = "Efisien & Tinggi"
    df_seg.loc[(df_seg["Burn_Rate"] > df_seg["Burn_Rate"].median()) &
               (df_seg["Revenue_Growth"] > df_seg["Revenue_Growth"].median()), "Segmen"] = "Boros & Tinggi"
    df_seg.loc[(df_seg["Burn_Rate"] <= df_seg["Burn_Rate"].median()) &
               (df_seg["Revenue_Growth"] <= df_seg["Revenue_Growth"].median()), "Segmen"] = "Efisien & Rendah"
    df_seg.loc[(df_seg["Burn_Rate"] > df_seg["Burn_Rate"].median()) &
               (df_seg["Revenue_Growth"] <= df_seg["Revenue_Growth"].median()), "Segmen"] = "Boros & Rendah"

    fig6, axes6 = plt.subplots(1, 2, figsize=(14, 6))

    warna_segmen = {
        "Efisien & Tinggi": "#1f4e79",
        "Boros & Tinggi"  : "#ed7d31",
        "Efisien & Rendah": "#70ad47",
        "Boros & Rendah"  : "#ff0000",
    }

    for segmen, color in warna_segmen.items():
        subset = df_seg[df_seg["Segmen"] == segmen]
        axes6[0].scatter(subset["Burn_Rate"], subset["Revenue_Growth"],
                         c=color, label=segmen, alpha=0.75, s=70, edgecolors="white", linewidth=0.4)

    med_burn = df_raw["Burn_Rate"].median()
    med_rev = df_raw["Revenue_Growth"].median()
    axes6[0].axvline(med_burn, color="gray", linestyle="--", linewidth=1, alpha=0.7)
    axes6[0].axhline(med_rev, color="gray", linestyle="--", linewidth=1, alpha=0.7)
    axes6[0].set_xlabel("Burn Rate", fontsize=11)
    axes6[0].set_ylabel("Revenue Growth (%)", fontsize=11)
    axes6[0].set_title("Peta Segmentasi Startup", fontweight="bold")
    axes6[0].legend(fontsize=9)

    segmen_count = df_seg["Segmen"].value_counts()
    colors_pie = [warna_segmen[s] for s in segmen_count.index]
    axes6[1].pie(segmen_count.values, labels=segmen_count.index, autopct="%1.1f%%",
                 colors=colors_pie, startangle=90, textprops={"fontsize": 9})
    axes6[1].set_title("Proporsi Segmen Startup", fontweight="bold")

    plt.tight_layout()
    st.pyplot(fig6)
    plt.close(fig6)

    st.markdown("Segmentasi berdasarkan nilai median Burn Rate dan Revenue Growth. Startup di kuadran **Efisien & Tinggi** adalah kandidat investasi terbaik.")


#profil kelompok
elif halaman == "Profil Kelompok":
    st.title("Profil Kelompok")
    st.markdown("---")

    st.markdown('<div class="section-title">Identitas Kelompok</div>', unsafe_allow_html=True)
    st.markdown("""
    **Mata Kuliah:** Praktikum Sistem Cerdas dan Pendukung Keputusan

    **Topik Proyek:** Pemilihan Startup untuk Membantu Investor dalam Pendanaan dengan Metode SAW
    """)

    st.markdown("---")
    st.markdown('<div class="section-title">Anggota Kelompok</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("""
        **Anggota 1**

        Nama : Radhitya Rasta Pramoja

        NIM  : 123240142
        """)

    with col_b:
        st.markdown("""
        **Anggota 2**

        Nama : Artsetya Evan Justine Wijaya

        NIM  : 123240169
        """)

    st.markdown("---")
    st.markdown('<div class="section-title">Dataset yang Digunakan</div>', unsafe_allow_html=True)
    st.markdown(f"""
    - Nama file    : DataStartup.csv
    - Jumlah data  : {len(df_raw)} startup
    - Jumlah kolom : {len(df_raw.columns)} (1 identitas + 5 kriteria)
    - Kriteria     : Revenue Growth, User Growth, Market Size, Burn Rate, Team Experience
    """)