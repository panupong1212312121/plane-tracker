"""Materialize the Knowledge Center project and OCR Service bug work items in Plane."""

import os
from typing import Iterable

from plane.client import PlaneClient
from plane.models.labels import CreateLabel
from plane.models.modules import CreateModule
from plane.models.projects import CreateProject
from plane.models.work_items import CreateWorkItem

PLANE_BASE_URL = os.getenv("PLANE_BASE_URL", "https://api.plane.so")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG", "panupong")

PROJECT_NAME = "Knowledge Center"
PROJECT_IDENTIFIER = "KC"
PROJECT_DESCRIPTION = (
    "ศูนย์รวมแจ้งและติดตาม Bug, Enhancement, Q&A และงานพัฒนาระบบ Knowledge Center "
    "(OCR Service, Document Ingestion, RAG & Knowledge Search)"
)

LABEL_DEFS = [
    # Dimension 1: Work Type (AGENTS.md 4B)
    ("คำถาม", "#2563EB", "ประเด็นข้อสงสัยและการทำงานของระบบ"),
    ("Bug", "#DC2626", "ข้อบกพร่อง, Error code หรือ Service ขัดข้อง"),
    ("สิ่งที่อยากให้ปรับปรุง", "#16A34A", "การปรับปรุงฟีเจอร์, UX/UI หรือประสิทธิภาพ"),
    ("งานปฏิบัติการ / แผนงาน", "#7C3AED", "งานปฏิบัติการ, การทดสอบ, และการส่งมอบ"),
    # Dimension 2: Technical Subsystem
    ("OCR Service", "#EA580C", "ระบบ OCR อ่านเอกสาร, การแปลง PDF/Image และ Response handling"),
    ("Document Ingestion", "#0D9488", "การนำเข้า อัปโหลด แบ่งหน้า และเตรียมเอกสารเข้าคลังความรู้"),
    ("RAG / Retrieval Engine", "#DB2777", "ระบบจัดเก็บ Vector, Index และการสืบค้นข้อมูล"),
    ("API / Network", "#E11D48", "การเชื่อมต่อ HTTP/Socket, Reverse Proxy, Payload Limit (413) และ Timeout"),
    ("UI / UX", "#0891B2", "หน้าจอผู้ใช้งาน การอัปโหลด และข้อความแจ้งเตือน"),
    ("Verify / QA", "#65A30D", "งานทดสอบระบบและยืนยันการแก้ไข"),
]

MODULE_DEFS = [
    (
        "01. ข้อผิดพลาด OCR Service และการนำเข้าเอกสาร (OCR & Ingestion Bugs)",
        "ติดตามและแก้ไขข้อผิดพลาดการเชื่อมต่อและการอ่านเอกสารผ่าน OCR Service และ Document Ingestion",
    ),
    (
        "02. ระบบสืบค้นความรู้และ RAG Engine (RAG & Retrieval)",
        "ระบบ Embedding, Vector DB, Indexing และการสืบค้นคลังความรู้",
    ),
    (
        "03. การจัดการเอกสารและ Metadata (Document & Schema)",
        "การจัดโครงสร้างเอกสาร, Schema, Metadata และการจัดการไฟล์",
    ),
    (
        "04. การแสดงผล UI & ประสบการณ์ใช้งาน (UI/UX)",
        "ปรับปรุงหน้าจอแสดงผล การอัปโหลด และการแจ้งเตือนข้อผิดพลาด",
    ),
    (
        "05. งานปฏิบัติการ ทดสอบ และ QA (Operations & QA)",
        "การทดสอบ Regression, การเฝ้าระวัง Service และการเตรียมพร้อมระบบ",
    ),
]

TARGET_MODULE = "01. ข้อผิดพลาด OCR Service และการนำเข้าเอกสาร (OCR & Ingestion Bugs)"

PARENT_EPIC = {
    "name": "[Bug Fixes] แก้ไขปัญหาการเชื่อมต่อและประมวลผล OCR Service (Knowledge Center)",
    "description_html": (
        "<p>รวบรวมและติดตามปัญหาที่พบจากการเรียกใช้งาน <b>OCR Service</b> ในระบบ Knowledge Center "
        "ทั้งปัญหาการเชื่อมต่อ Socket หลุด, ผลลัพธ์ไม่สมบูรณ์ (<code>partial_success</code>) "
        "และการปฏิเสธขนาดไฟล์ (HTTP <code>413</code>)</p>"
    ),
    "priority": "urgent",
    "labels": ["Bug", "OCR Service", "API / Network"],
}

SUB_ITEMS = [
    {
        "prefix": "[Bug #1]",
        "name": "[Bug #1] แก้ไขปัญหาเชื่อมต่อ OCR Service ไม่ได้: The socket connection was closed unexpectedly",
        "description_html": (
            "<p><b>อาการ:</b> ขณะเรียกใช้งาน OCR Service ระบบไม่สามารถติดต่อ Service ได้ "
            "และเกิดข้อผิดพลาดการตัดการเชื่อมต่อ Socket ดังนี้:</p>"
            "<blockquote><p><code>Could not reach the OCR Service: The socket connection was closed unexpectedly. "
            "For more information, pass `verbose: true` in the second argument to fetch()</code></p></blockquote>"
            "<p><b>วิธีแก้ไข (Solution) หรือ เป้าหมาย:</b></p>"
            "<ul>"
            "<li>ตรวจสอบสถานะ OCR Service (Container/Pod, Memory/OOMKill, Crash logs) ขณะรับไฟล์เอกสาร</li>"
            "<li>เปิด <code>verbose: true</code> ใน <code>fetch()</code> ชั่วคราวหรือดู Network/Proxy logs เพื่อระบุสาเหตุที่ Socket ถูกปิดก่อนตอบกลับ</li>"
            "<li>ตรวจสอบและปรับค่า Timeout / Keep-Alive ระหว่าง Backend และ OCR Service พร้อมเพิ่ม Retry/Error handling ให้เหมาะสม</li>"
            "</ul>"
        ),
        "priority": "urgent",
        "labels": ["Bug", "OCR Service", "API / Network"],
    },
    {
        "prefix": "[Bug #2]",
        "name": "[Bug #2] แก้ไขปัญหา OCR Service อ่านเอกสารไม่สมบูรณ์ (result came back as \"partial_success\")",
        "description_html": (
            "<p><b>อาการ:</b> เมื่อส่งเอกสารให้ OCR Service อ่าน ระบบไม่สามารถประมวลผลเอกสารได้สำเร็จครบทั้งฉบับ "
            "และส่งสถานะกลับมาเป็น <code>\"partial_success\"</code> ดังนี้:</p>"
            "<blockquote><p><code>The OCR Service could not read this document: the result came back as \"partial_success\"</code></p></blockquote>"
            "<p><b>วิธีแก้ไข (Solution) หรือ เป้าหมาย:</b></p>"
            "<ul>"
            "<li>ตรวจสอบ Response body และ Log ของ OCR Service เพื่อระบุหน้า/ส่วนของเอกสารที่ล้มเหลวภายใต้สถานะ <code>partial_success</code></li>"
            "<li>ปรับการจัดการสถานะ <code>partial_success</code> ใน Knowledge Center (เช่น retry เฉพาะหน้าที่ fail, บันทึกส่วนที่อ่านได้พร้อมระบุหน้าที่ตกหล่น, หรือแจ้งสาเหตุชัดเจนต่อผู้ใช้)</li>"
            "<li>ทดสอบกับไฟล์ต้นเหตุซ้ำจนระบบอ่านเอกสารหรือจัดการผลลัพธ์ <code>partial_success</code> ได้อย่างถูกต้อง</li>"
            "</ul>"
        ),
        "priority": "high",
        "labels": ["Bug", "OCR Service", "Document Ingestion"],
    },
    {
        "prefix": "[Bug #3]",
        "name": "[Bug #3] แก้ไขปัญหา OCR Service ปฏิเสธไฟล์ขนาดใหญ่ (refused with 413 Payload Too Large)",
        "description_html": (
            "<p><b>อาการ:</b> เมื่อส่งเอกสารให้ OCR Service อ่าน คำขอถูกปฏิเสธด้วย HTTP Status <code>413</code> "
            "(Payload Too Large) ดังนี้:</p>"
            "<blockquote><p><code>The OCR Service could not read this document: refused with 413</code></p></blockquote>"
            "<p><b>วิธีแก้ไข (Solution) หรือ เป้าหมาย:</b></p>"
            "<ul>"
            "<li>ตรวจสอบค่าจำกัดขนาด Request/Body บน Reverse Proxy (เช่น Nginx <code>client_max_body_size</code>, Ingress) และฝั่ง OCR Service / Backend</li>"
            "<li>ปรับเพิ่มขีดจำกัดขนาดไฟล์ให้รองรับเอกสารจริง หรือแบ่งไฟล์ PDF ขนาดใหญ่เป็น Batch/Chunk ก่อนส่งเข้า OCR Service</li>"
            "<li>เพิ่มการตรวจสอบขนาดไฟล์และข้อความแจ้งเตือนที่ชัดเจนก่อนส่งคำขอ พร้อมทดสอบไฟล์ที่เคยติด <code>413</code></li>"
            "</ul>"
        ),
        "priority": "high",
        "labels": ["Bug", "OCR Service", "Document Ingestion", "API / Network"],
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


def ensure_project(client: PlaneClient, workspace_slug: str) -> object:
    """Return existing Knowledge Center project or create it."""
    projects = _extract_results(client.projects.list(workspace_slug=workspace_slug))
    for proj in projects:
        ident = getattr(proj, "identifier", "")
        name = getattr(proj, "name", "")
        if ident == PROJECT_IDENTIFIER or name.strip().lower() == PROJECT_NAME.lower():
            print(f"Project exists: {proj.name} ({proj.identifier}) -> {proj.id}")
            return proj

    proj = client.projects.create(
        workspace_slug=workspace_slug,
        data=CreateProject(
            name=PROJECT_NAME,
            identifier=PROJECT_IDENTIFIER,
            description=PROJECT_DESCRIPTION,
            timezone="Asia/Bangkok",
            module_view=True,
            cycle_view=True,
            issue_views_view=True,
            page_view=True,
            intake_view=True,
        ),
    )
    print(f"Created project: {proj.name} ({proj.identifier}) -> {proj.id}")
    return proj


def ensure_labels(
    client: PlaneClient, workspace_slug: str, project_id: str
) -> dict[str, str]:
    """Create missing labels and return name-to-id mapping."""
    existing = _extract_results(
        client.labels.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    label_map = {lbl.name: lbl.id for lbl in existing}

    for name, color, description in LABEL_DEFS:
        if name in label_map:
            continue
        lbl = client.labels.create(
            workspace_slug=workspace_slug,
            project_id=project_id,
            data=CreateLabel(name=name, color=color, description=description),
        )
        label_map[lbl.name] = lbl.id
        print(f"Created label: {name} -> {lbl.id}")

    return label_map


def ensure_modules(
    client: PlaneClient, workspace_slug: str, project_id: str
) -> dict[str, str]:
    """Create missing modules and return name-to-id mapping."""
    existing = _extract_results(
        client.modules.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    module_map = {mod.name: mod.id for mod in existing}

    for name, description in MODULE_DEFS:
        if name in module_map:
            continue
        mod = client.modules.create(
            workspace_slug=workspace_slug,
            project_id=project_id,
            data=CreateModule(name=name, description=description),
        )
        module_map[mod.name] = mod.id
        print(f"Created module: {name} -> {mod.id}")

    return module_map


def resolve_states(
    client: PlaneClient, workspace_slug: str, project_id: str
) -> tuple[str, str]:
    """Return (todo_state_id, in_progress_state_id)."""
    states = _extract_results(
        client.states.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    by_name = {getattr(s, "name", "").lower(): s.id for s in states}
    by_group = {getattr(s, "group", ""): s.id for s in states}

    todo_id = by_name.get("todo") or by_group.get("unstarted") or states[0].id
    in_progress_id = by_name.get("in progress") or by_group.get("started") or todo_id
    return todo_id, in_progress_id


def _label_ids(label_map: dict[str, str], names: Iterable[str]) -> list[str]:
    return [label_map[n] for n in names if n in label_map]


def ensure_work_items(
    client: PlaneClient,
    workspace_slug: str,
    project_id: str,
    project_identifier: str,
    todo_state_id: str,
    in_progress_state_id: str,
    label_map: dict[str, str],
    module_map: dict[str, str],
) -> None:
    """Create Parent Epic and 3 OCR Service Bug sub-items idempotently."""
    existing = _extract_results(
        client.work_items.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    by_name = {getattr(i, "name", ""): i for i in existing}

    parent = by_name.get(PARENT_EPIC["name"])
    all_item_ids: list[str] = []

    if not parent:
        parent = client.work_items.create(
            workspace_slug=workspace_slug,
            project_id=project_id,
            data=CreateWorkItem(
                name=PARENT_EPIC["name"],
                description_html=PARENT_EPIC["description_html"],
                priority=PARENT_EPIC["priority"],
                state=in_progress_state_id,
                labels=_label_ids(label_map, PARENT_EPIC["labels"]),
            ),
        )
        print(f"Created parent: {project_identifier}-{parent.sequence_id} | {parent.name}")
    else:
        print(f"Parent exists: {project_identifier}-{parent.sequence_id} | {parent.name}")
    all_item_ids.append(parent.id)

    for spec in SUB_ITEMS:
        existing_sub = next(
            (item for name, item in by_name.items() if name.startswith(spec["prefix"])),
            None,
        )
        if existing_sub:
            print(
                f"Sub-item exists: {project_identifier}-{existing_sub.sequence_id} | {existing_sub.name}"
            )
            all_item_ids.append(existing_sub.id)
            continue

        sub = client.work_items.create(
            workspace_slug=workspace_slug,
            project_id=project_id,
            data=CreateWorkItem(
                name=spec["name"],
                description_html=spec["description_html"],
                priority=spec["priority"],
                state=todo_state_id,
                labels=_label_ids(label_map, spec["labels"]),
                parent=parent.id,
            ),
        )
        all_item_ids.append(sub.id)
        print(f"Created sub-item: {project_identifier}-{sub.sequence_id} | {sub.name}")

    module_id = module_map.get(TARGET_MODULE)
    if module_id and all_item_ids:
        mod_existing = _extract_results(
            client.modules.list_work_items(
                workspace_slug=workspace_slug, project_id=project_id, module_id=module_id
            )
        )
        mod_existing_ids = {
            getattr(m, "issue", None) or getattr(m, "id", None) for m in mod_existing
        }
        missing_ids = [iid for iid in all_item_ids if iid not in mod_existing_ids]
        if missing_ids:
            client.modules.add_work_items(
                workspace_slug=workspace_slug,
                project_id=project_id,
                module_id=module_id,
                issue_ids=missing_ids,
            )
            print(f"Attached {len(missing_ids)} work item(s) to module '{TARGET_MODULE}'")


def main() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError("PLANE_API_KEY environment variable is required.")

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)
    project = ensure_project(client, WORKSPACE_SLUG)
    label_map = ensure_labels(client, WORKSPACE_SLUG, project.id)
    module_map = ensure_modules(client, WORKSPACE_SLUG, project.id)
    todo_id, in_progress_id = resolve_states(client, WORKSPACE_SLUG, project.id)
    ensure_work_items(
        client,
        WORKSPACE_SLUG,
        project.id,
        project.identifier,
        todo_id,
        in_progress_id,
        label_map,
        module_map,
    )


if __name__ == "__main__":
    main()
