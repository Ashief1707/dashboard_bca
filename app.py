import datetime
import os
import re
from statistics import NormalDist

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="BCA SLA Monitoring", page_icon="📊", layout="wide")

JUDUL = "Bank Central Asia (BCA)"   # nama di sidebar
JUDUL_PENDEK = "BCA"                # nama singkat (navbar HP)
SUBJUDUL = "SLA Monitoring"         # teks kecil di bawah nama
LOGO = "logo.png"                   # file logo, taruh satu folder dengan app.py

# tema kaca (glassmorphism ala iOS)
TERANG = dict(bg="#FFFFFF", kaca="#FFFFFF", kaca_kuat="#FFFFFF",
              garis="rgba(15,23,42,0.08)", border="rgba(15,23,42,0.07)", text="#0F172A", muted="#5B6474",
              grid="rgba(15,23,42,0.07)", aktif="rgba(37,99,235,0.12)", aksen="#2563EB",
              bayang="rgba(15,23,42,0.06)", blob1="rgba(59,130,246,0.45)", blob2="rgba(147,197,253,0.60)",
              blob3="rgba(37,99,235,0.30)", blob4="rgba(191,219,254,0.70)", ikon="rgba(37,99,235,0.12)",
              kilau="rgba(255,255,255,0.22)", kilau_tepi="rgba(255,255,255,0.55)")
GELAP = dict(bg="#0B1220", kaca="#111A2E", kaca_kuat="#16213A",
             garis="rgba(255,255,255,0.09)", border="rgba(255,255,255,0.08)", text="#E8ECF4", muted="#9AA6BC",
             grid="rgba(255,255,255,0.07)", aktif="rgba(96,165,250,0.16)", aksen="#60A5FA",
             bayang="rgba(0,0,0,0.40)", blob1="rgba(37,99,235,0.55)", blob2="rgba(59,130,246,0.35)",
             blob3="rgba(29,78,216,0.45)", blob4="rgba(96,165,250,0.25)", ikon="rgba(96,165,250,0.16)",
             kilau="rgba(255,255,255,0.05)", kilau_tepi="rgba(255,255,255,0.12)")

# tema dibaca dari toggle dark mode (widget-nya dibuat di atas judul halaman, lihat judul_halaman)
gelap = st.session_state.get("gelap", False)
T = GELAP if gelap else TERANG

st.markdown(f"""<style>
:root {{{"".join(f"--{k}:{v};" for k, v in T.items())}}}
@media (max-width: 640px) {{ [data-testid="stHeader"]::before {{content:"{JUDUL_PENDEK}";}} }}
{'[data-testid="stDataFrame"] {filter:invert(.9) hue-rotate(180deg);}' if gelap else ''}
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp h1, .stApp div.card, .stApp button, .stApp input {
 font-family:-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'Segoe UI', sans-serif;}

/* latar polos (tanpa corak) */
.stApp {color:var(--text); background:var(--bg);}
/* lapisan bawaan Streamlit jangan menutupi latar */
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"], .main,
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {background:transparent !important;}
[data-testid="stAppViewContainer"] {position:relative; z-index:1;}
.stApp h1, .stApp p, .stApp label, .stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMarkdownContainer"] {color:var(--text);}
.stApp [data-testid="stCaptionContainer"] {color:var(--muted);}

/* efek kaca dipakai bersama */
.card, [class*="st-key-kotak"], [data-testid="stSidebar"], [data-testid="stExpander"] details,
.kaca {
 background:linear-gradient(135deg, var(--kilau), rgba(255,255,255,0.02)), var(--kaca) !important;
 -webkit-backdrop-filter:blur(24px) saturate(190%); backdrop-filter:blur(24px) saturate(190%);
 border:1px solid var(--garis) !important;
 box-shadow:0 12px 34px var(--bayang), inset 0 1px 0 var(--kilau_tepi), inset 0 -1px 0 rgba(255,255,255,0.06);}

/* navbar transparan; tombol bawaan Streamlit Cloud disembunyikan */
[data-testid="stHeader"] {background:transparent; -webkit-backdrop-filter:blur(14px); backdrop-filter:blur(14px);}
[data-testid="stHeader"] * {color:var(--text);}
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"] {display:none !important;}
[data-testid="stHeader"]::before {position:absolute; left:4rem; top:50%; transform:translateY(-50%);
 color:var(--text); font-size:16px; font-weight:800;}

/* sidebar kaca */
[data-testid="stSidebar"] {border-width:0 1px 0 0 !important; box-shadow:none;}
[data-testid="stSidebar"] > div {background:transparent;}
[data-testid="stSidebar"] * {color:var(--muted);}
[data-testid="stSidebarUserContent"] {padding-top:0 !important;}
[data-testid="stSidebar"] [data-testid="stElementToolbar"],
[data-testid="stSidebar"] button[title="View fullscreen"] {display:none !important;}
.brand {display:flex; align-items:center; gap:12px; margin:-2.2rem 0 1.6rem;}
.brand img, .brand .ikon-brand {width:44px; height:44px; border-radius:14px; object-fit:contain;}
.brand .ikon-brand {display:flex; align-items:center; justify-content:center; color:#fff !important;
 background:linear-gradient(135deg,#1D4ED8,#3B82F6); font-weight:800; font-size:15px;}
.brand .nama {font-size:17px; font-weight:800; color:var(--text) !important; line-height:1.15;}
.brand .sub {font-size:12px; color:var(--muted) !important;}
/* menu: radio tanpa bulatan, item membulat, yang aktif menyala */
[data-testid="stSidebar"] [role="radiogroup"] {width:100%; gap:4px;}
[data-testid="stSidebar"] [role="radiogroup"] label {width:100%; padding:11px 14px; border-radius:14px;
 transition:background .15s;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:var(--aktif);}
[data-testid="stSidebar"] [role="radiogroup"] label > div:not(:has(p)):not(:has([data-testid="stMarkdownContainer"])) {
 display:none !important;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:var(--kaca_kuat);
 box-shadow:0 4px 14px var(--bayang);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {color:var(--aksen) !important; font-weight:700;}
[data-testid="stSidebar"] [role="radiogroup"] p {font-size:15px; font-weight:600;}
.info-sumber {padding:16px; border-radius:18px; margin-top:1.5rem; font-size:13px;}
.info-sumber b {color:var(--text) !important;}

/* judul halaman */
.hero-t {font-size:34px; font-weight:800; letter-spacing:-.02em; color:var(--text); line-height:1.15;}
.hero-s {font-size:15px; color:var(--muted); margin:.2rem 0 1rem;}

/* kartu KPI */
.card {border-radius:22px; padding:20px 22px; margin-bottom:8px; color:var(--text); position:relative;}
.card.blue {background:linear-gradient(135deg, rgba(29,78,216,0.95), rgba(59,130,246,0.88)) !important; color:#fff;
 border-color:rgba(255,255,255,0.35) !important;}
.card.blue .label, .card.blue .mid, .card.blue span {color:#fff !important;}
.card .ikon {position:absolute; top:18px; right:18px; width:40px; height:40px; border-radius:50%;
 display:flex; align-items:center; justify-content:center; background:var(--ikon); color:var(--aksen);}
.card.blue .ikon {background:rgba(255,255,255,0.2); color:#fff;}
.card .ikon svg {width:20px; height:20px;}
.label {font-size:13px; opacity:.75; padding-right:46px;}
.mid {font-size:30px; font-weight:800; letter-spacing:-.02em; margin:.35rem 0 .1rem;}
.delta {font-size:13px; font-weight:600; margin-top:.25rem;}
.bar {height:6px; background:var(--grid); border-radius:9px; overflow:hidden; margin:10px 0 4px; display:flex;}
.bar > div {height:100%; border-radius:9px;}
.hijau {color:#10B981;}
.merah {color:#EF4444;}

/* kotak grafik / tabel */
[class*="st-key-kotak"] {border-radius:22px !important; padding:6px 6px 2px;}
.judul-kotak {display:flex; justify-content:space-between; align-items:baseline; margin:2px 4px 6px;}
.judul-kotak b {font-size:16px; color:var(--text);}
.judul-kotak span {font-size:12px; color:var(--muted);}
[data-testid="stDataFrame"] {border-radius:14px; overflow:hidden;}
[data-testid="stExpander"] details {border-radius:18px !important;}
[data-testid="stExpander"] summary {font-weight:600;}

/* input (selectbox, tanggal, cari) & menu pilihannya */
.stApp [data-baseweb="select"] > div, .stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"],
.stApp [data-baseweb="input"] input {background:var(--kaca_kuat) !important; border-color:var(--border) !important;
 color:var(--text) !important; border-radius:14px !important;}
.stApp [data-baseweb="select"] * {color:var(--text);}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"],
[data-baseweb="calendar"], [data-baseweb="calendar"] * {background-color:var(--kaca_kuat); color:var(--text);}
.stApp button[kind="primary"], .stApp [data-testid="stBaseButton-primary"] {border-radius:14px;
 background:linear-gradient(135deg,#1D4ED8,#3B82F6); border:0;}
.stApp button[kind="secondary"], .stApp [data-testid="stBaseButton-secondary"] {border-radius:14px;
 background:var(--kaca_kuat); border:1px solid var(--border);}
.stApp [data-baseweb="tab-list"] {gap:6px;}
.stApp [data-baseweb="tab"] {border-radius:12px; padding:6px 14px;}

/* toggle dark mode: pojok kanan atas halaman, sejajar judul */
.st-key-tema {display:flex; flex-direction:column; align-items:flex-end; margin-bottom:-3.4rem;
 position:relative; z-index:5;}
.st-key-tema [data-testid="stElementContainer"], .st-key-tema > div {width:auto !important; margin:0 !important;}
.st-key-tema p, .st-key-tema label {color:var(--text) !important; font-weight:600; white-space:nowrap;}

.block-container {padding:3.5rem 2rem 2.5rem !important; max-width:1500px;}
.stApp h1 a {display:none;}

/* ---------------- responsif: tablet & HP ---------------- */
.st-key-kartu_ov [data-testid="stHorizontalBlock"], .st-key-kartu_sla [data-testid="stHorizontalBlock"],
.st-key-kartu_upload [data-testid="stHorizontalBlock"], .st-key-filter_sla [data-testid="stHorizontalBlock"] {
 flex-wrap:wrap !important; gap:.9rem !important;}
@media (max-width: 1024px) {
 .block-container {padding:3.5rem 1.25rem 2rem !important;}
 .st-key-kartu_ov [data-testid="stColumn"], .st-key-kartu_ov [data-testid="column"] {
  flex:1 1 calc(33.33% - .9rem) !important; min-width:calc(33.33% - .9rem) !important;}
 .st-key-kartu_sla [data-testid="stColumn"], .st-key-kartu_sla [data-testid="column"],
 .st-key-kartu_upload [data-testid="stColumn"], .st-key-kartu_upload [data-testid="column"],
 .st-key-filter_sla [data-testid="stColumn"], .st-key-filter_sla [data-testid="column"] {
  flex:1 1 calc(50% - .9rem) !important; min-width:calc(50% - .9rem) !important;}
 .mid {font-size:26px;}
}
@media (max-width: 640px) {
 .block-container {padding:3.75rem .75rem 2rem !important;}
 .hero-t {font-size:26px;}
 .st-key-tema {margin-bottom:-.25rem;}        /* di HP toggle di atas judul, bukan sejajar */
 .card {padding:14px 16px; border-radius:18px;}
 .card .ikon {width:32px; height:32px; top:12px; right:12px;}
 .mid {font-size:22px;}
 .label {font-size:12px;}
 .st-key-kartu_ov [data-testid="stColumn"], .st-key-kartu_ov [data-testid="column"],
 .st-key-kartu_sla [data-testid="stColumn"], .st-key-kartu_sla [data-testid="column"],
 .st-key-kartu_upload [data-testid="stColumn"], .st-key-kartu_upload [data-testid="column"] {
  flex:1 1 calc(50% - .9rem) !important; min-width:calc(50% - .9rem) !important;}
 .st-key-filter_sla [data-testid="stColumn"], .st-key-filter_sla [data-testid="column"],
 .st-key-kartu_ov [data-testid="stColumn"]:last-child, .st-key-kartu_ov [data-testid="column"]:last-child {
  flex:1 1 100% !important; min-width:100% !important;}
 .judul-kotak {flex-wrap:wrap; gap:2px 10px;}
}
</style>""", unsafe_allow_html=True)

BULAN = ["Semua", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]

# ---------------------------------------------------------------- data SLA dari BigQuery
PROJECT = "polar-processor-466716-d0"
TABEL_CLOSING = f"{PROJECT}.dashboard_analitik.clossingan"
TABEL_TARGET = f"{PROJECT}.dashboard_analitik.sla_bca_raw"   # sumber Target_SLA per WSID
TABEL_DT = f"{PROJECT}.dashboard_analitik.master_kat_dt"     # Problem + Kategori -> DT / NON-DT
STATUS_DIBUANG = ("CANCEL", "PROGRESS")   # Status_Problem yang tidak dihitung


def hari_ini():
    return pd.Timestamp.now(tz="Asia/Jakarta").tz_localize(None)


def ke_waktu(kolom):
    """Teks '09/12/2026 18:28' atau '09-12-2026 18:31' -> datetime (kosong -> NaT)."""
    teks = kolom.astype("string").str.strip().replace("", pd.NA)
    rapi = teks.str.replace("-", "/", regex=False)
    hasil = pd.to_datetime(rapi, format="%d/%m/%Y %H:%M", errors="coerce")
    iso = teks.str.match(r"^\d{4}-").fillna(False)  # format tahun di depan, mis. 2026-12-05 10:15:00
    hasil[iso] = pd.to_datetime(teks[iso], errors="coerce", format="ISO8601")
    sisa = hasil.isna() & teks.notna()             # format lain (mis. ada detik) -> coba lebih longgar
    if sisa.any():
        hasil[sisa] = pd.to_datetime(teks[sisa].str.replace("-", "/", regex=False), dayfirst=True,
                                     errors="coerce", format="mixed")
    return hasil


def ke_angka(kolom):
    return pd.to_numeric(kolom.astype("string").str.strip().str.replace(",", ".", regex=False),
                         errors="coerce")


BULAN_ANGKA = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "mei": 5, "may": 5, "jun": 6, "jul": 7,
               "agu": 8, "agt": 8, "aug": 8, "sep": 9, "okt": 10, "oct": 10, "nov": 11, "des": 12, "dec": 12}


def ke_bulan(kolom):
    """Periode -> pd.Period bulanan. Paham 'November 2026', 'Nov-26', '2026-11', '11/2026', '01/11/2026'."""
    teks = kolom.astype("string").str.strip().str.lower()
    hasil = pd.Series(pd.NaT, index=kolom.index, dtype="period[M]")
    nama = teks.str.extract(r"([a-z]{3})[a-z]*[\s\-_/.]*(\d{2,4})")       # nama bulan + tahun
    bln = nama[0].map(BULAN_ANGKA)
    thn = pd.to_numeric(nama[1], errors="coerce")
    thn = thn.where(thn > 100, thn + 2000)
    ok = bln.notna() & thn.notna()
    hasil[ok] = [pd.Period(year=int(y), month=int(m), freq="M") for y, m in zip(thn[ok], bln[ok])]
    angka = teks.str.extract(r"^(\d{4})[-/](\d{1,2})|^(?:\d{1,2}[-/])?(\d{1,2})[-/](\d{4})")
    y = pd.to_numeric(angka[0].fillna(angka[3]), errors="coerce")
    m = pd.to_numeric(angka[1].fillna(angka[2]), errors="coerce")
    ok2 = hasil.isna() & y.notna() & m.between(1, 12)
    hasil[ok2] = [pd.Period(year=int(a), month=int(b), freq="M") for a, b in zip(y[ok2], m[ok2])]
    return hasil


def ke_persen(kolom):
    """'98%', '98,5', '0.98' -> 98.0 / 98.5 / 98.0"""
    x = ke_angka(kolom.astype("string").str.replace("%", "", regex=False))
    return x.where(x > 1.5, x * 100)


def menit_dari_jam(jam):
    """'07:00' -> 420, '24:00' -> 1440."""
    j = jam.astype("string").str.extract(r"(\d{1,2})[:.](\d{2})").astype(float)
    return j[0] * 60 + j[1]


SALINAN = "_salinan"                  # akhiran nama tabel salinan, mis. master_kat_dt_salinan
MANUAL = "INPUT MANUAL DASHBOARD"     # penanda baris yang ditambahkan dari menu Master Data


@st.cache_resource(show_spinner=False)
def klien_bq():
    """Login BigQuery.
    - Streamlit Cloud: pakai service account dari Secrets ([gcp_service_account] atau gcp_json).
    - Colab / komputer lokal: pakai login Google biasa (auth.authenticate_user / gcloud)."""
    import json
    from google.cloud import bigquery
    info = None
    try:
        if "gcp_service_account" in st.secrets:
            info = dict(st.secrets["gcp_service_account"])
        elif "gcp_json" in st.secrets:
            info = json.loads(st.secrets["gcp_json"])
    except Exception:                       # tidak ada file secrets (mis. di Colab)
        info = None
    if info:
        from google.oauth2 import service_account
        kred = service_account.Credentials.from_service_account_info(info)
        return bigquery.Client(project=PROJECT, credentials=kred)
    return bigquery.Client(project=PROJECT)


def tabel_ada(nama):
    from google.api_core.exceptions import NotFound
    try:
        klien_bq().get_table(nama)
        return True
    except NotFound:
        return False


def tabel_master(asli, sumber):
    """Pakai tabel salinan bila dipilih & sudah ada; kalau belum ada, pakai tabel asli."""
    if sumber == "Salinan" and tabel_ada(asli + SALINAN):
        return asli + SALINAN
    return asli


BULAN_DIMUAT = 12          # hanya N bulan terakhir yang dimuat ke dashboard (data lama tetap aman di BigQuery)


def _sql_tanggal(kolom):
    """Ekspresi SQL: teks '09/12/2026 18:28', '09-12-2026 ...' atau '2026-12-09 ...' -> DATE."""
    tok = f"REGEXP_EXTRACT(REPLACE(TRIM({kolom}), '-', '/'), r'^[^ T]+')"
    return f"COALESCE(SAFE.PARSE_DATE('%d/%m/%Y', {tok}), SAFE.PARSE_DATE('%Y/%m/%d', {tok}))"


@st.cache_data(ttl=3600, show_spinner="Mengambil data closing dari BigQuery…")
def ambil_closing(bulan=BULAN_DIMUAT):
    """Data closing (bagian paling berat). Disimpan 1 jam; dihapus saat upload / tombol muat ulang.
    Hanya kolom yang dipakai, dan hanya `bulan` bulan terakhir."""
    dibuang = ", ".join(f"'{x}'" for x in STATUS_DIBUANG)
    tgl = _sql_tanggal("Time_Problem_Start")
    sql = f"""
        SELECT ID, Cabang_FLM, Lokasi, Ops_Start, Ops_End, Ops_Day, Durasi_Operasional, Problem, Kategori,
               Time_Problem_Start, Down_Time, No_Tiket
        FROM `{TABEL_CLOSING}`
        WHERE UPPER(TRIM(IFNULL(Status_Problem, ''))) NOT IN ({dibuang})
          AND ({tgl} IS NULL OR {tgl} >= DATE_TRUNC(DATE_SUB(CURRENT_DATE('Asia/Jakarta'), INTERVAL {int(bulan) - 1} MONTH), MONTH))
    """
    df = klien_bq().query(sql).to_dataframe(create_bqstorage_client=False)

    t = pd.DataFrame({
        "wsid": df["ID"].astype("string").str.strip(),
        "cabang": df["Cabang_FLM"].astype("string").str.strip(),
        "lokasi": df["Lokasi"].astype("string").str.strip(),
        "ops_start": df["Ops_Start"].astype("string").str.strip(),
        "ops_end": df["Ops_End"].astype("string").str.strip(),
        "ops_day": df["Ops_Day"].astype("string").str.strip().str.upper(),
        "problem": df["Problem"], "kat_problem": df["Kategori"],
        "Time_Problem_Start": ke_waktu(df["Time_Problem_Start"]),     # satu-satunya kolom waktu yang dipakai
        "Down_Time": ke_angka(df["Down_Time"]).fillna(0).astype(float),
        "no_tiket": df["No_Tiket"].astype("string").str.strip().replace("", pd.NA),
    })
    # jam operasional per hari: dari Durasi_Operasional (menit); kalau kosong, dari Ops_Start-Ops_End
    durasi = ke_angka(df["Durasi_Operasional"])
    cadangan = menit_dari_jam(t["ops_end"]) - menit_dari_jam(t["ops_start"])
    t["jam_ops"] = (durasi.fillna(cadangan).where(lambda x: x > 0, 1440) / 60).astype(float)

    # tiket dobel (No_Tiket sama): ambil yang downtime-nya paling tinggi
    t = t.sort_values("Down_Time", ascending=False, kind="stable")
    ada_no = t["no_tiket"].notna()
    jumlah_awal = len(t)
    t = pd.concat([t[ada_no].drop_duplicates("no_tiket", keep="first"), t[~ada_no]])
    tiket_dobel = jumlah_awal - len(t)

    t = t.dropna(subset=["wsid", "Time_Problem_Start"])
    t["periode"] = t["Time_Problem_Start"].dt.to_period("M")
    t = t.sort_values("Time_Problem_Start").reset_index(drop=True)
    t.attrs["tiket_dobel"] = tiket_dobel
    return t


@st.cache_data(ttl=600, show_spinner=False)
def ambil_master_dt(sumber="Salinan"):
    """master_kat_dt -> kunci 'PROBLEM|KATEGORI' + status DT/NON-DT (ringan, cache sendiri)."""
    md = klien_bq().query(
        f"SELECT Problem, Kategori, STATUS_DT FROM `{tabel_master(TABEL_DT, sumber)}`"
    ).to_dataframe(create_bqstorage_client=False)
    md = pd.DataFrame({"kunci_dt": _kunci_dt(md["Problem"], md["Kategori"]),
                       "status_dt": md["STATUS_DT"].astype("string").str.strip().str.upper()})
    return md.dropna(subset=["kunci_dt"]).drop_duplicates("kunci_dt")


@st.cache_data(ttl=600, show_spinner=False)
def ambil_target(sumber="Salinan"):
    """sla_bca_raw -> (target per WSID & bulan, target terbaru per WSID) (ringan, cache sendiri)."""
    tg = klien_bq().query(
        f"SELECT WSID, Periode, Target_SLA FROM `{tabel_master(TABEL_TARGET, sumber)}`"
    ).to_dataframe(create_bqstorage_client=False)
    tg = pd.DataFrame({"kunci": tg["WSID"].astype("string").str.strip().str.upper(),
                       "periode": ke_bulan(tg["Periode"]),
                       "target_sla": ke_persen(tg["Target_SLA"])}).dropna(subset=["kunci", "target_sla"])
    tg = tg.sort_values("periode", na_position="first")
    per_bulan = tg.dropna(subset=["periode"]).drop_duplicates(["kunci", "periode"], keep="last")
    terbaru = tg.drop_duplicates("kunci", keep="last").set_index("kunci")["target_sla"]
    return per_bulan, terbaru


def _kunci_dt(p, k):
    return p.astype("string").str.strip().str.upper() + "|" + k.astype("string").str.strip().str.upper()


@st.cache_data(ttl=600, show_spinner="Menyiapkan data…")
def ambil_sla(sumber="Salinan"):
    """Gabungan data closing + status DT + target SLA. Kalau master diedit, hanya bagian ini yang dihitung
    ulang; data closing tetap diambil dari cache (tidak ditarik ulang dari BigQuery)."""
    t = ambil_closing().copy()
    tiket_dobel = t.attrs.get("tiket_dobel", 0)

    # Status DT (kunci Problem + Kategori). Hanya tiket DT yang dihitung downtime-nya;
    # NON-DT dan yang tidak ada di master (N/A) tetap tampil sebagai problem, tapi downtime-nya tidak dihitung.
    t["kunci_dt"] = _kunci_dt(t["problem"], t["kat_problem"])
    t = t.merge(ambil_master_dt(sumber), on="kunci_dt", how="left").drop(columns=["kunci_dt"])
    t["status_dt"] = t["status_dt"].fillna("N/A")
    t["Down_Time_DT"] = t["Down_Time"].where(t["status_dt"] == "DT", 0.0)

    # Target SLA (kunci WSID): per bulan kalau ada; kalau tidak, target terbaru; kalau WSID tidak ada -> kosong (-)
    per_bulan, terbaru = ambil_target(sumber)
    t["kunci"] = t["wsid"].str.upper()
    t = t.merge(per_bulan, on=["kunci", "periode"], how="left")
    isi = t["target_sla"].isna()
    t.loc[isi, "target_sla"] = t.loc[isi, "kunci"].map(terbaru)
    t["target_sla"] = t["target_sla"].astype(float)
    t = t.drop(columns=["kunci"]).sort_values("Time_Problem_Start").reset_index(drop=True)
    t.attrs["tiket_dobel"] = tiket_dobel
    return t


def hapus_cache_master():
    """Setelah Master Data disimpan: hitung ulang gabungan & tren, TANPA menarik ulang data closing."""
    for f in (ambil_sla, ambil_master_dt, ambil_target, ambil_batas_sigma, tren_bulanan):
        f.clear()


# ---------------------------------------------------------------- upload data closingan (.xls / .xlsx)
# Kolom A s.d. AZ di file closing (urut), dipetakan ke nama kolom tabel clossingan. Data mulai baris 4.
KOLOM_EXCEL = [
    "No", "Cabang_CR", "Cabang_FLM", "Bank", "ID", "Lokasi", "Ops_Start", "Ops_End", "Ops_Day",
    "Durasi_Operasional", "Tipe_Mesin", "Sektor_FLM", "TL_FLM", "Problem", "Kategori", "No_Reff",
    "Time_Problem_Start", "Time_Problem_Finish", "Time_Close", "Time_Input_Problem", "Time_FLM_1_Pick",
    "Time_FLM_2_Pick", "Time_FLM_Tiba", "Down_Time", "Down_Time_Over_Tiket", "Respon_Time_FLM",
    "Respon_Time_Real", "Staff_FLM_1", "Staff_FLM_2", "Force_Replenish", "Online_Gasper", "Open_Brangkas",
    "Islock", "Aktivitas_FLM", "Keterangan_Monitoring", "Jam_Over", "Jam_Selesai_Over", "Status_Problem",
    "Type_Problem", "Eskalasi", "User_Input", "User_Close", "Konfirmasi", "Detail_Problem", "Type_Closing",
    "Check_In_Type", "Status_Delete", "User_Delete", "Time_Delete", "Status", "Activity", "No_Tiket"]
BARIS_DATA = 4                                  # baris pertama data di Excel (1 = baris paling atas)
KOLOM_JAM = ("Ops_Start", "Ops_End")            # cukup jam:menit
TABEL_UPLOAD = TABEL_CLOSING + "_upload"        # tabel sementara untuk proses upload


def format_periode(waktu):
    """Kolom Periode diisi dari bulan Time_Problem_Start, mis. 'Desember 2026'."""
    return waktu.map(lambda w: f"{BULAN[w.month]} {w.year}" if pd.notna(w) else None)


def ke_teks(v, kolom):
    """Nilai sel Excel -> teks seperti data clossingan yang sudah ada di BigQuery."""
    if v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, (pd.Timestamp, datetime.datetime)):
        return v.strftime("%H:%M") if kolom in KOLOM_JAM else v.strftime("%d/%m/%Y %H:%M")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def baca_closing(file):
    """Baca file closing: kolom A–AZ mulai baris 4. Return (DataFrame teks, info)."""
    mentah = pd.read_excel(file, header=None, dtype=object,
                           engine="xlrd" if file.name.lower().endswith(".xls") else "openpyxl")
    if mentah.shape[1] < len(KOLOM_EXCEL):
        raise ValueError(f"File hanya punya {mentah.shape[1]} kolom, butuh minimal {len(KOLOM_EXCEL)} (A–AZ).")
    judul_az = " ".join(str(x) for x in mentah.iloc[:BARIS_DATA - 1, len(KOLOM_EXCEL) - 1].dropna())
    data = mentah.iloc[BARIS_DATA - 1:, :len(KOLOM_EXCEL)].copy()
    data.columns = KOLOM_EXCEL
    for c in KOLOM_EXCEL:
        data[c] = [ke_teks(v, c) for v in data[c]]
    data = data.dropna(how="all")
    info = {"terbaca": len(data), "cek_judul": "TIKET" in judul_az.upper()}
    tanpa = data["No_Tiket"].isna()
    info["tanpa_tiket"] = int(tanpa.sum())
    data = data[~tanpa]
    # No Tiket dobel di dalam file: ambil yang downtime-nya paling tinggi
    dt = pd.to_numeric(data["Down_Time"], errors="coerce").fillna(0)
    data = data.assign(_dt=dt).sort_values("_dt", ascending=False, kind="stable")
    info["dobel_file"] = int(data["No_Tiket"].duplicated().sum())
    data = data.drop_duplicates("No_Tiket").drop(columns="_dt").sort_index()
    data.insert(0, "Periode", format_periode(ke_waktu(data["Time_Problem_Start"])))
    return data.reset_index(drop=True), info


# ---------------------------------------------------------------- status & batas sigma
STATUS = ["🔴 Life time habis", "🟡 Warning", "🟢 Aman", "⚪ Tanpa target"]
ARTI = {
    "🔴 Life time habis": "Downtime bulan ini sudah melebihi total life time.",
    "🟡 Warning": "Sisa life time ≤ 50% dari total life time.",
    "🟢 Aman": "Sisa life time > 50% dari total life time.",
    "⚪ Tanpa target": "WSID tidak ditemukan di sla_bca_raw, jadi life time dan SLA tidak bisa dihitung.",
}
TABEL_SIGMA = f"{PROJECT}.dashboard_analitik.setting_sigma"   # batas persentase tiap level sigma


def sigma_bawaan():
    """Batas bawaan rumus Six Sigma (pergeseran 1,5σ): Sigma n = persentase minimal Φ(n − 1,5)."""
    return pd.DataFrame({"Sigma": list(range(1, 7)),
                         "Persen_Minimal": [round(NormalDist().cdf(n - 1.5) * 100, 4) for n in range(1, 7)]})


@st.cache_data(ttl=600, show_spinner=False)
def ambil_batas_sigma():
    """Baca setting_sigma; kalau tabel belum ada, dibuat otomatis berisi nilai bawaan."""
    try:
        from google.cloud import bigquery
        client = klien_bq()
        if not tabel_ada(TABEL_SIGMA):
            cfg = bigquery.LoadJobConfig(schema=[bigquery.SchemaField("Sigma", "INT64"),
                                                 bigquery.SchemaField("Persen_Minimal", "FLOAT64")],
                                         write_disposition="WRITE_TRUNCATE")
            client.load_table_from_dataframe(sigma_bawaan(), TABEL_SIGMA, job_config=cfg).result()
        df = client.query(f"SELECT Sigma, Persen_Minimal FROM `{TABEL_SIGMA}`").to_dataframe(
            create_bqstorage_client=False)
        df = df.dropna().astype({"Sigma": int, "Persen_Minimal": float}).sort_values("Sigma")
        return df.reset_index(drop=True) if not df.empty else sigma_bawaan()
    except Exception:
        return sigma_bawaan()


def level_sigma(persen, batas):
    """Level sigma tertinggi yang persentase minimalnya ≤ persen (0 = di bawah Sigma 1)."""
    if pd.isna(persen):
        return None
    lolos = batas[batas["Persen_Minimal"] <= persen]
    return int(lolos["Sigma"].max()) if len(lolos) else 0


def teks_sigma(level, html=False):
    if level is None:
        return "-"
    if level == 0:
        return "&lt; Sigma 1" if html else "< Sigma 1"
    return f"Sigma {level}"


def persen_id(x, desimal=1):
    return "-" if pd.isna(x) else f"{x:.{desimal}%}".replace(".", ",")


# ---------------------------------------------------------------- perhitungan SLA (dipakai Dashboard & Sisa LifeTime)
# hari operasional per kode Ops Day (0 = Senin ... 6 = Minggu); kode lain / kosong dianggap setiap hari
HARI_OPS = {"N-S": range(7), "M-F": range(5), "M-S": range(6)}


def jumlah_hari_ops(ops_day, periode, sampai):
    """Return (hari ops sebulan, hari ops dari tgl 1 s.d. `sampai`) untuk tiap mesin."""
    tgl = pd.date_range(periode.start_time, periode.end_time.normalize(), freq="D")
    hitung = {}
    for kode in ops_day.fillna("").unique():
        hari = set(HARI_OPS.get(kode, range(7)))
        cocok = tgl.weekday.isin(list(hari))
        hitung[kode] = (int(cocok.sum()), int(cocok[tgl.date <= sampai].sum()))
    kode = ops_day.fillna("")
    return kode.map(lambda k: hitung[k][0]), kode.map(lambda k: hitung[k][1])


def hitung_sla(tiket, periode, dari, sampai):
    """Status per WSID yang punya problem DT di rentang [dari, sampai].
    Life time & laju dihitung dari tgl 1 s.d. `sampai` (SLA bulanan), hanya downtime problem DT."""
    batas = pd.Timestamp(sampai) + pd.Timedelta(hours=23, minutes=59)
    hari_bulan = periode.days_in_month
    hari_jalan = sampai.day
    t = tiket[(tiket["periode"] == periode) & (tiket["Time_Problem_Start"] <= batas)]
    akum = t.groupby("wsid")["Down_Time_DT"].sum().rename("downtime_bulan")
    tgl = t["Time_Problem_Start"].dt.date
    di_rentang = t[(tgl >= dari) & (tgl <= sampai)]
    per = di_rentang.assign(dt=di_rentang["status_dt"] == "DT").groupby("wsid").agg(
        jumlah_problem=("wsid", "size"), jumlah_dt=("dt", "sum"), downtime=("Down_Time_DT", "sum"))
    dt = di_rentang[di_rentang["status_dt"] == "DT"]                     # hanya WSID dengan problem DT
    s = dt.groupby("wsid").tail(1).set_index("wsid").join(per).join(akum).reset_index()

    # jatah & laju memakai HARI OPERASIONAL (Ops Day): M-F tidak dihitung Sabtu-Minggu, M-S tidak Minggu
    ops_bulan, ops_jalan = jumlah_hari_ops(s["ops_day"], periode, sampai)
    s["hari_ops_bulan"], s["hari_ops_jalan"] = ops_bulan.astype(float), ops_jalan.astype(float)
    jalan = s["hari_ops_jalan"].where(s["hari_ops_jalan"] > 0)          # kosong bila belum ada hari ops
    menit_ops = s["jam_ops"] * 60 * s["hari_ops_bulan"]
    s["total_life_time"] = ((1 - s["target_sla"] / 100) * menit_ops).round()   # kosong bila tanpa target
    s["sisa_life_time"] = s["total_life_time"] - s["downtime_bulan"]
    s["sla_prediksi"] = ((100 * (1 - s["downtime_bulan"] / jalan * s["hari_ops_bulan"] / menit_ops)).clip(lower=0)
                         .where(s["target_sla"].notna()))
    sisa_hari = (s["hari_ops_bulan"] - s["hari_ops_jalan"]).where(lambda x: x > 0)
    s["laju"] = s["downtime_bulan"] / jalan
    s["laju_normal"] = s["total_life_time"] / s["hari_ops_bulan"]
    s["batas_ke_depan"] = s["sisa_life_time"].clip(lower=0) / sisa_hari
    ya = lambda kondisi: kondisi.fillna(False).to_numpy(dtype=bool)
    s["status"] = np.select(
        [ya(s["target_sla"].isna()), ya(s["sisa_life_time"] <= 0),
         ya(s["sisa_life_time"] <= 0.5 * s["total_life_time"])],
        [STATUS[3], STATUS[0], STATUS[1]], STATUS[2])
    return s, di_rentang, hari_jalan, hari_bulan


def ringkas(s, batas_sigma):
    """Angka kartu Dashboard. WSID tanpa target tidak dihitung."""
    dinilai = s[s["status"] != STATUS[3]]
    total = len(dinilai)
    capai = int(dinilai["status"].isin(STATUS[1:3]).sum())
    persen = capai / total * 100 if total else np.nan
    return dict(total=total, capai=capai, gagal=total - capai, persen=persen,
                level=level_sigma(persen, batas_sigma), tanpa=len(s) - total)


@st.cache_data(ttl=3600, show_spinner=False)
def tren_bulanan(_tiket, versi, batas):
    """Persentase tercapai & level sigma per bulan. Disimpan; dihitung ulang hanya kalau data/master berubah
    (`versi`) atau batas sigma berubah (`batas`)."""
    batas_df = pd.DataFrame(list(batas), columns=["Sigma", "Persen_Minimal"])
    baris = []
    for p in sorted(_tiket["periode"].dropna().unique()):
        akhir = tanggal_akhir_data(_tiket, p)
        rp = ringkas(hitung_sla(_tiket, p, p.start_time.date(), akhir)[0], batas_df)
        baris.append({"bulan": f"{BULAN[p.month][:3]} {p.year}", "persen": rp["persen"],
                      "label": f"{rp['persen']:.1f}% · {teks_sigma(rp['level'])}".replace(".", ",")
                      if rp["total"] else ""})
    return pd.DataFrame(baris)


def versi_data(tiket, sumber):
    """Sidik jari ringan data tiket (berubah kalau ada upload / edit master / ganti hari)."""
    return (sumber, len(tiket), str(tiket["Time_Problem_Start"].max()), round(float(tiket["Down_Time_DT"].sum()), 1),
            int(tiket["target_sla"].notna().sum()), str(hari_ini().date()))


def teks_rentang(dari, sampai):
    return f"{dari:%d/%m/%Y}" if dari == sampai else f"{dari:%d/%m}–{sampai:%d/%m/%Y}"


def tanggal_akhir_data(tiket, periode):
    return min(periode.end_time, max(hari_ini(), tiket["Time_Problem_Start"].max())).date()


def pilih_periode(tiket, kol_periode, kol_tanggal):
    """Filter Periode + Tanggal (1 tanggal atau rentang). Dipakai bersama Dashboard & Sisa LifeTime."""
    bulan_ada = sorted(tiket["periode"].dropna().unique(), reverse=True)
    label = {f"{BULAN[p.month]} {p.year}": p for p in bulan_ada}
    ingat("periode_sla", list(label)[0], list(label))
    periode = label[kol_periode.selectbox("Periode", list(label), key="periode_sla")]
    tgl_awal = periode.start_time.date()
    tgl_akhir = tanggal_akhir_data(tiket, periode)
    lama = st.session_state.get("rentang_sla")
    if not lama or len(lama) != 2 or not all(tgl_awal <= x <= tgl_akhir for x in lama):
        st.session_state["rentang_sla"] = (tgl_awal, tgl_akhir)          # awal buka / periode diganti
    rentang = kol_tanggal.date_input("Tanggal", key="rentang_sla", min_value=tgl_awal, max_value=tgl_akhir,
                                     format="DD/MM/YYYY",
                                     help="Klik 1 tanggal untuk melihat 1 hari, atau klik 2 tanggal untuk rentang.")
    dari, sampai = (rentang[0], rentang[-1]) if len(rentang) else (tgl_awal, tgl_akhir)
    return periode, dari, sampai


# ---------------------------------------------------------------- komponen tampilan
# ikon garis sederhana (gaya iOS/Lucide) untuk kartu KPI
_svg = lambda d: (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                  f'stroke-linecap="round" stroke-linejoin="round">{d}</svg>')
IKON = {
    "mesin": _svg('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'),
    "cek": _svg('<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>'),
    "silang": _svg('<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>'),
    "persen": _svg('<path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>'),
    "piala": _svg('<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M17 6h3v2a3 3 0 0 1-3 3M7 6H4v2a3 3 0 0 0 3 3"/>'),
    "api": _svg('<path d="M12 3s5 5 5 10a5 5 0 0 1-10 0c0-3 2-5 2-5s0 3 3 4c0-4 0-9 0-9Z"/>'),
    "awas": _svg('<path d="M12 3 2 20h20L12 3Z"/><path d="M12 10v4M12 17h.01"/>'),
    "aman": _svg('<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>'),
    "file": _svg('<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6Z"/><path d="M14 3v6h6"/>'),
    "tambah": _svg('<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>'),
    "ganti": _svg('<path d="M4 12a8 8 0 0 1 14-5l2 2M20 12a8 8 0 0 1-14 5l-2-2"/><path d="M20 4v5h-5M4 20v-5h5"/>'),
    "lewat": _svg('<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>'),
}


def kartu_html(judul, angka, ket="", biru=False, persen=None, warna_bar="#2563EB", ikon=None, delta=""):
    bar = ""
    if persen is not None and not pd.isna(persen):
        bar = (f'<div class="bar"><div style="width:{min(max(persen, 0), 1):.1%};background:{warna_bar}"></div></div>')
    simbol = f'<div class="ikon">{IKON[ikon]}</div>' if ikon in IKON else ""
    baris_delta = f'<div class="delta">{delta}</div>' if delta else ""
    return (f'<div class="card {"blue" if biru else ""}">{simbol}<div class="label">{judul}</div>'
            f'<div class="mid">{angka}</div>{baris_delta}{bar}<div class="label">{ket}</div></div>')


def judul_halaman(judul, sub=""):
    """Judul besar + subjudul (gaya iOS), dengan toggle dark mode di kanan."""
    with st.container(key="tema"):
        st.toggle("🌙 Dark mode", key="gelap")
    st.markdown(f'<div class="hero-t">{judul}</div><div class="hero-s">{sub}</div>', unsafe_allow_html=True)


def delta_html(sekarang, sebelum, nama, naik_baik=True, satuan=""):
    """Teks perbandingan dengan bulan lalu, mis. '▲ 3,2% vs Oktober' (hijau bila membaik)."""
    if sebelum is None or pd.isna(sekarang) or pd.isna(sebelum):
        return ""
    d = sekarang - sebelum
    if abs(d) < 1e-9:
        return f"= sama dengan {nama}"
    panah = "▲" if d > 0 else "▼"
    angka = f"{abs(d):.2f}".rstrip("0").rstrip(".") if satuan == "%" else f"{abs(d):,.0f}".replace(",", ".")
    warna = "inherit" if naik_baik is None else ("#10B981" if (d > 0) == naik_baik else "#EF4444")
    return (f'<span style="color:{warna};font-weight:700">{panah} {angka.replace(".", ",") if satuan == "%" else angka}'
            f'{satuan}</span> <span style="opacity:.7">vs {nama}</span>')


def angka_id(n):
    return f"{n:,}".replace(",", ".")


def grafik(fig, judul, tinggi=400, pilih=None, legenda_bawah=False, sub=""):
    """Tampilkan grafik dalam kotak. pilih=<key> membuat grafik bisa diklik (return event pilihan)."""
    fig.update_layout(height=tinggi, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="-apple-system, Inter, Segoe UI, sans-serif", color=T["muted"], size=12),
                      hoverlabel=dict(bgcolor=T["kaca_kuat"], font_color=T["text"], bordercolor=T["border"]),
                      margin=dict(l=10, r=20, t=10, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None))
    if legenda_bawah:            # mis. donut: legend di bawah supaya lingkaran tidak terpotong
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.02, x=0.5, xanchor="center"),
                          margin=dict(l=10, r=10, t=10, b=10))
    fig.update_xaxes(automargin=True, showgrid=False, title=None)
    fig.update_yaxes(automargin=True, title=None, zeroline=False)
    with st.container(border=True, key="kotak_" + re.sub(r"\W+", "_", judul.lower())):
        st.markdown(f'<div class="judul-kotak"><b>{judul}</b><span>{sub}</span></div>', unsafe_allow_html=True)
        opsi = dict(use_container_width=True, theme=None, config={"displayModeBar": False})
        if pilih:
            return st.plotly_chart(fig, on_select="rerun", selection_mode="points", key=pilih, **opsi)
        st.plotly_chart(fig, **opsi)


# palet biru (gelap -> terang), senada dengan tema biru-putih
PALET = ["#1E3A8A", "#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD", "#BFDBFE", "#DBEAFE", "#CBD5E1"]
# warna donut: tetap nuansa dingin (biru) tapi tiap irisan jelas beda; "Lainnya" abu-abu
PALET_DONUT = ["#1E3A8A", "#3B82F6", "#0EA5E9", "#14B8A6", "#6366F1", "#93C5FD", "#94A3B8"]


def cek_kosong(df):
    if df.empty:
        st.info("Tidak ada data pada pilihan ini.")
        st.stop()


def ingat(kunci_pilihan, awal, boleh=None):
    # simpan pilihan walaupun pindah menu
    nilai = st.session_state.get(kunci_pilihan, awal)
    if boleh is not None and nilai not in boleh:
        nilai = awal
    st.session_state[kunci_pilihan] = nilai


# dijalankan di semua menu supaya pilihan tidak terhapus
for k in ("periode_sla", "rentang_sla", "cari_sla", "status_sla", "urut_sla", "target_sla_filter",
          "sumber_master"):
    if k in st.session_state:
        st.session_state[k] = st.session_state[k]

MENU = {"Dashboard": ":material/space_dashboard:", "Sisa LifeTime": ":material/timelapse:",
        "Master Data": ":material/database:", "Upload Data": ":material/upload_file:"}
SUB = {"Dashboard": "Ringkasan pencapaian SLA mesin dengan problem DT",
       "Sisa LifeTime": "Sisa jatah downtime dan SLA saat ini per WSID",
       "Master Data": "Kelola kategori DT, target SLA, dan batas sigma",
       "Upload Data": "Tambahkan data closing FLM ke BigQuery"}

with st.sidebar:
    if os.path.exists(LOGO):
        import base64
        jenis = "svg+xml" if LOGO.lower().endswith(".svg") else LOGO.rsplit(".", 1)[-1].lower()
        isi_logo = base64.b64encode(open(LOGO, "rb").read()).decode()
        logo_html = f'<img src="data:image/{jenis};base64,{isi_logo}" alt="logo">'
    else:
        logo_html = f'<div class="ikon-brand">{JUDUL_PENDEK}</div>'
    st.markdown(f'<div class="brand">{logo_html}<div><div class="nama">{JUDUL}</div>'
                f'<div class="sub">{SUBJUDUL}</div></div></div>', unsafe_allow_html=True)
    if "pindah_ke" in st.session_state:            # mis. klik cabang di Dashboard -> buka Sisa LifeTime
        st.session_state["menu"] = st.session_state.pop("pindah_ke")
    ingat("menu", "Dashboard", list(MENU))
    menu = st.radio("Menu", list(MENU), key="menu", format_func=lambda m: f"{MENU[m]}  {m}",
                    label_visibility="collapsed")
    st.markdown('<div class="kaca info-sumber"><b>Sumber data</b><br>BigQuery · dashboard_analitik<br>'
                '<span style="font-size:12px">Data closing disimpan 1 jam · ' f'{BULAN_DIMUAT} bulan terakhir</span></div>', unsafe_allow_html=True)
    if st.button("↻ Muat ulang data", use_container_width=True, key="muat_ulang"):
        st.cache_data.clear()
        st.rerun()

judul_halaman(menu, SUB[menu])

if menu == "Dashboard":
    ingat("sumber_master", "Salinan", ["Salinan", "Asli"])
    tiket = ambil_sla(st.session_state["sumber_master"])
    cek_kosong(tiket)
    batas_sigma = ambil_batas_sigma()

    a, b, _ = st.columns([1.1, 1.3, 3.6])
    periode, dari, sampai = pilih_periode(tiket, a, b)
    s, di_rentang, hari_jalan, hari_bulan = hitung_sla(tiket, periode, dari, sampai)
    r = ringkas(s, batas_sigma)

    # pembanding: bulan sebelumnya (satu bulan penuh)
    lalu = periode - 1
    rl, nama_lalu = None, BULAN[lalu.month]
    if (tiket["periode"] == lalu).any():
        s_lalu = hitung_sla(tiket, lalu, lalu.start_time.date(), lalu.end_time.date())[0]
        rl = ringkas(s_lalu, batas_sigma)
    dl = lambda kunci, naik_baik=True, satuan="": delta_html(r[kunci], rl[kunci] if rl else None,
                                                              nama_lalu, naik_baik, satuan)

    with st.container(key="kartu_ov"):
        k = st.columns(5)
    rasio = r["capai"] / r["total"] if r["total"] else np.nan
    catatan = teks_rentang(dari, sampai) + (f" · {r['tanpa']} tanpa target tidak dihitung" if r["tanpa"] else "")
    k[0].markdown(kartu_html("Total WSID bermasalah", angka_id(r["total"]), catatan,
                             biru=True, ikon="mesin", delta=dl("total", None)), unsafe_allow_html=True)
    k[1].markdown(kartu_html("Tercapai", angka_id(r["capai"]),
                             f'<span class="hijau">{persen_id(rasio)}</span> · Warning + Aman' if r["total"] else "-",
                             persen=rasio, warna_bar="#10B981", ikon="cek", delta=dl("capai")),
                  unsafe_allow_html=True)
    k[2].markdown(kartu_html("Tidak tercapai", angka_id(r["gagal"]),
                             f'<span class="merah">{persen_id(1 - rasio)}</span> · life time habis' if r["total"] else "-",
                             persen=1 - rasio, warna_bar="#EF4444", ikon="silang", delta=dl("gagal", False)),
                  unsafe_allow_html=True)
    k[3].markdown(kartu_html("Persentase sigma", f"{r['persen']:.2f}%".replace(".", ",") if r["total"] else "-",
                             "tercapai ÷ total", persen=rasio, ikon="persen", delta=dl("persen", True, "%")),
                  unsafe_allow_html=True)
    k[4].markdown(kartu_html("Level sigma", teks_sigma(r["level"], html=True), "lihat batas sigma di bawah",
                             persen=(r["level"] or 0) / max(batas_sigma["Sigma"].max(), 1), warna_bar="#1D4ED8",
                             ikon="piala", delta=dl("level")), unsafe_allow_html=True)

    # penjelasan level sigma: tepat di bawah kartu KPI
    with st.expander("ℹ️ Persentase berapa masuk sigma berapa?"):
        tb = batas_sigma.copy()
        tb["Posisi sekarang"] = np.where(tb["Sigma"] == r["level"], "✅ di sini", "")
        st.markdown(f"Persentase sigma **{persen_id(r['persen'] / 100, 2)}** masuk **{teks_sigma(r['level'], True)}**. "
                    "Level sigma = level tertinggi yang persentase minimalnya terpenuhi."
                    if r["total"] else "Belum ada WSID yang bisa dinilai.")
        st.dataframe(tb, hide_index=True, use_container_width=True, column_config={
            "Sigma": st.column_config.NumberColumn("Sigma", format="Sigma %d"),
            "Persen_Minimal": st.column_config.NumberColumn("Persentase minimal", format="%.4f%%")})
        st.caption("Batas ini bisa diubah di menu **Master Data → Batas Sigma**.")

    # ---- baris 2: tren (lebar) + donut problem DT
    kiri, kanan = st.columns([1.75, 1])
    with kiri:
        tren = tren_bulanan(tiket, versi_data(tiket, st.session_state["sumber_master"]),
                            tuple(batas_sigma[["Sigma", "Persen_Minimal"]].itertuples(index=False, name=None)))
        fig = px.area(tren, x="bulan", y="persen", markers=True, text="label")
                # label titik pertama condong ke kanan, terakhir ke kiri, supaya tidak terpotong di tepi
        posisi = ["top center"] * len(tren)
        if len(tren) > 1:
            posisi[0], posisi[-1] = "top right", "top left"
        fig.update_traces(line=dict(color=T["aksen"], width=3, shape="spline"), marker=dict(size=9),
                          fillcolor="rgba(59,130,246,0.16)", textposition=posisi, cliponaxis=False)
        # ruang kosong di kiri-kanan sumbu X
        fig.update_xaxes(type="category", range=[-0.4, len(tren) - 0.6])
        fig.update_yaxes(range=[0, 112], gridcolor=T["grid"], ticksuffix="%")
        grafik(fig, "Tren persentase tercapai", 380, sub="per bulan · label = persentase & level sigma")
    with kanan:
        dt = di_rentang[di_rentang["status_dt"] == "DT"]
        kat = dt["kat_problem"].fillna("(kosong)").astype(str).str.strip().value_counts()
        kat_lengkap = kat.rename_axis("kategori").reset_index(name="jumlah")
        kat_lengkap["persen"] = kat_lengkap["jumlah"] / max(kat_lengkap["jumlah"].sum(), 1) * 100
        if len(kat) > 6:
            kat = pd.concat([kat.head(6), pd.Series({"Lainnya": kat.iloc[6:].sum()})])
        kat = kat.rename_axis("kategori").reset_index(name="jumlah")
        # legend: nama problem + persentase, mis. "COMM (31,1%)"
        kat["label"] = [f"{k} ({v / max(kat['jumlah'].sum(), 1) * 100:.1f}%)".replace(".", ",")
                        for k, v in zip(kat["kategori"], kat["jumlah"])]
        warna = {lb: ("#94A3B8" if k == "Lainnya" else PALET_DONUT[i % 6])
                 for i, (k, lb) in enumerate(zip(kat["kategori"], kat["label"]))}
        fig = px.pie(kat, names="label", values="jumlah", hole=0.7, color="label", color_discrete_map=warna)
        fig.update_traces(textinfo="none", sort=False, marker=dict(line=dict(color="rgba(255,255,255,0.6)", width=2)),
                          hovertemplate="%{label}: %{value} (%{percent})<extra></extra>")
        fig.add_annotation(text=f"<b>{angka_id(len(dt))}</b><br>problem DT", showarrow=False,
                           font=dict(size=18, color=T["text"]))
        grafik(fig, "Problem DT terbanyak", 380, legenda_bawah=True, sub=teks_rentang(dari, sampai))
        # rincian semua kategori: tepat di bawah donut
        with st.expander(f"📋 Semua kategori problem DT ({len(kat_lengkap)} kategori)"):
            st.dataframe(kat_lengkap, hide_index=True, use_container_width=True, height=250, column_config={
                "kategori": "Kategori", "jumlah": "Jumlah problem DT",
                "persen": st.column_config.ProgressColumn("% dari total", format="%.1f%%", min_value=0,
                                                          max_value=100)})

    # ---- baris 3: top 10 cabang + rekap per cabang
    dinilai = s[s["status"] != STATUS[3]]
    rekap = (dinilai.assign(capai=dinilai["status"].isin(STATUS[1:3]))
             .groupby("cabang").agg(total=("wsid", "size"), capai=("capai", "sum")).reset_index())
    rekap["gagal"] = rekap["total"] - rekap["capai"]
    rekap["persen"] = rekap["capai"] / rekap["total"] * 100
    rekap = rekap.sort_values(["gagal", "total"], ascending=False)
    kiri, kanan = st.columns([1, 1.2])
    with kiri:
        top = rekap[rekap["gagal"] > 0].head(10)
        fig = px.bar(top, y="cabang", x="gagal", orientation="h", text="gagal",
                     hover_data={"total": True, "cabang": False},
                     labels={"gagal": "Tidak tercapai", "total": "Total WSID"})
        fig.update_traces(marker_color="#3B82F6", textposition="outside", cliponaxis=False, width=0.55)
        fig.update_layout(barcornerradius=8, clickmode="event+select")
        fig.update_yaxes(categoryorder="total ascending")
        fig.update_xaxes(visible=False)
        ev = grafik(fig, "Top 10 cabang tidak tercapai", 420, pilih="klik_top10", sub="👆 klik batang untuk detail")
        titik = (ev or {}).get("selection", {}).get("points", []) if ev else []
        if titik:
            st.session_state["cari_sla"] = titik[0].get("y")
            st.session_state["pindah_ke"] = "Sisa LifeTime"
            st.session_state.pop("klik_top10", None)
            st.rerun()
    with kanan:
        with st.container(border=True, key="kotak_rekap"):
            st.markdown(f'<div class="judul-kotak"><b>Rekap mesin per cabang</b>'
                        f'<span>{teks_rentang(dari, sampai)}</span></div>', unsafe_allow_html=True)
            st.dataframe(rekap, use_container_width=True, hide_index=True, height=420, column_config={
                "cabang": "Cabang", "total": "Total WSID", "capai": "Tercapai", "gagal": "Tidak tercapai",
                "persen": st.column_config.ProgressColumn("% Tercapai", format="%.1f%%", min_value=0, max_value=100)})

    if r["tanpa"]:
        st.caption(f"⚠️ {r['tanpa']} WSID belum punya Target SLA dan tidak dihitung. "
                   "Isi targetnya di menu Master Data → Target SLA.")

elif menu == "Sisa LifeTime":
    ingat("sumber_master", "Salinan", ["Salinan", "Asli"])
    tiket = ambil_sla(st.session_state["sumber_master"])
    cek_kosong(tiket)
    URUT = ["Sisa life time: terkecil dulu", "Sisa life time: terbesar dulu"]
    # filter status bisa pilih lebih dari 1; kosong = semua status
    st.session_state["status_sla"] = [x for x in st.session_state.get("status_sla", []) if x in STATUS]
    ingat("urut_sla", URUT[0], URUT)

    with st.container(key="filter_sla"):
        a, b, c, d, e = st.columns([1.1, 1.3, 1.5, 1.6, 1.3])
    periode, dari, sampai = pilih_periode(tiket, a, b)
    status = d.multiselect("Status", STATUS, key="status_sla", placeholder="Semua status",
                           help="Bisa pilih lebih dari 1. Kosongkan untuk menampilkan semua.\n\n" +
                                "\n\n".join(f"**{k}**: {v}" for k, v in ARTI.items()))
    urut = e.selectbox("Urutkan", URUT, key="urut_sla")

    s, di_rentang, hari_jalan, hari_bulan = hitung_sla(tiket, periode, dari, sampai)
    tanpa_target = int(s["target_sla"].isna().sum())
    teks_rentang_ = teks_rentang(dari, sampai)

    with st.container(key="kartu_sla"):
        k = st.columns(4)
    k[0].markdown(kartu_html(f"WSID bermasalah · {teks_rentang_}", angka_id(len(s)),
                             f"{angka_id(int((di_rentang['status_dt'] == 'DT').sum()))} problem DT di rentang ini",
                             biru=True, ikon="mesin"), unsafe_allow_html=True)
    for kol, st_, ik in zip(k[1:], STATUS[:3], ["api", "awas", "aman"]):
        n = int((s["status"] == st_).sum())
        kol.markdown(kartu_html(st_[2:], angka_id(n), ARTI[st_].split(".")[0] + ".", ikon=ik,
                                persen=n / max(len(s), 1),
                                warna_bar={"api": "#EF4444", "awas": "#F59E0B", "aman": "#10B981"}[ik]),
                     unsafe_allow_html=True)

    with st.expander("ℹ️ Arti status & cara hitung"):
        st.markdown("\n".join(f"- **{k}**: {v}" for k, v in ARTI.items()) + f"""

**Cara hitung** (contoh: mesin 24 jam, target SLA 98%, bulan 31 hari)
- **Total life time** = jatah downtime sebulan = (100% − target SLA) × jam operasional × **jumlah hari operasional**
  → 2% × 24 jam × 60 × 31 = **893 menit**.
- **Hari operasional** mengikuti **Ops Day**: N-S = setiap hari, M-F = Senin–Jumat, M-S = Senin–Sabtu
  (libur nasional tidak berpengaruh). Contoh M-F di Desember 2026 = 23 hari, bukan 31.
- **Jumlah Problem** dan **Downtime** = dihitung sesuai rentang tanggal yang dipilih.
- **Sisa life time, laju, SLA saat ini** selalu dihitung dari **tanggal 1** sampai tanggal akhir rentang,
  karena SLA itu bulanan. Kalau rentang dimulai tanggal 1, angkanya sama persis dengan kolom Downtime.
- **Sisa life time** = total life time − downtime. Kalau minus, jatah sudah habis.
- **Laju** = rata-rata downtime per hari operasional sejauh ini = downtime ÷ hari operasional yang sudah lewat.
  Contoh hari ke-10, down 400 menit → **40 mnt/hari**.
- **Laju normal** = batas rata-rata per hari supaya SLA tercapai = total life time ÷ jumlah hari operasional
  → 893 ÷ 31 = **29 mnt/hari**. Laju di atas laju normal ditandai merah.
- **Batas downtime/hari ke depan** = sisa life time ÷ sisa hari operasional → (893 − 400) ÷ 21 = **23 mnt/hari**.
  Ini maksimal rata-rata downtime per hari mulai sekarang supaya SLA masih tercapai.
- **SLA saat ini** = 1 − downtime ÷ jam operasional dari tanggal 1 s.d. hari ini. Kalau laju downtime tetap,
  SLA akhir bulan juga sama dengan angka ini.
- **Total Downtime** = jumlah Down_Time (menit, dari tabel closingan) semua problem DT di rentang terpilih.
- **Status DT** dicocokkan ke tabel master_kat_dt lewat Problem + Kategori. Yang ditampilkan hanya **WSID yang
  punya problem DT**, dan hanya downtime problem DT yang masuk Total Downtime, sisa life time, laju, dan SLA
  prediksi. Problem NON-DT dan N/A (tidak ada di master) tetap dihitung di Jumlah Problem.
- **Tiket dobel** (No_Tiket sama) dibuang, yang dipakai tiket dengan downtime paling tinggi.
- **Target SLA** diambil dari tabel sla_bca_raw (dicocokkan lewat WSID). WSID yang tidak ada di tabel itu
  ditampilkan "-" dengan status ⚪ Tanpa target. Tiket berstatus Cancel dan Progress tidak dihitung.
""")

    # filter Target SLA (bisa pilih lebih dari 1; kosong = semua)
    teks_target = lambda x: "Tanpa target (-)" if pd.isna(x) else f"{x:g}%"
    pilihan_target = sorted({teks_target(x) for x in s["target_sla"]},
                            key=lambda v: (v.startswith("Tanpa"), -float(v[:-1]) if v.endswith("%") else 0))
    st.session_state["target_sla_filter"] = [x for x in st.session_state.get("target_sla_filter", [])
                                             if x in pilihan_target]
    # filter Target SLA di baris atas (kolom ke-3); kotak Cari di bawah info status
    pilih_target = c.multiselect("Target SLA", pilihan_target, key="target_sla_filter",
                                 placeholder="Semua target", help="Bisa pilih lebih dari 1.")
    f1, _ = st.columns([2, 3])
    cari = f1.text_input("Cari", key="cari_sla", placeholder="WSID, cabang atau lokasi…")

    if cari:
        kolom_cari = ["wsid", "cabang", "lokasi"]
        cocok = s[kolom_cari].apply(lambda x: x.str.contains(cari, case=False, regex=False)).any(axis=1)
        s = s[cocok]
    if status:
        s = s[s["status"].isin(status)]
    if pilih_target:
        cocok = s["target_sla"].map(teks_target).isin(pilih_target)
        s = s[cocok]
    s = s.sort_values("sisa_life_time", ascending=(urut == URUT[0]), na_position="last")

    kolom = ["cabang", "wsid", "ops_day", "ops_start", "ops_end", "lokasi", "jumlah_problem", "jumlah_dt", "downtime", "total_life_time", "sisa_life_time",
             "target_sla", "sla_prediksi", "laju", "laju_normal", "batas_ke_depan", "status"]
    tampil = s[kolom]

    def warna(df):
        # laju merah bila di atas laju normal, hijau bila masih aman
        w = pd.DataFrame("", index=df.index, columns=df.columns)
        w["laju"] = np.select([df["laju_normal"].isna().to_numpy(bool),
                               (df["laju"] > df["laju_normal"]).fillna(False).to_numpy(bool)],
                              ["", "color:#DC2626;font-weight:700"], "color:#059669;font-weight:700")
        w["sisa_life_time"] = np.where((df["sisa_life_time"] <= 0).fillna(False).to_numpy(bool),
                                       "color:#DC2626;font-weight:700", "")
        return w

    mnt = "{:.0f} mnt"
    format_ = {"Down_Time": mnt, "Down_Time_Over_Tiket": mnt, "downtime": mnt, "downtime_bulan": mnt,
               "total_life_time": mnt, "sisa_life_time": mnt, "laju": "{:.1f} mnt/hari",
               "laju_normal": "{:.1f} mnt/hari", "batas_ke_depan": "{:.1f} mnt/hari",
               "target_sla": "{:.1f}%", "sla_prediksi": "{:.2f}%"}
    gaya = tampil.style.apply(warna, axis=None).format(
        {k: v for k, v in format_.items() if k in tampil.columns}, na_rep="-")
    kol = st.column_config.Column
    na_dt = int((di_rentang["status_dt"] == "N/A").sum())
    if na_dt:
        st.caption(f"⚠️ {na_dt} problem di rentang ini tidak ada di master_kat_dt (Status DT N/A, "
                   "downtime-nya tidak dihitung).")
    if tiket.attrs.get("tiket_dobel"):
        st.caption(f"ℹ️ {angka_id(tiket.attrs['tiket_dobel'])} tiket dobel (No_Tiket sama) dibuang dari data.")
    if tanpa_target:
        st.caption(f"⚠️ {tanpa_target} WSID tidak ditemukan di sla_bca_raw (Target SLA \"-\", status ⚪ Tanpa target).")
    with st.container(border=True, key="kotak_sla"):
        st.markdown(f"**Sisa LifeTime per WSID** · {len(s)} WSID bermasalah pada {teks_rentang_} · "
                    f"hari ke-{hari_jalan} dari {hari_bulan}")
        st.dataframe(gaya, use_container_width=True, hide_index=True, height=560, column_config={
            # kolom Cabang s.d. Lokasi dibekukan (tetap terlihat saat tabel digeser ke kanan)
            "cabang": kol("Cabang", pinned=True), "wsid": kol("WSID", pinned=True),
            "ops_day": kol("Ops Day", pinned=True,
                           help="N-S = setiap hari · M-F = Senin–Jumat · M-S = Senin–Sabtu"),
            "ops_start": kol("Ops Start", pinned=True), "ops_end": kol("Ops End", pinned=True),
            "lokasi": kol("Lokasi", pinned=True),
            "jumlah_problem": kol("Jumlah Problem", help="Jumlah semua problem WSID ini di rentang tanggal terpilih"),
            "jumlah_dt": kol("Problem DT", help="Jumlah problem berstatus DT (yang downtime-nya dihitung)"),
            "downtime": kol("Total Downtime", help="Total downtime problem DT WSID ini di rentang tanggal terpilih"),
            "laju": kol("Laju", width="medium", help="Rata-rata downtime per hari sejauh ini. Merah = di atas laju normal"),
            "laju_normal": kol("Laju Normal", help="Batas rata-rata downtime per hari supaya SLA tercapai"),
            "batas_ke_depan": kol("Batas Downtime/Hari ke Depan",
                                  help="Maksimal rata-rata downtime per hari mulai sekarang supaya SLA tercapai"),
            "target_sla": "Target SLA",
            "total_life_time": kol("Total Life Time", help="Jatah downtime sebulan"),
            "sisa_life_time": kol("Sisa Life Time", help="Total life time − downtime akumulasi"),
            "sla_prediksi": kol("SLA Saat Ini", help="SLA dari tanggal 1 s.d. hari ini. Kalau laju downtime tetap, "
                                                     "SLA akhir bulan juga segini."),
            "status": st.column_config.TextColumn("Status", width="large", help="  \n".join(
                f"{k}: {v}" for k, v in ARTI.items()))})

elif menu == "Upload Data":
    from google.cloud import bigquery
    client = klien_bq()
    if "pesan_upload" in st.session_state:
        st.success(st.session_state.pop("pesan_upload"))
    st.markdown("Upload file **closing FLM** (`.xls` / `.xlsx`). Yang diambil kolom **A–AZ** (sampai No Tiket), "
                f"mulai **baris {BARIS_DATA}**. Kolom Periode diisi otomatis dari Time Problem Start. "
                "Tiket yang **No Tiket-nya sudah ada** di BigQuery akan **diganti** dengan data dari file ini.")
    file = st.file_uploader("File closing", type=["xls", "xlsx"], key="file_closing")
    if file:
        try:
            data, info = baca_closing(file)
        except Exception as e:
            st.error(f"File tidak bisa dibaca: {e}")
            st.stop()
        if not info["cek_judul"]:
            st.warning("Judul kolom AZ di file ini bukan 'NO TIKET'. Pastikan format file sama seperti biasanya.")
        ada = client.query(f"SELECT DISTINCT No_Tiket FROM `{TABEL_CLOSING}`").to_dataframe(
            create_bqstorage_client=False)["No_Tiket"].astype("string").str.strip()
        sudah = data["No_Tiket"].isin(set(ada.dropna()))
        periode = data["Periode"].dropna().unique().tolist()

        with st.container(key="kartu_upload"):
            k = st.columns(4)
        k[0].markdown(kartu_html("Baris terbaca", angka_id(info["terbaca"]), file.name, biru=True, ikon="file"),
                      unsafe_allow_html=True)
        k[1].markdown(kartu_html("Tiket baru", angka_id(int((~sudah).sum())), "akan ditambahkan", ikon="tambah"),
                      unsafe_allow_html=True)
        k[2].markdown(kartu_html("Tiket sudah ada", angka_id(int(sudah.sum())), "akan diganti data baru", ikon="ganti"),
                      unsafe_allow_html=True)
        k[3].markdown(kartu_html("Dilewati", angka_id(info["tanpa_tiket"] + info["dobel_file"]),
                                 f"{info['tanpa_tiket']} tanpa No Tiket · {info['dobel_file']} dobel di file", ikon="lewat"),
                      unsafe_allow_html=True)
        st.caption("Periode di file: " + (", ".join(periode) if periode else "-"))
        with st.container(border=True, key="kotak_preview_upload"):
            st.markdown("**Pratinjau 20 baris pertama** (sudah dalam format BigQuery)")
            st.dataframe(data.head(20), hide_index=True, use_container_width=True)

        if st.button(f"⬆️ Upload {angka_id(len(data))} tiket ke BigQuery", type="primary",
                     disabled=data.empty, key="upload_closing"):
            with st.spinner("Mengupload ke BigQuery…"):
                schema = client.get_table(TABEL_CLOSING).schema
                susun = pd.DataFrame({f.name: data[f.name] if f.name in data.columns else None for f in schema})
                cfg = bigquery.LoadJobConfig(schema=schema, write_disposition="WRITE_TRUNCATE")
                client.load_table_from_dataframe(susun, TABEL_UPLOAD, job_config=cfg).result()
                # satu perintah: buang tiket lama yang No Tiket-nya ada di file, lalu gabung dengan data baru
                # (tanpa DELETE, jadi tetap jalan di BigQuery sandbox; kalau gagal, tabel lama tidak berubah)
                client.query(f"""
                    CREATE OR REPLACE TABLE `{TABEL_CLOSING}` AS
                    SELECT * FROM `{TABEL_CLOSING}` AS c
                    WHERE NOT EXISTS (SELECT 1 FROM `{TABEL_UPLOAD}` AS u WHERE u.No_Tiket = c.No_Tiket)
                    UNION ALL
                    SELECT * FROM `{TABEL_UPLOAD}`
                """).result()
            st.cache_data.clear()
            st.session_state["pesan_upload"] = (f"{angka_id(len(data))} tiket terupload "
                                                f"({angka_id(int((~sudah).sum()))} baru, "
                                                f"{angka_id(int(sudah.sum()))} diganti).")
            st.session_state.pop("file_closing", None)
            st.rerun()

elif menu == "Master Data":
    from google.cloud import bigquery
    client = klien_bq()

    def ke_tabel(df, tabel, mode):
        """Tulis DataFrame ke tabel BigQuery dengan schema tabel itu (mode: WRITE_APPEND / WRITE_TRUNCATE)."""
        schema = client.get_table(tabel).schema
        out = pd.DataFrame(index=df.index)
        for f in schema:
            kol = df[f.name] if f.name in df.columns else pd.Series(None, index=df.index, dtype=object)
            if f.field_type in ("INTEGER", "INT64"):
                out[f.name] = pd.to_numeric(kol, errors="coerce").round().astype("Int64")
            elif f.field_type in ("FLOAT", "FLOAT64", "NUMERIC"):
                out[f.name] = pd.to_numeric(kol, errors="coerce")
            else:
                out[f.name] = kol.map(lambda v: None if pd.isna(v) or str(v).strip() == "" else str(v).strip())
        cfg = bigquery.LoadJobConfig(schema=schema, write_disposition=mode)
        client.load_table_from_dataframe(out.reset_index(drop=True), tabel, job_config=cfg).result()

    def selesai(pesan, *kunci_editor):
        hapus_cache_master()            # data closing tetap di cache, hanya master & hitungan yang diulang
        for k in kunci_editor:
            st.session_state.pop(k, None)
        st.session_state["pesan_master"] = pesan
        st.rerun()

    def panel_salinan(asli):
        """Tombol buat salinan bila belum ada. Return True bila salinan sudah siap."""
        salinan = asli + SALINAN
        if tabel_ada(salinan):
            st.caption(f"Mengedit tabel salinan `{salinan.split('.')[-1]}`. Tabel asli belum berubah.")
            return True
        st.info(f"Belum ada salinan untuk `{asli.split('.')[-1]}`. Semua perubahan akan masuk ke salinan dulu.")
        if st.button(f"Buat salinan {asli.split('.')[-1]}", type="primary", key=f"buat_{asli}"):
            client.query(f"CREATE TABLE IF NOT EXISTS `{salinan}` AS SELECT * FROM `{asli}`").result()
            selesai(f"Salinan {salinan.split('.')[-1]} berhasil dibuat.")
        return False

    def panel_terapkan(asli):
        salinan = asli + SALINAN
        with st.expander(f"⬆️ Terapkan salinan ke tabel asli `{asli.split('.')[-1]}`"):
            st.write("Isi tabel asli akan **diganti** dengan isi tabel salinan. Sebelumnya tabel asli "
                     "otomatis dicadangkan dengan nama `..._backup_TANGGAL_JAM`.")
            yakin = st.checkbox("Saya yakin isi salinan sudah benar", key=f"yakin_{asli}")
            if st.button("Terapkan ke tabel asli", disabled=not yakin, key=f"terapkan_{asli}") and yakin:
                cadangan = f"{asli}_backup_{hari_ini():%Y%m%d_%H%M}"
                client.query(f"CREATE TABLE `{cadangan}` AS SELECT * FROM `{asli}`").result()
                client.query(f"CREATE OR REPLACE TABLE `{asli}` AS SELECT * FROM `{salinan}`").result()
                selesai(f"Tabel asli diperbarui. Cadangan: {cadangan.split('.')[-1]}", f"yakin_{asli}")

    if "pesan_master" in st.session_state:
        st.success(st.session_state.pop("pesan_master"))

    ingat("sumber_master", "Salinan", ["Salinan", "Asli"])
    st.radio("Dashboard & Sisa LifeTime memakai tabel", ["Salinan", "Asli"], key="sumber_master",
             horizontal=True, help="Salinan: hasil edit di menu ini langsung terlihat di Dashboard & Sisa LifeTime. "
                                   "Kalau salinan belum dibuat, otomatis memakai tabel asli.")
    sumber = st.session_state["sumber_master"]
    tab_dt, tab_target, tab_sigma = st.tabs(["Kategori DT", "Target SLA", "Batas Sigma"])

    # ------------------------------------------------ Kategori DT
    with tab_dt:
        if panel_salinan(TABEL_DT):
            salinan = TABEL_DT + SALINAN
            tiket = ambil_sla(sumber)
            na = (tiket[tiket["status_dt"] == "N/A"].groupby(["problem", "kat_problem"], dropna=False)
                  .size().reset_index(name="jumlah_tiket").sort_values("jumlah_tiket", ascending=False))
            with st.container(border=True, key="kotak_na_dt"):
                st.markdown(f"**Problem + Kategori yang belum ada di master** · {len(na)} kombinasi · "
                            f"{int(na['jumlah_tiket'].sum())} tiket")
                if na.empty:
                    st.success("Semua problem sudah ada di master. 🎉")
                else:
                    na["STATUS_DT"] = None
                    na["KAT_DT"] = None
                    ed_na = st.data_editor(
                        na, hide_index=True, use_container_width=True, key="ed_na_dt",
                        disabled=["problem", "kat_problem", "jumlah_tiket"],
                        column_config={
                            "problem": "Problem", "kat_problem": "Kategori", "jumlah_tiket": "Jumlah Tiket",
                            "STATUS_DT": st.column_config.SelectboxColumn("STATUS_DT", options=["DT", "NON-DT"]),
                            "KAT_DT": st.column_config.TextColumn("KAT_DT (opsional)")})
                    baru = ed_na[ed_na["STATUS_DT"].notna()]
                    if st.button(f"Simpan {len(baru)} baris ke salinan", type="primary",
                                 disabled=baru.empty, key="simpan_na_dt"):
                        ke_tabel(pd.DataFrame({"Bank": "BCA", "Problem": baru["problem"],
                                               "Kategori": baru["kat_problem"], "STATUS_DT": baru["STATUS_DT"],
                                               "KAT_DT": baru["KAT_DT"], "Keterangan": MANUAL}),
                                 salinan, "WRITE_APPEND")
                        selesai(f"{len(baru)} baris ditambahkan ke salinan master_kat_dt.", "ed_na_dt")

            with st.container(border=True, key="kotak_master_dt"):
                st.markdown("**Isi tabel salinan master_kat_dt** · tambah baris di bawah tabel, hapus dengan "
                            "mencentang baris lalu tekan 🗑️, edit langsung di sel")
                isi = client.query(f"SELECT * FROM `{salinan}`").to_dataframe(create_bqstorage_client=False)
                ed_master = st.data_editor(isi, num_rows="dynamic", hide_index=True, use_container_width=True,
                                           key="ed_master_dt", column_config={
                                               "STATUS_DT": st.column_config.SelectboxColumn(
                                                   "STATUS_DT", options=["DT", "NON-DT"])})
                kosong = lambda df: (df["Problem"].fillna("").astype(str).str.strip().eq("")
                                     & df["Kategori"].fillna("").astype(str).str.strip().eq(""))
                n_kosong = int(kosong(isi).sum())
                b1, b2, _ = st.columns([1.3, 1.3, 3])
                if b1.button("Simpan perubahan tabel salinan", key="simpan_master_dt"):
                    ke_tabel(ed_master, salinan, "WRITE_TRUNCATE")
                    selesai("Perubahan tabel salinan master_kat_dt tersimpan.", "ed_master_dt")
                if b2.button(f"🧹 Bersihkan {n_kosong} baris kosong", disabled=not n_kosong, key="bersih_master_dt"):
                    ke_tabel(isi[~kosong(isi)], salinan, "WRITE_TRUNCATE")
                    selesai(f"{n_kosong} baris kosong dihapus dari salinan master_kat_dt.", "ed_master_dt")
            panel_terapkan(TABEL_DT)

    # ------------------------------------------------ Target SLA
    with tab_target:
        if panel_salinan(TABEL_TARGET):
            salinan = TABEL_TARGET + SALINAN
            tiket = ambil_sla(sumber)
            tanpa = (tiket[tiket["target_sla"].isna()].groupby("wsid")
                     .agg(cabang=("cabang", "last"), lokasi=("lokasi", "last"), jumlah_tiket=("wsid", "size"))
                     .reset_index().sort_values("jumlah_tiket", ascending=False))
            with st.container(border=True, key="kotak_tanpa_target"):
                st.markdown(f"**WSID tanpa Target SLA** · {len(tanpa)} WSID")
                if tanpa.empty:
                    st.success("Semua WSID sudah punya Target SLA. 🎉")
                else:
                    tanpa["Target_SLA"] = np.nan
                    ed_tanpa = st.data_editor(
                        tanpa, hide_index=True, use_container_width=True, key="ed_tanpa_target",
                        disabled=["wsid", "cabang", "lokasi", "jumlah_tiket"],
                        column_config={
                            "wsid": "WSID", "cabang": "Cabang", "lokasi": "Lokasi", "jumlah_tiket": "Jumlah Tiket",
                            "Target_SLA": st.column_config.NumberColumn("Target SLA (%)", min_value=0,
                                                                        max_value=100, step=0.1, format="%.1f")})
                    baru = ed_tanpa[ed_tanpa["Target_SLA"].notna()]
                    if st.button(f"Simpan {len(baru)} target ke salinan", type="primary",
                                 disabled=baru.empty, key="simpan_tanpa_target"):
                        ke_tabel(pd.DataFrame({"WSID": baru["wsid"], "Cabang_FLM": baru["cabang"],
                                               "Lokasi": baru["lokasi"],
                                               "Target_SLA": baru["Target_SLA"].map(lambda x: f"{x:g}%"),
                                               "Keterangan": MANUAL}), salinan, "WRITE_APPEND")
                        selesai(f"{len(baru)} target ditambahkan ke salinan sla_bca_raw.", "ed_tanpa_target")

            with st.container(border=True, key="kotak_target_manual"):
                st.markdown("**Target yang diisi dari dashboard** (di salinan sla_bca_raw) · edit, tambah, "
                            "atau hapus baris")
                manual = client.query(
                    f"SELECT WSID, Cabang_FLM, Lokasi, Target_SLA FROM `{salinan}` WHERE Keterangan = '{MANUAL}'"
                ).to_dataframe(create_bqstorage_client=False)
                ed_manual = st.data_editor(manual, num_rows="dynamic", hide_index=True, use_container_width=True,
                                           key="ed_target_manual")
                if st.button("Simpan perubahan target manual", key="simpan_target_manual"):
                    # tanpa DELETE (BigQuery mode gratis tidak mengizinkan DML): baca semua, ganti baris
                    # manual dengan hasil edit, lalu tulis ulang seluruh tabel salinan
                    semua = client.query(f"SELECT * FROM `{salinan}`").to_dataframe(create_bqstorage_client=False)
                    bukan_manual = semua[semua["Keterangan"].fillna("") != MANUAL]
                    simpan = ed_manual.dropna(subset=["WSID"]).assign(Keterangan=MANUAL)
                    ke_tabel(pd.concat([bukan_manual, simpan], ignore_index=True), salinan, "WRITE_TRUNCATE")
                    selesai("Perubahan target manual tersimpan.", "ed_target_manual")
            panel_terapkan(TABEL_TARGET)


    # ------------------------------------------------ Batas Sigma
    with tab_sigma:
        st.markdown("Atur **persentase minimal** untuk tiap level sigma. Level sigma = level tertinggi yang "
                    "persentase minimalnya terpenuhi. Contoh: Sigma 4 = 75 berarti persentase ≥ 75% masuk Sigma 4. "
                    "Tabel ini langsung dipakai di Dashboard (tabel `setting_sigma`, tanpa salinan).")
        batas = ambil_batas_sigma()
        ed_sigma = st.data_editor(batas, num_rows="dynamic", hide_index=True, key="ed_sigma", column_config={
            "Sigma": st.column_config.NumberColumn("Sigma", min_value=1, max_value=10, step=1, format="%d"),
            "Persen_Minimal": st.column_config.NumberColumn("Persentase minimal (%)", min_value=0,
                                                            max_value=100, format="%.4f")})
        s1, s2, _ = st.columns([1.2, 1.2, 3])
        if s1.button("Simpan batas sigma", type="primary", key="simpan_sigma"):
            cek = ed_sigma.dropna().sort_values("Sigma")
            if cek["Sigma"].duplicated().any():
                st.error("Ada level sigma yang dobel.")
            elif not cek["Persen_Minimal"].is_monotonic_increasing:
                st.error("Persentase minimal harus naik seiring level sigma (Sigma 2 > Sigma 1, dst).")
            else:
                ambil_batas_sigma()                                   # pastikan tabel sudah ada
                ke_tabel(cek, TABEL_SIGMA, "WRITE_TRUNCATE")
                selesai("Batas sigma tersimpan.", "ed_sigma")
        if s2.button("Kembalikan ke bawaan", key="reset_sigma"):
            ambil_batas_sigma()
            ke_tabel(sigma_bawaan(), TABEL_SIGMA, "WRITE_TRUNCATE")
            selesai("Batas sigma dikembalikan ke nilai bawaan Six Sigma.", "ed_sigma")
