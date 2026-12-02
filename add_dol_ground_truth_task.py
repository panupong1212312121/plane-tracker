"""Add [D4.1] Question Ground Truth 625-question test task under DOL [D4]."""

import os

from plane.client import PlaneClient
from plane.models.work_items import CreateWorkItem

PLANE_BASE_URL = os.getenv("PLANE_BASE_URL", "https://api.plane.so")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG", "panupong")
DOL_PROJECT_ID = "d0795c71-dd1f-40c4-b204-14e14b33c880"
D4_PARENT_ID = "214e02b8-9b6e-4d82-b091-1445cde7495e"
MODULE_D_ID = "6d87a7fa-3489-4ef7-902c-88cee22d5c5d"
CYCLE_DEC_MAR_ID = "866027ab-e788-49e7-a8fb-c93bcce3c82f"

TASK_PREFIX = "[D4.1]"
TASK_NAME = "[D4.1] รันทดสอบความแม่นยำระบบด้วยชุดคำถาม Question Ground Truth 625 ข้อ"
TASK_DESCRIPTION_HTML = (
    "<p><b>งาน:</b> รันทดสอบความแม่นยำของระบบ GenAI Agent / RAG ด้วยชุดคำถาม "
    "<b>Question Ground Truth จำนวน 625 ข้อ</b></p>"
    "<p><b>ขอบเขตและเป้าหมาย:</b></p>"
    "<ul>"
    "<li>นำชุดคำถามมาตรฐาน (Question Ground Truth) ทั้ง 625 ข้อ มารันทดสอบผ่านระบบตอบคำถามของกรมที่ดิน</li>"
    "<li>บันทึกผลลัพธ์คำตอบ, แหล่งอ้างอิง (Citation), และเวลาตอบกลับ (Latency) ครบทั้ง 625 ข้อ</li>"
    "<li>ประเมินและสรุปผลความแม่นยำเทียบกับ Ground Truth (Accuracy / F1 / Precision / Recall) "
    "เพื่อใช้ปรับจูน Prompt/RAG และประกอบการตรวจรับภายใต้ <code>[D4]</code></li>"
    "</ul>"
    "<p><b>งานที่เกี่ยวข้อง:</b> Parent <code>DOL-31</code> (<code>[D4] ทดสอบความแม่นยำ Agent</code>)</p>"
)
TARGET_LABEL_NAMES = [
    "Softnix",
    "AI / RAG / Intelligent",
    "TOR Compliance",
    "งวด 5 (25 มี.ค. 70)",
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


def main() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError("PLANE_API_KEY environment variable is required.")

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)

    existing_items = _extract_results(
        client.work_items.list(workspace_slug=WORKSPACE_SLUG, project_id=DOL_PROJECT_ID)
    )
    item = next(
        (i for i in existing_items if getattr(i, "name", "").startswith(TASK_PREFIX)),
        None,
    )

    if not item:
        states = _extract_results(
            client.states.list(workspace_slug=WORKSPACE_SLUG, project_id=DOL_PROJECT_ID)
        )
        todo_state_id = next(
            (s.id for s in states if getattr(s, "name", "").lower() == "todo"),
            states[0].id,
        )

        labels = _extract_results(
            client.labels.list(workspace_slug=WORKSPACE_SLUG, project_id=DOL_PROJECT_ID)
        )
        label_map = {lbl.name: lbl.id for lbl in labels}
        label_ids = [label_map[n] for n in TARGET_LABEL_NAMES if n in label_map]

        item = client.work_items.create(
            workspace_slug=WORKSPACE_SLUG,
            project_id=DOL_PROJECT_ID,
            data=CreateWorkItem(
                name=TASK_NAME,
                description_html=TASK_DESCRIPTION_HTML,
                priority="high",
                state=todo_state_id,
                parent=D4_PARENT_ID,
                labels=label_ids,
                start_date="2026-12-02",
                target_date="2027-01-15",
            ),
        )
        print(f"Created work item: DOL-{item.sequence_id} | {item.name} -> {item.id}")
    else:
        print(f"Work item exists: DOL-{item.sequence_id} | {item.name} -> {item.id}")

    mod_items = _extract_results(
        client.modules.list_work_items(
            workspace_slug=WORKSPACE_SLUG, project_id=DOL_PROJECT_ID, module_id=MODULE_D_ID
        )
    )
    mod_ids = {getattr(m, "issue", None) or getattr(m, "id", None) for m in mod_items}
    if item.id not in mod_ids:
        client.modules.add_work_items(
            workspace_slug=WORKSPACE_SLUG,
            project_id=DOL_PROJECT_ID,
            module_id=MODULE_D_ID,
            issue_ids=[item.id],
        )
        print(f"Attached DOL-{item.sequence_id} to Module D")

    cyc_items = _extract_results(
        client.cycles.list_work_items(
            workspace_slug=WORKSPACE_SLUG, project_id=DOL_PROJECT_ID, cycle_id=CYCLE_DEC_MAR_ID
        )
    )
    cyc_ids = {getattr(c, "issue", None) or getattr(c, "id", None) for c in cyc_items}
    if item.id not in cyc_ids:
        client.cycles.add_work_items(
            workspace_slug=WORKSPACE_SLUG,
            project_id=DOL_PROJECT_ID,
            cycle_id=CYCLE_DEC_MAR_ID,
            issue_ids=[item.id],
        )
        print(f"Attached DOL-{item.sequence_id} to Cycle ธ.ค. 2569 - มี.ค. 2570")


if __name__ == "__main__":
    main()
