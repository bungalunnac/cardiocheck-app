from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from ui import LABEL_ATRIBUT, plotly_tema, sidebar_info, terapkan_gaya

st.set_page_config(page_title="CardioCheck", page_icon="❤️", layout="wide")
terapkan_gaya()
sidebar_info()

ROOT = Path(__file__).resolve().parents[1]


@st.cache_data
def muat_ringkasan():
    shap_path = next(ROOT.rglob("shap_importance.csv"), None)
    klaster_path = next(ROOT.rglob("profil_klaster_b.csv"), None)
    df_shap = pd.read_csv(shap_path) if shap_path else None
    df_klaster = pd.read_csv(klaster_path) if klaster_path else None
    return df_shap, df_klaster


st.markdown(
    """
    <div class="cc-hero">
        <h1>CardioCheck</h1>
        <p>Alat bantu skrining awal risiko penyakit jantung &amp; pemetaan profil faktor risiko berbasis kuesioner kesehatan.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.warning(
    "**Disclaimer Medis:** Aplikasi ini merupakan alat bantu edukasi dan skrining awal berbasis data survei. "
    "Hasilnya **bukan diagnosis medis** dan tidak menggantikan pemeriksaan dokter atau tenaga kesehatan."
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Sumber Data", "BRFSS 2020", "Survei CDC")
k2.metric("Indikator Kesehatan", "17 Atribut", "Demografi & gaya hidup")
k3.metric("Model Skrining", "LightGBM", "Recall ~81% (data uji)")
k4.metric("Profil Risiko", "3 Klaster", "K-Prototypes")

st.markdown("### Pilih Fitur")
c1, c2 = st.columns(2, gap="large")

with c1:
    st.markdown(
        """
        <div class="cc-card">
            <span class="cc-badge">Klasifikasi Risiko</span>
            <h3>Fitur A: Skrining Penyakit Jantung</h3>
            <p>
                Periksa indikasi risiko penyakit jantung dari 17 pertanyaan kesehatan, lengkap dengan
                <b>skor probabilitas</b>, <b>simulator perubahan gaya hidup</b>, penjelasan faktor paling
                berpengaruh (<b>SHAP</b>), serta dashboard eksplorasi data.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/1_Fitur_A.py", label="Buka Fitur A: Skrining Risiko →", use_container_width=True)

with c2:
    st.markdown(
        """
        <div class="cc-card">
            <span class="cc-badge cc-badge-blue">Klastering Profil</span>
            <h3>Fitur B: Profil Faktor Risiko</h3>
            <p>
                Kelompokkan profil gaya hidup dan kondisi kesehatanmu ke dalam <b>3 klaster risiko</b>,
                bandingkan profilmu dengan rata-rata klaster pada <b>grafik radar interaktif</b>, serta
                dapatkan saran umum gaya hidup sehat.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/2_Fitur_B.py", label="Buka Fitur B: Profil Faktor Risiko →", use_container_width=True)

df_shap, df_klaster = muat_ringkasan()
if df_shap is not None or df_klaster is not None:
    st.markdown("### Sekilas Temuan Data")
    v1, v2 = st.columns(2, gap="large")

    if df_shap is not None:
        with v1:
            top5 = df_shap.head(6).copy()
            top5["Atribut"] = top5["atribut"].map(lambda v: LABEL_ATRIBUT.get(v, v))
            fig_top = px.bar(
                top5.iloc[::-1],
                x="rata_rata_abs_shap",
                y="Atribut",
                orientation="h",
                color_discrete_sequence=["#D62839"],
                title="6 Faktor Paling Berpengaruh (Model Skrining)",
                labels={"rata_rata_abs_shap": "Rata-rata |SHAP|", "Atribut": ""},
            )
            st.plotly_chart(plotly_tema(fig_top, tinggi=320), use_container_width=True)

    if df_klaster is not None:
        with v2:
            dk = df_klaster.copy()
            dk["Klaster"] = dk["klaster"].apply(lambda k: f"Klaster {int(k)}")
            fig_kl = px.bar(
                dk,
                x="Klaster",
                y="persen_penyakit_jantung",
                color="Klaster",
                text="persen_penyakit_jantung",
                color_discrete_sequence=["#0284C7", "#DC2626", "#D97706"],
                title="Prevalensi Penyakit Jantung per Klaster Profil",
                labels={"persen_penyakit_jantung": "Persentase (%)", "Klaster": ""},
            )
            fig_kl.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            fig_kl.update_layout(showlegend=False, yaxis_range=[0, max(dk["persen_penyakit_jantung"]) * 1.2])
            st.plotly_chart(plotly_tema(fig_kl, tinggi=320), use_container_width=True)

st.markdown("### Cara Penggunaan")
s1, s2, s3 = st.columns(3, gap="medium")
with s1:
    st.markdown(
        """
        <div class="cc-card">
            <h3>1. Pilih Fitur</h3>
            <p>Gunakan tombol di atas atau menu di sebelah kiri untuk membuka <b>Fitur A</b> (skrining risiko) atau <b>Fitur B</b> (profil klaster).</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        """
        <div class="cc-card">
            <h3>2. Isi atau Pilih Contoh</h3>
            <p>Gunakan tombol <b>Isi Cepat Contoh</b> untuk mencoba langsung, atau masukkan data kesehatanmu sendiri secara jujur.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        """
        <div class="cc-card">
            <h3>3. Simulasi &amp; Pahami</h3>
            <p>Lihat skor indikasi, coba ubah kebiasaan pada <b>Simulator Perubahan</b>, dan konsultasikan ke dokter jika diperlukan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with st.expander("Pertanyaan Umum (FAQ)"):
    st.markdown(
        """
        - **Apakah hasil CardioCheck bisa dijadikan diagnosis?**
          Tidak. Model dilatih pada data survei kuesioner (BRFSS 2020) dan hanya berfungsi sebagai skrining awal serta edukasi faktor risiko.
        - **Apa bedanya Fitur A dan Fitur B?**
          **Fitur A** memprediksi indikasi risiko penyakit jantung secara individual dan menjelaskan faktor pendorongnya (SHAP). **Fitur B** mengelompokkan profil gaya hidupmu ke dalam 3 klaster tanpa menggunakan label penyakit jantung saat pembentukan klaster.
        - **Mengapa precision Fitur A sekitar 22%?**
          Model sengaja dioptimalkan untuk **recall tinggi (~81%)** agar kasus yang berisiko tidak banyak terlewat, sehingga konsekuensinya ada sebagian responden sehat yang ikut ditandai untuk pemeriksaan lanjut.
        """
    )
