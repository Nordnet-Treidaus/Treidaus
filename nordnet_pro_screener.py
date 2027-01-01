import streamlit as st
import pandas as pd
import json, os
from data_lists import NAMES, MARKETS
from ui_parts import render_add_and_chart
from calc_engine import FX, get_curr, calc, load_one, analyze_market

st.set_page_config(page_title="Nordnet Treidausseuloja", layout="wide")

# --- PIN-KOODISUOJAUS ---
PIN_KOODI = "1705"

if "auth_ok" not in st.session_state:
    st.session_state.auth_ok = False

if not st.session_state.auth_ok:
    st.title("🔒 Nordnet Treidausseuloja")
    st.markdown("Syötä pääsykoodi (PIN) jatkaaksesi:")
    pin_in = st.text_input("PIN-koodi", type="password", max_chars=8)
    if st.button("Avaa sovellus", type="primary"):
        if pin_in == PIN_KOODI:
            st.session_state.auth_ok = True
            st.rerun()
        else:
            st.error("Väärä PIN-koodi.")
    st.stop()

# --- VARSINAINEN OHJELMA ---
PFILE = "oma_salkku.json"
ACCOUNTS = ["Olavi", "Oscar", "Elisabeth"]

def load_p():
    if os.path.exists(PFILE):
        try:
            with open(PFILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                for x in d: x.setdefault("account", "Olavi")
                return d
        except Exception: return []
    return []

def save_p(data):
    with open(PFILE, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)

@st.dialog("🟢 Milloin ostaa?")
def info_buy():
    st.markdown("* **🟢 VAHVA OSTO:** Nousutrendi + käänne ylös.\n* **🟡 HARKITSE OSTOA:** Alustava ostosignaali.\n* **⚪ ODOTA / 🔴 ÄLÄ OSTA:** Ei suuntaa tai yliostettu.")

@st.dialog("🔴 Milloin myydä?")
def info_sell():
    st.markdown("* **🛑 MYY NYT:** Stop Loss alitettu.\n* **💰 KOTIUTA VOITOT:** Take Profit saavutettu.\n* **🔴 MYY / KÄÄNNE:** Yliostettu tai laskukäänne.\n* **🟢 PIDÄ:** Nousu jatkuu.")

@st.dialog("💰 Kulut & Positiokoko")
def info_risk():
    st.markdown("* **Max positio 50 %:** Enintään 2 500 € yhteen osakkeeseen (5 000 € salkussa).\n* **Riski 3 %:** Suurin sallittu tappio Stop Loss -tasolla.\n* **Välityspalkkio:** Oletus 5 € / sivu.")

@st.dialog("📊 Graafin selitykset")
def info_chart():
    st.markdown("**Oranssi:** Keskiarvo 50 pv | **Sininen:** Keskiarvo 200 pv | **Punainen:** Stop Loss | **Vihreä:** Take Profit.")

st.sidebar.header("⚙️ Asetukset & Salkut")
active_acc = st.sidebar.selectbox("Aktiivinen treidisalkku", ACCOUNTS, help="Valitse kenen salkun pääomalla ostomäärät lasketaan.")
mkt = st.sidebar.selectbox("Valitse markkina", list(MARKETS.keys()), help="Valitse pörssi, josta osakkeet seulotaan.")
custom = st.sidebar.text_input("Lisää omia tunnuksia", placeholder="esim. KEMPOWR.HE, NVDA", help="Syötä Yahoo Financen osaketunnuksia pilkulla erotettuna.")
st.sidebar.divider()
p_sizes = {acc: st.sidebar.number_input(f"{acc} salkku (€)", 100.0, 2000000.0, 5000.0, 500.0, help=f"Henkilön {acc} treidikassan koko euroina.") for acc in ACCOUNTS}
port = p_sizes[active_acc]
st.sidebar.divider()
max_pos_pct = st.sidebar.slider("Max positio / osake (%)", 10, 100, 50, 5, help="Suurin sallittu osuus salkusta yhteen osakkeeseen.")
risk_p = st.sidebar.slider("Max riski / kauppa (%)", 0.5, 10.0, 3.0, 0.5, help="Suurin sallittu tappio yhdessä kaupassa, jos Stop Loss laukeaa.")
comm = st.sidebar.number_input("Välityspalkkio / sivu (€)", 0.0, 50.0, 5.0, 1.0, help="Nordnetin palkkio yhdelle toimeksiannolle (vähennetään 2x).")
atr_m = st.sidebar.slider("Stop Loss (x ATR)", 1.0, 3.0, 1.5, 0.25, help="Stop Lossin etäisyys osakkeen päiväheilunnan (ATR) mukaan.")
rr = st.sidebar.slider("Risk/Reward (1 : X)", 1.5, 4.0, 2.0, 0.5, help="Tuotto-riskisuhde (esim. 2.0 = tavoitevoitto on 2x riski).")
max_risk, max_pos_eur = port * (risk_p / 100.0), port * (max_pos_pct / 100.0)
st.sidebar.info(f"**{active_acc}:** Max tappio **{max_risk:.0f} €** | Max osto **{max_pos_eur:.0f} €**")

st.title("📈 Nordnet Treidausseuloja")
b1, b2, b3, b4, b5 = st.columns([1.2, 1.2, 1.3, 1.1, 1.4])
if b1.button("ℹ️ Milloin ostaa?", use_container_width=True): info_buy()
if b2.button("ℹ️ Milloin myydä?", use_container_width=True): info_sell()
if b3.button("ℹ️ Kulut & koko", use_container_width=True): info_risk()
if b4.button("ℹ️ Graafi", use_container_width=True): info_chart()
if b5.button("🔄 Päivitä kurssit", type="primary", use_container_width=True): st.cache_data.clear()

st.divider()
sc1, sc2 = st.columns([2.5, 1])
sc1.subheader("💼 Omat salkut (Milloin myydä?)")
view_acc = sc2.selectbox("Näytä salkku", ["Kaikki salkut"] + ACCOUNTS, label_visibility="collapsed")
p_items = load_p()
tot_val, tot_pnl, alert_cnt = 0.0, 0.0, 0

if p_items:
    p_rows = []
    for idx, item in enumerate(p_items):
        acc = item.get("account", "Olavi")
        if view_acc != "Kaikki salkut" and acc != view_acc: continue
        t, bp, qty, sl_u, tp_u = item["ticker"], float(item["buy_price"]), int(item["qty"]), float(item["sl"]), float(item["tp"])
        val = get_curr(t); fx = FX[val]
        try:
            df_p = load_one(t)
            if not df_p.empty and len(df_p) >= 50:
                df_p = calc(df_p.copy())
                cur, prv = df_p.iloc[-1], df_p.iloc[-2]
                np_p, rsi_p, s50_p = float(cur['Close']), float(cur['RSI']), float(cur['SMA50'])
                m_p, ms_p, pm_p, pms_p = float(cur['MACD']), float(cur['Sig']), float(prv['MACD']), float(prv['Sig'])
                pnl_pct, pnl_eur = ((np_p - bp) / bp) * 100.0, ((np_p - bp) * qty) / fx
                tot_val += (np_p * qty) / fx; tot_pnl += pnl_eur
                if sl_u > 0 and np_p <= sl_u: action = "🛑 MYY NYT (Stop Loss)"; alert_cnt += 1
                elif tp_u > 0 and np_p >= tp_u: action = "💰 KOTIUTA VOITOT"; alert_cnt += 1
                elif rsi_p > 70 or (m_p < ms_p and pm_p >= pms_p): action = "🔴 MYY / KÄÄNNE"; alert_cnt += 1
                elif np_p < s50_p and bp >= s50_p: action = "⚠️ TARKKAILE"
                else: action = "🟢 PIDÄ"
                p_rows.append({"ID": idx, "Ehdotus": action, "Salkku": acc, "Yhtiö (Tunnus)": f"{NAMES.get(t, t)} ({t})", "Hinta (Osto)": f"{np_p:.2f} {val} ({bp:.2f})", "Tuotto": f"{pnl_eur:+.0f} € ({pnl_pct:+.1f} %)", "Stop Loss / Take Profit": f"{sl_u:.2f} / {tp_u:.2f}"})
        except Exception: pass
    if p_rows:
        m1, m2, m3 = st.columns(3)
        m1.metric("Sijoitettu arvo nyt", f"{tot_val:,.0f} €".replace(",", " "))
        m2.metric("Avoin tuotto", f"{tot_pnl:+,.0f} €".replace(",", " "))
        m3.metric("Myyntihälytykset", f"{alert_cnt} kpl")
        st.dataframe(pd.DataFrame(p_rows).drop(columns=["ID"]), use_container_width=True, hide_index=True)
        dc1, dc2 = st.columns([3, 1])
        sel_d = dc1.selectbox("Poista myyty", [f"{r['ID']}: [{r['Salkku']}] {r['Yhtiö (Tunnus)']}" for r in p_rows], label_visibility="collapsed")
        if dc2.button("🗑️ Merkitse myydyksi", use_container_width=True):
            p_items.pop(int(sel_d.split(":")[0])); save_p(p_items); st.rerun()
else:
    st.info("Ei seurannassa olevia ostoja. Lisää ostos alla olevasta lomakkeesta.")

st.divider()
st.subheader(f"🔍 Markkinatutka: {mkt} (Salkku: {active_acc})")
tickers = MARKETS[mkt] + [t.strip().upper() for t in custom.split(",") if t.strip()]
res, hist_map = analyze_market(tickers, max_risk, max_pos_eur, comm, atr_m, rr)

if res:
    df_res = pd.DataFrame(res).sort_values(by=["Pisteet", "RSI_raw"], ascending=[False, True])
    f_opt = st.selectbox("Näytä kohteet", ["Kaikki kohteet", "Vain ostoehdotukset (🟢 / 🟡)", "Vain vahvat ostot (🟢)"])
    df_disp = df_res[df_res["Pisteet"] >= 1] if f_opt == "Vain ostoehdotukset (🟢 / 🟡)" else (df_res[df_res["Pisteet"] >= 3] if f_opt == "Vain vahvat ostot (🟢)" else df_res)
    st.dataframe(df_disp[["Ehdotus", "Yhtiö (Tunnus)", "Kurssi", "Trendi", "Suositusmäärä", "Stop Loss / Take Profit", "Perustelut"]], use_container_width=True, hide_index=True)
    render_add_and_chart(df_res, hist_map, p_items, save_p, ACCOUNTS, active_acc, info_chart)
else:
    st.warning("Dataa ei löytynyt. Kokeile toista markkinaa tai paina 'Päivitä kurssit'.")
