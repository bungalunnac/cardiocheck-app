import sys
from pathlib import Path
import joblib
import pandas as pd
import plotly.express as px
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


st.markdown(
    """
    <div class="cc-hero">
        <h1>Fitur B: Profil Faktor Risiko</h1>
        <p>Pengelompokan profil gaya hidup dan kondisi kesehatan ke dalam 3 klaster menggunakan K-Prototypes.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_cek, tab_profil, tab_eval, tab_dok = st.tabs(
    ["Cek Profil", "Profil Klaster", "Evaluasi Klaster", "Dokumentasi"]
)
profil = pd.read_csv(wajib("profil_klaster_b.csv"))

with tab_cek:
    st.caption("Masukkan data kondisi kesehatanmu untuk mengetahui kelompok profil mana yang paling mirip.")

    with st.form("isian_b"):
        k1, k2, k3 = st.columns(3, gap="large")
        x = {}

        with k1:
            st.markdown("#### Demografi & Fisik")
            x["AgeCategory"] = st.selectbox("Kelompok usia", AGE, index=5, format_func=format_usia)
            tinggi = st.number_input("Tinggi badan (cm)", 100, 230, 165)
            berat = st.number_input("Berat badan (kg)", 30, 250, 65)
            x["GenHealth"] = st.selectbox(
                "Kesehatan umum",
                GEN,
                index=2,
                format_func=lambda v: LABEL_GEN.get(v, v),
            )

        with k2:
            st.markdown("#### Kebiasaan & Kondisi Harian")
            x["SleepTime"] = st.slider("Rata-rata jam tidur per hari", 1, 24, 7)
            x["PhysicalHealth"] = st.slider("Hari kesehatan fisik terganggu (30 hari terakhir)", 0, 30, 0)
            x["MentalHealth"] = st.slider("Hari kesehatan mental terganggu (30 hari terakhir)", 0, 30, 0)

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
                x[kolom] = st.radio(label, ["No", "Yes"], format_func=LABEL_YA.get, horizontal=True)

        kirim = st.form_submit_button("Lihat Profil Saya", type="primary", use_container_width=True)

    if kirim:
        x["BMI"] = berat / (tinggi / 100) ** 2
        kat_bmi, _ = kategori_bmi(x["BMI"])
        k = int(tetapkan(pd.DataFrame([x]), muat_model_b())[0]) + 1
        baris = profil[profil.klaster == k].iloc[0]

        st.divider()
        st.subheader("Hasil Pemetaan Profil")

        m1, m2, m3 = st.columns(3)
        m1.metric("Klaster Terdekat", f"Klaster {k}", f"{int(baris.jumlah):,} responden")
        m2.metric("Prevalensi di Klaster Ini", f"{baris.persen_penyakit_jantung:.1f}%", "Melaporkan penyakit jantung")
        m3.metric("BMI Anda", f"{x['BMI']:.1f}", kat_bmi)

        st.info(
            f"Profilmu paling mirip dengan **Klaster {k}**. Pada kelompok ini, **{baris.persen_penyakit_jantung:.1f}%** "
            "responden survei melaporkan penyakit jantung. Angka ini adalah gambaran statistik kelompok, bukan peluang pribadimu."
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

with tab_profil:
    cols = st.columns(len(profil))
    for idx, (_, row) in enumerate(profil.iterrows()):
        with cols[idx]:
            st.metric(
                f"Klaster {int(row.klaster)}",
                f"{row.persen_penyakit_jantung:.1f}% sakit jantung",
                f"{int(row.jumlah):,} responden",
            )

    st.divider()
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
    st.plotly_chart(plotly_tema(fig_klaster, tinggi=380), use_container_width=True)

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
                <h3>Dataset & Metode Klastering</h3>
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
