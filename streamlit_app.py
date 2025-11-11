
import streamlit as st
from io import StringIO, TextIOWrapper
from datetime import datetime, timedelta
from typing import Iterator, Tuple, Optional, List

st.set_page_config(page_title="NEM12 → SQL", page_icon="⚡", layout="centered")

st.title("NEM12 → SQL INSERT Generator")
st.caption("Upload a NEM12 (MDFF) file and download PostgreSQL INSERT statements for `meter_readings`.")

with st.expander("Table schema (target)"):
    st.code('''create table meter_readings (
  id uuid default gen_random_uuid() not null,
  "nmi" varchar(10) not null,
  "timestamp" timestamp not null,
  "consumption" numeric not null,
  constraint meter_readings_pk primary key (id),
  constraint meter_readings_unique_consumption unique ("nmi", "timestamp")
);''', language="sql")

def _split_csv_line(line: str) -> List[str]:
    return [p.strip() for p in line.rstrip("\n\r").split(",")]

def _expected_intervals(m: int) -> Optional[int]:
    return {5:288, 15:96, 30:48, 60:24}.get(m)

def _is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except Exception:
        return False

def parse_nem12_to_rows(lines: Iterator[str]) -> Iterator[Tuple[str, datetime, float]]:
    current_nmi: Optional[str] = None
    interval_len: Optional[int] = None

    for raw in lines:
        if not raw.strip():
            continue
        parts = _split_csv_line(raw)
        if not parts:
            continue

        rec = parts[0]
        if rec == "200":
            current_nmi = parts[1] if len(parts) > 1 else None
            try:
                interval_len = int(parts[8]) if len(parts) > 8 and parts[8] else None
            except Exception:
                interval_len = None
            continue

        if rec == "300":
            if current_nmi is None or len(parts) < 2:
                continue
            try:
                date = datetime.strptime(parts[1], "%Y%m%d")
            except Exception:
                continue

            values = parts[2:]
            step = interval_len or 30
            expected = _expected_intervals(step) or len(values)
            values = values[:expected]

            t = date
            delta = timedelta(minutes=step)
            for v in values:
                if _is_number(v):
                    yield (current_nmi, t, float(v))
                t += delta

def batched(it, n: int):
    buf = []
    for x in it:
        buf.append(x)
        if len(buf) >= n:
            yield buf
            buf = []
    if buf:
        yield buf

def generate_sql_text(lines: Iterator[str], batch_size: int, on_conflict: bool) -> str:
    rows = parse_nem12_to_rows(lines)
    out = StringIO()
    for chunk in batched(rows, batch_size):
        vals = []
        for nmi, ts, cons in chunk:
            ts_s = ts.strftime("%Y-%m-%d %H:%M:%S")
            vals.append(f"('{nmi}','{ts_s}',{cons})")
        stmt = 'INSERT INTO meter_readings ("nmi","timestamp","consumption") VALUES\n  ' + ",\n  ".join(vals)
        if on_conflict:
            stmt += '\nON CONFLICT ("nmi","timestamp") DO NOTHING;\n'
        else:
            stmt += ';\n'
        out.write(stmt)
    return out.getvalue()

uploaded = st.file_uploader("Upload .nem12 / .csv", type=["nem12","csv","txt"])

col1, col2, col3 = st.columns([1,1,1])
with col1:
    batch_size = st.number_input("Batch size", min_value=1, max_value=5000, value=500, step=50)
with col2:
    on_conflict = st.checkbox('ON CONFLICT ("nmi","timestamp") DO NOTHING', value=True)
with col3:
    preview_rows = st.number_input("Preview rows", min_value=0, max_value=200, value=20, step=5)

if uploaded is not None:
    text_stream = TextIOWrapper(uploaded, encoding="utf-8", errors="ignore")
    text_stream.seek(0)
    all_lines = text_stream.read().splitlines(True)

    st.subheader("Preview of input")
    st.code("".join(all_lines[:10]))

    if st.button("Generate SQL"):
        sql_text = generate_sql_text(iter(all_lines), batch_size=batch_size, on_conflict=on_conflict)

        st.success("SQL generated.")
        if preview_rows > 0:
            st.subheader("Preview of SQL")
            st.code("\n".join(sql_text.splitlines()[:preview_rows]), language="sql")

        st.download_button(
            "Download inserts.sql",
            data=sql_text.encode("utf-8"),
            file_name="inserts.sql",
            mime="application/sql",
        )
else:
    st.info("Upload a NEM12 file to begin.")
