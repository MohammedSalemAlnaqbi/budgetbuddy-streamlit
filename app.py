from datetime import date
from math import isfinite

import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.linear_model import LinearRegression

st.set_page_config(page_title="BudgetBuddy", page_icon="📒", layout="wide")

AMOUNT = "Amount (AED)"
CHECKS = {
    "invoice": "Match the October payment to its invoice",
    "records": "Check expenses against business records",
    "statement": "Find the latest account statement",
}
SAMPLE_PAYMENT = date(2026, 10, 26)


def sample_transactions():
    incomes = [5200, 6100, 4800, 6500, 5700, 6200]
    expenses = [3900, 4200, 4050, 4500, 4100, 4350]
    rows = []
    for month, income, expense in zip(range(5, 11), incomes, expenses):
        rows.extend([
            {"Date": date(2026, month, 10), "Type": "Income", "Description": "Client payments", AMOUNT: float(income)},
            {"Date": date(2026, month, 20), "Type": "Expense", "Description": "Business expenses", AMOUNT: float(expense)},
        ])
    return pd.DataFrame(rows)


def money(x):
    return f"AED {x:,.2f}"

def monthly_summary(data):
    if data.empty:
        return pd.DataFrame(columns=["Month", "Income", "Expenses", "Net"])
    temp = data.copy()
    temp["Month"] = pd.to_datetime(temp["Date"]).dt.to_period("M").astype(str)
    pivot = temp.pivot_table(index="Month", columns="Type", values="Amount (AED)",
                             aggfunc="sum", fill_value=0).reset_index()
    if "Income" not in pivot:
        pivot["Income"] = 0.0
    if "Expense" not in pivot:
        pivot["Expense"] = 0.0
    pivot = pivot.rename(columns={"Expense": "Expenses"})
    pivot["Net"] = pivot["Income"] - pivot["Expenses"]
    return pivot.sort_values("Month")

def forecast_next_month(summary):
    # Educational MVP: linear regression on monthly net cash flow.
    # With fewer than three months, use the latest observed value.
    if summary.empty:
        return 0.0, "Not enough transaction data yet."
    y = summary["Net"].astype(float).values
    if len(y) >= 3:
        month_numbers = pd.PeriodIndex(summary["Month"], freq="M").asi8
        elapsed = (month_numbers - month_numbers[0]).reshape(-1, 1)
        model = LinearRegression().fit(elapsed, y)
        prediction = float(model.predict([[int(elapsed[-1, 0]) + 1]])[0])
        method = "Linear regression using monthly net cash-flow history."
    else:
        prediction = float(y[-1])
        method = "Latest-month estimate; add more months for a trend forecast."
    return prediction, method

def reset():
    st.session_state["transactions"] = sample_transactions()
    for key in CHECKS:
        st.session_state[f"check_{key}"] = False


def prepare_summary(months, forecast, review):
    lines = [
        "BudgetBuddy | Credit-preparation summary",
        "Mohammed Salem Alnaqbi | Abu Dhabi freelance designer in a fictional scenario",
        "Classroom example using fictional transaction records.",
        f"Recorded period: {months.iloc[0]['Month']} through {months.iloc[-1]['Month']}",
        f"Observed average monthly net: {money(months['Net'].mean())}",
        f"Illustrative next-month estimate: {money(forecast)}",
        "",
        "Month | Income | Expenses | Net",
    ]
    for row in months.itertuples(index=False):
        lines.append(f"{row.Month} | {money(row.Income)} | {money(row.Expenses)} | {money(row.Net)}")
    lines.extend(["", "Evidence review"])
    lines.extend(f"{'Reviewed' if review[key] else 'Pending'}: {label}" for key, label in CHECKS.items())
    lines.extend(["", "Check the figures and documents before sharing. The lender makes the credit decision."])
    return "\n".join(lines)


if "transactions" not in st.session_state:
    reset()

with st.sidebar:
    st.title("BudgetBuddy")
    st.caption("Credit preparation for UAE freelancers")
    page = st.radio("Freelancer journey", ["1. Record income", "2. Review cash flow", "3. Prepare summary"])
    st.divider()
    st.caption("Fictional demo data. Entries are kept in this session.")
    st.button("Reset demo data", on_click=reset)

st.caption("CLASSROOM DEMO  /  ABU DHABI")
st.title(page.split(". ", 1)[1])
st.markdown("**Mohammed Salem Alnaqbi** is a freelance designer in this fictional working-capital scenario.")
data = st.session_state.transactions
months = monthly_summary(data)
forecast, method = forecast_next_month(months)
next_month = (pd.Period(months.iloc[-1]["Month"], freq="M") + 1).strftime("%B %Y")

if page == "1. Record income":
    st.write("Add the AED 900 client payment received in October.")
    with st.form("transaction"):
        left, right = st.columns(2)
        transaction_date = left.date_input("Date received or paid", value=SAMPLE_PAYMENT)
        kind = right.selectbox("Transaction type", ["Income", "Expense"])
        amount = left.number_input("Amount (AED)", min_value=0.0, value=900.0, step=50.0, format="%.2f")
        description = right.text_input("Description", value="October design invoice")
        submitted = st.form_submit_button("Save transaction", type="primary")
    if submitted:
        if not isfinite(amount) or amount <= 0 or not description.strip():
            st.error("Enter a positive amount and a description.")
        else:
            row = pd.DataFrame([{"Date": transaction_date, "Type": kind, "Description": description.strip(), AMOUNT: amount}])
            st.session_state.transactions = pd.concat([data, row], ignore_index=True)
            for key in CHECKS:
                st.session_state.pop(f"check_{key}", None)
            st.session_state["saved_payment"] = True
            st.rerun()
    if st.session_state.pop('saved_payment', False):
        st.success('Transaction saved')
    st.subheader("Recent entries")
    st.dataframe(data.sort_values("Date", ascending=False).head(6), width="stretch", hide_index=True)

elif page == "2. Review cash flow":
    a, b, c = st.columns(3)
    a.metric("Average monthly net", money(months["Net"].mean()))
    b.metric("Latest monthly net", money(months.iloc[-1]["Net"]))
    c.metric(f"{next_month} estimate", money(forecast))
    chart = px.bar(months, x="Month", y="Net", labels={"Month": "Month", "Net": "Net cash flow (AED)"})
    chart.update_traces(marker_color="#137A65", hovertemplate="%{x}<br>AED %{y:,.2f}<extra></extra>")
    chart.update_layout(height=275, margin=dict(l=8, r=8, t=15, b=8))
    st.plotly_chart(chart, width="stretch")
    st.caption(f"{method} Classroom illustration based on {len(months)} recorded months. Review unusual or missing entries before using a forecast.")
    st.subheader("Example explanation")
    st.write(f"The recorded monthly average is {money(months['Net'].mean())}. The estimate for {next_month} is {money(forecast)}. Confirm the latest invoice payment and account statement before preparing your summary.")
    st.caption("This explanation uses the figures currently shown.")

else:
    a, b = st.columns(2)
    a.metric("Average monthly net", money(months["Net"].mean()))
    b.metric(f"{next_month} estimate", money(forecast))
    st.subheader("Review supporting records")
    review = {
        key: st.checkbox(label, key=f"check_{key}")
        for key, label in CHECKS.items()
    }
    pending = sum(not value for value in review.values())
    st.caption(f"{pending} item{'s' if pending != 1 else ''} pending. The export records the checklist status.")
    st.download_button(
        "Download preparation summary",
        data=prepare_summary(months, forecast, review),
        file_name="BudgetBuddy_Mohammed_Salem_Alnaqbi_Preparation_Summary.txt",
        mime="text/plain",
        type="primary",
    )
    st.caption("Illustrative records for review. The lender makes the credit decision.")
