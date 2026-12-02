import os
import requests
import json

api_key = os.getenv('PLANE_API_KEY', 'plane_api_753422726aad47afb951dc6cd3a7ceb4')
slug = os.getenv('PLANE_WORKSPACE_SLUG', 'panupong')
project_id = 'f0d660d0-9451-4b7a-8c00-5e9626f0712d'
parent_id = '86743e7c-6bad-43a8-95d4-c257a8278f06'
module_id = '5a85ce09-1667-44dc-a171-891f3b25fca5'
assignee_id = '6de5a3e3-a9ad-42a1-bdfa-21c193d628ef'

headers = {
    'x-api-key': api_key,
    'Content-Type': 'application/json'
}

issue_payload = {
    "name": "[Feature #7] เพิ่มการค้นหาชื่อผู้ใช้งาน (User) ผ่านช่อง Search ในเมนู Knowledge (Knowledge Management)",
    "description_html": (
        "<div>"
        "<p><b>รายละเอียด:</b> พัฒนาระบบค้นหาในหน้าเมนู Knowledge ให้สามารถค้นหาด้วยชื่อผู้ใช้งาน (User / Username) "
        "ผู้สร้างหรือผู้อัปโหลดเอกสารผ่านช่องกรอกค้นหา (Search Input) เพื่อให้ผู้ดูแลระบบและเจ้าหน้าที่สามารถกรองและค้นหาเอกสารองค์ความรู้ที่เกี่ยวข้องกับผู้ใช้งานแต่ละคนได้อย่างสะดวกรวดเร็ว</p>"
        "<p><b>ข้อกำหนดฟังก์ชันการทำงาน (Functional Requirements):</b></p>"
        "<ul>"
        "<li><b>Search Field Matching:</b> ปรับปรุงช่องค้นหา (Search Box) ในหน้าเมนู Knowledge ให้รองรับการ Match ค่าจากฟิลด์ชื่อผู้ใช้งาน (Created By / Owner / Username) นอกเหนือจากการค้นหาด้วยชื่อหรือเนื้อหาเอกสาร</li>"
        "<li><b>Search Mechanism:</b> รองรับการค้นหาแบบบางส่วน (Partial Match) และไม่แยกแยะตัวพิมพ์เล็ก-ใหญ่ (Case-Insensitive)</li>"
        "<li><b>Search Trigger:</b> ค้นหาทันทีเมื่อกดปุ่ม Enter หรือกดไอคอนค้นหา รวมถึงรองรับการหน่วงเวลาค้นหาขณะพิมพ์ (Debounce Search)</li>"
        "<li><b>Empty State:</b> กรณีค้นหาไม่พบข้อมูล ให้แสดงสถานะ Empty State พร้อมข้อความที่ชัดเจน เช่น <code>\"ไม่พบรายการ Knowledge ที่ตรงกับผู้ใช้งานนี้\"</code></li>"
        "</ul>"
        "<p><b>เป้าหมาย / Solution (Acceptance Criteria):</b></p>"
        "<ul>"
        "<li>ผู้ใช้งานสามารถกรอกชื่อหรือ Username ในช่อง Search แล้วระบบแสดงผลลัพธ์รายการ Knowledge ของผู้ใช้งานรายนั้นได้อย่างถูกต้อง แม่นยำ</li>"
        "<li>ความเร็วในการตอบสนอง (Response Time) อยู่ในเกณฑ์มาตรฐาน และไม่ส่งผลกระทบต่อประสิทธิภาพการค้นหาเดิมของระบบ</li>"
        "</ul>"
        "</div>"
    ),
    "parent": parent_id,
    "state": "de672684-ac83-483d-b0d2-d2175057b018", # Todo
    "priority": "medium",
    "start_date": "2026-11-23",
    "target_date": None,
    "labels": [
        "0c299e8c-7ef7-4113-8f7c-79dfe37831ad", # สิ่งที่อยากให้ปรับปรุง
        "edf91ae8-9784-4a93-932e-7947b0302d7b"  # UI/Display
    ],
    "assignees": [assignee_id]
}

print("Creating issue...")
r = requests.post(f"https://api.plane.so/api/v1/workspaces/{slug}/projects/{project_id}/issues/", headers=headers, json=issue_payload)
print("Create status:", r.status_code)
issue_data = r.json()
print("Response:", json.dumps(issue_data, indent=2, ensure_ascii=False))

if r.status_code in [200, 201]:
    new_issue_id = issue_data.get('id')
    seq_id = issue_data.get('sequence_id')
    print(f"Created issue successfully: ID={new_issue_id}, Sequence=POST-{seq_id}")
    
    # Attach to module
    print(f"Attaching to Module {module_id}...")
    r_mod = requests.post(
        f"https://api.plane.so/api/v1/workspaces/{slug}/projects/{project_id}/modules/{module_id}/module-issues/",
        headers=headers,
        json={"issues": [new_issue_id]}
    )
    print("Module attach status:", r_mod.status_code)
    print("Module attach response:", r_mod.text)
