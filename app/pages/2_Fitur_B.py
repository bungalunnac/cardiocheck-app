import sys
from pathlib import Path
import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from ui import (
    LABEL_ATRIBUT,
    LABEL_GEN,
    LABEL_YA,
    format_usia,
    kategori_bmi,
    plotly_tema,
    sidebar_info,
    terapkan_gaya,
)

st.set_page_config(page_title="CardioCheck | Fitur B", page_icon="❤️", layout="wide")
terapkan_gaya()
sidebar_info()

ROOT = Path(__file__).resolve().parents[2]


def wajib(nama):
    hasil = [p for p in ROOT.rglob(nama) if "arsip" not in str(p).lower()]
    hasil.sort(key=lambda p: "fitur_b" not in str(p).lower())
    if not hasil:
        st.error(f"File {nama} tidak ditemukan di repo.")
        st.stop()
    return hasil[0]


sys.path.insert(0, str(wajib("clustering_b.py").parent))
from clustering_b import AGE, GEN, tetapkan


@st.cache_resource
def muat_model_b():
    return joblib.load(wajib("model_b.pkl"))


PRESETS_B = {
    "sehat": {
        "AgeCategory": "25-29", "tinggi": 165, "berat": 58, "GenHealth": "Very good",
        "SleepTime": 8, "PhysicalHealth": 0, "MentalHealth": 2,
        "Smoking": "No", "AlcoholDrinking": "No", "PhysicalActivity": "Yes",
        "Diabetic": "No", "Stroke": "No", "DiffWalking": "No", "KidneyDisease": "No", "Asthma": "No",
    },
    "perokok": {
        "AgeCategory": "45-49", "tinggi": 170, "berat": 76, "GenHealth": "Good",
        "SleepTime": 6, "PhysicalHealth": 3, "MentalHealth": 5,
        "Smoking": "Yes", "AlcoholDrinking": "Yes", "PhysicalActivity": "Yes",
        "Diabetic": "No", "Stroke": "No", "DiffWalking": "No", "KidneyDisease": "No", "Asthma": "No",
    },
    "risiko_tinggi": {
        "AgeCategory": "65-69", "tinggi": 164, "berat": 88, "GenHealth": "Poor",
        "SleepTime": 6, "PhysicalHealth": 20, "MentalHealth": 10,
        "Smoking": "Yes", "AlcoholDrinking": "No", "PhysicalActivity": "No",
        "Diabetic": "Yes", "Stroke": "No", "DiffWalking": "Yes", "KidneyDisease": "Yes", "Asthma": "Yes",
    },
}


def terapkan_preset_b(nama_preset: str):
    for k, v in PRESETS_B[nama_preset].items():
        st.session_state[f"fb_{k}"] = v


def inisialisasi_state_b():
    for k, v in PRESETS_B["sehat"].items():
        if f"fb_{k}" not in st.session_state:
            st.session_state[f"fb_{k}"] = v


def skala_radar(row_dict: dict) -> list[float]:
    """Normalisasi 6 indikator ke skala 0-100 untuk grafik radar."""
    bmi = min(max((row_dict["BMI"] - 15) / 30 * 100, 0), 100)
    tidur = min(max(row_dict["SleepTime"] / 12 * 100, 0), 100)
    fisik = min(max(row_dict["PhysicalHealth"] / 30 * 100, 0), 100)
    mental = min(max(row_dict["MentalHealth"] / 30 * 100, 0), 100)
    usia_idx = row_dict["AgeCategory"] if isinstance(row_dict["AgeCategory"], (int, float)) else AGE.index(row_dict["AgeCategory"])
    usia = usia_idx / (len(AGE) - 1) * 100
    gen_idx = row_dict["GenHealth"] if isinstance(row_dict["GenHealth"], (int, float)) else GEN.index(row_dict["GenHealth"])
    gen = gen_idx / (len(GEN) - 1) * 100
    return [bmi, tidur, fisik, mental, usia, gen]


inisialisasi_state_b()

st.markdown(
    """
    <div class="cc-hero">
        <h1>Fitur B: Profil Faktor Risiko</h1>
        <p>Pengelompokan profil gaya hidup &amp; kondisi kesehatan ke dalam 3 klaster menggunakan K-Prototypes.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_cek, tab_profil, tab_eval, tab_dok = st.tabs(
    ["Cek Profil", "Profil Klaster", "Evaluasi Klaster", "Dokumentasi"]
)
profil = pd.read_csv(wajib("profil_klaster_b.csv"))

DESKRIPSI_KLASTER = {
    1: ("Risiko Rendah & Aktif", "cc-badge-blue", "Dominan tidak merokok, aktif secara fisik, dan keluhan fisik relatif rendah."),
    2: ("Risiko Tinggi & Keluhan Fisik", "cc-badge", "Usia lebih lanjut, keluhan fisik/berjalan tinggi, serta prevalensi diabetes dan penyakit jantung tertinggi."),
    3: ("Perokok Aktif", "cc-badge-amber", "Seluruh anggota klaster memiliki riwayat merokok dengan tingkat aktivitas fisik cukup baik."),
}
RADAR_LABELS = ["BMI", "Jam Tidur", "Keluhan Fisik", "Keluhan Mental", "Usia", "Kesehatan Umum"]

with tab_cek:
    st.markdown("**Isi Cepat Contoh Profil** *(opsional, klik lalu sesuaikan di bawah)*:")
    b1, b2, b3 = st.columns(3)
    if b1.button("Contoh: Aktif & Sehat", use_container_width=True):
        terapkan_preset_b("sehat")
    if b2.button("Contoh: Perokok Aktif", use_container_width=True):
        terapkan_preset_b("perokok")
    if b3.button("Contoh: Keluhan Fisik Tinggi", use_container_width=True):
        terapkan_preset_b("risiko_tinggi")

    with st.form("isian_b"):
        k1, k2, k3 = st.columns(3, gap="large")
        x = {}

        with k1:
            st.markdown("#### Demografi & Fisik")
            x["AgeCategory"] = st.selectbox("Kelompok usia", AGE, format_func=format_usia, key="fb_AgeCategory")
            tinggi = st.number_input("Tinggi badan (cm)", 100, 230, key="fb_tinggi")
            berat = st.number_input("Berat badan (kg)", 30, 250, key="fb_berat")
            x["GenHealth"] = st.selectbox(
                "Kesehatan umum",
                GEN,
                format_func=lambda v: LABEL_GEN.get(v, v),
                key="fb_GenHealth",
            )

        with k2:
            st.markdown("#### Kebiasaan & Kondisi Harian")
            x["SleepTime"] = st.slider("Rata-rata jam tidur per hari", 1, 24, key="fb_SleepTime")
            x["PhysicalHealth"] = st.slider("Hari kesehatan fisik terganggu (30 hari terakhir)", 0, 30, key="fb_PhysicalHealth")
            x["MentalHealth"] = st.slider("Hari kesehatan mental terganggu (30 hari terakhir)", 0, 30, key="fb_MentalHealth")

        with k3:
            st.markdown("#### Riwayat Kondisi & Gaya Hidup")
            for kolom, label in [
                ("Smoking", "Pernah merokok minimal 100 batang"),
                ("AlcoholDrinking", "Peminum alkohol berat"),
                ("PhysicalActivity", "Aktif fisik 30 hari terakhir"),
                ("Diabetic", "Diabetes"),
                ("Stroke", "Pernah stroke"),
                ("DiffWalking", "Sulit berjalan atau naik tangga"),
                ("KidneyDisease", "Penyakit ginjal"),
                ("Asthma", "Asma"),
            ]:
                x[kolom] = st.radio(label, ["No", "Yes"], format_func=LABEL_YA.get, horizontal=True, key=f"fb_{kolom}")

        kirim = st.form_submit_button("Lihat Profil Saya", type="primary", use_container_width=True)

    if kirim:
        x["BMI"] = berat / (tinggi / 100) ** 2
        kat_bmi, _ = kategori_bmi(x["BMI"])
        k = int(tetapkan(pd.DataFrame([x]), muat_model_b())[0]) + 1
        baris = profil[profil.klaster == k].iloc[0]
        judul_k, badge_cls, desk_k = DESKRIPSI_KLASTER.get(k, (f"Klaster {k}", "cc-badge", ""))

        st.divider()
        st.subheader("Hasil Pemetaan Profil")

        m1, m2, m3 = st.columns(3)
        m1.metric("Klaster Terdekat", f"Klaster {k}", judul_k)
        m2.metric("Prevalensi di Klaster Ini", f"{baris.persen_penyakit_jantung:.1f}%", f"{int(baris.jumlah):,} responden")
        m3.metric("BMI Anda", f"{x['BMI']:.1f}", kat_bmi)

        c_res1, c_res2 = st.columns([1.1, 1.2], gap="large")
        with c_res1:
            st.info(
                f"Profilmu paling mirip dengan **Klaster {k} ({judul_k})**. {desk_k} "
                f"Pada kelompok ini, **{baris.persen_penyakit_jantung:.1f}%** responden survei melaporkan penyakit jantung."
            )

            saran = []
            if x["Smoking"] == "Yes":
                saran.append("Jika masih merokok, pertimbangkan berhenti dan cari dukungan berhenti merokok.")
            if x["PhysicalActivity"] == "No":
                saran.append("Mulai aktivitas fisik ringan secara rutin sesuai kemampuan tubuh.")
            if x["SleepTime"] < 7:
                saran.append("Usahakan tidur lebih cukup, umumnya minimal 7 jam per hari untuk orang dewasa.")
            if x["AlcoholDrinking"] == "Yes":
                saran.append("Kurangi konsumsi alkohol.")
            if x["BMI"] >= 25:
                saran.append("Diskusikan target berat badan yang sehat dengan tenaga kesehatan.")
            if "Yes" in (x["Diabetic"], x["Stroke"], x["KidneyDisease"]):
                saran.append("Lakukan kontrol rutin untuk kondisi medis yang sudah ada.")

            daftar_saran = "".join(
                f"<li>{item}</li>"
                for item in (saran or ["Pertahankan kebiasaan hidup sehat dan lakukan pemeriksaan berkala."])
            )
            st.markdown(
                f"""
                <div class="cc-card">
                    <h3>Saran Umum Gaya Hidup</h3>
                    <ul style="margin-bottom:0.4rem; color:#334155;">{daftar_saran}</ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.caption("Saran umum gaya hidup, bukan nasihat medis.")

        with c_res2:
            fig_radar = go.Figure()
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=skala_radar(x),
                    theta=RADAR_LABELS,
                    fill="toself",
                    name="Profil Anda",
                    line_color="#D62839",
                )
            )
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=skala_radar(baris.to_dict()),
                    theta=RADAR_LABELS,
                    fill="toself",
                    name=f"Rata-rata Klaster {k}",
                    line_color="#0284C7",
                )
            )
            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                title=f"Perbandingan Profil Anda vs Rata-rata Klaster {k} (Skala 0–100)",
            )
            st.plotly_chart(plotly_tema(fig_radar, tinggi=400), use_container_width=True)

with tab_profil:
    cols = st.columns(len(profil))
    for idx, (_, row) in enumerate(profil.iterrows()):
        k_id = int(row.klaster)
        judul_k, badge_cls, desk_k = DESKRIPSI_KLASTER.get(k_id, (f"Klaster {k_id}", "cc-badge", ""))
        with cols[idx]:
            st.markdown(
                f"""
                <div class="cc-card">
                    <span class="cc-badge {badge_cls}">Klaster {k_id} • {int(row.jumlah):,} orang</span>
                    <h3>{judul_k}</h3>
                    <p>{desk_k}</p>
                    <p style="margin:0; font-weight:700; color:#0F172A;">Sakit Jantung: {row.persen_penyakit_jantung:.1f}%</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    p_left, p_right = st.columns(2, gap="large")
    with p_left:
        pilihan = st.selectbox(
            "Bandingkan indikator antar klaster",
            [c for c in profil.columns if c != "klaster"],
            index=len(profil.columns) - 2,
            format_func=lambda v: LABEL_ATRIBUT.get(v, v.replace("_", " ").title()),
        )
        fig_klaster = px.bar(
            profil.assign(klaster=profil.klaster.astype(str)),
            x="klaster",
            y=pilihan,
            color="klaster",
            color_discrete_sequence=["#0284C7", "#DC2626", "#D97706"],
            title=f"Perbandingan {LABEL_ATRIBUT.get(pilihan, pilihan)} per Klaster",
            labels={"klaster": "Klaster", pilihan: LABEL_ATRIBUT.get(pilihan, pilihan)},
        )
        fig_klaster.update_layout(showlegend=False)
        st.plotly_chart(plotly_tema(fig_klaster, tinggi=370), use_container_width=True)

    with p_right:
        fig_all = go.Figure()
        warna_k = {1: "#0284C7", 2: "#DC2626", 3: "#D97706"}
        for _, row in profil.iterrows():
            k_id = int(row.klaster)
            fig_all.add_trace(
                go.Scatterpolar(
                    r=skala_radar(row.to_dict()),
                    theta=RADAR_LABELS,
                    fill="toself",
                    name=f"Klaster {k_id}",
                    line_color=warna_k.get(k_id, "#64748B"),
                )
            )
        fig_all.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            title="Peta Radar Karakteristik 3 Klaster (Skala 0–100)",
        )
        st.plotly_chart(plotly_tema(fig_all, tinggi=415), use_container_width=True)

    g1, g2 = st.columns(2, gap="large")
    with g1:
        st.image(str(wajib("profil_b.png")), caption="Profil Karakteristik Klaster", use_container_width=True)
    with g2:
        st.image(str(wajib("sebaran_b.png")), caption="Sebaran Responden per Klaster", use_container_width=True)

    with st.expander("Lihat Tabel Lengkap Profil Klaster"):
        st.dataframe(profil.set_index("klaster").T, use_container_width=True)

with tab_eval:
    ev = pd.read_csv(wajib("evaluasi_klaster_b.csv"))
    c1, c2 = st.columns(2, gap="large")
    with c1:
        fig_sil = px.line(
            ev,
            x="k",
            y="silhouette",
            color="metode",
            markers=True,
            title="Skor Silhouette per Jumlah Klaster (k)",
        )
        st.plotly_chart(plotly_tema(fig_sil, tinggi=360), use_container_width=True)
    with c2:
        fig_ari = px.line(
            ev,
            x="k",
            y="stabilitas_ari",
            color="metode",
            markers=True,
            title="Stabilitas Klaster (ARI) per Jumlah Klaster (k)",
        )
        st.plotly_chart(plotly_tema(fig_ari, tinggi=360), use_container_width=True)

    st.subheader("Tabel Evaluasi Klaster")
    st.dataframe(ev, hide_index=True, use_container_width=True)

with tab_dok:
    d1, d2 = st.columns(2, gap="large")
    with d1:
        st.markdown(
            """
            <div class="cc-card">
                <h3>Dataset &amp; Metode Klastering</h3>
                <p><b>Dataset:</b> Personal Key Indicators of Heart Disease (BRFSS 2020), sama dengan Fitur A.</p>
                <p><b>Metode:</b> K-Prototypes dan K-Medoids dengan jarak Gower untuk <i>k = 2</i> sampai <i>6</i>. Status penyakit jantung tidak dipakai saat membentuk klaster, melainkan hanya untuk mendeskripsikan profil klaster yang terbentuk.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with d2:
        st.markdown(
            """
            <div class="cc-card">
                <h3>Keterbatasan</h3>
                <p>Klaster dibentuk dari sampel data survei sehingga batas antar klaster bersifat kontinu dan tidak tegas.</p>
                <p>Seluruh jawaban berasal dari laporan mandiri responden (<i>self-reported</i>), sehingga hasil pemetaan bersifat deskriptif dan edukatif.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
