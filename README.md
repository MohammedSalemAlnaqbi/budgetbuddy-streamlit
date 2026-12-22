# BudgetBuddy

A local Streamlit classroom demo for AIM 8604. The walkthrough uses Mohammed Salem Alnaqbi as its example freelancer. All financial records and events in the walkthrough are fictional.

## Run

Use Python 3.10 or newer. Open a terminal in this folder and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address localhost
```

## Walkthrough

1. Open **Record income** and save the prefilled AED 900 payment once.
2. Open **Review cash flow**. The six-month average should be AED 1,716.67 and the illustrative November 2026 estimate AED 2,476.67.
3. Open **Prepare summary**. Mark the invoice and expenses reviewed, leave the account statement pending, and download the text summary.
4. Reset the sample before repeating the demonstration.

The forecast uses a linear regression on monthly net cash flow. The explanation uses a fixed template populated with the displayed figures. The summary is a classroom example for human review. A lender makes any credit decision.
