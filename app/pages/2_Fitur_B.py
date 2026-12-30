import sys
from pathlib import Path
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="CardioCheck | Fitur B", layout="wide")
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

st.title("Fitur B: Profil Faktor Risiko")
tab_profil, tab_cek, tab_eval, tab_dok = st.tabs(["Profil Klaster", "Cek Profil", "Evaluasi", "Dokumentasi"])
profil = pd.read_csv(wajib("profil_klaster_b.csv"))

with tab_profil:
    st.dataframe(profil.set_index("klaster").T)
    pilihan = st.selectbox("Bandingkan antar klaster", [c for c in profil.columns if c != "klaster"],
                           index=len(profil.columns) - 2)
    st.plotly_chart(px.bar(profil.assign(klaster=profil.klaster.astype(str)), x="klaster", y=pilihan))
    st.image(str(wajib("profil_b.png")))
    st.image(str(wajib("sebaran_b.png")))

with tab_cek:
    ya = {"No": "Tidak", "Yes": "Ya"}
    with st.form("isian_b"):
        k1, k2, k3 = st.columns(3)
        x = {}
        x["AgeCategory"] = k1.selectbox("Kelompok usia", AGE, index=5)
        tinggi = k1.number_input("Tinggi badan (cm)", 100, 230, 165)
        berat = k1.number_input("Berat badan (kg)", 30, 250, 65)
        x["GenHealth"] = k1.selectbox("Kesehatan umum", GEN, index=2)
        x["SleepTime"] = k2.slider("Jam tidur per hari", 1, 24, 7)
        x["PhysicalHealth"] = k2.slider("Hari kesehatan fisik terganggu (30 hari)", 0, 30, 0)
        x["MentalHealth"] = k2.slider("Hari kesehatan mental terganggu (30 hari)", 0, 30, 0)
        for kolom, label in [("Smoking", "Pernah merokok minimal 100 batang"), ("AlcoholDrinking", "Peminum alkohol berat"),
                             ("PhysicalActivity", "Aktif fisik 30 hari terakhir"), ("Diabetic", "Diabetes"),
                             ("Stroke", "Pernah stroke"), ("DiffWalking", "Sulit berjalan"),
                             ("KidneyDisease", "Penyakit ginjal"), ("Asthma", "Asma")]:
            x[kolom] = k3.radio(label, ["No", "Yes"], format_func=ya.get, horizontal=True)
        kirim = st.form_submit_button("Lihat profil")
    if kirim:
        x["BMI"] = berat / (tinggi / 100) ** 2
        k = int(tetapkan(pd.DataFrame([x]), joblib.load(wajib("model_b.pkl")))[0]) + 1
        baris = profil[profil.klaster == k].iloc[0]
        st.success(f"Profilmu paling mirip dengan Klaster {k}.")
        st.write(f"Di kelompok ini, {baris.persen_penyakit_jantung:.1f}% responden survei melaporkan penyakit jantung. "
                 "Angka ini gambaran kelompok, bukan peluang pribadimu.")
        saran = []
        if x["Smoking"] == "Yes": saran.append("Kalau masih merokok, pertimbangkan berhenti dan cari dukungan berhenti merokok.")
        if x["PhysicalActivity"] == "No": saran.append("Mulai aktivitas fisik ringan secara rutin, sesuai kemampuan.")
        if x["SleepTime"] < 7: saran.append("Usahakan tidur lebih cukup, umumnya minimal 7 jam untuk orang dewasa.")
        if x["AlcoholDrinking"] == "Yes": saran.append("Kurangi konsumsi alkohol.")
        if x["BMI"] >= 25: saran.append("Diskusikan berat badan yang sehat dengan tenaga kesehatan.")
        if "Yes" in (x["Diabetic"], x["Stroke"], x["KidneyDisease"]):
            saran.append("Lakukan kontrol rutin untuk kondisi yang sudah ada.")
        st.subheader("Saran umum")
        for s in saran or ["Pertahankan kebiasaan sehat dan lakukan pemeriksaan berkala."]:
            st.write("- " + s)
        st.caption("Saran umum gaya hidup, bukan nasihat medis.")

with tab_eval:
    ev = pd.read_csv(wajib("evaluasi_klaster_b.csv"))
    st.dataframe(ev, hide_index=True)
    for m in ["silhouette", "stabilitas_ari"]:
        st.plotly_chart(px.line(ev, x="k", y=m, color="metode", markers=True))

with tab_dok:
    st.markdown("""
**Dataset:** Personal Key Indicators of Heart Disease (BRFSS 2020), sama dengan Fitur A.

**Metode:** K-Prototypes dan K-Medoids dengan jarak Gower, k = 2 sampai 6. Status penyakit jantung tidak
dipakai untuk membentuk klaster, hanya untuk menggambarkan klaster yang sudah terbentuk.

**Keterbatasan:** klaster dibentuk dari sampel data, batas antar klaster tidak tegas, dan data berasal dari
laporan responden sendiri.
""")
