# Talent Market Scout Agent
A LangGraph agent that turns a hiring request into an evidence-backed market brief (JSON and Markdown).
Free stack: Groq (gpt-oss-120b, fallback gpt-oss-20b), Adzuna, Frankfurter for currency conversion.

## Run with one command
No Python or manual environment needed. The first run needs internet and downloads everything;
it then asks for your three free keys once and saves them in `.env`.

    .\run.bat          # Windows
    bash run.sh        # Mac or Linux

Sample runs (on Mac or Linux use `bash run.sh` instead of `.\run.bat`):

    .\run.bat --role "Data Analyst" --location "Bangalore" --out samples/clear
    .\run.bat --role "Engineer" --location "Texas" --out samples/ambiguous

## Deploy (Streamlit Community Cloud)
Point a new app at `app.py` and add the `.env` values under Secrets in TOML form (`KEY = "value"`).

## Known limitations
- Adzuna returns shortened descriptions, so skills are under-counted.
- Hourly and monthly pay are detected by size, which can misclassify outliers.
- No talent-supply data, so the hiring outlook is a demand-side judgement.
- Memory is in-process: paused runs are lost on restart. No long-term preference store.
- Free-tier rate limits make large runs slow.
