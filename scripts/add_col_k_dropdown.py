import openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

src_path = "Thailand_Post_Change_Issue_Tracker_v2.xlsx"
out_path = "Thailand_Post_Change_Issue_Tracker_v3.xlsx"
wb = openpyxl.load_workbook(src_path)

ws_dd = wb["Dropdowns"]
ws_trk = wb["Change & Issue Tracker"]

thin_side = Side(style="thin", color="CBD5E1")
border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
font_family = "Sarabun"

k_options = [
    "ยังไม่กำหนดวันเสร็จ",
    "รอสรุป Mockup ก่อน",
    "รอบ Patch ถัดไป (ขึ้นพร้อมกัน)",
    "ภายในสัปดาห์นี้",
    "ภายในเดือนนี้",
    "อัปเดตแล้ว",
    "ยกยอดไปงบปี 70",
]

# 1. Add Col G in Dropdowns (Cols A-F remain untouched)
hdr = ws_dd.cell(row=1, column=7, value="กำหนดอัปเดต / เป้าหมาย (รอบ Patch)")
hdr.font = Font(name=font_family, size=10, bold=True, color="FFFFFF")
hdr.fill = PatternFill("solid", fgColor="475569")
hdr.border = border_all
ws_dd.column_dimensions["G"].width = 34

for idx, val in enumerate(k_options, start=2):
    c = ws_dd.cell(row=idx, column=7, value=val)
    c.font = Font(name=font_family, size=10)
    c.border = border_all

# 2. Re-attach Data Validations for C, D, H, I, J, M and add K
# (openpyxl strips x14 extLst Data Validations when loading Excel-saved files)
max_row = max(ws_trk.max_row, 100)
dd_col_map = {
    "C": (1, "stop"),
    "D": (2, "stop"),
    "H": (3, "stop"),
    "I": (4, "stop"),
    "J": (5, "stop"),
    "M": (6, "stop"),
    "K": (7, "warning"),  # Warning allows choosing from dropdown OR typing a custom date
}

for col_letter, (dd_col, err_style) in dd_col_map.items():
    last_r = 2
    for r in range(2, ws_dd.max_row + 1):
        if ws_dd.cell(r, dd_col).value is not None:
            last_r = r
    dd_letter = openpyxl.utils.get_column_letter(dd_col)
    formula_ref = f"=Dropdowns!${dd_letter}$2:${dd_letter}${last_r}"
    dv = DataValidation(type="list", formula1=formula_ref, allow_blank=True, errorStyle=err_style)
    if err_style == "warning":
        dv.error = "สามารถเลือกจากรายการ หรือพิมพ์วันที่/กำหนดการเองได้ครับ"
        dv.errorTitle = "กำหนดการไม่ตรงรายการมาตรฐาน"
    else:
        dv.error = "กรุณาเลือกจากรายการ Dropdown ที่มีให้"
        dv.errorTitle = "เลือกไม่ถูกต้อง"
    ws_trk.add_data_validation(dv)
    dv.add(f"{col_letter}3:{col_letter}{max_row}")

wb.save(out_path)
print("Saved successfully! DVs count:", len(ws_trk.data_validations.dataValidation))
for dv in ws_trk.data_validations.dataValidation:
    print(" ", dv.sqref, "->", dv.formula1, f"(style={dv.errorStyle})")
