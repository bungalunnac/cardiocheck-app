import streamlit as st

AGE = [
    "18-24", "25-29", "30-34", "35-39", "40-44", "45-49",
    "50-54", "55-59", "60-64", "65-69", "70-74", "75-79", "80 or older",
]
GEN = ["Poor", "Fair", "Good", "Very good", "Excellent"]

LABEL_YA = {"No": "Tidak", "Yes": "Ya"}
LABEL_SEX = {"Female": "Perempuan", "Male": "Laki-laki"}
LABEL_GEN = {
    "Poor": "Buruk",
    "Fair": "Cukup",
    "Good": "Baik",
    "Very good": "Sangat Baik",
    "Excellent": "Sangat Baik Sekali",
}
LABEL_DIABETIC = {
    "No": "Tidak",
    "No, borderline diabetes": "Ambang diabetes",
    "Yes": "Ya",
    "Yes (during pregnancy)": "Ya (saat hamil)",
}
LABEL_RACE = {
    "American Indian/Alaskan Native": "Indian Amerika / Penduduk Asli Alaska",
    "Asian": "Asia",
    "Black": "Kulit Hitam",
    "Hispanic": "Hispanik",
    "Other": "Lainnya",
    "White": "Kulit Putih",
}
LABEL_ATRIBUT = {
    "AgeCategory": "Kelompok Usia",
    "GenHealth": "Kesehatan Umum",
    "Sex": "Jenis Kelamin",
    "Smoking": "Riwayat Merokok",
    "Diabetic": "Diabetes",
    "Stroke": "Riwayat Stroke",
    "PhysicalHealth": "Hari Fisik Terganggu",
    "DiffWalking": "Sulit Berjalan",
    "KidneyDisease": "Penyakit Ginjal",
    "BMI": "Indeks Massa Tubuh (BMI)",
    "Race": "Ras / Etnis",
    "Asthma": "Asma",
    "SleepTime": "Jam Tidur",
    "AlcoholDrinking": "Konsumsi Alkohol Berat",
    "MentalHealth": "Hari Mental Terganggu",
    "SkinCancer": "Kanker Kulit",
    "PhysicalActivity": "Aktivitas Fisik",
}


def format_usia(v: str) -> str:
    return "80 tahun ke atas" if v == "80 or older" else f"{v} tahun"


def kategori_bmi(bmi: float) -> tuple[str, str]:
    if bmi < 18.5:
        return "Kurus", "#0284C7"
    if bmi < 25.0:
        return "Normal", "#16A34A"
    if bmi < 30.0:
        return "Gemuk (Overweight)", "#D97706"
    return "Obesitas", "#DC2626"


def terapkan_gaya():
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1220px;
        }
        .cc-hero {
            background: linear-gradient(135deg, #881337 0%, #D62839 55%, #FB7185 100%);
            color: #FFFFFF;
            padding: 1.75rem 2.1rem;
            border-radius: 18px;
            margin-bottom: 1.25rem;
            box-shadow: 0 12px 28px -12px rgba(214, 40, 57, 0.5);
        }
        .cc-hero h1 {
            margin: 0 0 0.35rem 0;
            font-size: 2.05rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .cc-hero p {
            margin: 0;
            font-size: 1rem;
            color: rgba(255, 255, 255, 0.94);
        }
        .cc-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.3rem 1.4rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            height: 100%;
        }
        .cc-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 24px -8px rgba(15, 23, 42, 0.12);
        }
        .cc-card h3 {
            margin-top: 0;
            margin-bottom: 0.45rem;
            font-size: 1.15rem;
            font-weight: 700;
            color: #0F172A;
        }
        .cc-card p {
            color: #475569;
            font-size: 0.94rem;
            line-height: 1.55;
            margin-bottom: 0.75rem;
        }
        .cc-badge {
            display: inline-block;
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            background: #FFE4E6;
            color: #BE123C;
            margin-bottom: 0.55rem;
        }
        .cc-badge-blue {
            background: #E0F2FE;
            color: #0369A1;
        }
        .cc-badge-amber {
            background: #FEF3C7;
            color: #B45309;
        }
        .cc-result-box {
            border-radius: 14px;
            padding: 1.25rem 1.4rem;
            border: 1px solid #E2E8F0;
            background: #FFFFFF;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }
        .cc-result-high {
            border-left: 6px solid #DC2626;
            background: #FEF2F2;
        }
        .cc-result-low {
            border-left: 6px solid #16A34A;
            background: #F0FDF4;
        }
        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 0.9rem 1.05rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
        }
        div[data-baseweb="tab-list"] {
            gap: 0.35rem;
            background: #F1F5F9;
            padding: 0.35rem;
            border-radius: 12px;
        }
        button[data-baseweb="tab"] {
            font-weight: 600;
            font-size: 0.92rem;
            border-radius: 9px;
            padding: 0.45rem 0.95rem;
            color: #475569;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background: #FFFFFF !important;
            color: #0F172A !important;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08);
        }
        .stButton > button, .stFormSubmitButton > button {
            border-radius: 10px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_info():
    with st.sidebar:
        st.markdown("### CardioCheck")
        st.caption("Skrining awal & pemetaan profil risiko penyakit jantung berbasis survei BRFSS 2020.")
        st.divider()
        st.info("Bukan alat diagnosis medis. Konsultasikan hasil dengan tenaga kesehatan.")


def plotly_tema(fig, tinggi: int | None = None):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=44, b=16),
        font=dict(family="sans-serif", color="#0F172A"),
    )
    if tinggi:
        fig.update_layout(height=tinggi)
    return fig
