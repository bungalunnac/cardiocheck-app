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


PRESETS_A = {
    "sehat": {
        "Sex": "Female", "AgeCategory": "25-29", "Race": "Asian", "tinggi": 162, "berat": 56,
        "GenHealth": "Very good", "PhysicalHealth": 0, "MentalHealth": 2, "SleepTime": 8,
        "Diabetic": "No", "Smoking": "No", "AlcoholDrinking": "No", "Stroke": "No",
        "DiffWalking": "No", "PhysicalActivity": "Yes", "Asthma": "No",
        "KidneyDisease": "No", "SkinCancer": "No",
    },
    "perokok": {
        "Sex": "Male", "AgeCategory": "45-49", "Race": "Asian", "tinggi": 170, "berat": 82,
        "GenHealth": "Fair", "PhysicalHealth": 5, "MentalHealth": 8, "SleepTime": 5,
        "Diabetic": "No, borderline diabetes", "Smoking": "Yes", "AlcoholDrinking": "Yes",
        "Stroke": "No", "DiffWalking": "No", "PhysicalActivity": "No", "Asthma": "No",
        "KidneyDisease": "No", "SkinCancer": "No",
    },
    "risiko_tinggi": {
        "Sex": "Male", "AgeCategory": "70-74", "Race": "White", "tinggi": 168, "berat": 90,
        "GenHealth": "Poor", "PhysicalHealth": 18, "MentalHealth": 6, "SleepTime": 6,
        "Diabetic": "Yes", "Smoking": "Yes", "AlcoholDrinking": "No", "Stroke": "Yes",
        "DiffWalking": "Yes", "PhysicalActivity": "No", "Asthma": "No",
        "KidneyDisease": "Yes", "SkinCancer": "No",
    },
}


def terapkan_preset_a(nama_preset: str):
    for k, v in PRESETS_A[nama_preset].items():
        st.session_state[f"fa_{k}"] = v


def inisialisasi_state_a():
    for k, v in PRESETS_A["sehat"].items():
        if f"fa_{k}" not in st.session_state:
            st.session_state[f"fa_{k}"] = v


inisialisasi_state_a()

st.markdown(
    """
    <div class="cc-hero">
        <h1>Fitur A: Skrining Penyakit Jantung</h1>
        <p>Klasifikasi indikasi risiko penyakit jantung menggunakan LightGBM, simulator perubahan gaya hidup, &amp; penjelasan SHAP.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_demo, tab_eda, tab_eval, tab_int, tab_dok = st.tabs(
    ["Demo Model", "Dashboard EDA", "Evaluasi Model", "Interpretasi (SHAP)", "Dokumentasi"]
)

df = muat_data()
KOLOM_FITUR = [c for c in df.columns if c != "HeartDisease"]

with tab_demo:
    model = muat_model()
    st.markdown("**Isi Cepat Contoh Profil** *(opsional, klik lalu sesuaikan di bawah)*:")
    p1, p2, p3 = st.columns(3)
    if p1.button("Contoh: Profil Sehat", use_container_width=True):
        terapkan_preset_a("sehat")
    if p2.button("Contoh: Perokok & Kurang Tidur", use_container_width=True):
        terapkan_preset_a("perokok")
    if p3.button("Contoh: Lansia Risiko Tinggi", use_container_width=True):
        terapkan_preset_a("risiko_tinggi")

    with st.form("isian"):
        k1, k2, k3 = st.columns(3, gap="large")
        x = {}

        with k1:
            st.markdown("#### Demografi & Fisik")
            x["Sex"] = st.selectbox("Jenis kelamin", ["Female", "Male"], format_func=LABEL_SEX.get, key="fa_Sex")
            x["AgeCategory"] = st.selectbox("Kelompok usia", AGE, format_func=format_usia, key="fa_AgeCategory")
            x["Race"] = st.selectbox(
                "Ras / etnis (kategori dataset)",
                sorted(df.Race.unique()),
                format_func=lambda v: LABEL_RACE.get(v, v),
                key="fa_Race",
            )
            tinggi = st.number_input("Tinggi badan (cm)", 100, 230, key="fa_tinggi")
            berat = st.number_input("Berat badan (kg)", 30, 250, key="fa_berat")

        with k2:
            st.markdown("#### Kesehatan Umum & Kebiasaan")
            x["GenHealth"] = st.selectbox(
                "Kesehatan umum (penilaian sendiri)",
                GEN,
                format_func=lambda v: LABEL_GEN.get(v, v),
                key="fa_GenHealth",
            )
            x["PhysicalHealth"] = st.slider("Hari kesehatan fisik terganggu (30 hari terakhir)", 0, 30, key="fa_PhysicalHealth")
            x["MentalHealth"] = st.slider("Hari kesehatan mental terganggu (30 hari terakhir)", 0, 30, key="fa_MentalHealth")
            x["SleepTime"] = st.slider("Rata-rata jam tidur per hari", 1, 24, key="fa_SleepTime")
            x["Diabetic"] = st.selectbox(
                "Riwayat diabetes",
                ["No", "No, borderline diabetes", "Yes", "Yes (during pregnancy)"],
                format_func=LABEL_DIABETIC.get,
                key="fa_Diabetic",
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
                x[kolom] = st.radio(label, ["No", "Yes"], format_func=LABEL_YA.get, horizontal=True, key=f"fa_{kolom}")

        kirim = st.form_submit_button("Periksa Risiko", type="primary", use_container_width=True)

    if kirim:
        x["BMI"] = berat / (tinggi / 100) ** 2
        st.session_state["fa_last_input"] = dict(x)
        st.session_state["fa_last_tinggi"] = tinggi
        st.session_state["fa_last_berat"] = berat

    if "fa_last_input" in st.session_state:
        x_now = dict(st.session_state["fa_last_input"])
        kat_bmi, _ = kategori_bmi(x_now["BMI"])
        data = pd.DataFrame([x_now])[KOLOM_FITUR]
        skor = float(model.predict_proba(data)[0, 1])
        persen_skor = skor * 100

        st.divider()
        st.subheader("Hasil Skrining")

        r1, r2 = st.columns([1.05, 1.35], gap="large")
        with r1:
            m1, m2 = st.columns(2)
            m1.metric("Skor Indikasi Model", f"{persen_skor:.1f}%", "Ambang: 50%")
            m2.metric("BMI Anda", f"{x_now['BMI']:.1f}", kat_bmi)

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

        st.divider()
        st.subheader("Simulator Perubahan Gaya Hidup (What-If)")
        st.caption("Ubah faktor gaya hidup di bawah ini secara langsung untuk melihat dampaknya terhadap skor model.")

        w1, w2, w3, w4 = st.columns(4)
        sim_smoking = w1.selectbox(
            "Status Merokok",
            ["No", "Yes"],
            index=0 if x_now["Smoking"] == "No" else 1,
            format_func=LABEL_YA.get,
            key="sim_smoke",
        )
        sim_activity = w2.selectbox(
            "Aktif Fisik (30 hari)",
            ["No", "Yes"],
            index=0 if x_now["PhysicalActivity"] == "No" else 1,
            format_func=LABEL_YA.get,
            key="sim_act",
        )
        sim_sleep = w3.slider("Jam Tidur / Hari", 1, 24, int(x_now["SleepTime"]), key="sim_sleep")
        sim_berat = w4.slider(
            "Berat Badan (kg)",
            35,
            200,
            int(st.session_state.get("fa_last_berat", 65)),
            key="sim_berat",
        )

        x_sim = dict(x_now)
        x_sim["Smoking"] = sim_smoking
        x_sim["PhysicalActivity"] = sim_activity
        x_sim["SleepTime"] = sim_sleep
        tinggi_m = st.session_state.get("fa_last_tinggi", 165) / 100
        x_sim["BMI"] = sim_berat / (tinggi_m ** 2)

        skor_sim = float(model.predict_proba(pd.DataFrame([x_sim])[KOLOM_FITUR])[0, 1]) * 100
        delta_sim = skor_sim - persen_skor

        sm1, sm2, sm3 = st.columns([1, 1, 1.5])
        sm1.metric("Skor Awal", f"{persen_skor:.1f}%")
        sm2.metric(
            "Skor Simulasi",
            f"{skor_sim:.1f}%",
            f"{delta_sim:+.1f}% poin",
            delta_color="inverse",
        )
        with sm3:
            df_cmp = pd.DataFrame(
                {"Kondisi": ["Awal", "Simulasi"], "Skor (%)": [persen_skor, skor_sim]}
            )
            fig_cmp = px.bar(
                df_cmp,
                x="Skor (%)",
                y="Kondisi",
                orientation="h",
                color="Kondisi",
                color_discrete_map={"Awal": "#64748B", "Simulasi": "#D62839"},
                range_x=[0, 100],
            )
            fig_cmp.update_layout(showlegend=False, yaxis_title="")
            st.plotly_chart(plotly_tema(fig_cmp, tinggi=150), use_container_width=True)

with tab_eda:
    st.markdown("#### Filter Eksplorasi Data")
    f1, f2 = st.columns(2)
    pilih_sex = f1.multiselect(
        "Filter Jenis Kelamin",
        ["Female", "Male"],
        default=["Female", "Male"],
        format_func=LABEL_SEX.get,
    )
    pilih_usia = f2.multiselect(
        "Filter Kelompok Usia",
        AGE,
        default=AGE,
        format_func=format_usia,
    )

    df_eda = df[df["Sex"].isin(pilih_sex or ["Female", "Male"]) & df["AgeCategory"].isin(pilih_usia or AGE)]

    a, b, c = st.columns(3)
    a.metric("Responden Terfilter", f"{len(df_eda):,}", f"dari {len(df):,} total")
    b.metric("Proporsi Penyakit Jantung", f"{(df_eda.HeartDisease == 'Yes').mean():.2%}", "Pada data terfilter")
    c.metric("Rata-rata BMI", f"{df_eda['BMI'].mean():.1f}", "Indeks Massa Tubuh")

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
        t = df_eda.assign(persen=(df_eda.HeartDisease == "Yes") * 100).groupby(kat)["persen"].mean().reset_index()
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
        h = df_eda.groupby(["HeartDisease", num]).size().rename("jumlah").reset_index()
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

    ef1, ef2 = st.columns(2)
    m = ef1.selectbox(
        "Metrik perbandingan",
        [c for c in ["recall", "precision", "f1", "pr_auc", "roc_auc", "balanced_acc", "akurasi"] if c in uji],
    )
    skenario_pilih = ef2.multiselect(
        "Filter skenario",
        uji["skenario"].unique().tolist(),
        default=uji["skenario"].unique().tolist(),
    )
    uji_f = uji[uji["skenario"].isin(skenario_pilih or uji["skenario"].unique().tolist())]

    ev1, ev2 = st.columns(2, gap="large")
    with ev1:
        fig_eval = px.bar(
            uji_f,
            x="model",
            y=m,
            color="skenario",
            barmode="group",
            title=f"Perbandingan Metrik: {m.upper()}",
        )
        st.plotly_chart(plotly_tema(fig_eval, tinggi=390), use_container_width=True)
    with ev2:
        fig_trade = px.scatter(
            uji_f,
            x="recall",
            y="precision",
            color="model",
            symbol="skenario",
            size="f1",
            hover_data=["roc_auc", "balanced_acc"],
            title="Trade-off Recall vs Precision (Ukuran = F1)",
        )
        st.plotly_chart(plotly_tema(fig_trade, tinggi=390), use_container_width=True)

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
                <h3>Dataset &amp; Preprocessing</h3>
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
                <h3>Cara Pakai &amp; Keterbatasan</h3>
                <p><b>Cara pakai:</b> buka tab <i>Demo Model</i>, pilih contoh atau isi kuesioner, tekan <i>Periksa Risiko</i>, lalu eksplorasi dampaknya pada simulator <i>What-If</i>.</p>
                <p><b>Keterbatasan:</b> data berasal dari laporan mandiri (<i>self-reported</i>), targetnya penyakit yang sudah tercatat (bukan prediksi masa depan), presisi masih rendah (banyak <i>false positive</i>), dan belum divalidasi secara klinis pada populasi Indonesia.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
