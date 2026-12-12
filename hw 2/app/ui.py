import pandas as pd
import streamlit as st
from app.common import connect

st.set_page_config(page_title="Fraud stream", layout="wide")
st.title("Результаты скоринга")
if st.button("Посмотреть результаты"):
    with connect() as db:
        rows = db.execute("SELECT transaction_id,score,model_version,amount,us_state,recorded_at FROM scores WHERE fraud_flag=1 ORDER BY recorded_at DESC LIMIT 10").fetchall()
        st.dataframe(pd.DataFrame(rows, columns=["transaction_id","score","model_version","amount","us_state","recorded_at"]))
        scores = db.execute("SELECT score FROM scores ORDER BY recorded_at DESC LIMIT 100").fetchall()
        import plotly.express as px
        st.plotly_chart(px.histogram(pd.DataFrame(scores, columns=["score"]), x="score", nbins=20))
