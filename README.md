
# NEM12 → SQL (Simple UI)

A tiny Streamlit app: upload a NEM12 (MDFF) file, get PostgreSQL INSERT statements as a download.

## Run (Windows PowerShell)

```powershell
cd path\to\nem12-ui
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```
Open the URL it shows (usually http://localhost:8501), upload your `.nem12`, click **Generate SQL**, then **Download**.


==========================================================================
(Q1)Technology Choices and Rationale 

I chose technologies that were fast to build, simple to maintain, and realistic for a production-style data workflow:

Python — clean syntax, strong standard library for file parsing, and ideal for quick prototyping and data transformation.

Streamlit — provides a lightweight web UI that works instantly without frontend or backend setup.

PostgreSQL — realistic target database that supports ON CONFLICT and high-volume inserts.

Plain streaming I/O — processes files line-by-line instead of loading everything into memory, enabling the tool to handle very large datasets.

The combination of these tools makes the project both practical and scalable. It works for small samples and for multi-million-row datasets without any architecture changes.



==========================================================================
(Q2) What I Would Improve with More Time 

If I had more time, I’d focus on:

Adding a COPY FROM mode (bulk ingestion for PostgreSQL) for 100× faster loads.

Expanding automated tests to cover malformed records, missing intervals, and data validation.

Adding a progress bar or file processing indicator in the UI.

Exposing the logic as an API using FastAPI for automation and integration.

Adding better logging and validation to make the tool production-ready.


==========================================================================
(Q3)Design and Implementation 

The design is intentionally modular and easy to reason about:

Parse — read NEM12 records line-by-line (streaming, constant memory).

Transform — convert to timestamped consumption readings.

Emit — generate batched SQL insert statements (default 500 per batch).

Each part is separate, reusable, and testable.

Design principles:

Streaming parser → handles huge files efficiently.

Batch inserts → improves database write speed.

Conflict-safe SQL → allows safe re-runs.

Minimal dependencies → fewer moving parts.

Same logic shared between CLI and web app → maintainable and consistent.
