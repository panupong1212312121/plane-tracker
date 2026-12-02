import os
import requests
import json

api_key = os.getenv('PLANE_API_KEY', 'plane_api_753422726aad47afb951dc6cd3a7ceb4')
slug = os.getenv('PLANE_WORKSPACE_SLUG', 'panupong')
project_id = 'f0d660d0-9451-4b7a-8c00-5e9626f0712d'
parent_id = '86743e7c-6bad-43a8-95d4-c257a8278f06'
module_id = 'ec6b3929-07cf-4f62-973a-a94663b07bb5'  # 01. หน้าบ้านและรายงานการใช้งาน (Web Chat & Usage Log)
assignee_id = '6de5a3e3-a9ad-42a1-bdfa-21c193d628ef'

headers = {
    'x-api-key': api_key,
    'Content-Type': 'application/json'
}

issue_payload = {
    "name": "[Feature #8] ปรับปรุงปุ่มไม้คฑา Auto Enhance Prompt ให้แสดงผลลัพธ์เป็นภาษาไทย (แทนภาษาอังกฤษ)",
    "description_html": (
        "<div>"
        "<p><b>รายละเอียด:</b> ปัจจุบันฟังก์ชันปุ่มไม้คฑา (Auto Enhance Prompt) สำหรับช่วยปรับแต่งและขยายความ Prompt อัตโนมัติ "
        "ให้ผลลัพธ์ออกมาเป็นภาษาอังกฤษ ซึ่งไม่สะดวกต่อผู้ใช้งานฝั่งไปรษณีย์ไทยที่ใช้งานภาษาไทยเป็นหลัก "
        "จึงต้องการปรับปรุงให้ระบบ Auto Enhance Prompt สร้างผลลัพธ์เป็นภาษาไทยแทน</p>"
        "<p><b>ข้อกำหนดฟังก์ชันการทำงาน (Functional Requirements):</b></p>"
        "<ul>"
        "<li><b>Prompt Language Output:</b> ปรับ System Prompt / Instruction ของฟีเจอร์ปุ่มไม้คฑา (Auto Enhance Prompt) ให้ตอบกลับและเรียบเรียง Prompt ใหม่เป็น<b>ภาษาไทย</b>โดยค่าเริ่มต้น</li>"
        "<li><b>Context Preservation:</b> คงความหมายและบริบทเดิมของคำสั่งที่ผู้ใช้งานพิมพ์ไว้ พร้อมขยายความให้ชัดเจนและเหมาะสมกับการถาม AI มากขึ้น</li>"
        "<li><b>Technical Terms:</b> หากผู้ใช้งานใส่ศัพท์เทคนิคหรือคำเฉพาะภาษาอังกฤษไว้ใน Prompt ต้นทาง สามารถคงคำศัพท์เฉพาะนั้นไว้ได้ตามความเหมาะสม</li>"
        "</ul>"
        "<p><b>เป้าหมาย / Solution (Acceptance Criteria):</b></p>"
        "<ul>"
        "<li>เมื่อผู้ใช้งานพิมพ์ข้อความและกดปุ่มไม้คฑา (Auto Enhance Prompt) ระบบต้องแสดงผลลัพธ์ Prompt ที่ปรับปรุงแล้วเป็นภาษาไทยอย่างถูกต้องและเป็นธรรมชาติ</li>"
        "<li>ใช้งานได้ทั้งกรณี Prompt ต้นทางเป็นภาษาไทยล้วน หรือภาษาไทยผสมคำศัพท์ภาษาอังกฤษ</li>"
        "</ul>"
        "</div>"
    ),
    "parent": parent_id,
    "state": "de672684-ac83-483d-b0d2-d2175057b018",  # Todo
    "priority": "medium",
    "start_date": "2026-11-25",
    "target_date": None,
    "labels": [
        "0c299e8c-7ef7-4113-8f7c-79dfe37831ad",  # สิ่งที่อยากให้ปรับปรุง
        "edf91ae8-9784-4a93-932e-7947b0302d7b"   # UI/Display
    ],
    "assignees": [assignee_id]
}

print("Creating issue POST-12...")
r = requests.post(
    f"https://api.plane.so/api/v1/workspaces/{slug}/projects/{project_id}/issues/",
    headers=headers,
    json=issue_payload
)
print("Create status:", r.status_code)
issue_data = r.json()
print("Created:", issue_data.get('sequence_id'), issue_data.get('id'), issue_data.get('name'))

if r.status_code in [200, 201]:
    new_issue_id = issue_data.get('id')
    r_mod = requests.post(
        f"https://api.plane.so/api/v1/workspaces/{slug}/projects/{project_id}/modules/{module_id}/module-issues/",
        headers=headers,
        json={"issues": [new_issue_id]}
    )
    print("Module attach status:", r_mod.status_code)
