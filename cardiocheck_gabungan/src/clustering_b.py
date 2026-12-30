import numpy as np
import pandas as pd

AGE = ["18-24","25-29","30-34","35-39","40-44","45-49","50-54","55-59","60-64","65-69","70-74","75-79","80 or older"]
GEN = ["Poor","Fair","Good","Very good","Excellent"]
NUM = ["BMI", "SleepTime", "PhysicalHealth", "MentalHealth", "AgeCategory", "GenHealth"]
CAT = ["Smoking", "AlcoholDrinking", "PhysicalActivity", "Diabetic", "Stroke", "DiffWalking", "KidneyDisease", "Asthma"]

def angka(df):
    """Atribut numerik dan ordinal sebagai angka."""
    d = df[NUM].copy()
    d["AgeCategory"] = d["AgeCategory"].map({v: i for i, v in enumerate(AGE)})
    d["GenHealth"] = d["GenHealth"].map({v: i for i, v in enumerate(GEN)})
    return d.to_numpy(dtype=np.float32)

def biner(df):
    """Atribut kategorikal menjadi 0/1 (Diabetic: hanya "Yes" yang dihitung 1)."""
    return (df[CAT] == "Yes").to_numpy(dtype=np.int8)

def fit_skala(df):
    A = angka(df)
    lo, hi = np.percentile(A, 1, axis=0), np.percentile(A, 99, axis=0)
    hi = np.where(hi > lo, hi, lo + 1)
    Z = np.clip(A, lo, hi)
    return {"lo": lo, "hi": hi, "mean": Z.mean(0), "std": Z.std(0) + 1e-9}

def siapkan(df, s, metode):
    Z = np.clip(angka(df), s["lo"], s["hi"])
    if metode == "gower":
        N = (Z - s["lo"]) / (s["hi"] - s["lo"])
    else:
        N = (Z - s["mean"]) / s["std"]
    return N.astype(np.float32), biner(df)

def jarak(N, C, pN, pC, metode, gamma=0.5):
    """Jarak setiap baris ke setiap pusat klaster."""
    D = np.empty((len(N), len(pN)), dtype=np.float32)
    for j in range(len(pN)):
        beda = (C != pC[j]).sum(1)
        if metode == "gower":
            D[:, j] = (np.abs(N - pN[j]).sum(1) + beda) / (N.shape[1] + C.shape[1])
        else:
            D[:, j] = ((N - pN[j]) ** 2).sum(1) + gamma * beda
    return D

def awal(N, C, k, metode, rng):
    """Pusat awal ala k-means++."""
    idx = [int(rng.integers(len(N)))]
    for _ in range(k - 1):
        d = jarak(N, C, N[idx], C[idx], metode).min(1).astype(float)
        if metode == "gower":
            d = d ** 2
        idx.append(int(rng.choice(len(N), p=d / d.sum())))
    return idx

def k_prototypes(N, C, k, seed=42, n_init=5, max_iter=50, gamma=0.5):
    rng = np.random.default_rng(seed)
    terbaik = None
    for _ in range(n_init):
        idx = awal(N, C, k, "proto", rng)
        pN, pC = N[idx].copy(), C[idx].copy()
        label = None
        for _ in range(max_iter):
            D = jarak(N, C, pN, pC, "proto", gamma)
            baru = D.argmin(1)
            if label is not None and (baru == label).all():
                break
            label = baru
            for j in range(k):
                m = label == j
                if m.any():
                    pN[j] = N[m].mean(0)                               # rata-rata
                    pC[j] = (C[m].mean(0) > 0.5).astype(np.int8)       # modus
        biaya = float(D.min(1).sum())
        if terbaik is None or biaya < terbaik[0]:
            terbaik = (biaya, pN.copy(), pC.copy(), D.argmin(1))
    return terbaik[1], terbaik[2], terbaik[3]

def matriks_gower(N, C):
    n, p = len(N), N.shape[1] + C.shape[1]
    D = np.zeros((n, n), dtype=np.float32)
    for f in range(N.shape[1]):
        D += np.abs(N[:, f, None] - N[None, :, f])
    for f in range(C.shape[1]):
        D += (C[:, f, None] != C[None, :, f])
    D /= p
    return D

def k_medoids(D, k, seed=42, n_init=5, max_iter=50):
    """K-Medoids metode alternating pada matriks jarak."""
    rng = np.random.default_rng(seed)
    terbaik = None
    for _ in range(n_init):
        idx = [int(rng.integers(len(D)))]
        for _ in range(k - 1):
            d = D[:, idx].min(1).astype(float) ** 2
            idx.append(int(rng.choice(len(D), p=d / d.sum())))
        med = np.array(idx)
        for _ in range(max_iter):
            label = D[:, med].argmin(1)
            baru = med.copy()
            for j in range(k):
                anggota = np.where(label == j)[0]
                if len(anggota):
                    baru[j] = anggota[D[np.ix_(anggota, anggota)].sum(1).argmin()]
            if (baru == med).all():
                break
            med = baru
        biaya = float(D[:, med].min(1).sum())
        if terbaik is None or biaya < terbaik[0]:
            terbaik = (biaya, med.copy())
    return terbaik[1], D[:, terbaik[1]].argmin(1)

def tetapkan(df, model):
    """Menentukan klaster untuk data baru."""
    N, C = siapkan(df, model["skala"], model["metode"])
    hasil = [jarak(N[i:i+20000], C[i:i+20000], model["pN"], model["pC"], model["metode"]).argmin(1)
             for i in range(0, len(N), 20000)]
    return np.concatenate(hasil)
