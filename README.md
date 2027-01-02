# CardioCheck

An early screening aid for heart disease based on health survey data. This repository is the **deployment repository** that combines both features of the product into one Streamlit app.

Final project for the Data Mining course, Informatics Engineering, Universitas Dian Nuswantoro.

> CardioCheck is for research and education. It is not a diagnosis and does not replace an examination by a medical professional.

**Live app:** https://cardiocheck-app.streamlit.app (the app interface is in Indonesian)

If the app shows a "gone to sleep" message, click **Yes, get this app back up!** and wait a few minutes.

## Features

| Feature | What it does | Method | Developer |
|---|---|---|---|
| A: Heart disease status | Flags whether a profile resembles respondents who reported heart disease | Classification with LightGBM and undersampling | Bungalunna Nashuha Camelia (A11.2024.15611) |
| B: Risk factor profile | Places a person in a group with similar risk factors and shows general advice | Clustering with K-Medoids and Gower distance, k = 3 | Valencia Angela Permatasari (A11.2024.15537) |

The two features have separate pages and forms, so each can be used on its own.

## Model Performance

- **Feature A** (test set, 60,344 rows): recall 0.809, precision 0.218, F1 0.344, ROC-AUC 0.835. The low precision means many flagged people did not report heart disease.
- **Feature B:** silhouette 0.299 and Adjusted Rand Index 0.965. The clusters are stable but only weakly separated.

## Dataset

[Personal Key Indicators of Heart Disease](https://www.kaggle.com/datasets/kamilpytlak/personal-key-indicators-of-heart-disease) (Kaggle, derived from the 2020 BRFSS survey): 319,795 rows and 18 columns.

## Project Structure

```
app/                 Streamlit app (app.py is the entry point, pages/ holds the features)
data/raw/            dataset
src/                 data preparation and clustering code
models/              trained models
reports/             result tables and figures
requirements.txt     Python packages
packages.txt         system packages for Streamlit Community Cloud
```

Experiment notebooks are kept in each developer's feature repository. Feature A: https://github.com/bungalunnac/data_mining

## Run Locally

Use Python 3.13.

```
pip install -r requirements.txt
streamlit run app/app.py
```