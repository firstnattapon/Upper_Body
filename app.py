from __future__ import annotations

import json
from pathlib import Path

import requests
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# Page Config & Full-Viewport CSS (Isolated Biomechanics 3D App)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Biomechanics 3D",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

FULL_VIEWPORT_CSS = """
<style>
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
.block-container,
[data-testid="stVerticalBlock"] {
  background-color: #0c1015 !important;
  color: #edf2f7 !important;
  margin: 0 !important;
  padding: 0 !important;
  overflow: hidden !important;
  height: 100vh !important;
  height: 100dvh !important;
  max-height: 100vh !important;
  max-height: 100dvh !important;
  min-height: 0 !important;
  width: 100% !important;
  max-width: 100% !important;
  gap: 0 !important;
}
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
  display: none !important;
}
[data-testid="stElementContainer"]:has(style) {
  display: none !important;
}
[data-testid="stElementContainer"]:has(iframe),
[data-testid="stCustomComponentV1"] {
  margin: 0 !important;
  padding: 0 !important;
  width: 100% !important;
  height: 100vh !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  min-height: 0 !important;
  overflow: hidden !important;
}
iframe[title="st.iframe"],
[data-testid="stMain"] iframe {
  position: fixed !important;
  inset: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  width: 100% !important;
  height: 100vh !important;
  height: 100dvh !important;
  border: 0 !important;
  display: block !important;
  z-index: 1 !important;
}
</style>
"""


# ---------------------------------------------------------------------------
# Google Sheets (Apps Script) Secrets & Pre-Fetch for Biomechanics 3D
# ---------------------------------------------------------------------------
def get_sheet_secrets() -> tuple[str, str]:
    try:
        url = str(st.secrets.get("SHEET_URL", "")).strip().strip('"').strip("'")
        key = str(st.secrets.get("SHEET_KEY", "")).strip().strip('"').strip("'")
        return url, key
    except Exception:
        return "", ""


def _validate_sheet_url(url: str) -> str:
    if not url:
        return ""
    if "docs.google.com/spreadsheets" in url:
        return (
            "ลิงก์ SHEET_URL เป็นลิงก์หน้า Google Sheets ไม่ใช่ลิงก์ Web App — "
            "ไปที่ Apps Script → การทำให้ใช้งานได้ (Deploy) → ก๊อป Web app URL ที่ลงท้ายด้วย /exec"
        )
    if "/edit" in url or url.endswith("/dev"):
        return (
            "ลิงก์ SHEET_URL ต้องเป็น Web app URL ที่ลงท้ายด้วย /exec "
            "(ไม่ใช่ /edit หรือ /dev)"
        )
    return ""


def _parse_apps_script_response(resp: requests.Response) -> tuple[dict | None, str]:
    raw = (resp.text or "").strip()
    final_url = str(getattr(resp, "url", "") or "")
    low = raw[:600].lower()
    if (
        "accounts.google.com" in final_url
        or "servicelogin" in low
        or "<html" in low
        or "<!doctype html" in low
    ):
        if "script function not found" in low:
            return (
                None,
                "ไม่พบฟังก์ชัน doGet/doPost ใน Apps Script — ตรวจสอบว่าวางโค้ด apps_script.gs ครบและกดบันทึกแล้ว",
            )
        return (
            None,
            "Google Apps Script ส่งหน้าล็อกอินกลับมาแทน JSON — "
            "ไปที่ Apps Script → การทำให้ใช้งานได้ (Deploy) → จัดการการทำให้ใช้งานได้ → "
            "แก้ 'ผู้ที่มีสิทธิ์เข้าถึง (Who has access)' เป็น 'ทุกคน (Anyone)' แล้วกดบันทึก (จากนั้นรีเฟรชหน้าเว็บ)",
        )
    if not raw:
        return None, "Google Apps Script ตอบกลับเป็นค่าว่าง — ตรวจสอบการ Deploy เป็น Web App อีกครั้ง"
    try:
        return json.loads(raw), ""
    except Exception as exc:
        return None, f"Google Apps Script ตอบกลับไม่ใช่ JSON ({exc})"


@st.cache_data(ttl=60, show_spinner=False)
def _fetch_sheet_rows_cached(url: str, key: str) -> list[dict]:
    resp = requests.get(
        url,
        params={"key": key},
        headers={"Accept": "application/json"},
        allow_redirects=True,
        timeout=15,
    )
    resp.raise_for_status()
    data, parse_err = _parse_apps_script_response(resp)
    if parse_err:
        raise ValueError(parse_err)
    if not data or not data.get("ok"):
        raise ValueError(f"Google Sheets ตอบกลับผิดพลาด: {(data or {}).get('error', 'Invalid key')}")
    return list(data.get("rows", []))


def fetch_sheet_rows(url: str, key: str) -> tuple[list[dict], str]:
    if not url:
        return [], ""
    url_err = _validate_sheet_url(url)
    if url_err:
        return [], url_err
    try:
        return _fetch_sheet_rows_cached(url, key), ""
    except ValueError as exc:
        return [], str(exc)
    except Exception as exc:
        return [], f"เชื่อมต่อ Google Sheets ไม่ได้ชั่วคราว ({exc})"


# ---------------------------------------------------------------------------
# Render Isolated Full-Viewport Biomechanics 3D Studio
# ---------------------------------------------------------------------------
def render_biomechanics_3d() -> None:
    html_path = Path(__file__).parent / "upper-body-biomechanics-3d.html"
    if not html_path.exists():
        st.error("ไม่พบไฟล์ `upper-body-biomechanics-3d.html` ในโฟลเดอร์เดียวกับ `app.py`")
        return

    sheet_url, sheet_key = get_sheet_secrets()
    logs, sheet_err = fetch_sheet_rows(sheet_url, sheet_key)

    html_src = html_path.read_text(encoding="utf-8")
    cfg_payload = json.dumps(
        {
            "url": sheet_url,
            "key": sheet_key,
            "logs": logs,
            "error": sheet_err,
            "inStreamlit": True,
            "initCat": "back",
            "hideTopbar": False,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")
    inject_tag = f"<script>window.__BIO3D_SHEET_CFG__={cfg_payload};</script>\n"
    if "</head>" in html_src:
        html_src = html_src.replace("</head>", inject_tag + "</head>", 1)
    else:
        html_src = inject_tag + html_src

    st.markdown(FULL_VIEWPORT_CSS, unsafe_allow_html=True)
    components.html(html_src, height=700, scrolling=True)


render_biomechanics_3d()
