import yfinance as yf
import pandas as pd
import streamlit as st
from data_lists import NAMES

FX = {"EUR": 1.0, "SEK": 11.45, "USD": 1.08, "DKK": 7.46, "NOK": 11.70}

def get_curr(t):
    if t.endswith((".HE", ".DE")) or t in ["^GDAXI", "^OMXH25"]: return "EUR"
    if t.endswith(".ST") or t == "^OMX": return "SEK"
    if t.endswith(".CO"): return "DKK"
    if t.endswith(".OL"): return "NOK"
    return "USD"

def calc(df):
    c, h, l = df['Close'], df['High'], df['Low']
    d = c.diff()
    rs = d.where(d > 0, 0.0).ewm(alpha=1/14, min_periods=14, adjust=False).mean() / (-d.where(d < 0, 0.0)).ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    df['RSI'] = 100 - (100 / (1 + rs))
    df['SMA50'], df['SMA200'] = c.rolling(50).mean(), c.rolling(200).mean()
    df['MACD'] = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    df['Sig'] = df['MACD'].ewm(span=9, adjust=False).mean()
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    df['ATR'] = tr.rolling(14).mean()
    return df

@st.cache_data(ttl=900)
def load_one(ticker):
    return yf.Ticker(ticker).history(period="2y", interval="1d")

def analyze_market(tickers, max_risk, max_pos_eur, comm, atr_m, rr):
    res, hist_map = [], {}
    prog = st.progress(0)
    for i, t in enumerate(tickers):
        try:
            df_t = load_one(t)
            if not df_t.empty and len(df_t) >= 200:
                df = calc(df_t.copy())
                hist_map[t] = df
                cur, prv = df.iloc[-1], df.iloc[-2]
                p, rsi, s50, s200, atr = float(cur['Close']), float(cur['RSI']), float(cur['SMA50']), float(cur['SMA200']), float(cur['ATR'])
                m, ms, pm, pms = float(cur['MACD']), float(cur['Sig']), float(prv['MACD']), float(prv['Sig'])
                val = get_curr(t); fx = FX[val]
                sigs, sc = [], 0
                if rsi < 30: sigs.append("Ylimyyty"); sc += 2
                elif rsi < 40: sigs.append("Lähestyy ylimyytyä"); sc += 1
                elif rsi > 70: sigs.append("Yliostettu"); sc -= 2
                if m > ms and pm <= pms: sigs.append("MACD-nousu"); sc += 2
                elif m < ms and pm >= pms: sigs.append("MACD-lasku"); sc -= 2
                if p > s200 and s50 > s200: sigs.append("Nousutrendi"); sc += 1
                elif p < s200 and s50 < s200: sigs.append("Laskutrendi"); sc -= 1
                buy_rec = "🟢 VAHVA OSTO" if sc >= 3 else ("🟡 HARKITSE OSTOA" if sc >= 1 else ("🔴 ÄLÄ OSTA" if sc <= -1 else "⚪ ODOTA"))
                sl, tp = p - atr_m * atr, p + (atr_m * atr) * rr
                bud = max(0, max_risk - comm * 2) * fx
                qty = int(bud // (atr_m * atr)) if atr > 0 else 0
                pos_eur = (qty * p) / fx
                if pos_eur > max_pos_eur:
                    qty = int((max_pos_eur * fx) // p)
                    pos_eur = (qty * p) / fx
                win_eur = ((tp - p) * qty) / fx - (comm * 2)
                loss_eur = ((p - sl) * qty) / fx + (comm * 2)
                qty_txt = f"{qty} kpl (~{pos_eur:.0f} €)" + (" ⚠️ Pieni" if 0 < pos_eur < 800 else "")
                res.append({
                    "Pisteet": sc, "RSI_raw": rsi, "Yhtiö": NAMES.get(t, t), "Tunnus": t, "Valuutta": val,
                    "Hinta": round(p, 2), "Osta (kpl)": qty, "Positio_EUR": round(pos_eur, 2),
                    "Voitto_EUR": round(win_eur, 2), "Tappio_EUR": round(loss_eur, 2), "Kulut_EUR": round(comm * 2, 2),
                    "Stop Loss": round(sl, 2), "Take Profit": round(tp, 2), "Ehdotus": buy_rec,
                    "Yhtiö (Tunnus)": f"{NAMES.get(t, t)} ({t})", "Kurssi": f"{p:.2f} {val}",
                    "Trendi": "📈 Nousu" if p > s200 else "📉 Lasku", "Suositusmäärä": qty_txt,
                    "Stop Loss / Take Profit": f"{sl:.2f} / {tp:.2f}", "Perustelut": " + ".join(sigs) if sigs else "Neutraali"
                })
        except Exception:
            pass
        prog.progress((i + 1) / len(tickers))
    prog.empty()
    return res, hist_map
