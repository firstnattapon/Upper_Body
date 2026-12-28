from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# Page Config & Warm Obsidian Custom CSS (matches upper-body-biomechanics-3d.html)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Biomechanics 3D · ตารางฝึกทุกวัน 30 นาที",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
:root {
  --bg: #0c1015;
  --surface: #141a22;
  --surface-2: #1b232e;
  --border: rgba(255,255,255,0.09);
  --accent: #f5a623;
  --text: #edf2f7;
  --muted: #93a4b8;
}
.stApp { background-color: var(--bg); color: var(--text); }
header[data-testid="stHeader"] {
  background: rgba(12,16,21,0.88) !important;
  backdrop-filter: blur(10px);
}
.block-container {
  max-width: 1120px;
  padding-top: 3.75rem !important;
  padding-bottom: 3rem !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
  padding-top: 8px !important;
  padding-bottom: 10px !important;
  font-size: 14.5px !important;
  font-weight: 700 !important;
}
.today-banner {
  background: linear-gradient(180deg, rgba(245,166,35,0.09), rgba(20,26,34,0.96) 72%);
  border: 1px solid rgba(245,166,35,0.34);
  border-radius: 16px;
  padding: 18px 20px;
  margin-bottom: 14px;
}
.today-date-pill {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  background: #1b232e;
  border: 1px solid rgba(255,255,255,0.14);
  font-size: 12.5px;
  font-weight: 600;
  color: #dce6f1;
  margin-bottom: 6px;
}
.today-title { margin: 0 0 4px 0; font-size: 24px; font-weight: 800; line-height: 1.25; }
.today-sub { margin: 0; font-size: 13.5px; color: #9eb0c4; }
.ex-card {
  background: #141a22;
  border: 1px solid rgba(255,255,255,0.09);
  border-radius: 15px;
  padding: 15px 17px 12px 17px;
  margin-bottom: 8px;
}
.ex-card.done {
  border-color: rgba(52,211,153,0.45);
  background: linear-gradient(180deg, rgba(52,211,153,0.06), #141a22 50%);
}
.ex-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; flex-wrap: wrap; }
.ex-title { font-size: 16px; font-weight: 750; color: #edf2f7; }
.ex-badges { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 5px; }
.badge-ang {
  padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 700;
  background: rgba(245,166,35,0.14); color: #ffca6b; border: 1px solid rgba(245,166,35,0.34);
}
.badge-tgt {
  padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 600;
  background: #1b232e; color: #d3dfec; border: 1px solid rgba(255,255,255,0.09);
}
.badge-rec {
  padding: 2px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
  background: rgba(52,211,153,0.14); color: #6ee7b7; border: 1px solid rgba(52,211,153,0.36);
}
.badge-up {
  padding: 2px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
  background: rgba(245,166,35,0.18); color: #ffda8a; border: 1px solid rgba(245,166,35,0.42);
}
.ex-eq-tip {
  font-size: 12.2px; color: #a7b8ca; margin-top: 7px; line-height: 1.48;
}
.ex-eq-tip b { color: #ffca6b; }
.ex-eq-warn {
  font-size: 12px; color: #fca5a5; margin-top: 4px; line-height: 1.4;
}
.ex-cue { font-size: 12.5px; color: #a7b8ca; margin: 7px 0 6px 0; line-height: 1.5; }
.ex-last { font-size: 12.5px; color: #93a4b8; margin-bottom: 4px; }
.ex-last.ok { color: #6ee7b7; font-weight: 650; }
.stp-box {
  background: #1b232e; border: 1px solid rgba(255,255,255,0.12);
  border-radius: 10px; padding: 6px 8px; text-align: center;
  font-size: 15px; font-weight: 800; color: #ffffff;
  min-height: 38px; display: flex; align-items: center; justify-content: center;
}
.stp-box small { font-size: 12px; font-weight: 500; color: #93a4b8; margin-left: 3px; }
div[data-testid="stTextInput"] > div > div {
  background: #1b232e !important;
  border: 1px solid rgba(255,255,255,0.14) !important;
  border-radius: 10px !important;
}
div[data-testid="stTextInput"] input {
  background: transparent !important;
  color: #ffffff !important;
  text-align: center !important;
  font-size: 14.5px !important;
  font-weight: 800 !important;
  padding: 6px 8px !important;
  height: 36px !important;
}
div[data-testid="stTextInput"] > div > div:focus-within {
  border-color: rgba(245,166,35,0.68) !important;
  box-shadow: 0 0 0 1px rgba(245,166,35,0.38) !important;
}
div[data-testid="stRadio"] > div[role="radiogroup"] {
  gap: 8px !important;
  flex-wrap: wrap !important;
}
div[data-testid="stRadio"] label[data-baseweb="radio"] {
  background: #141a22;
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 9px;
  padding: 4px 12px 4px 8px !important;
  margin-right: 0 !important;
}
.wstep-lbl {
  font-size: 12px; font-weight: 700; color: #9eb0c4; margin: 2px 0 3px 2px;
}
.week-strip { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.w-pill {
  padding: 4px 9px; border-radius: 8px; font-size: 12px; font-weight: 650;
  border: 1px solid rgba(255,255,255,0.1); background: #1b232e; color: #9eb0c4;
}
.w-pill.push { background: rgba(245,166,35,0.14); border-color: rgba(245,166,35,0.36); color: #ffca6b; }
.w-pill.pull { background: rgba(96,165,250,0.14); border-color: rgba(96,165,250,0.36); color: #93c5fd; }
.w-pill.shld { background: rgba(52,211,153,0.13); border-color: rgba(52,211,153,0.35); color: #6ee7b7; }
.w-pill.today { box-shadow: 0 0 0 2px #ffffff; color: #ffffff; }
div[data-testid="stButton"] > button {
  border-radius: 10px !important;
  font-weight: 700 !important;
}
.lg-hero {
  background: linear-gradient(155deg, rgba(52,211,153,0.11), rgba(20,26,34,0.96) 58%, rgba(245,166,35,0.08));
  border: 1px solid rgba(52,211,153,0.34);
  border-radius: 16px; padding: 20px 22px; margin-bottom: 14px;
}
.lg-pill {
  display: inline-block; padding: 3px 11px; border-radius: 999px;
  background: rgba(52,211,153,0.14); border: 1px solid rgba(52,211,153,0.38);
  color: #6ee7b7; font-size: 12px; font-weight: 700; margin-bottom: 8px;
}
.lg-hero h1 { margin: 0 0 8px 0; font-size: 24px; font-weight: 800; line-height: 1.28; color: #f3f7fb; }
.lg-hero h1 em { font-style: normal; color: #f5a623; }
.lg-hero p { margin: 0; font-size: 14px; line-height: 1.68; color: #cdd8e5; }
.lg-core {
  margin-top: 12px; padding: 11px 14px; border-radius: 11px;
  background: rgba(245,166,35,0.10); border: 1px solid rgba(245,166,35,0.32);
  font-size: 13.5px; line-height: 1.6; color: #f6e2bb;
}
.lg-core b { color: #ffca6b; }
.lg-sec {
  background: #141a22; border: 1px solid rgba(255,255,255,0.09);
  border-radius: 16px; padding: 18px 20px; margin-bottom: 14px;
}
.lg-sec h2 { margin: 0 0 6px 0; font-size: 18.5px; font-weight: 800; color: #f3f7fb; line-height: 1.35; }
.lg-num {
  display: inline-flex; align-items: center; justify-content: center;
  width: 24px; height: 24px; border-radius: 7px; margin-right: 8px; vertical-align: middle;
  background: rgba(245,166,35,0.16); border: 1px solid rgba(245,166,35,0.42);
  color: #f5a623; font-size: 13px; font-weight: 800;
}
.lg-sub { margin: 0 0 14px 0; font-size: 13.5px; color: #9eb0c4; line-height: 1.6; }
.lg-grid3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px; }
.lg-grid2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 10px; }
.lg-card {
  background: #1b232e; border: 1px solid rgba(255,255,255,0.09);
  border-radius: 13px; padding: 14px 15px;
}
.lg-card.sag { border-top: 3px solid #f5a623; }
.lg-card.fro { border-top: 3px solid #34d399; }
.lg-card.tra { border-top: 3px solid #60a5fa; }
.lg-card-title { font-size: 15px; font-weight: 750; color: #f3f7fb; margin-bottom: 2px; }
.lg-card-sub { font-size: 11.8px; color: #93a4b8; margin-bottom: 10px; }
.lg-row {
  padding: 8px 10px; border-radius: 9px; margin-bottom: 7px;
  background: #121821; border: 1px solid rgba(255,255,255,0.07);
  font-size: 13px; line-height: 1.5; color: #d6e0ea;
}
.lg-tag {
  display: inline-block; margin-top: 4px; padding: 2px 8px; border-radius: 999px;
  font-size: 11.8px; font-weight: 700;
  background: rgba(245,166,35,0.14); color: #ffca6b; border: 1px solid rgba(245,166,35,0.34);
}
.lg-card.fro .lg-tag { background: rgba(52,211,153,0.14); color: #6ee7b7; border-color: rgba(52,211,153,0.34); }
.lg-card.tra .lg-tag { background: rgba(96,165,250,0.14); color: #93c5fd; border-color: rgba(96,165,250,0.34); }
.lg-trick {
  padding: 8px 10px; border-radius: 9px;
  background: rgba(52,211,153,0.09); border: 1px solid rgba(52,211,153,0.28);
  font-size: 12.5px; line-height: 1.55; color: #c7f5e4;
}
.lg-trick b { color: #6ee7b7; }
.lg-note {
  margin-top: 12px; padding: 11px 14px; border-radius: 11px;
  background: rgba(96,165,250,0.09); border: 1px solid rgba(96,165,250,0.28);
  font-size: 13px; line-height: 1.6; color: #d6e7fc;
}
.lg-note b { color: #93c5fd; }
.lg-mech {
  background: #1b232e; border: 1px solid rgba(255,255,255,0.09);
  border-radius: 12px; padding: 13px 14px;
}
.lg-mech b { display: block; font-size: 13.8px; color: #f3f7fb; margin-bottom: 4px; }
.lg-mech p { margin: 0; font-size: 12.8px; line-height: 1.58; color: #b8c6d6; }
.lg-mech strong { color: #ffca6b; }
.lg-foot {
  margin-top: 12px; padding: 10px 13px; border-radius: 9px;
  background: rgba(255,255,255,0.035); border-left: 3px solid #f5a623;
  font-size: 12.8px; line-height: 1.58; color: #c2cfdd;
}
.lg-res {
  margin-top: 10px; padding: 14px 16px; border-radius: 12px;
  background: #151c26; border: 1px solid rgba(52,211,153,0.36);
}
.lg-res-m { font-size: 15.5px; font-weight: 800; color: #6ee7b7; margin-bottom: 6px; }
.lg-res p { margin: 0 0 5px 0; font-size: 13px; line-height: 1.58; color: #cdd8e4; }
.lg-res p:last-child { margin-bottom: 0; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Workout Split Data (Exact 3 Groups × 3 Exercises × 3 Sets = 30 min/day)
# ---------------------------------------------------------------------------
TZ_TH = ZoneInfo("Asia/Bangkok")
WEIGHT_STEPS = [1.25, 1.5, 2.0]
TH_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]  # weekday(): 0=Mon..6=Sun
TH_MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]

GROUPS = {
    "A": {
        "code": "A",
        "tone": "push",
        "color": "#ffca6b",
        "tag": "กลุ่ม A · อก + หลังแขน",
        "title": "อกกลาง + อกบน (ไม่ใช้ม้านั่ง) + หลังแขน",
        "meta": "3 ท่า × 3 เซต = 9 เซต · ~27–29 นาที",
        "items": [
            {
                "id": "d1_bench",
                "name": "Dumbbell Bench Press",
                "angle": "45°",
                "angle_lbl": "มุมศอก 45°",
                "target": "อกกลาง (Mid Pecs)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 90 วิ",
                "cue": "กางศอก ~45° ถนอมข้อไหล่ ลดช้าลงแนวนมแล้วยืดเต็มที่ ดันขึ้นหยุดก่อนล็อกข้อศอก (~90% ROM) ไม่ล็อกพักด้านบน (ไม่มีม้าใช้ Floor Press 0° แทนได้)",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> — บีบเข้ากลางอกได้สุด วางมุมศอก 45° สบายข้อไหล่ และปลอดภัยกว่าตอนเล่นคนเดียว (บาร์เบลใส่น้ำหนักรวมได้หนักกว่าถ้ามีแร็คเซฟ)",
                "def_w": 10.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d1_upper_scoop",
                "name": "Standing Dumbbell Scoop Fly",
                "angle": "45°",
                "angle_lbl": "หุบเฉียง 45° · หงายมือ",
                "target": "อกบน (ไม่ใช้ม้านั่ง)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 75 วิ",
                "cue": "ยืนอกผาย หงายฝ่ามือ กวาดเฉียงขึ้นหยุดพอดีระดับไหปลาร้า (~45° · แรงบิด 100%) ค้างบีบ 1 วิ ไม่เหวี่ยงสูงเลยระดับไหล่",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> (ดีที่สุด) — หงายฝ่ามือกวาดเฉียงขึ้นหุบเข้าหากันระดับไหปลาร้าได้อิสระ โดนอกบนตรงแนวใยกล้ามเนื้อ บาร์เบลหุบแขนเข้าหากันไม่ได้",
                "eq_warn_bb": "⚠️ ท่า Scoop Fly ต้องหุบแขนเข้าหากัน บาร์เบลทำไม่ได้ — แนะนำใช้ดัมเบล (หรือเปลี่ยนเป็น Landmine Press แทนครับ)",
                "def_w": 5.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d1_triceps",
                "name": "Overhead Dumbbell Triceps Extension",
                "angle": "30°",
                "angle_lbl": "มุมศอก 30°",
                "target": "หลังแขน (ไตรเซ็ปส์หัวยาว)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 75 วิ",
                "cue": "ประคองดัมเบลหลังหัว กางศอก ~30° พับลงลึกกว่า 90° ยืดหัวยาวเต็มพิกัด แล้วเหยียดขึ้นหยุดก่อนล็อกข้อศอก (~90% ROM) ไม่ล็อกพักด้านบน",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> — ยกข้ามหัวคนเดียวง่าย ไม่ตึงข้อมือ และยืดหัวยาวได้ลึก (บาร์เบลควรใช้คานโค้ง EZ-Bar คานตรงมักตึงข้อศอก/ข้อมือ)",
                "def_w": 8.0,
                "def_r": "10-15",
                "max_r": 15,
            },
        ],
    },
    "B": {
        "code": "B",
        "tone": "pull",
        "color": "#93c5fd",
        "tag": "กลุ่ม B · หลัง + หน้าแขน",
        "title": "ปีก (0°) + หลังบน/ไหล่หลัง (90°) + หน้าแขน",
        "meta": "3 ท่า × 3 เซต = 9 เซต · ~27–29 นาที",
        "items": [
            {
                "id": "d2_row0",
                "name": "ยืนโน้ม 45° · Bent-Over Row (ศอกแนบตัว)",
                "angle": "0°",
                "angle_lbl": "0° · ศอกแนบตัว",
                "target": "ปีก (Lats)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 90 วิ",
                "cue": "ดึงลงหาสะโพก ศอกเฉียดลำตัวถึงแนวหลังแล้วบีบค้าง (ไม่เหวี่ยงศอกเลยแนว) → เน้นปีก (Lats) เต็มๆ",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> — ดึงศอกเฉียดข้างสะโพกได้ลึกไม่ติดหน้าท้อง โดนปีก (Lats) เต็มช่วง (บาร์เบลโหลดหนักรวมได้ดี แต่คานชนลำตัวก่อนดึงสุด)",
                "def_w": 10.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d2_row90",
                "name": "ยืนโน้ม 45° · Bent-Over Row (ศอกกางออกข้าง)",
                "angle": "90°",
                "angle_lbl": "90° · ศอกกางออกข้าง",
                "target": "หลังบน + ไหล่หลัง",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 90 วิ",
                "cue": "ต้นแขนตั้งฉากลำตัว (90°) ดึงศอกถึงระดับแนวไหล่ (แรงบิด 100%) บีบสะบักค้าง 1 วิ ไม่เหวี่ยงศอกสูงเลยแนวหลัง",
                "eq_rec": "บาร์เบล",
                "eq_tip": "💡 แนะนำ <b>บาร์เบล (จับกว้าง)</b> — คานช่วยล็อกแนวศอกกาง 90° ซ้าย-ขวาสมมาตร บีบหลังบน+ไหล่หลังชัด (ดัมเบลเหมาะถ้าตึงข้อไหล่และอยากหมุนข้อมืออิสระ)",
                "def_w": 8.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d2_curl",
                "name": "Dumbbell Biceps Curl",
                "angle": "180°",
                "angle_lbl": "หงายมือ 180°",
                "target": "หน้าแขน (Biceps)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 75 วิ",
                "cue": "หงายฝ่ามือสุด ล็อกศอกนิ่ง คุมลงช้าผ่านมุม 90° (100%) และหยุดบีบสุดที่ ~120° ไม่พับเกิน 125°–135° เข้าจุดพักหน้าไหล่",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> — บิดหงายฝ่ามือสุด 180° ตามสรีระ ไม่ฝืนข้อมือและคุมซ้าย-ขวาเท่ากัน (บาร์เบลโหลดหนักรวมได้ดี เหมาะกับคานโค้ง EZ-Bar)",
                "def_w": 8.0,
                "def_r": "10-15",
                "max_r": 15,
            },
        ],
    },
    "C": {
        "code": "C",
        "tone": "shld",
        "color": "#6ee7b7",
        "tag": "กลุ่ม C · ไหล่ + สะพานคอ",
        "title": "ไหล่หน้า + ไหล่ข้าง + สะพานคอ (Shrug)",
        "meta": "3 ท่า × 3 เซต = 9 เซต · ~25–27 นาที",
        "items": [
            {
                "id": "d3_press",
                "name": "Dumbbell Shoulder Press",
                "angle": "60°",
                "angle_lbl": "มุมศอก 60°",
                "target": "ไหล่หน้า + ไหล่รวม",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 90 วิ",
                "cue": "วางศอกระนาบสะบัก 60° ดันขึ้นหยุดก่อนล็อกข้อศอกเหนือหัว (~90% ROM) ไม่ล็อกพักด้านบน คุม RIR 1–2 เก็บแรงให้วันอกพรุ่งนี้",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> — วางศอกระนาบสะบัก 60° ถนอมข้อไหล่และไม่ต้องหลบคาง (บาร์เบล OHP เหมาะเมื่ออยากฝึกแกนกลางและโหลดหนักเพิ่ม)",
                "def_w": 8.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d3_lateral",
                "name": "Dumbbell Lateral Raise",
                "angle": "30°",
                "angle_lbl": "มุมแขน 30°",
                "target": "ไหล่ข้าง (Side Delt)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 75 วิ",
                "cue": "เหวี่ยงแขนเฉียงหน้า ~30° หยุดพอดีระดับไหล่ (90° = แรงบิด 100%) ห้ามยกเกินระดับไหล่ กันสะพานคอแย่งงานและไหล่ขัด",
                "eq_rec": "ดัมเบล",
                "eq_tip": "💡 แนะนำ <b>ดัมเบล</b> (ดีที่สุด) — กางแขนแยกซ้าย-ขวาโดนไหล่ข้างตรงจุด บาร์เบลกางข้างไม่ได้ (หากมีแค่บาร์เบลให้เปลี่ยนเป็น Wide Upright Row)",
                "eq_warn_bb": "⚠️ ท่า Lateral Raise กางแขนด้วยบาร์เบลไม่ได้ — แนะนำใช้ดัมเบล หรือเปลี่ยนเป็น Wide-Grip Upright Row แทนครับ",
                "def_w": 5.0,
                "def_r": "10-15",
                "max_r": 15,
            },
            {
                "id": "d3_shrug",
                "name": "Shrug · สะพานคอ",
                "angle": "0°",
                "angle_lbl": "มุมโน้ม 0° (ยืนตรง)",
                "target": "Trapezius บน (สะพานคอ)",
                "rx": "3 เซต × 10–15 ครั้ง · พัก 75 วิ",
                "cue": "แขนเหยียดตรง ยักบ่าขึ้นตรงๆ หาใบหู ค้างจุดบน 1 วิ ห้ามหมุนไหล่เป็นวงกลม",
                "eq_rec": "บาร์เบล",
                "eq_tip": "💡 แนะนำ <b>บาร์เบล</b> — ใส่น้ำหนักหนักๆ ปั้นสะพานคอได้เต็มที่ (โน้มตัว ~10° กันคานครูดขา) · ส่วน <b>ดัมเบล</b> ยักแนวดิ่งข้างลำตัวได้ลื่นไม่ติดต้นขา",
                "def_w": 12.5,
                "def_r": "10-15",
                "max_r": 15,
            },
        ],
    },
}

# ---------------------------------------------------------------------------
# Google Sheets (Apps Script) Helpers + Safe Local Fallback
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
            return None, "ไม่พบฟังก์ชัน doGet/doPost ใน Apps Script — ตรวจสอบว่าวางโค้ด apps_script.gs ครบและกดบันทึกแล้ว"
        return (
            None,
            "Google Apps Script ส่งหน้าล็อกอินกลับมาแทน JSON — "
            "ไปที่ Apps Script → การทำให้ใช้งานได้ (Deploy) → จัดการการทำให้ใช้งานได้ → "
            "แก้ 'ผู้ที่มีสิทธิ์เข้าถึง (Who has access)' เป็น 'ทุกคน (Anyone)' แล้วกดบันทึก (จากนั้นกด 🔄 ลองใหม่)",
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


fetch_sheet_rows.clear = _fetch_sheet_rows_cached.clear


def post_sheet_row(url: str, key: str, row: dict) -> tuple[bool, str]:
    if not url:
        return False, "local"
    url_err = _validate_sheet_url(url)
    if url_err:
        return False, url_err
    try:
        payload = json.dumps({"action": "append", "key": key, "row": row}, ensure_ascii=False)
        resp = requests.post(
            url,
            data=payload.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8", "Accept": "application/json"},
            allow_redirects=True,
            timeout=15,
        )
        resp.raise_for_status()
        data, parse_err = _parse_apps_script_response(resp)
        if parse_err:
            return False, parse_err
        if data and data.get("ok"):
            fetch_sheet_rows.clear()
            return True, "synced"
        return False, str((data or {}).get("error", "API error"))
    except Exception as exc:
        return False, str(exc)


def get_logs(url: str, key: str) -> tuple[list[dict], str]:
    if "local_logs" not in st.session_state:
        st.session_state.local_logs = []
    if url:
        rows, err = fetch_sheet_rows(url, key)
        if not err:
            return rows, ""
        return st.session_state.local_logs, err
    return st.session_state.local_logs, ""


def save_workout_entry(url: str, key: str, row: dict) -> tuple[bool, str]:
    # Always mirror in session state for instant zero-lag UI feedback
    logs = st.session_state.setdefault("local_logs", [])
    updated = False
    for i in range(len(logs) - 1, -1, -1):
        if logs[i].get("date") == row["date"] and logs[i].get("exercise_id") == row["exercise_id"]:
            logs[i] = row
            updated = True
            break
    if not updated:
        logs.append(row)

    if url:
        return post_sheet_row(url, key, row)
    return True, "local"


def parse_weight_value(val: object, fallback: float = 10.0) -> float:
    s = str(val if val is not None else "").replace(",", ".").strip()
    m = re.search(r"\d+(?:\.\d+)?", s)
    if not m:
        return round(float(fallback), 2)
    return max(0.0, min(300.0, round(float(m.group(0)), 2)))


def format_weight(w: float) -> str:
    r = round(float(w), 2)
    if r.is_integer():
        return f"{int(r)}"
    return f"{r:.2f}".rstrip("0").rstrip(".")


def format_weight_input(w: float) -> str:
    return f"{format_weight(w)} กก."


def step_weight_by(cur_w: float, direction: int, step: float) -> float:
    return max(0.0, min(300.0, round(float(cur_w) + direction * float(step), 2)))


def clean_reps_storage(val: object) -> str:
    s = str(val or "").strip()
    s = re.sub(r"\s*(ครั้ง|ที)\s*$", "", s).strip()
    return s if s and s != "0" else "10-15"


def format_reps_input(val: object) -> str:
    return f"{clean_reps_storage(val)} ครั้ง"


def step_reps_text(val: object, delta: int) -> str:
    core = clean_reps_storage(val)
    nums = [int(x) for x in re.findall(r"\d+", core)]
    if not nums:
        target = 10 if delta < 0 else 15
    elif len(nums) >= 2:
        # From a range like "10-15": minus -> low bound (10), plus -> high bound (15)
        target = nums[0] if delta < 0 else nums[-1]
    else:
        target = max(1, min(50, nums[0] + delta))
    return f"{target} ครั้ง"


def reps_hit_ceiling(val: object, max_r: int) -> bool:
    nums = [int(x) for x in re.findall(r"\d+", str(val or ""))]
    return bool(nums) and min(nums) >= max_r


def _step_weight_cb(w_key: str, delta: int, fallback: float = 10.0) -> None:
    step = float(st.session_state.get("weight_step_kg", 1.25))
    cur_w = parse_weight_value(st.session_state.get(w_key, fallback), fallback)
    st.session_state[w_key] = format_weight_input(step_weight_by(cur_w, delta, step))


def _step_reps_cb(r_key: str, delta: int) -> None:
    st.session_state[r_key] = step_reps_text(st.session_state.get(r_key, "10-15 ครั้ง"), delta)


def get_today_th() -> dict:
    now = dt.datetime.now(TZ_TH)
    dow = now.weekday()  # 0=Mon .. 6=Sun
    iso = now.strftime("%Y-%m-%d")
    thai_date = f"วัน{TH_DAYS[dow]}ที่ {now.day} {TH_MONTHS[now.month - 1]} {now.year + 543}"
    return {"now": now, "date": now.date(), "dow": dow, "iso": iso, "thai_date": thai_date}


def resolve_today_group(today: dict, mode: str) -> str:
    if mode == "6d":
        # Mon/Thu -> A, Tue/Fri -> B, Wed/Sat -> C, Sun -> REST
        return {0: "A", 1: "B", 2: "C", 3: "A", 4: "B", 5: "C", 6: "REST"}[today["dow"]]
    # Continuous 7-day cycle anchored on Mon 2026-12-28 = A
    anchor = dt.date(2026, 12, 28)
    diff = (today["date"] - anchor).days
    return ["A", "B", "C"][diff % 3]


def find_last_log(logs: list[dict], ex_id: str) -> dict | None:
    for r in reversed(logs):
        if r.get("exercise_id") == ex_id:
            return r
    return None


def find_today_log(logs: list[dict], ex_id: str, iso: str) -> dict | None:
    for r in reversed(logs):
        if r.get("exercise_id") == ex_id and str(r.get("date", ""))[:10] == iso:
            return r
    return None


# ---------------------------------------------------------------------------
# App Initialization
# ---------------------------------------------------------------------------
sheet_url, sheet_key = get_sheet_secrets()
today = get_today_th()
logs, sheet_err = get_logs(sheet_url, sheet_key)

tab_today, tab_3d, tab_learn, tab_stats = st.tabs(
    [
        "📅 วันนี้เล่นอะไร · บันทึกอัตโนมัติ",
        "🧊 โมเดล 3D ชีวกลศาสตร์",
        "📖 คู่มือการเรียนรู้",
        "📈 สถิติ & ประวัติ (Sheets / Excel)",
    ]
)

# ===========================================================================
# TAB 1: Calendar-Aware Zero-Typing Auto Logger
# ===========================================================================
with tab_today:
    mode_choice = st.session_state.get("cal_mode", "6d")
    override = st.session_state.get("group_override", "AUTO")
    auto_group = resolve_today_group(today, mode_choice)
    active_code = auto_group if override == "AUTO" else override

    if active_code == "REST":
        st.markdown(
            f"""
            <div class="today-banner">
              <span class="today-date-pill">📅 {today["thai_date"]}</span>
              <h1 class="today-title">วันพักฟื้น / ยืดเหยียด 15 นาที</h1>
              <p class="today-sub">ครบ 2 รอบในสัปดาห์นี้แล้ว หรือกดสลับกลุ่มฝึกได้ในเมนูด้านล่าง</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        grp = GROUPS[active_code]
        done_today = sum(1 for it in grp["items"] if find_today_log(logs, it["id"], today["iso"]))
        st.markdown(
            f"""
            <div class="today-banner">
              <span class="today-date-pill">📅 {today["thai_date"]} · ทำแล้ว {done_today}/3 ท่า</span>
              <h1 class="today-title" style="color:{grp['color']};">{grp["tag"]}</h1>
              <p class="today-sub">{grp["meta"]} · แตะเซต 1-2-3 บันทึกอัตโนมัติ</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if sheet_err:
            w_col, r_col = st.columns([4.2, 1])
            with w_col:
                st.warning(sheet_err)
            with r_col:
                if st.button("🔄 ลองใหม่", key="retry_sheets", use_container_width=True):
                    fetch_sheet_rows.clear()
                    st.rerun()

        # Global Weight Increment Selector: 1.25 / 1.50 / 2.00 kg
        if "weight_step_kg" not in st.session_state or st.session_state["weight_step_kg"] not in WEIGHT_STEPS:
            st.session_state["weight_step_kg"] = 1.25
        st.markdown('<div class="wstep-lbl">⚖️ ขั้นเพิ่ม-ลดน้ำหนัก (ปุ่ม − / ＋):</div>', unsafe_allow_html=True)
        w_step = float(
            st.radio(
                "ขั้นเพิ่ม-ลดน้ำหนัก",
                options=WEIGHT_STEPS,
                format_func=lambda x: f"±{x:.2f} กก.",
                horizontal=True,
                key="weight_step_kg",
                label_visibility="collapsed",
            )
        )
        w_step_lbl = f"{w_step:.2f}"

        # Render 3 Clean Automatic Exercise Cards (Editable 1.25/1.50/2.00 kg + 10-15 reps + BB/DB Selector)
        for idx, it in enumerate(grp["items"], start=1):
            ex_id = it["id"]
            last = find_last_log(logs, ex_id)
            t_log = find_today_log(logs, ex_id, today["iso"])
            w_key = f"w_{ex_id}"
            r_key = f"r_{ex_id}"
            eq_key = f"eq_{ex_id}"
            s_key = f"sets_{today['iso']}_{ex_id}"

            if w_key not in st.session_state or not isinstance(st.session_state[w_key], str):
                init_w = (
                    float(last["weight_kg"])
                    if last and last.get("weight_kg") is not None and float(last.get("weight_kg") or 0) > 0
                    else float(it["def_w"])
                )
                st.session_state[w_key] = format_weight_input(init_w)
            if r_key not in st.session_state:
                last_reps = last.get("reps") if last else ""
                st.session_state[r_key] = format_reps_input(last_reps if str(last_reps or "").strip() not in ("", "0") else it["def_r"])
            if eq_key not in st.session_state:
                last_eq = str(last.get("equipment", "")).strip() if last else ""
                st.session_state[eq_key] = last_eq if last_eq in ("ดัมเบล", "บาร์เบล") else it["eq_rec"]
            if s_key not in st.session_state:
                st.session_state[s_key] = [bool(t_log), bool(t_log), bool(t_log)]

            cur_eq = str(st.session_state[eq_key])
            sets_done = st.session_state[s_key]

            up_badge = ""
            if last and str(last.get("date", ""))[:10] != today["iso"] and reps_hit_ceiling(last.get("reps", ""), it["max_r"]):
                up_badge = '<span class="badge-up">🔥 +1 ขั้น</span>'

            if t_log:
                t_eq = f' · {t_log["equipment"]}' if str(t_log.get("equipment", "")).strip() else ""
                last_html = (
                    f'<div class="ex-last ok">✓ บันทึกแล้ว: {format_weight(float(t_log["weight_kg"]))} กก. × '
                    f'{clean_reps_storage(t_log.get("reps"))}{t_eq}</div>'
                )
            elif last:
                l_eq = f' · {last["equipment"]}' if str(last.get("equipment", "")).strip() else ""
                last_html = (
                    f'<div class="ex-last">ล่าสุด ({str(last.get("date", ""))[:10]}): '
                    f'<b>{format_weight(float(last["weight_kg"]))} กก. × {clean_reps_storage(last.get("reps"))}{l_eq}</b></div>'
                )
            else:
                last_html = f'<div class="ex-last">{it["rx"]}</div>'

            warn_html = (
                f'<div class="ex-eq-warn">{it["eq_warn_bb"]}</div>'
                if cur_eq == "บาร์เบล" and it.get("eq_warn_bb")
                else ""
            )

            st.markdown(
                f"""
                <div class="ex-card{' done' if t_log else ''}">
                  <div class="ex-head">
                    <div class="ex-title">{'✓ ' if t_log else f'{idx}. '}{it["name"]}</div>
                    {last_html}
                  </div>
                  <div class="ex-badges">
                    <span class="badge-ang">{it["angle_lbl"]}</span>
                    <span class="badge-tgt">{it["target"]}</span>
                    <span class="badge-rec">★ แนะนำ: {it["eq_rec"]}</span>
                    {up_badge}
                  </div>
                  <div class="ex-eq-tip">{it["eq_tip"]}</div>
                  {warn_html}
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Row 0: Dumbbell / Barbell Equipment Selector
            cur_eq = st.radio(
                f"อุปกรณ์ {it['name']}",
                options=["ดัมเบล", "บาร์เบล"],
                format_func=lambda x, rec=it["eq_rec"]: f"{x} ★ แนะนำ" if x == rec else x,
                horizontal=True,
                key=eq_key,
                label_visibility="collapsed",
            )

            # Row 1: Editable Weight Stepper (±1.25 / ±1.50 / ±2.00 kg) & Editable 10-15 Reps Input + Stepper
            col_wm, col_wv, col_wp, col_sp, col_rm, col_rv, col_rp = st.columns([0.78, 1.25, 0.78, 0.18, 0.58, 1.45, 0.58])
            with col_wm:
                st.button(
                    f"−{w_step_lbl}",
                    key=f"wm_{ex_id}",
                    use_container_width=True,
                    on_click=_step_weight_cb,
                    args=(w_key, -1, float(it["def_w"])),
                )
            with col_wv:
                cur_w_raw = st.text_input(
                    f"น้ำหนัก {it['name']}",
                    key=w_key,
                    label_visibility="collapsed",
                    placeholder="10 กก.",
                )
            with col_wp:
                st.button(
                    f"+{w_step_lbl}",
                    key=f"wp_{ex_id}",
                    use_container_width=True,
                    on_click=_step_weight_cb,
                    args=(w_key, 1, float(it["def_w"])),
                )
            with col_rm:
                st.button("−", key=f"rm_{ex_id}", use_container_width=True, on_click=_step_reps_cb, args=(r_key, -1))
            with col_rv:
                cur_r_raw = st.text_input(
                    f"จำนวนครั้ง {it['name']}",
                    key=r_key,
                    label_visibility="collapsed",
                    placeholder="10-15 ครั้ง",
                )
            with col_rp:
                st.button("＋", key=f"rp_{ex_id}", use_container_width=True, on_click=_step_reps_cb, args=(r_key, 1))

            cur_w = parse_weight_value(cur_w_raw, float(it["def_w"]))
            cur_r_clean = clean_reps_storage(cur_r_raw)

            # Row 2: Automatic 3-Set Buttons (Set 3 Auto-Saves!) + 1-Tap Instant Log
            c_s1, c_s2, c_s3, c_go = st.columns([1, 1, 1, 1.55])
            trigger_save = False
            for s_idx, col_s in enumerate([c_s1, c_s2, c_s3]):
                with col_s:
                    lbl = f"{'✓ ' if sets_done[s_idx] else ''}เซต {s_idx + 1}"
                    if st.button(lbl, key=f"s{s_idx}_{ex_id}", use_container_width=True):
                        sets_done[s_idx] = not sets_done[s_idx]
                        st.session_state[s_key] = sets_done
                        if all(sets_done):
                            trigger_save = True
                        else:
                            st.rerun()
            with c_go:
                go_lbl = (
                    f"✓ อัปเดต ({format_weight(cur_w)} กก.)"
                    if t_log
                    else f"⚡ จบ 3 เซต ({format_weight(cur_w)} กก.)"
                )
                if st.button(go_lbl, key=f"go_{ex_id}", type="primary", use_container_width=True):
                    st.session_state[s_key] = [True, True, True]
                    trigger_save = True

            if trigger_save:
                entry = {
                    "timestamp": dt.datetime.now(TZ_TH).isoformat(timespec="seconds"),
                    "date": today["iso"],
                    "group": grp["code"],
                    "exercise_id": ex_id,
                    "exercise": it["name"],
                    "equipment": cur_eq,
                    "angle": it["angle"],
                    "weight_kg": cur_w,
                    "reps": cur_r_clean,
                    "sets": 3,
                    "source": "streamlit-auto",
                }
                ok, status = save_workout_entry(sheet_url, sheet_key, entry)
                if ok and status == "synced":
                    st.toast(
                        f"☁️ บันทึกเข้า Google Sheets แล้ว: {it['name']} ({cur_eq} {format_weight(cur_w)} กก. × {cur_r_clean} ครั้ง)",
                        icon="✅",
                    )
                elif ok:
                    st.toast(
                        f"💾 บันทึกแล้ว: {it['name']} ({cur_eq} {format_weight(cur_w)} กก. × {cur_r_clean} ครั้ง)",
                        icon="✅",
                    )
                else:
                    st.error(f"ซิงก์เข้า Google Sheets ไม่สำเร็จ ({status}) แต่เก็บไว้ในหน้าจอนี้แล้ว")
                st.rerun()

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # Collapsed Drawer for Calendar Mode, Day Override, Week Strip & Google Sheets Setup
    with st.expander("⚙️ ปฏิทิน · เปลี่ยนกลุ่มวันนี้ & ตั้งค่า Sheets", expanded=False):
        c_mode, c_pick = st.columns([1.3, 1.4])
        with c_mode:
            st.radio(
                "โหมดปฏิทิน",
                options=["6d", "7d"],
                format_func=lambda x: "6 วัน + พักอาทิตย์" if x == "6d" else "7 วันต่อเนื่อง (A→B→C)",
                horizontal=True,
                key="cal_mode",
            )
        with c_pick:
            st.radio(
                "กลุ่มวันนี้",
                options=["AUTO", "A", "B", "C"],
                format_func=lambda x: "อัตโนมัติ" if x == "AUTO" else f"กลุ่ม {x}",
                horizontal=True,
                key="group_override",
            )
        week_days = [
            (0, "จ.", "A อก", "push"),
            (1, "อ.", "B หลัง", "pull"),
            (2, "พ.", "C ไหล่", "shld"),
            (3, "พฤ.", "A อก", "push"),
            (4, "ศ.", "B หลัง", "pull"),
            (5, "ส.", "C ไหล่", "shld"),
            (6, "อา.", "พักฟื้น" if mode_choice == "6d" else "วนต่อ", "" if mode_choice == "6d" else "push"),
        ]
        pills_html = "".join(
            f'<span class="w-pill {cls}{" today" if d_idx == today["dow"] else ""}">{dow_lbl} {lbl}</span>'
            for d_idx, dow_lbl, lbl, cls in week_days
        )
        st.markdown(f'<div class="week-strip">{pills_html}</div>', unsafe_allow_html=True)
        if sheet_url:
            st.caption("☁️ เชื่อมต่อ Google Sheets แล้ว (ซิงก์อัตโนมัติทุกครั้งที่กดบันทึก)")
        else:
            st.markdown(
                """
วาง 2 บรรทัดนี้ใน **Streamlit Cloud → Settings → Secrets** เพื่อซิงก์เข้า Google Sheets:
```toml
SHEET_URL = "https://script.google.com/macros/s/YOUR_DEPLOY_ID/exec"
SHEET_KEY = "my-gym-2026"
```
"""
            )

# ===========================================================================
# TAB 2: Embedded 3D Biomechanics Studio
# ===========================================================================
with tab_3d:
    html_path = Path(__file__).parent / "upper-body-biomechanics-3d.html"
    if html_path.exists():
        html_src = html_path.read_text(encoding="utf-8")
        cfg_payload = json.dumps(
            {
                "url": sheet_url,
                "key": sheet_key,
                "logs": logs,
                "inStreamlit": True,
            },
            ensure_ascii=False,
        ).replace("</", "<\\/")
        inject_tag = f"<script>window.__BIO3D_SHEET_CFG__={cfg_payload};</script>\n"
        if "</head>" in html_src:
            html_src = html_src.replace("</head>", inject_tag + "</head>", 1)
        else:
            html_src = inject_tag + html_src
        components.html(html_src, height=920, scrolling=True)
    else:
        st.error("ไม่พบไฟล์ `upper-body-biomechanics-3d.html` ในโฟลเดอร์เดียวกับ `app.py`")

# ===========================================================================
# TAB 3: Learning Guide (Planes + Angles, Not Machine Names)
# ===========================================================================
with tab_learn:
    st.markdown(
        """
<div class="lg-hero">
  <span class="lg-pill">📖 คู่มือการเรียนรู้ · ชีวกลศาสตร์พื้นฐาน</span>
  <h1>จำ <em>"ระนาบ + องศา"</em> ไม่ใช่จำ <em>"ชื่อเครื่อง"</em></h1>
  <p>เลิกท่องจำว่า <b>"เครื่องนี้เล่นส่วนไหน"</b> แล้วเปลี่ยนมาดูแค่ว่า <b>"แขนขยับไปทางไหน + น้ำหนักดึงสวนมาจากทางไหน"</b> เพราะกล้ามเนื้อไม่รู้จักชื่ออุปกรณ์ มันรู้แค่ว่าต้องออกแรงต้านในทิศไหน</p>
  <div class="lg-core"><b>แก่นสำคัญ:</b> ถ้าเข้าใจหลักนี้ จะใช้อุปกรณ์อะไร (<b>ดัมเบล · เคเบิล · หรือแมชชีน</b>) ก็เล่นโดนทุกมัดเหมือนกัน</div>
</div>

<div class="lg-sec">
  <h2><span class="lg-num">1</span>ดูแค่ว่าแขนขยับอยู่ใน "3 เส้นทางหลัก" ของร่างกาย</h2>
  <p class="lg-sub">ไม่ว่าท่าฝึกจะชื่ออะไร แขนมนุษย์เคลื่อนไหวอยู่ใน 3 ระนาบหลักนี้เสมอ (เปิดแท็บ <b>🧊 โมเดล 3D ชีวกลศาสตร์</b> เพื่อเทียบมุมจริงได้ทันที)</p>
  <div class="lg-grid3">
    <div class="lg-card sag">
      <div class="lg-card-title">แนวหน้า–หลัง</div>
      <div class="lg-card-sub">Sagittal Plane</div>
      <div class="lg-row">
        <b>ยกแขนไปด้านหน้า (Flexion)</b><br>
        <span class="lg-tag">→ โดน ไหล่หน้า + อกบน</span>
      </div>
      <div class="lg-row" style="margin-bottom:0">
        <b>ดัน/ดึงแขนไปด้านหลัง (Extension)</b><br>
        <span class="lg-tag">→ โดน ไหล่หลัง + ปีก</span>
      </div>
    </div>
    <div class="lg-card fro">
      <div class="lg-card-title">แนวซ้าย–ขวา / ระนาบสะบัก</div>
      <div class="lg-card-sub">Frontal / Scapular Plane</div>
      <div class="lg-row">
        <b>กางแขนออกด้านข้าง (Abduction)</b><br>
        <span class="lg-tag">→ โดน ไหล่ข้าง</span>
      </div>
      <div class="lg-trick"><b>ทริค:</b> เอียงแขนมาด้านหน้าเล็กน้อย (ประมาณ <b>15°–30°</b>) เพื่อให้อยู่ในแนวกระดูกสะบัก ข้อไหล่จะเคลื่อนไหวได้ลื่นและลดโอกาสบาดเจ็บ</div>
    </div>
    <div class="lg-card tra">
      <div class="lg-card-title">แนวนอน</div>
      <div class="lg-card-sub">Transverse / Horizontal Plane</div>
      <div class="lg-row" style="margin-bottom:0">
        <b>กวาดแขนขนานพื้นไปด้านหลัง (Horizontal Extension)</b><br>
        <span class="lg-tag">→ โดน ไหล่หลัง + หลังบน</span>
      </div>
    </div>
  </div>
  <div class="lg-note">
    <b>*ข้อสังเกตเรื่องอุปกรณ์:</b> ดัมเบล เคเบิล หรือเครื่องแมชชีน ใช้ <b>3 ระนาบนี้เหมือนกันหมด</b> — ต่างกันแค่ว่า <b>"น้ำหนักไปตึงสุดที่องศาไหน"</b> ตามทิศทางของแรงต้าน
  </div>
</div>

<div class="lg-sec">
  <h2><span class="lg-num">2</span>กฎ 90°: ทำไมท่าดันขึ้นเหนือหัว (Shoulder Press) ถึงไม่ได้โดนแค่ไหล่ข้าง?</h2>
  <p class="lg-sub">หลายคนสงสัยว่าทั้งท่ากางแขน (Lateral Raise) และท่าดันขึ้น (Shoulder Press) ก็ขยับแขนออกด้านข้างเหมือนกัน ทำไมพอกดขึ้นเลยระดับไหล่ (<b>90° ถึง 180°</b>) มัดหลักถึงเปลี่ยนเป็น <b>ไหล่หน้า + บ่าบน + หลังแขน (Triceps)</b>? คำตอบมาจาก <b>3 กลไกธรรมชาติของข้อไหล่</b>:</p>
  <div class="lg-grid3">
    <div class="lg-mech">
      <b>(1) แขนหมุนออก (External Rotation)</b>
      <p>พอดันแขนขึ้น ข้อไหล่จะหมุนเอา <strong>"ไหล่หน้า"</strong> พลิกขึ้นมาอยู่ด้านบนรับแรงโน้มถ่วงโดยตรง</p>
    </div>
    <div class="lg-mech">
      <b>(2) เอียงมาด้านหน้า (Scapular Plane)</b>
      <p>เราไม่ได้กางแบนราบไปข้างลำตัวเป๊ะ แต่จะเอียงศอกมาด้านหน้า <strong>15°–30°</strong> แนวออกแรงเลยเอนไปทางด้านหน้าเพิ่มอีก</p>
    </div>
    <div class="lg-mech">
      <b>(3) สะบักช่วยหมุนรับช่วงต่อ (Scapulohumeral Rhythm ~2:1)</b>
      <p>พอเลย 90° ขึ้นไป กระดูกสะบักจะหมุนขึ้นช่วยยกแขน ทำให้ <strong>"บ่าบน"</strong> กับ <strong>"หลังแขน (Triceps)"</strong> (ที่ทำหน้าที่เหยียดศอกจนสุด) เข้ามารับภาระหนักคู่กับไหล่หน้า</p>
    </div>
  </div>
  <div class="lg-foot">
    <b>หมายเหตุ:</b> ไหล่ข้างไม่ได้หยุดทำงานทันทีที่เลย 90° เพียงแต่ภาระหลักจะเอนไปทาง <b>ไหล่หน้า บ่าบน และหลังแขน</b> มากขึ้น
  </div>
</div>

<div class="lg-sec">
  <h2><span class="lg-num">3</span>เช็กลิสต์สั้นๆ เอาไว้ถามตัวเองหน้าเครื่อง</h2>
  <p class="lg-sub">ตอบ 2 ข้อนี้ได้ ก็จะรู้ทันทีว่าท่านั้นเน้นกล้ามเนื้อมัดไหน โดยไม่ต้องจำชื่อเครื่องครับ</p>
  <div class="lg-grid2">
    <div class="lg-mech" style="border-color:rgba(245,166,35,0.3)">
      <b>ข้อ 1 · แขนกำลังวิ่งอยู่ในระนาบไหน และกางสูงแค่ไหน?</b>
      <p>ดูว่าเป็น หน้า–หลัง / ซ้าย–ขวา / แนวนอน และอยู่ <strong>ต่ำกว่า 90°</strong> หรือ <strong>เลย 90° ขึ้นเหนือหัว</strong></p>
    </div>
    <div class="lg-mech" style="border-color:rgba(245,166,35,0.3)">
      <b>ข้อ 2 · แรงดึงของน้ำหนักกำลังสวนทางแขนจากทิศไหน?</b>
      <p>ดูว่าแรงต้าน <strong>ดึงลงพื้นตรงๆ (แรง g)</strong> หรือ <strong>ดึงเฉียงตามสายเคเบิล / แกนเครื่อง</strong></p>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("#### ⚡ ทดลองตอบเช็กลิสต์ 2 ข้อหน้าเครื่อง (ดูมัดกล้ามที่โดนทันที)")
    checklist_moves = [
        {
            "label": "หน้า–หลัง (Sagittal) · ยกแขนไปด้านหน้า (Flexion)",
            "muscles": "ไหล่หน้า (Front Delt) + อกบน (Upper Pecs)",
            "grav": "แรงโน้มถ่วงดึงลงตรงๆ → หนักสุด 100% ตอนแขนยื่นขนานพื้นด้านหน้า (ระดับไหล่/ไหปลาร้า)",
            "cable": "แรงดึงตามสายเคเบิล/แมชชีน → ปรับจุดตึงสุดได้ตั้งแต่ช่วงล่าง (ยืดสุด) จนถึงช่วงบนตามมุมสายที่ตั้งฉากแขน",
            "tip": "หงายฝ่ามือ + หุบแขนเฉียงเข้ากลางอกบน (~45°) จะย้ายแรงมาลงอกบนเด่นขึ้น · ถ้ายกตรงหน้า (0°) จะเน้นไหล่หน้าเป็นหลัก",
        },
        {
            "label": "หน้า–หลัง (Sagittal) · ดึง/ดันแขนไปด้านหลัง (Extension)",
            "muscles": "ปีก (Lats) + ไหล่หลัง (Rear Delt)",
            "grav": "แรงโน้มถ่วงดึงลงพื้น (เช่น โน้มตัว 45° Row) → หนักสุดตอนดึงศอกชิดลำตัวถึงแนวหลัง/สะโพก",
            "cable": "แรงดึงจากด้านหน้า/ด้านบน (เช่น Cable Pullover / Seated Row ศอกแนบตัว) → ตึงตั้งแต่ช่วงยืดด้านหน้าต่อเนื่องถึงตอนดึงสุด",
            "tip": "หุบศอกแนบลำตัว (0°) แล้วดึงเฉียดเข้าหาสะโพก จะโฟกัสปีก (Lats) เต็มๆ โดยไม่โดนหลังบนแย่งงาน",
        },
        {
            "label": "ซ้าย–ขวา / สะบัก (15°–30°) · กางแขน ต่ำกว่า 90°",
            "muscles": "ไหล่ข้าง (Side Delt) เป็นมัดหลัก!",
            "grav": "แรงโน้มถ่วงดึงลงตรงๆ (ดัมเบล) → ช่วงล่างเบา และพุ่งตึงสุด 100% พอดีตอนแขนขนานพื้น (90°)",
            "cable": "สายเคเบิลตั้งระดับข้อมือ/ต้นขา → ได้แรงตึงตั้งแต่ช่วงล่างที่ดัมเบลเบา (Stretch) ต่อเนื่องถึง 90°",
            "tip": "เอียงแขนมาด้านหน้า ~15°–30° (ระนาบสะบัก) และหยุดพอดีระดับไหล่ (90°) ข้อไหล่จะลื่นและกันสะพานคอแย่งงาน",
        },
        {
            "label": "ซ้าย–ขวา / สะบัก (15°–30°) · ดันขึ้น เลย 90° เหนือหัว (90°–180°)",
            "muscles": "ไหล่หน้า + บ่าบน (Upper Traps) + หลังแขน (Triceps)",
            "grav": "แรงโน้มถ่วงดึงลงตรงๆ → หนักสุดช่วงล่างระดับหู แล้วภาระเอนไปไหล่หน้า + บ่าบน + ไตรเซ็ปส์เมื่อดันเลย 90° ขึ้นไป",
            "cable": "แมชชีน/เคเบิลดันเหนือหัว → แนวแรงคุมได้นิ่งกว่าดัมเบล แต่กฎ 90° (External Rotation + สะบักหมุน 2:1) ทำงานเหมือนกันเป๊ะ!",
            "tip": "วางศอกเฉียงหน้าในระนาบสะบัก (60°) และหยุดก่อนล็อกข้อศอก (~90% ROM) ไหล่ข้างยังช่วยทำงานร่วมแต่ไม่ใช่ผู้รับภาระหลักเพียงมัดเดียว",
        },
        {
            "label": "แนวนอน (Transverse) · กวาดแขนขนานพื้นไปด้านหลัง",
            "muscles": "ไหล่หลัง (Rear Delt) + หลังบน (Mid Traps & Rhomboids)",
            "grav": "โน้มตัวกางศอก 90°–120° (ดัมเบล/บาร์เบล) → ตึงสุดตอนดึงศอกขึ้นระดับแนวหัวไหล่พอดี",
            "cable": "Reverse Pec Deck / Face Pull / Cable Rear Delt Fly → แรงตึงสม่ำเสมอตลอดแนวราบไม่ต้องเกร็งหลังล่างพยุงตัว",
            "tip": "กางศอก 90° เน้นหลังบน+ไหล่หลังสมดุล · กางสูง 120° (ดัมเบลเบา) โฟกัสไหล่หลัง+กล้ามหมุนไหล่ชัดขึ้น",
        },
    ]
    c_q1, c_q2 = st.columns([3, 2])
    with c_q1:
        picked_move_lbl = st.selectbox(
            "1) แขนกำลังวิ่งอยู่ในระนาบไหน และกางสูงแค่ไหน?",
            [m["label"] for m in checklist_moves],
            index=2,
            key="learn_q1",
        )
    with c_q2:
        picked_dir = st.radio(
            "2) แรงดึงของน้ำหนักสวนทางจากทิศไหน?",
            ["แรงโน้มถ่วงดึงลงพื้น (ดัมเบล/บาร์เบล)", "ดึงเฉียงตามสายเคเบิล / แมชชีน"],
            key="learn_q2",
        )
    mv = next(m for m in checklist_moves if m["label"] == picked_move_lbl)
    res_tension = mv["grav"] if "โน้มถ่วง" in picked_dir else mv["cable"]
    st.markdown(
        f"""
<div class="lg-res">
  <div class="lg-res-m">🎯 โดนมัดหลัก: {mv["muscles"]}</div>
  <p><b>จุดที่แรงต้านตึงสุด:</b> {res_tension}</p>
  <p><b>ทริคจัดมุม:</b> {mv["tip"]}</p>
</div>
""",
        unsafe_allow_html=True,
    )

# ===========================================================================
# TAB 4: Statistics, Progression Chart & Excel CSV Export
# ===========================================================================
with tab_stats:
    h_left, h_right = st.columns([3, 1])
    with h_left:
        st.subheader("📈 สถิติ & พัฒนาการน้ำหนัก (Google Sheets / Excel)")
    with h_right:
        if st.button("🔄 รีเฟรชจาก Sheets", use_container_width=True):
            fetch_sheet_rows.clear()
            st.rerun()

    if not logs:
        st.info("ยังไม่มีข้อมูลการฝึก — กลับไปที่แท็บ **วันนี้เล่นอะไร** แล้วกดปุ่มเซต 1-2-3 หรือ **⚡ จบ 3 เซต** ได้เลยครับ")
    else:
        df = pd.DataFrame(logs)
        for col in ["date", "group", "exercise", "equipment", "angle", "weight_kg", "reps", "sets"]:
            if col not in df.columns:
                df[col] = ""
        df["equipment"] = df["equipment"].fillna("").astype(str).str.strip()
        df["weight_kg"] = pd.to_numeric(df["weight_kg"], errors="coerce").fillna(0.0)
        df["reps"] = df["reps"].fillna("").astype(str).str.strip()
        df["sets"] = pd.to_numeric(df["sets"], errors="coerce").fillna(3).astype(int)
        df = df.sort_values("date")

        week_ago = (today["date"] - dt.timedelta(days=6)).strftime("%Y-%m-%d")
        sets_7d = int(df.loc[df["date"] >= week_ago, "sets"].sum())

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("จำนวนวันที่ฝึก", f"{df['date'].nunique()} วัน")
        m2.metric("เซตรวม 7 วันล่าสุด", f"{sets_7d} เซต")
        m3.metric("บันทึกทั้งหมด", f"{len(df)} รายการ")
        m4.metric("น้ำหนักสูงสุดที่บันทึก", f"{format_weight(float(df['weight_kg'].max()))} กก.")

        ex_list = list(dict.fromkeys(df["exercise"].dropna().tolist()))
        if ex_list:
            picked_ex = st.selectbox("ดูกราฟพัฒนาการน้ำหนักตามท่าฝึก", ex_list)
            sub = df[df["exercise"] == picked_ex].groupby("date", as_index=False)["weight_kg"].max()
            if len(sub) >= 1:
                st.line_chart(sub.set_index("date")["weight_kg"], height=260)

        show_cols = ["date", "group", "exercise", "equipment", "angle", "weight_kg", "reps", "sets"]
        st.dataframe(
            df[show_cols].iloc[::-1].rename(
                columns={
                    "date": "วันที่",
                    "group": "กลุ่ม",
                    "exercise": "ท่าฝึก",
                    "equipment": "อุปกรณ์",
                    "angle": "มุม",
                    "weight_kg": "น้ำหนัก (กก.)",
                    "reps": "ครั้ง",
                    "sets": "เซต",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

        csv_bytes = df[show_cols].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 ดาวน์โหลด CSV (เปิดใน Microsoft Excel)",
            data=csv_bytes,
            file_name=f"workout-log-{today['iso']}.csv",
            mime="text/csv",
            use_container_width=True,
        )
