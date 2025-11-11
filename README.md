
# NEM12 → SQL (Simple UI)

A tiny Streamlit app: upload a NEM12 (MDFF) file, get PostgreSQL INSERT statements as a download.

## Run (Windows PowerShell)

```powershell
cd path\to\nem12-ui
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
Open the URL it shows (usually http://localhost:8501), upload your `.nem12`, click **Generate SQL**, then **Download**.
