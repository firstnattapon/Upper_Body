# Biomechanics 3D + ตารางฝึกทุกวัน (30 นาที · A/B/C) + Google Sheets Auto-Log

ชุดแอปพร้อมใช้งานสำหรับ **Streamlit Community Cloud + Google Sheets (Apps Script)** และไฟล์เดี่ยว `upper-body-biomechanics-3d.html`:

- **รับรู้ปฏิทินเวลาไทย (`Asia/Bangkok`) อัตโนมัติ:** เปิดแอปแล้วบอกทันทีว่าวันนี้ต้องเล่น **กลุ่ม A / B / C** หรือ **วันพักฟื้น**
- **ปุ่มอัตโนมัติ ไม่ต้องพิมพ์จดเอง:** กดปุ่ม `−` / `+` ปรับน้ำหนักตามขั้นดัมเบลจริง (`1, 2, ..., 10, 12.5, 15 กก.`) แล้วแตะ **`เซต 1` → `เซต 2` → `เซต 3`** (หรือกด **`⚡ บันทึกครบ 3 เซต`**) ระบบบันทึกเข้า Google Sheets ให้อัตโนมัติ พร้อมจำน้ำหนักรอบล่าสุดให้ทุกครั้ง

---

## ขั้นที่ 1: ตั้งค่า Google Sheets + Apps Script (~2 นาที)
1. สร้าง Google Sheets ใหม่ 1 ไฟล์
2. ไปที่เมนู **Extensions (ส่วนขยาย) → Apps Script**
3. ลบโค้ดเดิม แล้วก๊อปโค้ดทั้งหมดจากไฟล์ `apps_script.gs` มาวาง
4. เปลี่ยนค่า `SECRET_KEY = "my-gym-2026"` เป็นรหัสลับของคุณเอง แล้วกด Save
5. กด **Deploy → New deployment → Select type: Web app**
   - **Execute as:** `Me`
   - **Who has access:** `Anyone`
6. กด **Deploy** แล้วก๊อป **Web app URL** (`https://script.google.com/macros/s/.../exec`) เก็บไว้

---

## ขั้นที่ 2: อัปขึ้น Streamlit Community Cloud (~2 นาที)
1. อัปโหลดโฟลเดอร์ `workout-app/` นี้ขึ้น GitHub repository ของคุณ (ต้องมี `app.py`, `requirements.txt`, `upper-body-biomechanics-3d.html`, และ `.streamlit/config.toml`)
2. ไปที่ [share.streamlit.io](https://share.streamlit.io) → **Create app** → เลือก repo และไฟล์ `app.py`
3. เปิด **Advanced settings → Secrets** แล้ววาง 2 บรรทัดนี้:
   ```toml
   SHEET_URL = "https://script.google.com/macros/s/YOUR_DEPLOYMENT_ID/exec"
   SHEET_KEY = "my-gym-2026"
   ```
4. กด **Deploy!** เปิดลิงก์จากมือถือแล้วกดบันทึกแบบไม่ต้องพิมพ์ได้เลยครับ

> 💡 **ใช้งานแบบไฟล์ HTML เดี่ยว (ไม่ผ่าน Streamlit):** เปิด `upper-body-biomechanics-3d.html` แล้วไปที่แท็บ **`ตารางทุกวัน`** → กด **`⚙️ ตั้งค่า Google Sheets`** วาง `Web App URL` และ `Secret Key` ชุดเดียวกันได้ทันทีครับ
