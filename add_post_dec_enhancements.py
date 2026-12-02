"""Add [Feature #9], [Feature #10], [Feature #11] stamped 2026-12-02 to Thailand Post (POST)."""

import os
from typing import Iterable

from plane.client import PlaneClient
from plane.models.labels import CreateLabel
from plane.models.work_items import CreateWorkItem

PLANE_BASE_URL = os.getenv("PLANE_BASE_URL", "https://api.plane.so")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG", "panupong")
POST_PROJECT_ID = "f0d660d0-9451-4b7a-8c00-5e9626f0712d"
POST_ENHANCEMENT_PARENT_ID = "86743e7c-6bad-43a8-95d4-c257a8278f06"  # POST-5
MODULE_WEBCHAT_LOG_ID = "ec6b3929-07cf-4f62-973a-a94663b07bb5"  # 01. หน้าบ้านและรายงานการใช้งาน
MODULE_BACKEND_ID = "5a85ce09-1667-44dc-a171-891f3b25fca5"  # 02. ระบบจัดการหลังบ้าน

STAMP_DATE = "2026-12-02"

EXTRA_LABELS = [
    ("OCR / Document", "#EA580C", "งานเกี่ยวกับ OCR Engine และการอ่าน/สกัดเอกสาร"),
    ("Permission / Admin", "#4F46E5", "งานเกี่ยวกับสิทธิ์ผู้ใช้ (RBAC), Department และการเข้าถึงข้อมูลระดับ Admin"),
]

NEW_ITEMS = [
    {
        "prefix": "[Feature #9]",
        "name": "[Feature #9] เปลี่ยน/อัปเกรด OCR Engine ตัวใหม่เพื่อเพิ่มความแม่นยำในการอ่านเอกสาร (แทน OCR ตัวเดิม)",
        "description_html": (
            "<p><b>วันที่แจ้ง:</b> 2 ธันวาคม 2026 (2026-12-02)</p>"
            "<p><b>รายละเอียด:</b> ผู้ใช้งานแจ้งความต้องการเปลี่ยนหรืออัปเกรด <b>OCR Engine ตัวใหม่</b> "
            "เนื่องจาก OCR ตัวเดิมยังไม่แม่นยำเพียงพอต่อการอ่านเอกสารใช้งานจริง</p>"
            "<p><b>เป้าหมาย / Solution:</b></p>"
            "<ul>"
            "<li>ประเมินและเชื่อมต่อ OCR Engine ตัวใหม่ที่มีความแม่นยำสูงขึ้น (รองรับภาษาไทย/อังกฤษ/ตาราง/เอกสารสแกน)</li>"
            "<li>เปรียบเทียบผลลัพธ์ความแม่นยำกับ OCR ตัวเดิมบนเอกสารตัวอย่างของไปรษณีย์ไทย</li>"
            "<li>ทดสอบ End-to-End Ingestion และปรับใช้งานจริงบนระบบ</li>"
            "</ul>"
        ),
        "priority": "high",
        "labels": ["สิ่งที่อยากให้ปรับปรุง", "OCR / Document"],
        "module_id": MODULE_BACKEND_ID,
    },
    {
        "prefix": "[Feature #10]",
        "name": "[Feature #10] ปรับปรุงระบบ User Permission และการจัดการ Department (หลังบ้าน: Gen AI Services)",
        "description_html": (
            "<p><b>วันที่แจ้ง:</b> 2 ธันวาคม 2026 (2026-12-02)</p>"
            "<p><b>รายละเอียด:</b> ปรับปรุงระบบกำหนดสิทธิ์ผู้ใช้งาน (<b>User Permission</b>) "
            "และการบริหารจัดการแผนก (<b>Department Management</b>) ให้รองรับโครงสร้างองค์กรและการแบ่งสิทธิ์แต่ละแผนกได้ชัดเจนยิ่งขึ้น</p>"
            "<p><b>เป้าหมาย / Solution:</b></p>"
            "<ul>"
            "<li>ทบทวนและปรับปรุง Role / Permission Matrix (เช่น Super Admin, Department Admin, User)</li>"
            "<li>ปรับปรุงการสร้าง แก้ไข และผูกผู้ใช้งานเข้ากับ Department</li>"
            "<li>ตรวจสอบการบังคับใช้สิทธิ์ (Access Control) ทั้งฝั่ง UI และ Backend API</li>"
            "</ul>"
        ),
        "priority": "high",
        "labels": ["สิ่งที่อยากให้ปรับปรุง", "Permission / Admin", "UI/Display"],
        "module_id": MODULE_BACKEND_ID,
    },
    {
        "prefix": "[Feature #11]",
        "name": "[Feature #11] เพิ่มสิทธิ์การเข้าถึง GEN AI LOG สำหรับ Admin แผนก (Web Chat: Service Usage Log)",
        "description_html": (
            "<p><b>วันที่แจ้ง:</b> 2 ธันวาคม 2026 (2026-12-02)</p>"
            "<p><b>รายละเอียด:</b> เปิดให้ <b>Admin ประจำแผนก (Department Admin)</b> "
            "สามารถเข้าถึงและตรวจสอบข้อมูล <b>GEN AI LOG</b> (Service Usage Log) ของแผนกตนเองได้</p>"
            "<p><b>เป้าหมาย / Solution:</b></p>"
            "<ul>"
            "<li>กำหนดสิทธิ์ให้บทบาท Admin แผนกเข้าดูหน้า GEN AI LOG / Usage Log ได้</li>"
            "<li>จำกัดขอบเขตข้อมูล (Data Scope / Filter) ให้ Admin แผนกเห็นเฉพาะ Log การใช้งานใน Department ของตนเอง</li>"
            "<li>ทดสอบการเข้าถึงและการ Export ข้อมูล Log ภายใต้สิทธิ์ Admin แผนก</li>"
            "</ul>"
        ),
        "priority": "high",
        "labels": ["สิ่งที่อยากให้ปรับปรุง", "Permission / Admin", "UI/Display"],
        "module_id": MODULE_WEBCHAT_LOG_ID,
    },
]


def _extract_results(resp: object) -> list:
    if isinstance(resp, list):
        return resp
    results = getattr(resp, "results", None)
    if results is not None:
        return list(results)
    if isinstance(resp, dict):
        return resp.get("results", [])
    return []


def ensure_labels(client: PlaneClient) -> dict[str, str]:
    existing = _extract_results(
        client.labels.list(workspace_slug=WORKSPACE_SLUG, project_id=POST_PROJECT_ID)
    )
    label_map = {lbl.name: lbl.id for lbl in existing}

    for name, color, description in EXTRA_LABELS:
        if name in label_map:
            continue
        lbl = client.labels.create(
            workspace_slug=WORKSPACE_SLUG,
            project_id=POST_PROJECT_ID,
            data=CreateLabel(name=name, color=color, description=description),
        )
        label_map[lbl.name] = lbl.id
        print(f"Created label: {name} -> {lbl.id}")
    return label_map


def _label_ids(label_map: dict[str, str], names: Iterable[str]) -> list[str]:
    return [label_map[n] for n in names if n in label_map]


def main() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError("PLANE_API_KEY environment variable is required.")

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)
    label_map = ensure_labels(client)

    states = _extract_results(
        client.states.list(workspace_slug=WORKSPACE_SLUG, project_id=POST_PROJECT_ID)
    )
    todo_state_id = next(
        (s.id for s in states if getattr(s, "name", "").lower() == "todo"),
        states[0].id,
    )

    existing_items = _extract_results(
        client.work_items.list(workspace_slug=WORKSPACE_SLUG, project_id=POST_PROJECT_ID)
    )

    module_bundles: dict[str, list[str]] = {}
    for spec in NEW_ITEMS:
        item = next(
            (i for i in existing_items if getattr(i, "name", "").startswith(spec["prefix"])),
            None,
        )
        if not item:
            item = client.work_items.create(
                workspace_slug=WORKSPACE_SLUG,
                project_id=POST_PROJECT_ID,
                data=CreateWorkItem(
                    name=spec["name"],
                    description_html=spec["description_html"],
                    priority=spec["priority"],
                    state=todo_state_id,
                    parent=POST_ENHANCEMENT_PARENT_ID,
                    labels=_label_ids(label_map, spec["labels"]),
                    start_date=STAMP_DATE,
                ),
            )
            print(f"Created item: POST-{item.sequence_id} | {item.name} -> {item.id}")
        else:
            print(f"Item exists: POST-{item.sequence_id} | {item.name} -> {item.id}")

        module_bundles.setdefault(spec["module_id"], []).append(item.id)

    for mod_id, item_ids in module_bundles.items():
        mod_existing = _extract_results(
            client.modules.list_work_items(
                workspace_slug=WORKSPACE_SLUG, project_id=POST_PROJECT_ID, module_id=mod_id
            )
        )
        mod_existing_ids = {
            getattr(m, "issue", None) or getattr(m, "id", None) for m in mod_existing
        }
        missing = [iid for iid in item_ids if iid not in mod_existing_ids]
        if missing:
            client.modules.add_work_items(
                workspace_slug=WORKSPACE_SLUG,
                project_id=POST_PROJECT_ID,
                module_id=mod_id,
                issue_ids=missing,
            )
            print(f"Attached {len(missing)} item(s) to module {mod_id}")


if __name__ == "__main__":
    main()
