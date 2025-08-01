
import streamlit as st
import pandas as pd
from itertools import combinations

st.set_page_config(page_title="CP Round Robin Engine", layout="wide")

st.title("🔥 CP's Underdog Strike Team – Round Robin Engine")

st.markdown("Upload your Rotowire CSV file, pick 8 underdogs, and let CP do the barking.")

uploaded_file = st.file_uploader("Upload Rotowire-style CSV", type=["csv"])

if uploaded_file:
    try:
        df_raw = pd.read_csv(uploaded_file)
        df_raw.columns = df_raw.iloc[0]
        df_raw = df_raw[1:].reset_index(drop=True)
        df_raw = df_raw.rename(columns={"Team": "Team", "Moneyline": "Moneyline"})
        df_raw["Moneyline"] = pd.to_numeric(df_raw["Moneyline"], errors="coerce")
        df = df_raw[["Team", "Moneyline"]].dropna()

        st.subheader("Step 1: Select 8 Underdogs")
        df_sorted = df.sort_values(by="Moneyline", ascending=False)
        selected = st.multiselect("Pick 8 teams (usually +200 or higher):",
                                  options=df_sorted["Team"].tolist(),
                                  default=df_sorted["Team"].head(8).tolist())

        if len(selected) == 8:
            st.success("✅ 8 teams selected. Generating 56 parlays...")

            team_odds = dict(zip(df["Team"], df["Moneyline"]))
            results = []
            for combo in combinations(selected, 3):
                ml = [team_odds[t] for t in combo]

                def to_dec(ml): return (ml / 100 + 1) if ml > 0 else (100 / abs(ml)) + 1
                payout = round(10 * to_dec(ml[0]) * to_dec(ml[1]) * to_dec(ml[2]), 2)

                if payout > 1500:
                    comment = "🧠 CP: This one's hotter than a Melbourne sidewalk."
                elif payout > 800:
                    comment = "🐾 CP: Bark-worthy value, lad."
                else:
                    comment = "🦴 CP: Respectable chew, but don’t quit your job."

                results.append({
                    "Team 1": combo[0],
                    "Team 2": combo[1],
                    "Team 3": combo[2],
                    "Moneylines": f"{ml[0]}, {ml[1]}, {ml[2]}",
                    "Payout (from $10)": f"${payout}",
                    "CP Commentary": comment
                })

            results_df = pd.DataFrame(results)
            st.dataframe(results_df)

            csv = results_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Parlay Sheet (CSV)", csv, "cp_parlay_results.csv", "text/csv")
        elif len(selected) < 8:
            st.warning("Please select exactly 8 teams.")
        else:
            st.error("You've selected more than 8. Trim it down, champ.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")
