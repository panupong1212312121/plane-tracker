"""Materialize the Softnix Product Tracker project and initial bug ticket in Plane."""

import os
from typing import Iterable

from plane.client import PlaneClient
from plane.models.labels import CreateLabel
from plane.models.modules import CreateModule
from plane.models.projects import CreateProject
from plane.models.work_items import CreateWorkItem

PLANE_BASE_URL = os.getenv("PLANE_BASE_URL", "https://api.plane.so")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG", "panupong")

PROJECT_NAME = "Softnix Product Tracker"
PROJECT_IDENTIFIER = "SNX"
PROJECT_DESCRIPTION = (
    "ศูนย์กลางแจ้งและติดตาม Bug, Enhancement และ New Feature ของผลิตภัณฑ์ต่าง ๆ ในเครือ Softnix "
    "(Sovereign AI & Data Platform — softnix.co.th) แยกประเภทด้วย Label/Tag ตามประเภทงาน ผลิตภัณฑ์ และระบบย่อย"
)

LABEL_DEFS = [
    # Dimension 1: Work Type
    ("Type: Bug", "#DC2626", "ข้อบกพร่อง, Error, Service ล่ม หรือพฤติกรรมผิดพลาด"),
    ("Type: Enhancement", "#16A34A", "ปรับปรุงฟีเจอร์เดิม, ประสิทธิภาพ, UX/UI หรือ Prompt"),
    ("Type: New Feature", "#2563EB", "ความสามารถใหม่, เครื่องมือใหม่ หรือการเชื่อมต่อใหม่"),
    ("Type: Ops / QA", "#7C3AED", "งานทดสอบระบบ, Deploy, ตรวจสอบ Log หรือเอกสาร"),
    # Dimension 2: Softnix Products (https://softnix.co.th/ + cross-product)
    ("Product: Softnix Gen AI", "#4F46E5", "Softnix Gen AI Platform, AI Gateway, Local LLM, Guardrails, RAG Tools"),
    ("Product: PrivateClaw", "#9333EA", "ผู้ช่วย AI ส่วนตัวระดับองค์กร (On-Premise AI Workforce / Harness Agent)"),
    ("Product: Servio", "#0891B2", "แพลตฟอร์ม AI Customer Support & Multi-Agent (Web Chat, Voice, Human-in-the-Loop)"),
    ("Product: InsightDOC", "#0D9488", "โซลูชัน AI จัดการและสกัดข้อมูลเอกสารองค์กร (Document Processing / OCR)"),
    ("Product: Data Lakehouse", "#0284C7", "Softnix Data Lakehouse Platform (SDP) คลังข้อมูลองค์กรและ Data Pipeline"),
    ("Product: Data Catalog & Agent", "#059669", "Softnix Data Catalog, Metadata Governance, MCP Data Connector และ AI Data Analyst"),
    ("Product: Logger & CyBOT", "#D97706", "Softnix Logger (Log Management & Compliance) และ Softnix Logger CyBOT (Security Analytics)"),
    ("Product: Other / Shared", "#64748B", "ผลิตภัณฑ์อื่น ๆ ในเครือ Softnix, Shared SDK/API หรือ Core Infrastructure"),
    # Dimension 3: Subsystem / Technical Area
    ("Area: RAG / Knowledge", "#DB2777", "Agentic RAG, RAG Legacy, LightRAG, Vector DB, Timeline/Knowledge Retrieval"),
    ("Area: LLM / Model", "#EA580C", "Model Routing, Tool Calling, Gemma/Llama/Qwen/Typhoon/Gemini Serving"),
    ("Area: API / Backend", "#E11D48", "REST API, MCP Server, Endpoint Routing, HTTP 4xx/5xx, Database Access"),
    ("Area: UI / UX", "#06B6D4", "Frontend, Web Chat, Dashboard, การแสดงผลและปฏิสัมพันธ์ผู้ใช้"),
    ("Area: Infra / Security", "#78716C", "On-Premise Deployment, Auth/RBAC, Guardrails, Monitoring"),
]

MODULE_DEFS = [
    (
        "01. Softnix Gen AI & RAG Platform",
        "แพลตฟอร์ม Generative AI กลาง, AI Gateway, Local LLM, Agentic RAG, RAG Legacy และ Prompt/Guardrails",
    ),
    (
        "02. PrivateClaw & Servio (AI Agents)",
        "ผู้ช่วย AI ส่วนตัวระดับองค์กร (PrivateClaw) และแพลตฟอร์มบริการลูกค้าอัจฉริยะ (Servio)",
    ),
    (
        "03. InsightDOC (Document AI & OCR)",
        "ระบบประมวลผล สกัดข้อมูล และจัดเตรียมเอกสารเข้าคลังความรู้ขององค์กร",
    ),
    (
        "04. Data Lakehouse, Catalog & Data Agent",
        "ระบบคลังข้อมูล Softnix Data Lakehouse (SDP), Data Catalog, Metadata และ AI Data Analyst",
    ),
    (
        "05. Softnix Logger & CyBOT (Security & Compliance)",
        "ระบบบริหารจัดการ Log (Compliance) และ Security Threat Analytics / CyBOT",
    ),
    (
        "06. Shared Infrastructure, API & Other Products",
        "โครงสร้างพื้นฐานกลาง, Shared API/MCP, Auth/Governance และผลิตภัณฑ์อื่น ๆ",
    ),
]

FIRST_TICKET_PREFIX = "[Bug #1]"
FIRST_TICKET_NAME = (
    "[Bug #1] แก้ไข Error 404 Not Found ฐานข้อมูลลำดับเหตุการณ์เมื่อใช้ Tool Agentic RAG และ RAG Legacy (Gemma-4-31B-IT)"
)
FIRST_TICKET_DESCRIPTION_HTML = (
    "<p><b>อาการ:</b> เมื่อผู้ใช้งานเลือกโมเดล <code>Gemma-4-31B-IT</code> และเรียกใช้งาน Tool "
    "<b>Agentic RAG</b> กับ <b>RAG Legacy</b> ระบบแสดงข้อความตอบกลับว่าไม่สามารถเข้าถึงฐานข้อมูลเพื่อดึงข้อมูลลำดับเหตุการณ์ได้ "
    "พร้อม Error <code>404 Not Found</code> ดังนี้:</p>"
    "<blockquote>"
    "<p>Gemma-4-31B-IT<br/>Q Analyzing your question ...</p>"
    "<p>ขออภัยครับ ขณะนี้ไม่สามารถเข้าถึงฐานข้อมูลเพื่อดึงข้อมูลลำดับเหตุการณ์ได้<br/>"
    "เนื่องจากเกิดข้อผิดพลาดทางเทคนิค (404 Not Found) กรุณาลองใหม่อีกครั้งในภายหลังครับ</p>"
    "</blockquote>"
    "<p><b>ขอบเขตที่พบ:</b></p>"
    "<ul>"
    "<li><b>Model:</b> <code>Gemma-4-31B-IT</code></li>"
    "<li><b>Tools:</b> <code>Agentic RAG</code>, <code>RAG Legacy</code></li>"
    "<li><b>HTTP / Error Status:</b> <code>404 Not Found</code> (ไม่สามารถเข้าถึงฐานข้อมูลเพื่อดึงข้อมูลลำดับเหตุการณ์ได้)</li>"
    "</ul>"
    "<p><b>วิธีแก้ไข (Solution) หรือ เป้าหมาย:</b></p>"
    "<ul>"
    "<li>ตรวจสอบ Endpoint URL / Route และสถานะ Service ฐานข้อมูลลำดับเหตุการณ์ที่ Tool <code>Agentic RAG</code> และ <code>RAG Legacy</code> เรียกใช้</li>"
    "<li>ตรวจสอบ Payload / Tool Call Parameter จากโมเดล <code>Gemma-4-31B-IT</code> ว่า Path, Collection/Index ID หรือ API Version ถูกต้องตรงกับ Backend หรือไม่</li>"
    "<li>ทดสอบ Regression ทั้ง <code>Agentic RAG</code> และ <code>RAG Legacy</code> บนโมเดล <code>Gemma-4-31B-IT</code> ให้สืบค้นและตอบคำถามได้สำเร็จโดยไม่เกิด <code>404 Not Found</code></li>"
    "</ul>"
)
FIRST_TICKET_LABELS = [
    "Type: Bug",
    "Product: Softnix Gen AI",
    "Area: RAG / Knowledge",
    "Area: LLM / Model",
    "Area: API / Backend",
]
FIRST_TICKET_MODULE = "01. Softnix Gen AI & RAG Platform"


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
    """Return existing Softnix project by identifier or create a new one."""
    projects = _extract_results(client.projects.list(workspace_slug=workspace_slug))
    for proj in projects:
        if getattr(proj, "identifier", None) == PROJECT_IDENTIFIER:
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
    """Create missing labels and return a name-to-id mapping."""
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
    """Create missing modules and return a name-to-id mapping."""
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


def resolve_todo_state_id(
    client: PlaneClient, workspace_slug: str, project_id: str
) -> str:
    """Resolve the Todo (unstarted) state ID for the project."""
    states = _extract_results(
        client.states.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    for st in states:
        if getattr(st, "name", "").lower() == "todo":
            return st.id
    for st in states:
        if getattr(st, "group", "") == "unstarted":
            return st.id
    return states[0].id


def ensure_first_bug_ticket(
    client: PlaneClient,
    workspace_slug: str,
    project_id: str,
    state_id: str,
    label_map: dict[str, str],
    module_map: dict[str, str],
) -> object:
    """Create the initial bug work item if absent and attach it to its module."""
    existing = _extract_results(
        client.work_items.list(workspace_slug=workspace_slug, project_id=project_id)
    )
    for item in existing:
        if getattr(item, "name", "").startswith(FIRST_TICKET_PREFIX):
            print(f"Ticket exists: {PROJECT_IDENTIFIER}-{item.sequence_id} | {item.name}")
            return item

    label_ids: Iterable[str] = [label_map[name] for name in FIRST_TICKET_LABELS if name in label_map]
    item = client.work_items.create(
        workspace_slug=workspace_slug,
        project_id=project_id,
        data=CreateWorkItem(
            name=FIRST_TICKET_NAME,
            description_html=FIRST_TICKET_DESCRIPTION_HTML,
            priority="high",
            state=state_id,
            labels=list(label_ids),
        ),
    )
    print(f"Created ticket: {PROJECT_IDENTIFIER}-{item.sequence_id} | {item.name} -> {item.id}")

    module_id = module_map.get(FIRST_TICKET_MODULE)
    if module_id:
        client.modules.add_work_items(
            workspace_slug=workspace_slug,
            project_id=project_id,
            module_id=module_id,
            issue_ids=[item.id],
        )
        print(f"Attached {PROJECT_IDENTIFIER}-{item.sequence_id} to module '{FIRST_TICKET_MODULE}'")

    return item


def main() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError("PLANE_API_KEY environment variable is required.")

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)
    project = ensure_project(client, WORKSPACE_SLUG)
    label_map = ensure_labels(client, WORKSPACE_SLUG, project.id)
    module_map = ensure_modules(client, WORKSPACE_SLUG, project.id)
    todo_state_id = resolve_todo_state_id(client, WORKSPACE_SLUG, project.id)
    ensure_first_bug_ticket(
        client, WORKSPACE_SLUG, project.id, todo_state_id, label_map, module_map
    )


if __name__ == "__main__":
    main()
