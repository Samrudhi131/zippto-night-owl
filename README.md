# Zippto Night Owl: do nights burn cash or build a habit?

**Answer: in their current form they lose money (₹-21.52 per night order), and the free-delivery lift faded to zero by week 8.** End free delivery, close nights in Gurugram and Hyderabad, and test Bengaluru and Mumbai with a stop rule.

- [CFO memo](docs/cfo_memo.pdf)
- [Report](docs/report.pdf) (data quality, unit economics, experiment, bonus, AI judgment)
- [Answer table with queries](docs/answers.md)
- Live dashboard: ADD STREAMLIT LINK HERE

## Run
    pip install -r requirements.txt
    python run_analysis.py   # SQL cleaning + 12 answers
    python experiment.py
    python extras.py         # robustness, scenarios, halo, forecast
    python verify.py         # independent pandas cross-check
    python build_report.py   # PDFs (needs DejaVu fonts, path set in the script)
    streamlit run app.py
