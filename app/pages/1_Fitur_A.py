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
    AGE,
    GEN,
    LABEL_ATRIBUT,
    LABEL_DIABETIC,
    LABEL_GEN,
    LABEL_RACE,
    LABEL_SEX,
    LABEL_YA,
    format_usia,
    kategori_bmi,
    plotly_tema,
    sidebar_info,
    terapkan_gaya,
)

st.set_page_config(page_title="CardioCheck | Fitur A", page_icon="❤️", layout="wide")
terapkan_gaya()
sidebar_info()

ROOT = Path(__file__).resolve().parents[2]


def cari(nama):
    hasil = [p for p in ROOT.rglob(nama) if "arsip" not in str(p).lower()]
    hasil.sort(key=lambda p: "fitur_a" not in str(p).lower())
    return hasil[0] if hasil else None


def wajib(nama):
    p = cari(nama)
    if p is None:
        st.error(f"File {nama} tidak ditemukan di repo.")
        st.stop()
    return p


@st.cache_resource
def muat_model():
    sys.path.insert(0, str(wajib("data_preprocessing.py").parent))
    return joblib.load(wajib("best_model.pkl"))


@st.cache_data
def muat_data():
    return pd.read_csv(wajib("heart_2020_cleaned.csv")).drop_duplicates()


def gambar(nama, caption=None):
    p = cari(nama)
    if p:
        st.image(str(p), caption=caption, use_container_width=True)
    else:
        st.info(f"{nama} belum ada di repo.")


st.markdown(
    """
    <div class="cc-hero">
        <h1>Fitur A: Skrining Penyakit Jantung</h1>
        <p>Klasifikasi indikasi risiko penyakit jantung menggunakan LightGBM beserta penjelasan faktor risiko (SHAP).</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_demo, tab_eda, tab_eval, tab_int, tab_dok = st.tabs(
    ["Demo Model", "Dashboard EDA", "Evaluasi Model", "Interpretasi (SHAP)", "Dokumentasi"]
)

df = muat_data()

with tab_demo:
    model = muat_model()
    st.caption("Isi kuesioner singkat di bawah ini, lalu klik **Periksa Risiko** untuk melihat hasil skrining dan faktor yang paling memengaruhinya.")

    with st.form("isian"):
        k1, k2, k3 = st.columns(3, gap="large")
        x = {}

        with k1:
            st.markdown("#### Demografi & Fisik")
            x["Sex"] = st.selectbox("Jenis kelamin", ["Female", "Male"], format_func=LABEL_SEX.get)
            x["AgeCategory"] = st.selectbox("Kelompok usia", AGE, index=5, format_func=format_usia)
            x["Race"] = st.selectbox(
                "Ras / etnis (kategori dataset)",
                sorted(df.Race.unique()),
                format_func=lambda v: LABEL_RACE.get(v, v),
            )
            tinggi = st.number_input("Tinggi badan (cm)", 100, 230, 165)
            berat = st.number_input("Berat badan (kg)", 30, 250, 65)

        with k2:
            st.markdown("#### Kesehatan Umum & Kebiasaan")
            x["GenHealth"] = st.selectbox(
                "Kesehatan umum (penilaian sendiri)",
                GEN,
                index=2,
                format_func=lambda v: LABEL_GEN.get(v, v),
            )
            x["PhysicalHealth"] = st.slider("Hari kesehatan fisik terganggu (30 hari terakhir)", 0, 30, 0)
            x["MentalHealth"] = st.slider("Hari kesehatan mental terganggu (30 hari terakhir)", 0, 30, 0)
            x["SleepTime"] = st.slider("Rata-rata jam tidur per hari", 1, 24, 7)
            x["Diabetic"] = st.selectbox(
                "Riwayat diabetes",
                ["No", "No, borderline diabetes", "Yes", "Yes (during pregnancy)"],
                format_func=LABEL_DIABETIC.get,
            )

        with k3:
            st.markdown("#### Riwayat Kondisi & Gaya Hidup")
            for kolom, label in [
                ("Smoking", "Pernah merokok minimal 100 batang"),
                ("AlcoholDrinking", "Peminum alkohol berat"),
                ("Stroke", "Pernah stroke"),
                ("DiffWalking", "Sulit berjalan atau naik tangga"),
                ("PhysicalActivity", "Aktif fisik 30 hari terakhir"),
                ("Asthma", "Asma"),
                ("KidneyDisease", "Penyakit ginjal"),
                ("SkinCancer", "Kanker kulit"),
            ]:
                x[kolom] = st.radio(label, ["No", "Yes"], format_func=LABEL_YA.get, horizontal=True)

        kirim = st.form_submit_button("Periksa Risiko", type="primary", use_container_width=True)

    if kirim:
        x["BMI"] = berat / (tinggi / 100) ** 2
        kat_bmi, _ = kategori_bmi(x["BMI"])
        data = pd.DataFrame([x])[[c for c in df.columns if c != "HeartDisease"]]
        skor = float(model.predict_proba(data)[0, 1])
        persen_skor = skor * 100

        st.divider()
        st.subheader("Hasil Skrining")

        r1, r2 = st.columns([1.05, 1.35], gap="large")
        with r1:
            m1, m2 = st.columns(2)
            m1.metric("Skor Indikasi Model", f"{persen_skor:.1f}%", "Ambang: 50%")
            m2.metric("BMI Anda", f"{x['BMI']:.1f}", kat_bmi)

            if skor >= 0.5:
                st.markdown(
                    """
                    <div class="cc-result-box cc-result-high">
                        <h4 style="margin:0 0 0.35rem 0; color:#991B1B;">Terindikasi Berisiko</h4>
                        <p style="margin:0; color:#7F1D1D;">
                            Skor model melewati ambang skrining (50%). Sebaiknya jadwalkan pemeriksaan dengan dokter atau tenaga kesehatan.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div class="cc-result-box cc-result-low">
                        <h4 style="margin:0 0 0.35rem 0; color:#166534;">Tidak Terindikasi Berisiko</h4>
                        <p style="margin:0; color:#14532D;">
                            Skor model berada di bawah ambang skrining (50%). Tetap jaga pola hidup sehat—hasil ini bukan jaminan bebas penyakit.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=persen_skor,
                    number={"suffix": "%", "font": {"size": 34}},
                    title={"text": "Tingkat Indikasi Risiko", "font": {"size": 15}},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#DC2626" if skor >= 0.5 else "#16A34A"},
                        "steps": [
                            {"range": [0, 50], "color": "#DCFCE7"},
                            {"range": [50, 100], "color": "#FEE2E2"},
                        ],
                        "threshold": {
                            "line": {"color": "#0F172A", "width": 3},
                            "thickness": 0.75,
                            "value": 50,
                        },
                    },
                )
            )
            st.plotly_chart(plotly_tema(gauge, tinggi=260), use_container_width=True)
            st.caption("Pada data uji, model menemukan sekitar 81% kasus sakit, dan sekitar 22% yang ditandai memang tercatat sakit.")

        with r2:
            # nilai SHAP dihitung dengan TreeSHAP bawaan LightGBM
            B = model[:-1].transform(data)
            kontrib = model[-1].booster_.predict(B, pred_contrib=True)[0][:-1]
            nama = [n.split("__", 1)[1] for n in model.named_steps["pre"].get_feature_names_out()]
            asal = [n.split("_")[0] if n.startswith(("Sex_", "Race_", "Diabetic_")) else n for n in nama]
            s = pd.Series(kontrib, index=asal).groupby(level=0).sum()
            s = s.reindex(s.abs().sort_values().index).tail(8)

            df_shap = pd.DataFrame(
                {
                    "Atribut": [LABEL_ATRIBUT.get(k, k) for k in s.index],
                    "Kontribusi": s.values,
                    "Arah": ["Menaikkan risiko" if v > 0 else "Menurunkan risiko" for v in s.values],
                }
            )
            fig_shap = px.bar(
                df_shap,
                x="Kontribusi",
                y="Atribut",
                color="Arah",
                orientation="h",
                color_discrete_map={"Menaikkan risiko": "#DC2626", "Menurunkan risiko": "#0284C7"},
                title="8 Faktor yang Paling Memengaruhi Hasil Anda (SHAP)",
            )
            fig_shap.update_layout(legend_title_text="", yaxis_title="", xaxis_title="Kontribusi terhadap skor risiko")
            st.plotly_chart(plotly_tema(fig_shap, tinggi=410), use_container_width=True)

with tab_eda:
    a, b, c = st.columns(3)
    a.metric("Responden Unik", f"{len(df):,}", "Setelah hapus duplikat")
    b.metric("Jumlah Atribut", df.shape[1] - 1, "Prediktor kesehatan")
    c.metric("Proporsi Penyakit Jantung", f"{(df.HeartDisease == 'Yes').mean():.2%}", "Kelas positif")

    st.divider()
    col_eda1, col_eda2 = st.columns(2, gap="large")

    with col_eda1:
        kat = st.selectbox(
            "Persentase penyakit jantung menurut kategori",
            [k for k in df.select_dtypes(exclude="number").columns if k != "HeartDisease"],
            index=0,
            format_func=lambda v: LABEL_ATRIBUT.get(v, v),
        )
        urut = {"AgeCategory": AGE, "GenHealth": GEN}.get(kat)
        t = df.assign(persen=(df.HeartDisease == "Yes") * 100).groupby(kat)["persen"].mean().reset_index()
        fig_kat = px.bar(
            t,
            x=kat,
            y="persen",
            category_orders={kat: urut} if urut else None,
            color_discrete_sequence=["#D62839"],
            title=f"Prevalensi Penyakit Jantung per {LABEL_ATRIBUT.get(kat, kat)}",
            labels={"persen": "Persentase (%)", kat: LABEL_ATRIBUT.get(kat, kat)},
        )
        st.plotly_chart(plotly_tema(fig_kat, tinggi=400), use_container_width=True)

    with col_eda2:
        num = st.selectbox(
            "Distribusi atribut numerik",
            ["BMI", "PhysicalHealth", "MentalHealth", "SleepTime"],
            format_func=lambda v: LABEL_ATRIBUT.get(v, v),
        )
        h = df.groupby(["HeartDisease", num]).size().rename("jumlah").reset_index()
        h["persen"] = h["jumlah"] / h.groupby("HeartDisease")["jumlah"].transform("sum") * 100
        h["Status"] = h["HeartDisease"].map({"Yes": "Penyakit Jantung", "No": "Tidak"})
        fig_num = px.histogram(
            h,
            x=num,
            y="persen",
            color="Status",
            nbins=40,
            histfunc="sum",
            barmode="overlay",
            color_discrete_map={"Penyakit Jantung": "#DC2626", "Tidak": "#64748B"},
            title=f"Distribusi {LABEL_ATRIBUT.get(num, num)} per Kelas",
            labels={"persen": "Persentase dalam kelas (%)", num: LABEL_ATRIBUT.get(num, num)},
        )
        st.plotly_chart(plotly_tema(fig_num, tinggi=400), use_container_width=True)

    st.caption("Persentase dihitung di dalam tiap kelas. Hubungan bersifat asosiasi statistik, bukan sebab-akibat.")

with tab_eval:
    uji = pd.read_csv(cari("hasil_uji_balanced.csv") or wajib("hasil_uji.csv"))
    final_row = uji[(uji["model"] == "LGBM") & (uji["skenario"] == "S3 undersampling")]

    st.info("Model final yang dipilih adalah **LightGBM + Undersampling (S3)** karena memprioritaskan *recall* agar kasus berisiko tidak banyak terlewat.")
    if not final_row.empty:
        r = final_row.iloc[0]
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Recall", f"{r['recall']:.1%}")
        e2.metric("Precision", f"{r['precision']:.1%}")
        e3.metric("ROC-AUC", f"{r['roc_auc']:.3f}")
        e4.metric("Balanced Accuracy", f"{r['balanced_acc']:.1%}")

    m = st.selectbox(
        "Bandingkan metrik antar model & skenario",
        [c for c in ["recall", "precision", "f1", "pr_auc", "roc_auc", "balanced_acc", "akurasi"] if c in uji],
    )
    fig_eval = px.bar(
        uji,
        x="model",
        y=m,
        color="skenario",
        barmode="group",
        title=f"Perbandingan Metrik: {m.upper()}",
    )
    st.plotly_chart(plotly_tema(fig_eval, tinggi=420), use_container_width=True)

    g1, g2 = st.columns(2, gap="large")
    with g1:
        gambar("kurva_roc_pr.png", caption="Kurva ROC & Precision-Recall")
    with g2:
        gambar("confusion_matrix.png", caption="Confusion Matrix Model")

    with st.expander("Lihat Tabel Lengkap Hasil Evaluasi, Cross-Validation & Ablasi GenHealth"):
        st.subheader("Data Uji")
        st.dataframe(uji, hide_index=True, use_container_width=True)
        st.subheader("Validasi Silang (Cross-Validation)")
        st.dataframe(pd.read_csv(wajib("hasil_cv.csv")), hide_index=True, use_container_width=True)
        st.subheader("Eksperimen Tanpa GenHealth")
        st.dataframe(pd.read_csv(wajib("hasil_ablasi_genhealth.csv")), hide_index=True, use_container_width=True)

with tab_int:
    imp = pd.read_csv(wajib("shap_importance.csv")).copy()
    imp["Atribut"] = imp["atribut"].map(lambda v: LABEL_ATRIBUT.get(v, v))
    fig_imp = px.bar(
        imp.iloc[::-1],
        x="rata_rata_abs_shap",
        y="Atribut",
        orientation="h",
        color_discrete_sequence=["#D62839"],
        title="Rata-rata Pengaruh Global Atribut (SHAP Importance)",
        labels={"rata_rata_abs_shap": "Rata-rata |SHAP|", "Atribut": ""},
    )
    st.plotly_chart(plotly_tema(fig_imp, tinggi=520), use_container_width=True)

    st.markdown(
        """
        - **Kelompok Usia** memiliki pengaruh terbesar, disusul **Kesehatan Umum**, **Jenis Kelamin**, **Merokok**, dan **Diabetes**.
        - **GenHealth** merupakan penilaian subjektif responden dan dapat mencerminkan kondisi penyakit yang sudah ada.
        - Nilai SHAP menjelaskan bagaimana model mengambil keputusan, bukan hubungan sebab-akibat medis.
        """
    )

    s1, s2 = st.columns(2, gap="large")
    with s1:
        gambar("shap_beeswarm.png", caption="SHAP Beeswarm Plot")
    with s2:
        gambar("shap_waterfall.png", caption="Contoh SHAP Waterfall Plot")

    st.divider()
    st.subheader("Perbandingan Interpretabilitas Model Lain")
    p1, p2 = st.columns(2, gap="large")
    with p1:
        st.markdown("**Decision Tree:** aturan *if-then* yang dapat dibaca langsung.")
        gambar("dt_pohon.png")
        if cari("dt_aturan.txt"):
            with st.expander("Lihat aturan Decision Tree dalam teks"):
                st.code(cari("dt_aturan.txt").read_text(), language=None)
    with p2:
        st.markdown("**Naive Bayes:** rasio peluang tiap nilai atribut antara kelompok sakit dan tidak sakit.")
        gambar("nb_rasio.png")
        st.markdown("**KNN:** tidak memiliki aturan global; penjelasan berbasis tetangga terdekat.")
        if cari("knn_contoh.txt"):
            with st.expander("Lihat contoh penjelasan KNN"):
                st.code(cari("knn_contoh.txt").read_text(), language=None)

with tab_dok:
    d1, d2 = st.columns(2, gap="large")
    with d1:
        st.markdown(
            """
            <div class="cc-card">
                <h3>Dataset & Preprocessing</h3>
                <p><b>Dataset:</b> Personal Key Indicators of Heart Disease (Pytlak, Kaggle), turunan survei BRFSS 2020 CDC.</p>
                <p><b>Pipeline:</b> penghapusan duplikat, <i>clipping</i> BMI dan SleepTime (persentil 1 &amp; 99 data latih), encoding fitur ordinal/nominal, standardisasi, split 80/20 stratified, dan perbandingan KNN, Decision Tree, Naive Bayes, serta LightGBM.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with d2:
        st.markdown(
            """
            <div class="cc-card">
                <h3>Cara Pakai & Keterbatasan</h3>
                <p><b>Cara pakai:</b> buka tab <i>Demo Model</i>, isi kuesioner sesuai kondisi saat ini, lalu tekan <i>Periksa Risiko</i>.</p>
                <p><b>Keterbatasan:</b> data berasal dari laporan mandiri (<i>self-reported</i>), targetnya penyakit yang sudah tercatat (bukan prediksi masa depan), presisi masih rendah (banyak <i>false positive</i>), dan belum divalidasi secara klinis pada populasi Indonesia.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
