
import streamlit as st
import pandas as pd
from itertools import combinations

# Set Streamlit app config
st.set_page_config(page_title="CP's Underdog Strike Team", layout="wide")

# Custom CSS styling for visuals
st.markdown("""
<style>
    body {
        background-color: #111;
        color: #e0e0e0;
    }
    .css-1d391kg { 
        background-color: #222; 
    }
    h1, h2, h3 {
        color: #f7c948;
    }
    .stButton>button {
        background-color: #0f766e;
        color: white;
        border-radius: 8px;
        height: 2.5em;
        width: 100%;
    }
    .stDataFrame {
        background-color: #1f1f1f;
        color: #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# Top header and intro
st.markdown("# 🔥 CP's Underdog Strike Team")
st.markdown("#### A Round Robin Parlay Engine for Warriors Who Bark at the Odds 🐾")
st.markdown("---")

# File upload
st.markdown("### 🗂️ Step 1: Upload Your Daily Odds CSV")
uploaded_file = st.file_uploader("Drop the Rotowire CSV here, Lad. Let's see what the books are hiding.", type=["csv"])

# App logic
if uploaded_file:
    try:
        df_raw = pd.read_csv(uploaded_file)
        df_raw.columns = df_raw.iloc[0]
        df_raw = df_raw[1:].reset_index(drop=True)
        df_raw = df_raw.rename(columns={"Team": "Team", "Moneyline": "Moneyline"})
        df_raw["Moneyline"] = pd.to_numeric(df_raw["Moneyline"], errors="coerce")
        df = df_raw[["Team", "Moneyline"]].dropna()

        st.markdown("### 🎯 Step 2: Select 8 Underdog Teams")
        df_sorted = df.sort_values(by="Moneyline", ascending=False)
        selected = st.multiselect("Choose the dogs with the loudest bark (usually +200 or higher):",
                                  options=df_sorted["Team"].tolist(),
                                  default=df_sorted["Team"].head(8).tolist())

        if len(selected) == 8:
            st.success("✅ 8 teams selected. Generating 56 round robin parlays...")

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
            st.markdown("### 📊 Your 56 Round Robin Combos")
            st.dataframe(results_df)

            csv = results_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Results as CSV", csv, "cp_parlay_results.csv", "text/csv")
        elif len(selected) < 8:
            st.warning("Please select exactly 8 teams.")
        else:
            st.error("You've selected more than 8. Trim it down, champ.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")

# Footer
st.markdown("---")
st.markdown("##### Powered by CPknows.com 💥 | Engineered by Jay & CP 🧠🐾")
