/**
 * Google Apps Script Web App — Workout Auto-Logger (Google Sheets Backend)
 *
 * วิธีติดตั้ง (ใช้เวลา ~2 นาที ไม่ต้องเข้า Google Cloud Console):
 * 1. เปิด Google Sheets เปล่าๆ -> เมนู Extensions (ส่วนขยาย) -> Apps Script
 * 2. ลบโค้ดเดิมแล้ววางไฟล์นี้ลงไป -> เปลี่ยนค่า SECRET_KEY ด้านล่างเป็นรหัสของคุณเอง
 * 3. กด Deploy -> New deployment -> Type = Web app
 *    - Execute as: Me
 *    - Who has access: Anyone
 * 4. กด Deploy แล้วก๊อป Web App URL (.../exec) ไปใส่ใน:
 *    - Streamlit Secrets (SHEET_URL และ SHEET_KEY) หรือ
 *    - ปุ่ม "ตั้งค่า Google Sheets" ในไฟล์ upper-body-biomechanics-3d.html
 */

const SECRET_KEY = "my-gym-2026"; // <-- เปลี่ยนเป็นรหัสลับของคุณเอง
const SHEET_NAME = "WorkoutLog";
const HEADERS = [
  "timestamp",
  "date",
  "group",
  "exercise_id",
  "exercise",
  "angle",
  "weight_kg",
  "reps",
  "sets",
  "source",
  "equipment"
];

function getOrCreateSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.appendRow(HEADERS);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight("bold");
    sh.setFrozenRows(1);
    sh.getRange("B:B").setNumberFormat("@"); // เก็บวันที่เป็น YYYY-MM-DD ตรงตัว
    sh.getRange("H:H").setNumberFormat("@"); // เก็บจำนวนครั้งเช่น "10-15" เป็นข้อความ ไม่แปลงเป็นวันที่
  } else {
    // อัปเกรดชีตเดิมที่มี 10 คอลัมน์ให้รองรับคอลัมน์ equipment อัตโนมัติ
    const eqHead = sh.getRange(1, HEADERS.length).getDisplayValue();
    if (!eqHead) {
      sh.getRange(1, HEADERS.length).setValue("equipment").setFontWeight("bold");
    }
  }
  return sh;
}

function jsonOut_(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

// ดึงประวัติการฝึกทั้งหมด (GET ?key=...)
function doGet(e) {
  const key = (e && e.parameter && e.parameter.key) ? String(e.parameter.key) : "";
  if (SECRET_KEY && key !== SECRET_KEY) {
    return jsonOut_({ ok: false, error: "Invalid key" });
  }
  const sh = getOrCreateSheet_();
  const vals = sh.getDataRange().getDisplayValues();
  if (vals.length <= 1) {
    return jsonOut_({ ok: true, rows: [] });
  }
  const head = vals[0];
  const rows = [];
  for (let i = 1; i < vals.length; i++) {
    const r = vals[i];
    if (!r[1] && !r[3]) continue;
    const obj = {};
    for (let c = 0; c < head.length; c++) {
      obj[head[c]] = r[c];
    }
    obj.weight_kg = Number(obj.weight_kg) || 0;
    obj.reps = String(obj.reps == null ? "" : obj.reps).trim();
    obj.sets = Number(obj.sets) || 3;
    obj.equipment = String(obj.equipment || "").trim();
    rows.push(obj);
  }
  return jsonOut_({ ok: true, rows: rows });
}

// บันทึกข้อมูลการฝึกอัตโนมัติ (POST JSON — อัปเดตแถวเดิมถ้าวันเดียว+ท่าเดียว กันซ้ำ)
function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) ? e.postData.contents : "{}";
    const payload = JSON.parse(raw);
    if (SECRET_KEY && String(payload.key || "") !== SECRET_KEY) {
      return jsonOut_({ ok: false, error: "Invalid key" });
    }
    const row = payload.row || payload;
    const sh = getOrCreateSheet_();
    const record = [
      String(row.timestamp || new Date().toISOString()),
      String(row.date || "").slice(0, 10),
      String(row.group || ""),
      String(row.exercise_id || ""),
      String(row.exercise || ""),
      String(row.angle || ""),
      Number(row.weight_kg) || 0,
      String(row.reps == null ? "10-15" : row.reps).trim() || "10-15",
      Number(row.sets) || 3,
      String(row.source || "web"),
      String(row.equipment || "").trim()
    ];

    // Upsert: ถ้าวันนี้ + exercise_id เดิมมีอยู่แล้ว ให้แก้แถวเดิมแทนการเพิ่มซ้ำ
    const lastRow = sh.getLastRow();
    let updatedRow = -1;
    if (lastRow > 1) {
      const scanStart = Math.max(2, lastRow - 40);
      const recent = sh.getRange(scanStart, 1, lastRow - scanStart + 1, 4).getDisplayValues();
      for (let i = recent.length - 1; i >= 0; i--) {
        if (recent[i][1] === record[1] && recent[i][3] === record[3]) {
          updatedRow = scanStart + i;
          break;
        }
      }
    }

    const targetRow = updatedRow > 0 ? updatedRow : lastRow + 1;
    sh.getRange(targetRow, 2).setNumberFormat("@"); // date
    sh.getRange(targetRow, 8).setNumberFormat("@"); // reps (กัน "10-15" แปลงเป็นวันที่)
    sh.getRange(targetRow, 1, 1, HEADERS.length).setValues([record]);

    return jsonOut_({ ok: true, updated: updatedRow > 0, row: row });
  } catch (err) {
    return jsonOut_({ ok: false, error: String(err) });
  }
}
