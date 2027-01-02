import streamlit as st
from ui import sidebar_info, terapkan_gaya

st.set_page_config(page_title="CardioCheck", page_icon="❤️", layout="wide")
terapkan_gaya()
sidebar_info()

st.markdown(
    """
    <div class="cc-hero">
        <h1>CardioCheck</h1>
        <p>Alat bantu skrining awal risiko penyakit jantung & pemetaan profil faktor risiko berbasis kuesioner kesehatan.</p>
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
                <b>skor probabilitas</b>, penjelasan faktor paling berpengaruh (<b>SHAP</b>),
                dashboard eksplorasi data, dan perbandingan performa model.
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
                lihat gambaran prevalensi penyakit jantung pada kelompok serupa, serta dapatkan saran umum gaya hidup sehat.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/2_Fitur_B.py", label="Buka Fitur B: Profil Faktor Risiko →", use_container_width=True)

st.markdown("### Cara Penggunaan")
s1, s2, s3 = st.columns(3)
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
            <h3>2. Isi Kuesioner</h3>
            <p>Masukkan data usia, tinggi &amp; berat badan, kebiasaan tidur/merokok, serta riwayat kondisi kesehatan secara jujur.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        """
        <div class="cc-card">
            <h3>3. Pahami Hasil</h3>
            <p>Lihat skor indikasi, faktor yang paling berkontribusi, dan saran gaya hidup. Jika ragu atau berisiko, konsultasikan ke tenaga kesehatan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
