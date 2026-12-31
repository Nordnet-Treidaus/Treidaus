import streamlit as st
import plotly.graph_objects as go

def render_add_and_chart(df_res, hist_map, p_items, save_p, ACCOUNTS, active_acc, info_chart):
    with st.expander("➕ Lukitse ostettu kohde salkkuun (Olavi / Oscar / Elisabeth)"):
        df_res["Valinta"] = df_res["Yhtiö"] + " (" + df_res["Tunnus"] + ")"
        add_sel = st.selectbox("Kohde", df_res["Valinta"].tolist(), key="add_box")
        add_row = df_res[df_res["Valinta"] == add_sel].iloc[0]
        ac0, ac1, ac2, ac3, ac4 = st.columns(5)
        in_acc = ac0.selectbox("Salkku", ACCOUNTS, index=ACCOUNTS.index(active_acc))
        in_qty = ac1.number_input("Määrä (kpl)", 1, 1000000, max(1, int(add_row["Osta (kpl)"])), 1)
        in_price = ac2.number_input("Ostohinta", 0.01, 1000000.0, float(add_row["Hinta"]), 0.1)
        in_sl = ac3.number_input("Stop Loss (Tappionpysäytys)", 0.0, 1000000.0, float(add_row["Stop Loss"]), 0.1)
        in_tp = ac4.number_input("Take Profit (Voitonkotiutus)", 0.0, 1000000.0, float(add_row["Take Profit"]), 0.1)
        if st.button("📌 Tallenna salkkuun", type="primary"):
            p_items.append({
                "account": in_acc,
                "ticker": add_row["Tunnus"],
                "qty": in_qty,
                "buy_price": in_price,
                "sl": in_sl,
                "tp": in_tp
            })
            save_p(p_items)
            st.rerun()

    st.divider()
    g1, g2 = st.columns([3, 1])
    g1.subheader("📊 Tekninen graafi ja euromääräinen tuotto-/riskilaskelma")
    if g2.button("ℹ️ Graafin selitykset", use_container_width=True):
        info_chart()

    df_res["Valinta"] = df_res["Yhtiö"] + " (" + df_res["Tunnus"] + ")"
    sel_lbl = st.selectbox("Valitse kohde tarkempaan tarkasteluun", df_res["Valinta"].tolist())
    row = df_res[df_res["Valinta"] == sel_lbl].iloc[0]
    sel = row["Tunnus"]

    # Selkeät euromääräiset kortit valitulle osakkeelle
    pos_e = float(row.get("Positio_EUR", 0))
    win_e = float(row.get("Voitto_EUR", 0))
    loss_e = float(row.get("Tappio_EUR", 0))
    kulut_e = float(row.get("Kulut_EUR", 0))
    qty_kpl = int(row["Osta (kpl)"])

    win_pct = (win_e / pos_e * 100) if pos_e > 0 else 0
    loss_pct = (loss_e / pos_e * 100) if pos_e > 0 else 0

    m1, m2, m3 = st.columns(3)
    m1.metric(
        label=f"💰 Ehdotettu ostosumma ({qty_kpl} kpl)",
        value=f"{pos_e:,.0f} €".replace(",", " "),
        delta=f"Sis. kulut {kulut_e:.0f} € (osto+myynti)",
        delta_color="off"
    )
    m2.metric(
        label="🟢 Oletettu voitto (Take Profit)",
        value=f"+{win_e:,.0f} €".replace(",", " "),
        delta=f"+{win_pct:.1f} % (kulujen jälkeen)"
    )
    m3.metric(
        label="🔴 Maksimitappio (Stop Loss)",
        value=f"-{loss_e:,.0f} €".replace(",", " "),
        delta=f"-{loss_pct:.1f} % (sis. kulut)",
        delta_color="inverse"
    )

    h = hist_map[sel].tail(120)
    fig = go.Figure()
    fig.add_trace(go.Candlestick(x=h.index, open=h['Open'], high=h['High'], low=h['Low'], close=h['Close'], name="Kurssi"))
    fig.add_trace(go.Scatter(x=h.index, y=h['SMA50'], line=dict(color='orange', width=1.5), name="Keskiarvo 50 pv"))
    fig.add_trace(go.Scatter(x=h.index, y=h['SMA200'], line=dict(color='blue', width=1.5), name="Keskiarvo 200 pv"))
    fig.add_hline(y=row["Stop Loss"], line_dash="dash", line_color="red", annotation_text=f"Stop Loss ({row['Stop Loss']})")
    fig.add_hline(y=row["Take Profit"], line_dash="dash", line_color="green", annotation_text=f"Take Profit ({row['Take Profit']})")
    fig.update_layout(height=500, xaxis_rangeslider_visible=False, title=f"{row['Yhtiö']} [{sel}] ({row['Valuutta']})")
    st.plotly_chart(fig, use_container_width=True)
