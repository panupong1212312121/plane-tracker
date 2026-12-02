import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Thailand_Post_Change_Issue_Tracker_v2.xlsx")

# Human-friendly Dropdown Values
DROPDOWNS = {
    "เมนู / หน้าจอ": [
        "Web Chat (หน้าบ้าน)",
        "Web Chat: Service Usage Log",
        "หลังบ้าน: Gen AI Services",
        "หลังบ้าน: AI Knowledge",
        "Export / Report",
        "อื่นๆ",
    ],
    "ประเภทเรื่อง": [
        "แจ้งบั๊ก / ระบบมีปัญหา",
        "ขอปรับปรุงหน้าตา / การใช้งาน",
        "ขอเพิ่มฟีเจอร์ใหม่",
        "สอบถาม / ขอคำแนะนำ",
    ],
    "ประเมินความยากง่าย & งบ": [
        "ทำได้ (อยู่ในขอบเขตงาน)",
        "รอสรุปแนวทาง / รอ Mockup",
        "แก้ยาก / ขอยกไปทำงบปี 70",
        "กำลังประเมิน",
        "นอกขอบเขตงาน (ไม่ได้ทำ)",
    ],
    "สถานะฝั่งทีมพัฒนา": [
        "รอตรวจสอบ",
        "รับเรื่องแล้ว (รอคิวทำ)",
        "กำลังทำ / รอ Mockup",
        "แก้เสร็จแล้ว (รอขึ้นระบบ)",
        "ยกยอดไปงบปี 70",
    ],
    "สถานะอัปเดตขึ้นระบบ": [
        "ยังไม่ถึงรอบอัปเดต",
        "รออัปเดต Patch รอบหน้า",
        "อัปเดตขึ้นระบบจริงแล้ว",
        "ไม่ต้องอัปเดตระบบ",
    ],
    "สถานะตรวจรับ (ปณท)": [
        "รอขึ้นระบบก่อน",
        "รอ ปณท ลองเทส",
        "เทสผ่านแล้ว (ปิดงาน)",
        "ยังมีจุดต้องแก้เพิ่ม",
    ],
}

# Real items synced from Plane POST project (POST-2 .. POST-12) written in natural Thai
INITIAL_ROWS = [
    {
        "req_id": "REQ-001",
        "req_date": "06/11/2026",
        "module": "Web Chat (หน้าบ้าน)",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": "ลบชื่อตัวหนังสือสีดำที่ขึ้นเบียด ๆ กันบนหน้าจอออก (แต่ตอน Export ไฟล์ยังมีให้อยู่)",
        "requester": "คุณขวัญ (ปณท)",
        "plane_ref": "POST-2",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "แก้เสร็จแล้ว (รอขึ้นระบบ)",
        "patch_status": "อัปเดตขึ้นระบบจริงแล้ว",
        "target_patch": "อัปเดตแล้ว (11/11/2026)",
        "remark": "แก้ไขและอัปเดตขึ้นระบบเรียบร้อยแล้ว ส่วนอื่นของระบบยังเหมือนเดิมครับ",
        "uat_status": "เทสผ่านแล้ว (ปิดงาน)",
        "closed_date": "11/11/2026",
    },
    {
        "req_id": "REQ-002",
        "req_date": "06/11/2026",
        "module": "Web Chat: Service Usage Log",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": 'เพิ่มคอลัมน์ "department" ในไฟล์ CSV ตอนกด Export (หน้า Service Usage Log)',
        "requester": "คุณขวัญ (ปณท)",
        "plane_ref": "POST-3",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "แก้เสร็จแล้ว (รอขึ้นระบบ)",
        "patch_status": "อัปเดตขึ้นระบบจริงแล้ว",
        "target_patch": "อัปเดตแล้ว (11/11/2026)",
        "remark": 'เพิ่มคอลัมน์ "department" ในไฟล์ Export CSV เรียบร้อยแล้วครับ',
        "uat_status": "เทสผ่านแล้ว (ปิดงาน)",
        "closed_date": "11/11/2026",
    },
    {
        "req_id": "REQ-003",
        "req_date": "11/11/2026",
        "module": "Web Chat: Service Usage Log",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": "จัดข้อความชื่อใต้กราฟแกน X ใหม่ ไม่ให้ตัวหนังสือทับกัน (หน้า Service Usage Log)",
        "requester": "คุณขวัญ (ปณท) / ประชุม 11 พ.ย.",
        "plane_ref": "POST-6",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "แก้เสร็จแล้ว (รอขึ้นระบบ)",
        "patch_status": "รออัปเดต Patch รอบหน้า",
        "target_patch": "รอบ Patch ถัดไป (ขึ้นพร้อมกัน)",
        "remark": "ทีม Dev แก้เสร็จแล้วครับ รออัปเดต Patch ขึ้นระบบพร้อมรายการอื่นทีเดียว",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-004",
        "req_date": "11/11/2026",
        "module": "Web Chat (หน้าบ้าน)",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": "ปรับหน้าตา UX/UI ของ Web Chat ให้ดูสวย เป็นมิตร และใช้งานง่ายขึ้น (ตามที่คุยกันวันที่ 11 พ.ย.)",
        "requester": "คุณขวัญ (ปณท) / ประชุม 11 พ.ย.",
        "plane_ref": "POST-7",
        "feasibility": "รอสรุปแนวทาง / รอ Mockup",
        "dev_status": "กำลังทำ / รอ Mockup",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "รอสรุป Mockup ก่อน",
        "remark": "รอส่งหน้า UX/UI Mockup ให้ทาง ปณท ช่วยเลือกและสรุปแนวทางสุดท้ายครับ",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-005",
        "req_date": "11/11/2026",
        "module": "หลังบ้าน: Gen AI Services",
        "type": "แจ้งบั๊ก / ระบบมีปัญหา",
        "details": "แก้วันเวลา update date กับ create date ให้ตรงกันกับ Activity Log (หลังบ้าน: Gen AI Services)",
        "requester": "คุณขวัญ (ปณท) / ประชุม 11 พ.ย.",
        "plane_ref": "POST-8",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "รับเรื่องแล้ว (รอคิวทำ)",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "ยังไม่กำหนดวันเสร็จ",
        "remark": "ยังไม่ได้แก้ครับ กำลังไล่เช็กการบันทึกเวลาให้ตรงกับ Activity Log",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-006",
        "req_date": "11/11/2026",
        "module": "หลังบ้าน: Gen AI Services",
        "type": "ขอเพิ่มฟีเจอร์ใหม่",
        "details": "เพิ่มช่องกรอง (Filter) ค้นหา Service ตามประเภท Public/Private, แผนก (Department) และช่วงวันเวลา dd/mm/yyyy HH:MM:SS",
        "requester": "คุณขวัญ (ปณท) / ประชุม 11 พ.ย.",
        "plane_ref": "POST-9",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "รับเรื่องแล้ว (รอคิวทำ)",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "ยังไม่กำหนดวันเสร็จ",
        "remark": "ยังไม่ได้แก้ครับ รอทำพร้อมกับตัว Filter และตารางหลังบ้าน",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-007",
        "req_date": "11/11/2026",
        "module": "หลังบ้าน: Gen AI Services",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": 'เพิ่มคอลัมน์ "created date" ในตารางข้อมูล (หลังบ้าน: Gen AI Services)',
        "requester": "คุณขวัญ (ปณท) / ประชุม 11 พ.ย.",
        "plane_ref": "POST-10",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "รับเรื่องแล้ว (รอคิวทำ)",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "ยังไม่กำหนดวันเสร็จ",
        "remark": 'ยังไม่ได้แก้ครับ จะเพิ่มคอลัมน์ "created date" ให้กดเรียงลำดับได้ด้วย',
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-008",
        "req_date": "23/11/2026",
        "module": "หลังบ้าน: AI Knowledge",
        "type": "ขอเพิ่มฟีเจอร์ใหม่",
        "details": "เพิ่มให้ค้นหาชื่อ User ผ่านช่องกรอก Search ในเมนู Knowledge ได้",
        "requester": "คุณขวัญ (ปณท)",
        "plane_ref": "POST-11",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "รับเรื่องแล้ว (รอคิวทำ)",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "ยังไม่กำหนดวันเสร็จ",
        "remark": "เปิดงานวันที่ 23/11/2026 — ให้พิมพ์แค่บางส่วนของชื่อ User ก็ค้นหาเจอได้",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
    {
        "req_id": "REQ-009",
        "req_date": "25/11/2026",
        "module": "Web Chat (หน้าบ้าน)",
        "type": "ขอปรับปรุงหน้าตา / การใช้งาน",
        "details": "แก้ปุ่มไม้คฑา (Auto Enhance Prompt) ให้ช่วยแต่งข้อความออกมาเป็นภาษาไทย แทนภาษาอังกฤษที่เป็นอยู่ตอนนี้",
        "requester": "คุณขวัญ (ปณท)",
        "plane_ref": "POST-12",
        "feasibility": "ทำได้ (อยู่ในขอบเขตงาน)",
        "dev_status": "รับเรื่องแล้ว (รอคิวทำ)",
        "patch_status": "ยังไม่ถึงรอบอัปเดต",
        "target_patch": "ยังไม่กำหนดวันเสร็จ",
        "remark": "เปิดงานวันที่ 25/11/2026 — ปรับคำสั่งหลังบ้านของปุ่มไม้คฑาให้ตอบกลับเป็นภาษาไทย",
        "uat_status": "รอขึ้นระบบก่อน",
        "closed_date": "",
    },
]


def build_workbook():
    wb = openpyxl.Workbook()

    font_family = "Sarabun"
    thin_side = Side(style="thin", color="CBD5E1")
    med_divider = Side(style="medium", color="94A3B8")
    border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    # ==========================================================
    # 1. TAB: Summary (รายงาน ผอ.)
    # ==========================================================
    ws_sum = wb.active
    ws_sum.title = "Summary (รายงาน ผอ.)"
    ws_sum.views.sheetView[0].showGridLines = True

    ws_sum.merge_cells("A1:F1")
    ws_sum["A1"] = "📊 สรุปความคืบหน้าการปรับปรุงและแก้ไขระบบ — โครงการไปรษณีย์ไทย"
    ws_sum["A1"].font = Font(name=font_family, size=14, bold=True, color="FFFFFF")
    ws_sum["A1"].fill = PatternFill("solid", fgColor="1E3A8A")
    ws_sum["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_sum.row_dimensions[1].height = 36

    ws_sum.merge_cells("A2:F2")
    ws_sum["A2"] = "อัปเดตข้อมูลล่าสุด 25 พ.ย. 2569 | ตัวเลขดึงอัตโนมัติจากหน้า Change & Issue Tracker (ใช้เปิดหรือแคปหน้านี้รายงาน ผอ. ได้เลย)"
    ws_sum["A2"].font = Font(name=font_family, size=10, italic=True, color="334155")
    ws_sum["A2"].fill = PatternFill("solid", fgColor="EFF6FF")
    ws_sum["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws_sum.row_dimensions[2].height = 24

    ws_sum["A4"] = "1. ภาพรวมสถานะงานทั้งหมด"
    ws_sum["A4"].font = Font(name=font_family, size=12, bold=True, color="0F172A")
    ws_sum.row_dimensions[4].height = 24

    headers_s1 = ["สถานะงาน", "จำนวน (เรื่อง)", "คิดเป็น (%)", "ความหมายแบบเข้าใจง่าย (สำหรับรายงาน ผอ.)"]
    for col_idx, h in enumerate(headers_s1, 1):
        c = ws_sum.cell(row=5, column=col_idx, value=h)
        c.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="334155")
        c.alignment = Alignment(horizontal="center" if col_idx in (2, 3) else "left", vertical="center")
        c.border = border_all
    ws_sum.row_dimensions[5].height = 24

    status_descriptions = [
        ("✅ ปิดงานแล้ว", "แก้เสร็จ ขึ้นระบบจริงแล้ว และทาง ปณท ลองเทสผ่านเรียบร้อย", "DCFCE7"),
        ("🚀 แก้แล้ว (รอขึ้นระบบ)", "ทีมพัฒนาแก้เสร็จแล้ว รออัปเดต Patch ขึ้นระบบพร้อมกันรอบหน้า", "DBEAFE"),
        ("🔍 รอ ปณท ลองเทส", "อัปเดตขึ้นระบบแล้ว รอคุณขวัญ/ปณท ช่วยเช็กว่าใช้งานได้ตรงตามต้องการ", "E0F2FE"),
        ("⏳ รอสรุป Mockup / ลูกค้า", "ส่งแบบหรือรอทาง ปณท ยืนยันแนวทางก่อนลงมือทำ", "FEF9C3"),
        ("🛠️ รอแก้ไข / กำลังทำ", "รับเรื่องเข้าระบบแล้ว กำลังอยู่ในคิวแก้ไขของทีมพัฒนา", "FFEDD5"),
        ("📅 ยกยอดงบปี 70", "ประเมินแล้วแก้ยากหรือเกินขอบเขตปัจจุบัน เสนอทำในงบประมาณปี 70", "F3E8FF"),
    ]

    for idx, (st_label, st_desc, bg_hex) in enumerate(status_descriptions, start=6):
        c1 = ws_sum.cell(row=idx, column=1, value=st_label)
        c2 = ws_sum.cell(row=idx, column=2, value=f'=COUNTIF(\'Change & Issue Tracker\'!$O$3:$O$200, A{idx})')
        c3 = ws_sum.cell(row=idx, column=3, value=f'=IF($B$12=0, 0, B{idx}/$B$12)')
        c4 = ws_sum.cell(row=idx, column=4, value=st_desc)

        c1.fill = PatternFill("solid", fgColor=bg_hex)
        c1.font = Font(name=font_family, size=10, bold=True, color="0F172A")
        c2.font = Font(name=font_family, size=10, bold=True, color="0F172A")
        c2.alignment = Alignment(horizontal="center", vertical="center")
        c2.number_format = "#,##0"
        c3.font = Font(name=font_family, size=10, color="334155")
        c3.alignment = Alignment(horizontal="center", vertical="center")
        c3.number_format = "0.0%"
        c4.font = Font(name=font_family, size=10, color="334155")
        for c in (c1, c2, c3, c4):
            c.border = border_all
        ws_sum.row_dimensions[idx].height = 22

    # Total Row
    ws_sum.cell(row=12, column=1, value="รวมทั้งหมด").font = Font(name=font_family, size=10, bold=True)
    ws_sum.cell(row=12, column=2, value="=SUM(B6:B11)").number_format = "#,##0"
    ws_sum.cell(row=12, column=2).font = Font(name=font_family, size=10, bold=True)
    ws_sum.cell(row=12, column=2).alignment = Alignment(horizontal="center", vertical="center")
    ws_sum.cell(row=12, column=3, value="=SUM(C6:C11)").number_format = "0.0%"
    ws_sum.cell(row=12, column=3).font = Font(name=font_family, size=10, bold=True)
    ws_sum.cell(row=12, column=3).alignment = Alignment(horizontal="center", vertical="center")
    ws_sum.cell(row=12, column=4, value="จำนวนเรื่องทั้งหมดที่รับแจ้งเข้ามา").font = Font(name=font_family, size=10, italic=True, color="475569")
    for col_idx in range(1, 5):
        c = ws_sum.cell(row=12, column=col_idx)
        c.fill = PatternFill("solid", fgColor="F1F5F9")
        c.border = border_all
    ws_sum.row_dimensions[12].height = 24

    # Section 2: Summary by Module
    ws_sum["A14"] = "2. แยกจำนวนเรื่องตามเมนู / หน้าจอ"
    ws_sum["A14"].font = Font(name=font_family, size=12, bold=True, color="0F172A")
    ws_sum.row_dimensions[14].height = 24

    headers_s2 = ["เมนู / หน้าจอ", "ทั้งหมด", "✅ ปิดงานแล้ว", "🚀 รอขึ้นระบบ", "⏳ รอ Mockup", "🛠️ รอแก้ไข"]
    for col_idx, h in enumerate(headers_s2, 1):
        c = ws_sum.cell(row=15, column=col_idx, value=h)
        c.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="334155")
        c.alignment = Alignment(horizontal="left" if col_idx == 1 else "center", vertical="center")
        c.border = border_all
    ws_sum.row_dimensions[15].height = 24

    for idx, mod_name in enumerate(DROPDOWNS["เมนู / หน้าจอ"], start=16):
        ws_sum.cell(row=idx, column=1, value=mod_name).font = Font(name=font_family, size=10, bold=True)
        ws_sum.cell(row=idx, column=2, value=f'=COUNTIF(\'Change & Issue Tracker\'!$C$3:$C$200, A{idx})')
        ws_sum.cell(row=idx, column=3, value=f'=COUNTIFS(\'Change & Issue Tracker\'!$C$3:$C$200, A{idx}, \'Change & Issue Tracker\'!$O$3:$O$200, "✅ ปิดงานแล้ว")')
        ws_sum.cell(row=idx, column=4, value=f'=COUNTIFS(\'Change & Issue Tracker\'!$C$3:$C$200, A{idx}, \'Change & Issue Tracker\'!$O$3:$O$200, "🚀 แก้แล้ว (รอขึ้นระบบ)")')
        ws_sum.cell(row=idx, column=5, value=f'=COUNTIFS(\'Change & Issue Tracker\'!$C$3:$C$200, A{idx}, \'Change & Issue Tracker\'!$O$3:$O$200, "⏳ รอสรุป Mockup / ลูกค้า")')
        ws_sum.cell(row=idx, column=6, value=f'=COUNTIFS(\'Change & Issue Tracker\'!$C$3:$C$200, A{idx}, \'Change & Issue Tracker\'!$O$3:$O$200, "🛠️ รอแก้ไข / กำลังทำ")')
        for col_idx in range(1, 7):
            c = ws_sum.cell(row=idx, column=col_idx)
            c.border = border_all
            if col_idx > 1:
                c.font = Font(name=font_family, size=10)
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.number_format = "#,##0"
        ws_sum.row_dimensions[idx].height = 22

    sum_widths = {1: 32, 2: 16, 3: 16, 4: 50, 5: 16, 6: 16}
    for col_idx, width in sum_widths.items():
        ws_sum.column_dimensions[get_column_letter(col_idx)].width = width

    # ==========================================================
    # 2. TAB: Dropdowns
    # ==========================================================
    ws_dd = wb.create_sheet(title="Dropdowns")
    for col_idx, (title, vals) in enumerate(DROPDOWNS.items(), 1):
        c = ws_dd.cell(row=1, column=col_idx, value=title)
        c.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="475569")
        c.border = border_all
        ws_dd.column_dimensions[get_column_letter(col_idx)].width = 34
        for row_idx, val in enumerate(vals, start=2):
            vc = ws_dd.cell(row=row_idx, column=col_idx, value=val)
            vc.font = Font(name=font_family, size=10)
            vc.border = border_all

    # ==========================================================
    # 3. TAB: Change & Issue Tracker (With Clear Zone Highlighting)
    # ==========================================================
    ws_trk = wb.create_sheet(title="Change & Issue Tracker")
    ws_trk.freeze_panes = "F3"

    # Row 1: Big Visual Zone Banners (So Khun Kwan immediately sees where to type!)
    zone_banners = [
        ("A1:F1", "🟦 ส่วนที่ 1: ปณท กรอกแจ้งเรื่องใหม่ (คุณขวัญกรอกช่องสีฟ้าอ่อนได้เลยครับ)", "1E40AF"),
        ("G1:L1", "🟧 ส่วนที่ 2: ทีมพัฒนาประเมิน & อัปเดตความคืบหน้า (ฝั่งบริษัทกรอก)", "9A3412"),
        ("M1:N1", "🟩 ส่วนที่ 3: ปณท ตรวจรับงาน (คุณขวัญอัปเดตหลังลองเทส)", "166534"),
        ("O1:O1", "📊 สรุปอัตโนมัติ (ไม่ต้องกรอก)", "334155"),
    ]
    ws_trk.row_dimensions[1].height = 28
    for cell_range, text, bg_hex in zone_banners:
        if ":" in cell_range and cell_range.split(":")[0] != cell_range.split(":")[1]:
            ws_trk.merge_cells(cell_range)
        top_left = cell_range.split(":")[0]
        c = ws_trk[top_left]
        c.value = text
        c.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=bg_hex)
        c.alignment = Alignment(horizontal="center", vertical="center")
        # Apply border to merged cells
        start_col, end_col = cell_range.split(":")
        c_idx1 = openpyxl.utils.column_index_from_string(start_col[:-1])
        c_idx2 = openpyxl.utils.column_index_from_string(end_col[:-1])
        for ci in range(c_idx1, c_idx2 + 1):
            ws_trk.cell(row=1, column=ci).border = border_all

    # Row 2: Column Headers
    # (Header Name, Width, Header Color, Data Cell Highlight Fill Color)
    columns = [
        ("รหัสอ้างอิง\n(Auto)", 12, "2563EB", "F1F5F9"),                       # A - Auto ID
        ("วันที่แจ้ง\n(วว/ดด/ปปปป)", 14, "2563EB", "EFF6FF"),                 # B - User input (Light Blue)
        ("เมนู / หน้าจอ\n(เลือกจากรายการ)", 26, "2563EB", "EFF6FF"),          # C - User input (Light Blue)
        ("ประเภทเรื่อง\n(เลือกจากรายการ)", 24, "2563EB", "EFF6FF"),          # D - User input (Light Blue)
        ("อยากให้แก้หรือเพิ่มอะไร?\n(พิมพ์อธิบายสั้นๆ)", 46, "2563EB", "EFF6FF"), # E - User input (Light Blue)
        ("ใครเป็นคนแจ้ง / ลิงก์รูป\n(ถ้ามี)", 24, "2563EB", "EFF6FF"),         # F - User input (Light Blue)
        ("รหัสใน Plane\n(ทีมงานดู)", 12, "EA580C", "FFFFFF"),                 # G - Vendor (White)
        ("ทำได้ไหม / อยู่ในงบไหม?\n(ทีมงานประเมิน)", 26, "EA580C", "FFF7ED"), # H - Vendor (Soft Warm)
        ("สถานะฝั่งทีมพัฒนา\n(Dev ทำถึงไหนแล้ว)", 26, "EA580C", "FFF7ED"),     # I - Vendor
        ("อัปเดตขึ้นระบบหรือยัง?\n(Patch Status)", 24, "EA580C", "FFF7ED"),     # J - Vendor
        ("กำหนดอัปเดต / เป้าหมาย\n(รอบ Patch)", 24, "EA580C", "FFF7ED"),       # K - Vendor
        ("โน้ตจากทีมพัฒนา\n(อธิบายเพิ่มเติม)", 40, "EA580C", "FFF7ED"),         # L - Vendor
        ("ปณท ลองเทสแล้วหรือยัง?\n(คุณขวัญเลือก)", 24, "16A34A", "F0FDF4"),    # M - Client UAT (Light Green)
        ("วันที่ปิดงานจริง\n(วว/ดด/ปปปป)", 15, "16A34A", "F0FDF4"),           # N - Client UAT (Light Green)
        ("สถานะสรุปสำหรับ ผอ.\n(คำนวณอัตโนมัติ)", 28, "475569", "F8FAFC"),      # O - Auto Formula
    ]

    ws_trk.row_dimensions[2].height = 38
    for col_idx, (col_name, col_width, hdr_hex, _) in enumerate(columns, 1):
        c = ws_trk.cell(row=2, column=col_idx, value=col_name)
        c.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=hdr_hex)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        # Thicker divider between zones (after F=6, L=12, N=14)
        right_b = med_divider if col_idx in (6, 12, 14) else thin_side
        c.border = Border(left=thin_side, right=right_b, top=thin_side, bottom=thin_side)
        ws_trk.column_dimensions[get_column_letter(col_idx)].width = col_width

    max_template_rows = 100
    for row_idx in range(3, max_template_rows + 1):
        data_idx = row_idx - 3
        if data_idx < len(INITIAL_ROWS):
            item = INITIAL_ROWS[data_idx]
            row_vals = [
                item["req_id"],
                item["req_date"],
                item["module"],
                item["type"],
                item["details"],
                item["requester"],
                item["plane_ref"],
                item["feasibility"],
                item["dev_status"],
                item["patch_status"],
                item["target_patch"],
                item["remark"],
                item["uat_status"],
                item["closed_date"],
            ]
        else:
            req_num = f"REQ-{row_idx - 2:03d}"
            row_vals = [f'=IF(E{row_idx}="","","{req_num}")', "", "", "", "", "", "", "", "", "", "", "", "", ""]

        for col_idx, val in enumerate(row_vals, 1):
            c = ws_trk.cell(row=row_idx, column=col_idx, value=val)
            c.font = Font(name=font_family, size=10, color="0F172A")
            bg_fill = columns[col_idx - 1][3]
            c.fill = PatternFill("solid", fgColor=bg_fill)
            right_b = med_divider if col_idx in (6, 12, 14) else thin_side
            c.border = Border(left=thin_side, right=right_b, top=thin_side, bottom=thin_side)
            horiz = "center" if col_idx in (1, 2, 7, 14) else "left"
            c.alignment = Alignment(horizontal=horiz, vertical="top", wrap_text=True)

        # Column O: Auto Overall Status formula
        formula_o = (
            f'=IF(E{row_idx}="", "", '
            f'IF(H{row_idx}="แก้ยาก / ขอยกไปทำงบปี 70", "📅 ยกยอดงบปี 70", '
            f'IF(M{row_idx}="เทสผ่านแล้ว (ปิดงาน)", "✅ ปิดงานแล้ว", '
            f'IF(AND(I{row_idx}="แก้เสร็จแล้ว (รอขึ้นระบบ)", J{row_idx}="รออัปเดต Patch รอบหน้า"), "🚀 แก้แล้ว (รอขึ้นระบบ)", '
            f'IF(J{row_idx}="อัปเดตขึ้นระบบจริงแล้ว", "🔍 รอ ปณท ลองเทส", '
            f'IF(H{row_idx}="รอสรุปแนวทาง / รอ Mockup", "⏳ รอสรุป Mockup / ลูกค้า", '
            f'"🛠️ รอแก้ไข / กำลังทำ"))))))'
        )
        co = ws_trk.cell(row=row_idx, column=15, value=formula_o)
        co.font = Font(name=font_family, size=10, bold=True, color="0F172A")
        co.fill = PatternFill("solid", fgColor=columns[14][3])
        co.border = border_all
        co.alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)

        if data_idx < len(INITIAL_ROWS):
            ws_trk.row_dimensions[row_idx].height = 42

    ws_trk.auto_filter.ref = f"A2:O{max_template_rows}"

    # Data Validations
    dv_configs = [
        ("C", f"=Dropdowns!$A$2:$A${len(DROPDOWNS['เมนู / หน้าจอ']) + 1}"),
        ("D", f"=Dropdowns!$B$2:$B${len(DROPDOWNS['ประเภทเรื่อง']) + 1}"),
        ("H", f"=Dropdowns!$C$2:$C${len(DROPDOWNS['ประเมินความยากง่าย & งบ']) + 1}"),
        ("I", f"=Dropdowns!$D$2:$D${len(DROPDOWNS['สถานะฝั่งทีมพัฒนา']) + 1}"),
        ("J", f"=Dropdowns!$E$2:$E${len(DROPDOWNS['สถานะอัปเดตขึ้นระบบ']) + 1}"),
        ("M", f"=Dropdowns!$F$2:$F${len(DROPDOWNS['สถานะตรวจรับ (ปณท)']) + 1}"),
    ]
    for col_letter, formula_ref in dv_configs:
        dv = DataValidation(type="list", formula1=formula_ref, allow_blank=True)
        dv.error = "กรุณาเลือกจากรายการ Dropdown ที่มีให้"
        dv.errorTitle = "เลือกไม่ถูกต้อง"
        ws_trk.add_data_validation(dv)
        dv.add(f"{col_letter}3:{col_letter}{max_template_rows}")

    # Conditional Formatting on Column O
    cf_rules = [
        ('"✅ ปิดงานแล้ว"', "DCFCE7", "166534"),
        ('"🚀 แก้แล้ว (รอขึ้นระบบ)"', "DBEAFE", "1E40AF"),
        ('"🔍 รอ ปณท ลองเทส"', "E0F2FE", "0369A1"),
        ('"⏳ รอสรุป Mockup / ลูกค้า"', "FEF9C3", "854D0E"),
        ('"🛠️ รอแก้ไข / กำลังทำ"', "FFEDD5", "9A3412"),
        ('"📅 ยกยอดงบปี 70"', "F3E8FF", "6B21A8"),
    ]
    for target_val, bg_hex, fg_hex in cf_rules:
        rule = CellIsRule(
            operator="equal",
            formula=[target_val],
            fill=PatternFill("solid", fgColor=bg_hex),
            font=Font(name=font_family, size=10, bold=True, color=fg_hex),
        )
        ws_trk.conditional_formatting.add(f"O3:O{max_template_rows}", rule)

    wb.save(OUTPUT_PATH)
    print(f"Successfully updated: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_workbook()
