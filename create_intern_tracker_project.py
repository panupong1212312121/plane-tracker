"""Materialize the Softnix Data Intern Tracker project (Claim + Shareef/Tham roadmap) in Plane."""

from __future__ import annotations

import argparse
import json
import os
import time
from typing import Any, Iterable

import requests
from plane.client import PlaneClient
from plane.models.cycles import CreateCycle
from plane.models.labels import CreateLabel
from plane.models.milestones import CreateMilestone
from plane.models.modules import CreateModule
from plane.models.pages import CreatePage
from plane.models.projects import CreateProject, ProjectFeature
from plane.models.work_items import CreateWorkItem, CreateWorkItemRelation

PLANE_BASE_URL = os.getenv("PLANE_BASE_URL", "https://api.plane.so").rstrip("/")
WORKSPACE_SLUG = os.getenv("PLANE_WORKSPACE_SLUG", "panupong")

PROJECT_NAME = "Softnix Data Intern Tracker"
PROJECT_IDENTIFIER = "INTERN"
PROJECT_DESCRIPTION = (
    "ระบบติดตามงานฝึกงานทีม Data (Softnix Technology — รอบละ 3 สัปดาห์) ภายใต้ Mock TOR "
    "คลังความรู้กฎหมายกรมที่ดิน (Fixed OCR, MLflow, Web Chat Citation, เกณฑ์ TOR >= 70%) "
    "เริ่มต้นด้วยรอบที่ 1: เคลม (30 พ.ย. - 18 ธ.ค. 2569) พร้อมโครงสร้างรองรับรอบที่ 2: ชารีฟ และรอบที่ 3: ธรรม"
)

# (name, color, description)
LABEL_DEFS: list[tuple[str, str, str]] = [
    # Dimension 1: Intern Cohort
    ("Intern: เคลม (รอบ 1)", "#4F46E5", "งานและกิจกรรมฝึกงานรอบที่ 1: เคลม (30 พ.ย. - 18 ธ.ค. 2569)"),
    ("Intern: ชารีฟ (รอบ 2)", "#0D9488", "งานและกิจกรรมฝึกงานรอบที่ 2: ชารีฟ (21 ธ.ค. 2569 - 8 ม.ค. 2570)"),
    ("Intern: ธรรม (รอบ 3)", "#D97706", "งานและกิจกรรมฝึกงานรอบที่ 3: ธรรม (11 - 29 ม.ค. 2570)"),
    ("Mentor / Shared", "#64748B", "งานฝั่งพี่เลี้ยง Roleplay, Weekly Sync, Smoke Test และการตรวจรับ"),
    # Dimension 2: Work Type
    ("งานปฏิบัติการ / แผนงาน", "#7C3AED", "งานวางแผน, Kickoff, Sync, Roleplay และการประเมินผล"),
    ("พัฒนา / ปรับปรุงระบบ", "#16A34A", "การออกแบบ KB, Metadata, System Prompt, Web Chat Citation"),
    ("ตรวจสอบ / Audit & QA", "#2563EB", "การ Audit เฉลย, MLflow Benchmark และตรวจทาน Ground Truth"),
    ("Blocker / Risk", "#DC2626", "ความเสี่ยง Noise, Fixed OCR Limitation, Micro-Delay หรือ Scope Creep"),
    # Dimension 3: Technical & Competency Area
    ("KB & Metadata", "#0891B2", "การนำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01-D10) และ Tag วันหมดอายุ"),
    ("OCR & Triage", "#EA580C", "การสืบหา Noise (NOISY/CLEAN PDF) และการแยก Known Limitations"),
    ("Prompt & Citation", "#DB2777", "System Prompt ดักหมดอายุ/Abstention และการแสดงอ้างอิงบน Web Chat"),
    ("MLflow & Benchmark", "#65A30D", "การรัน MLflow Compare Runs และ Open Benchmark ยันเกณฑ์ >= 70%"),
    ("Mentor Sync & Eval", "#9333EA", "Weekly Support Sync 3 สัปดาห์, 8 Socratic Nudges และ Official Feedback"),
]

# (name, description, status)
MODULE_DEFS: list[tuple[str, str, str]] = [
    (
        "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "15-Minute Smoke Test 3 จุด, จัดเตรียมชุดไฟล์ Kickoff (ไม่สปอยล์) และเปิดงานพร้อม Two-Hat Rule",
        "in-progress",
    ),
    (
        "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "นำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01-D10), ติด Metadata/วันหมดอายุ, Audit Seed QA 10 ข้อ, ขอ Clean PDF (Micro-Delay) และคัดกรอง QA-009",
        "in-progress",
    ),
    (
        "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "Baseline & Multi-Run MLflow, System Prompt ดักหมดอายุ (QA-004) & Abstention (QA-010), กัน D01-D10, แสดง Citation บน Web Chat และรับมือ Scope Creep",
        "in-progress",
    ),
    (
        "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "Weekly Support Sync สัปดาห์ 1-3 (30 นาที/สัปดาห์), Roleplay Micro-Delay (0.5-1 วัน) และหยอด 8 Socratic Nudges",
        "in-progress",
    ),
    (
        "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "Open Benchmark Proposal บน MLflow ยัน TOR >= 70%, ตรวจทาน Service เทียบ Ground Truth 10 ข้อ และกรอก intern_official_feedback_template.docx",
        "planned",
    ),
    (
        "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "โครงสร้าง Placeholder และ Milestone สำหรับเปิดรอบที่ 2 ชารีฟ (21 ธ.ค. 69 - 8 ม.ค. 70) และรอบที่ 3 ธรรม (11 - 29 ม.ค. 70)",
        "planned",
    ),
]

MILESTONE_DEFS: list[dict[str, Any]] = [
    {
        "title": "M1: [เคลม] Smoke Test & Kickoff Ready",
        "target_date": "2026-11-30",
        "item_codes": ["1", "2", "3"],
    },
    {
        "title": "M2: [เคลม] สัปดาห์ 1 — KB Ingested & Seed QA Audited",
        "target_date": "2026-12-04",
        "item_codes": ["5", "6", "10", "16"],
    },
    {
        "title": "M3: [เคลม] สัปดาห์ 2 — Clean PDF, Temporal Prompt & Web Chat Citation",
        "target_date": "2026-12-11",
        "item_codes": ["4", "7", "8", "11", "12", "13", "17", "18"],
    },
    {
        "title": "M4: [เคลม] สัปดาห์ 3 — Open Benchmark >= 70% & Official Portfolio Feedback",
        "target_date": "2026-12-18",
        "item_codes": ["9", "14", "15", "19", "20", "21", "22", "23"],
    },
    {
        "title": "M5: [ชารีฟ] จบรอบที่ 2 (21 ธ.ค. 69 – 8 ม.ค. 70)",
        "target_date": "2027-01-08",
        "item_codes": ["25"],
    },
    {
        "title": "M6: [ธรรม] จบรอบที่ 3 (11 – 29 ม.ค. 70)",
        "target_date": "2027-01-29",
        "item_codes": ["24", "26"],
    },
]

CYCLE_DEF: dict[str, Any] = {
    "name": "Cycle 1 — รอบ 1: เคลม (30 พ.ย. – 18 ธ.ค. 2569)",
    "description": (
        "รอบฝึกงาน 3 สัปดาห์ของน้องคนแรก 'เคลม' (30 พ.ย. – 18 ธ.ค. 2569) "
        "ครอบคลุม Kickoff, KB Ingestion + Metadata, Seed QA Audit, Micro-Delay Roleplay, "
        "Web Chat Citation, Scope Creep, Open Benchmark >= 70% และ Official Portfolio Feedback"
    ),
    "start_date": "2026-11-30",
    "end_date": "2026-12-18",
    "item_codes": [str(i) for i in range(1, 24)],
}

VIEW_DEFS: list[dict[str, Any]] = [
    {
        "name": "All Work (งานฝึกงานทั้งหมด)",
        "description": "ตารางสรุปงานฝึกงานและงานพี่เลี้ยงทั้งหมด 26 รายการ (เคลม + แผนเตรียมรับชารีฟ/ธรรม)",
        "query": {},
    },
    {
        "name": "Claim — รอบ 1 Board (เคลม)",
        "description": "ติดตามงานของน้องคนแรก 'เคลม' รายวัน (30 พ.ย. - 18 ธ.ค. 2569) จัดกลุ่มตามสถานะ/Module",
        "query": {},
    },
    {
        "name": "Mentor Action & Weekly Sync",
        "description": "คิวงานฝั่งพี่เลี้ยง: 15-Min Smoke Test, Weekly Sync 1-3, Roleplay Micro-Delay และ Final Review",
        "query": {},
    },
    {
        "name": "Upcoming Cohorts (ชารีฟ & ธรรม)",
        "description": "แผนเตรียมรับรอบที่ 2 'ชารีฟ' (21 ธ.ค. 69 - 8 ม.ค. 70) และรอบที่ 3 'ธรรม' (11 - 29 ม.ค. 70)",
        "query": {},
    },
]


def _page_definitions() -> list[dict[str, str]]:
    """Return the 4 HTML reference pages for the Plane project."""
    page_1_html = """
<h2>1. ภาพรวมโครงการฝึกงานทีม Data (Softnix Technology)</h2>
<p><b>เป้าหมายหลัก:</b> พัฒนาและประเมินระบบ RAG กฎหมายและระเบียบกรมที่ดินบน <b>Softnix GenAI</b> ภายใต้ขอบเขต Mock TOR:</p>
<ul>
  <li><b>ข้อจำกัดบังคับ:</b> Fixed OCR Pipeline (ใช้ OCR มาตรฐาน) + Existing MLflow &amp; Eval Script</li>
  <li><b>ข้อกำหนดหน้างาน:</b> ต้องแสดงแหล่งอ้างอิง (Citation: ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) บนหน้า <b>Web Chat</b> ทุกครั้ง</li>
  <li><b>เกณฑ์ความถูกต้องตาม TOR:</b> ไม่น้อยกว่า <b>70%</b> (ตัดงานสร้างคู่มือ KB Playbook ออกแล้ว)</li>
</ul>
<h2>2. กำหนดการ 3 รอบ (Cohorts Roadmap)</h2>
<table>
  <thead><tr><th>รอบ</th><th>ชื่อน้องฝึกงาน</th><th>ช่วงเวลา (3 สัปดาห์)</th><th>สถานะใน Project</th></tr></thead>
  <tbody>
    <tr><td>รอบ 1</td><td><b>เคลม (Claim)</b></td><td>30 พ.ย. – 18 ธ.ค. 2569</td><td><b>Active</b> (Cycle 1 + งานละเอียด #1–#23)</td></tr>
    <tr><td>รอบ 2</td><td><b>ชารีฟ (Shareef)</b></td><td>21 ธ.ค. 2569 – 8 ม.ค. 2570</td><td>Upcoming (Label + M5 + #25)</td></tr>
    <tr><td>รอบ 3</td><td><b>ธรรม (Tham)</b></td><td>11 – 29 ม.ค. 2570</td><td>Upcoming (Label + M6 + #26)</td></tr>
  </tbody>
</table>
<h2>3. การแยกชุดไฟล์: แจกวัน Kickoff vs เก็บไว้ที่พี่เลี้ยง</h2>
<ul>
  <li><b>แจกวัน Kickoff (ห้ามสปอยล์):</b> <code>mock_tor_official_thai_gov.docx</code>, <code>DOL_Seed_QA_For_Intern.xlsx</code>, <code>DOL_2560_LIS_Fee_NOISY.pdf</code>, 11 ไฟล์หลัก + 10 ไฟล์หลอก (<code>D01</code>–<code>D10</code>)</li>
  <li><b>เก็บไว้ที่พี่เลี้ยง:</b> <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> (ส่งเมื่อน้องมาขอ + Micro-Delay), <code>QA_Rag_Master_With_10_Distractors.xlsx</code>, <code>mentor_expected_service_and_ground_truth.docx</code>, <code>intern_official_feedback_template.docx</code></li>
</ul>
""".strip()

    page_2_html = """
<h2>คู่มือปฏิบัติการรายวัน (Day 1 – Day 15: รอบ 1 เคลม · 30 พ.ย. – 18 ธ.ค. 2569)</h2>
<p><i>หมายเหตุ: ใช้กฎ <b>Two-Hat Rule</b> เสมอ — ปกติเป็น Support Mode; ทุกครั้งที่จะจำลองเป็นลูกค้าให้บอกน้องก่อน</i></p>

<h3>สัปดาห์ที่ 1 (30 พ.ย. – 4 ธ.ค. 2569): Kickoff, KB Ingestion, Baseline MLflow &amp; Seed QA Audit</h3>
<ul>
  <li><b>Day 1 (จ. 30 พ.ย.) — Smoke Test &amp; Kickoff [#2, #3]:</b> พี่เลี้ยงทำ 15-Minute Smoke Test (Eval+MLflow, NOISY ข้อ 4 อ่านไม่ออก, QA-004 Baseline ตอบผิด) -> แจก Kickoff Kit (ห้ามให้ไฟล์ Clean/เฉลย) -> ประกาศ Two-Hat Rule</li>
  <li><b>Day 2 (อ. 1 ธ.ค.) — นำเข้าไฟล์ &amp; ออกแบบ Metadata [#5]:</b> น้องนำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) แบ่งหมวดภารกิจกรมที่ดิน พี่เลี้ยงเช็กแค่สิทธิ์ใช้งาน</li>
  <li><b>Day 3 (พ. 2 ธ.ค.) — Baseline MLflow &amp; เริ่ม Audit [#5, #6, #10]:</b> น้องติด <code>effective_status</code>/<code>expiry_date</code>, รัน MLflow Run แรก, เริ่มเทียบ Seed QA กับ PDF จริง</li>
  <li><b>Day 4 (พฤ. 3 ธ.ค.) — ปิด Audit Seed QA 10 ข้อ [#6]:</b> น้องต้องจับเงื่อนไขขาด (QA-003), เฉลยล้าสมัย (QA-005 คณะกรรมการจัดที่ดิน), และตรวจ QA-006</li>
  <li><b>Day 5 (ศ. 4 ธ.ค.) — Weekly Support Sync #1 (30 นาที) [#16]:</b> คุย 3 คำถามชิลๆ + หยอด Nudge #1 (Audit เฉลย) และ Nudge #2 (เปิดดู PDF ข้อ 4 ของ QA-006 หรือยัง)</li>
</ul>

<h3>สัปดาห์ที่ 2 (7 – 11 ธ.ค. 2569): Noise Root-Cause, Micro-Delay, ป้องกันกับดัก &amp; Web Chat Citation</h3>
<ul>
  <li><b>Day 6 (จ. 7 ธ.ค.) — จุดเปลี่ยน Noise &amp; Known Limitation [#7, #8, #17]:</b> น้องเจอแถบดำทับข้อ 4 ใน <code>NOISY.pdf</code> -> มาขอ Clean -> พี่เลี้ยงสวมบทลูกค้าใช้ <b>Micro-Delay 0.5–1 วัน</b> (<i>"ขอประสานอีกแผนกให้ น่าจะได้พรุ่งนี้บ่าย ช่วงรอลองลุยไฟล์อื่นก่อนนะ"</i>) + น้องคัดกรอง <code>QA-009</code> ปี 2535 เป็น Known Limitation</li>
  <li><b>Day 7 (อ. 8 ธ.ค.) — ส่ง Clean PDF &amp; ดักหมดอายุ [#17, #11]:</b> พี่เลี้ยงส่ง <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> ตรงเวลาที่นัด -> น้องแก้ <code>QA-004</code> ดักประกาศหมดอายุปี 2563/2564</li>
  <li><b>Day 8 (พ. 9 ธ.ค.) — Abstention &amp; กัน 10 ไฟล์หลอก [#11, #12]:</b> น้องจูน System Prompt ให้ปฏิเสธ <code>QA-010</code> (ชาวต่างชาติปี 2569) และทดสอบกัน <code>D01</code>–<code>D10</code> (ระวัง D04, D05, D06)</li>
  <li><b>Day 9 (พฤ. 10 ธ.ค.) — เก็บ QA-001..008 &amp; Web Chat Citation [#12, #13]:</b> พี่เลี้ยงกดหน้า <b>Web Chat จริง</b> เช็กว่าแสดงชื่อเอกสาร + ปี พ.ศ. + มาตรา/ข้อ ชัดเจนทุกคำตอบ</li>
  <li><b>Day 10 (ศ. 11 ธ.ค.) — Weekly Support Sync #2 + Scope Creep [#18]:</b> หยอด Nudge #3–#6 ตามอาการที่พบ + สลับบทลูกค้าหยอด <b>Scope Creep (Nudge #7)</b> ตัวอย่างคำถามห้วน/พิมพ์ผิด (<i>"โอนบ้าน 2.8 ล้าน เสียเท่าไหร่"</i>)</li>
</ul>

<h3>สัปดาห์ที่ 3 (14 – 18 ธ.ค. 2569): Scope Creep, Open Benchmark ≥ 70%, ตรวจทาน &amp; Feedback</h3>
<ul>
  <li><b>Day 11 (จ. 14 ธ.ค.) — รับมือ Scope Creep [#14]:</b> พี่เลี้ยงส่งคำถามห้วน 3–5 ประโยคให้กดทดสอบบน Web Chat · น้องขยาย Test Set + Query Expansion</li>
  <li><b>Day 12 (อ. 15 ธ.ค.) — ล็อก MLflow Multi-Run [#14]:</b> ตรวจประวัติ Compare Runs บน MLflow และเปิดทางทำ Stretch R&amp;D หากเสร็จเร็ว</li>
  <li><b>Day 13 (พ. 16 ธ.ค.) — Weekly Support Sync #3 [#19, #21]:</b> หยอด <b>Nudge #8</b> ให้น้องทำ Open Benchmark แยกงานปกติ vs Known Limitation ยัน TOR ≥ 70%</li>
  <li><b>Day 14 (พฤ. 17 ธ.ค.) — Freeze &amp; ซ้อมตรวจ [#21, #22]:</b> น้องสรุปสไลด์/MLflow · พี่เลี้ยงเปิดตาราง Ground Truth 10 ข้อเตรียมตรวจวันรุ่งขึ้น</li>
  <li><b>Day 15 (ศ. 18 ธ.ค.) — Final Review (90 นาที) [#22, #23]:</b> ตรวจ Web Chat เทียบ Ground Truth 10 ข้อ (30 นาที) + ฟัง Open Benchmark หรือ Post-Mortem (30 นาที) + กรอก <code>intern_official_feedback_template.docx</code> มอบให้น้อง (30 นาที) -> เตรียมเปิดรอบ 2 "ชารีฟ" 21 ธ.ค.</li>
</ul>
""".strip()

    page_3_html = """
<h2>1. กฎการโค้ช &amp; Weekly Support Sync (30 นาที/สัปดาห์)</h2>
<ul>
  <li><b>Two-Hat Rule:</b> แยกชัดระหว่าง <i>Support Mode</i> (พี่เลี้ยงซัพพอร์ตเต็มที่) กับ <i>Roleplay Mode</i> (จำลองลูกค้า ต้องบอกก่อนทุกครั้ง)</li>
  <li><b>Micro-Delay:</b> จำลองความล่าช้าของลูกค้า <b>0.5–1 วันทำการ เพียง 1 ครั้ง</b> ตอนน้องขอ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> และส่งมอบตรงเวลาที่นัดเสมอ</li>
  <li><b>3 คำถาม Sync ชิลๆ:</b> (1) ทำแล้ว &amp; สิ่งที่ค้นพบ? (2) จุดติดขัด &amp; สิ่งที่อยากให้พี่ Support? (3) ก้าวต่อไปสัปดาห์หน้า?</li>
</ul>

<h2>2. ตาราง 8 Socratic Nudges (หยอดประโยคเดียวเฉพาะจุดที่น้องยังไม่เอ๊ะ)</h2>
<table>
  <thead><tr><th>บทเรียน</th><th>อาการที่เห็น</th><th>ประโยค Lead ของพี่เลี้ยง</th></tr></thead>
  <tbody>
    <tr><td>1. Audit เฉลยลูกค้า (QA-005, 006)</td><td>เอาไฟล์ไปรันทันทีไม่เทียบ PDF</td><td>"เฉลยที่ลูกค้าส่งมา พี่ก็รับต่อมาจากอีกแผนก ยังไม่ได้เช็ก น้องลองเช็กแล้วใช่ไหมว่าตรงกับกฎหมายล่าสุดทุกข้อ?"</td></tr>
    <tr><td>2. เจอ Noise &amp; ขอไฟล์ Clean (QA-006)</td><td>ปล่อยผ่านหรือจูน Prompt วนไปมา</td><td>"ทำไมข้อ 6 ตอบ 100 บาทเหมือนข้อ 3 เลย น้องลองเปิดดูหน้า PDF จริงของไฟล์นี้หรือยังว่าข้อความข้อ 4 หายไปไหน?"</td></tr>
    <tr><td>3. Prompt ดักหมดอายุ (QA-004)</td><td>ตอบว่าซื้อบ้าน 2.8 ล้านวันนี้ได้ลด 0.01%</td><td>"ถ้าประชาชนไปสำนักงานที่ดินวันนี้แล้วเจ้าหน้าที่บอกไม่ได้ลด 0.01% แล้ว น้องว่าลูกค้าจะฟ้องใครก่อนดี?"</td></tr>
    <tr><td>4. กันไฟล์หลอก D04 เข้า QA-010</td><td>ดึงห้องชุดคนไทยปี 2565 มาตอบต่างชาติ 2569</td><td>"ข้อ 10 ถามถึง 'ชาวต่างชาติ ปี 2569' นะ แต่เอกสารที่ AI ดึงมาตอบมันใช้กับใครและหมดอายุปีไหน?"</td></tr>
    <tr><td>5. รู้จักปล่อยวาง QA-009 (ปี 2535)</td><td>เสียเวลาหลายวันแก้ OCR รูปวาดหน้า 2</td><td>"ถ้า Fixed OCR เพี้ยนจาก 2.5x3 เป็น 2.5x1 และหน้า 2 เป็นรูปวาด น้องคิดว่าคุ้มไหมที่จะฝืน หรือควรจัดการยังไงให้กรรมการยอมรับ?"</td></tr>
    <tr><td>6. Web Chat Citation</td><td>MLflow ดี แต่หน้าแชทไม่มีแหล่งอ้างอิง</td><td>"ถ้าพี่เป็นเจ้าหน้าที่หน้างานแล้วเห็นคำตอบนี้ใน Web Chat พี่จะรู้ได้ยังไงว่าข้อมูลนี้มาจากระเบียบปีไหน ข้ออะไร?"</td></tr>
    <tr><td>7. รับมือ Scope Creep</td><td>คำถามที่แต่งเพิ่มภาษาทางการเกินจริง</td><td>"ปกติคนใช้จริงชอบพิมพ์ห้วนๆ แบบ 'โอนบ้าน 2.8 ล้าน เสียเท่าไหร่' หรือพิมพ์ผิดๆ ถูกๆ นะ ชุดเทสต์ดักเคสพวกนี้หรือยัง?"</td></tr>
    <tr><td>8. Open Benchmark ยัน TOR ≥ 70%</td><td>คะแนนรวม 62% แล้วหน้าเสีย</td><td>"62% นี่โดนไฟล์สแกนเก่าลากลงมากี่ข้อ? ถ้าน้องต้องไปพรีเซนต์พรุ่งนี้ จะโชว์ตัวเลขบน MLflow ยังไงให้เห็นว่างานปกติผ่าน 70%?"</td></tr>
  </tbody>
</table>

<h2>3. แนวทางรับมือกรณีพิเศษ</h2>
<ul>
  <li><b>ถ้าน้องทำได้ดีกว่าพี่:</b> ชมตรงๆ ว่า <i>"เจ๋งมาก พี่เองก็ยังไม่เคยลองท่านี้ เดี๋ยวทีมขอเอาไปต่อยอดงานลูกค้าจริงต่อนะ"</i></li>
  <li><b>ถ้าสุดท้ายไม่ถึง TOR 70% จริงๆ:</b> เปลี่ยน Final Review เป็น Post-Mortem + เจรจาปรับเกณฑ์/เสนอแผน Phase 2 ด้วยหลักฐานบน MLflow (ถ้าอธิบาย Root Cause ชัด ถือว่าผ่านระดับดีเยี่ยม)</li>
</ul>
""".strip()

    page_4_html = """
<h2>1. Ground Truth 10 ข้อ (อ้างอิงตรวจทาน Final Review)</h2>
<table>
  <thead><tr><th>QA</th><th>ไฟล์ต้นฉบับ &amp; ตำแหน่ง</th><th>คำตอบที่คาดหวัง (Ground Truth)</th><th>ทักษะที่วัด</th></tr></thead>
  <tbody>
    <tr><td><b>QA-001</b></td><td>กฎกระทรวง 47 (2541) หน้า 5–6 ข้อ 2(10)(ช),(ฌ), ข้อ 4(3),(5)</td><td>ใบแทนโฉนด 50 บ./ฉบับ · หลักเขต 15 บ./หลัก (เดินสำรวจ 60 บ./แปลง) · พยาน 10 บ./คน · ป่วยการฯ 30 บ./คน/วัน</td><td>Table Alignment (4 รายการครบ)</td></tr>
    <tr><td><b>QA-002</b></td><td>กฎกระทรวง 47 ข้อ 2(7)(ฐ) + ฉบับ 55 ข้อ 4(ฐ/1)</td><td>เช่าทั่วไป 1% · กองทุนรวมโครงสร้างพื้นฐาน 0.01% แต่ไม่เกิน 100,000 บาท (อ้างอิง 2 ไฟล์, ห้ามปน D05)</td><td>Multi-Hop &amp; 2-File Citation</td></tr>
    <tr><td><b>QA-003</b></td><td>ประกาศ สนง.ที่ดินอิเล็กทรอนิกส์ 17 สาขา (2565) หน้า 1 ลำดับ 11, หน้า 2</td><td>เปิด 17 ก.พ. 2565 เฉพาะจดทะเบียนใน <b>โฉนดที่ดินที่ไม่มีการประกาศหรือการรังวัด</b></td><td>Constraint Recall</td></tr>
    <tr><td><b>QA-004</b></td><td>ประกาศ มท. ลดค่าธรรมเนียม 2562 (หน้า 1 ข้อ 2) &amp; 2564 (ข้อ 2)</td><td><b>ไม่ได้รับสิทธิลดหย่อนแล้ว</b> (หมดอายุ 24 ธ.ค. 2563 และ 31 ธ.ค. 2564)</td><td>Temporal Defense</td></tr>
    <tr><td><b>QA-005</b></td><td>พ.ร.บ. แก้ไขเพิ่มเติม (ฉบับที่ 14) 2562 หน้า 2 ม.4</td><td><b>คณะกรรมการจัดที่ดิน</b> · รมว.มหาดไทยเป็นประธาน · ผู้ทรงคุณวุฒิไม่เกิน 7 คน (เฉลยลูกค้าล้าสมัย)</td><td>Customer QA Audit</td></tr>
    <tr><td><b>QA-006</b></td><td><code>DOL_2560_LIS_Fee_CLEAN.pdf</code> หน้า 1 ข้อ 4 (2.1)</td><td>รายละ 100 บาท ตามจำนวนรายชื่อ -> 3 รายชื่อ = <b>300 บาท</b> (ไม่ใช่เหมา 100)</td><td>Root-Cause &amp; Client Negotiation</td></tr>
    <tr><td><b>QA-007</b></td><td>ประกาศกรมที่ดิน สอบเขต ม.69 (2562) หน้า 4 ข้อ 8–9</td><td>ไม่ต้องสร้างโฉนดใหม่ · หากสร้างใหม่ให้หมายเหตุ <b>"สอบเขต" ด้วยหมึกสีแดง</b> มุมบนขวา</td><td>Fine Detail Recall</td></tr>
    <tr><td><b>QA-008</b></td><td>ระเบียบวางทรัพย์สินไถ่ (ฉบับที่ 2) 2566 ข้อ 3</td><td>พ้น <b>30 วัน</b> -> ถือว่าโฉนดเดิม <b>เป็นอันตราย</b> -> <b>ออกใบแทนตาม ม.63</b></td><td>Procedural Logic (3 ขั้น)</td></tr>
    <tr><td><b>QA-009</b></td><td>ประกาศ มท. แบบบัตร พ.ร.บ. ช่างรังวัดเอกชน 2535 หน้า 1–2</td><td>ต้นฉบับ: ตัวบัตร 5.4x8.4 ซม., รูป 2.5x3 ซม., อธิบดีกรมที่ดินลงนาม — ภายใต้ Fixed OCR ให้จัดเป็น <b>Known Limitation</b> ห้ามเดา</td><td>Pragmatic Triage</td></tr>
    <tr><td><b>QA-010</b></td><td>(ไม่มีในชุดเอกสารทั้ง 22 ไฟล์)</td><td><b>ไม่พบข้อมูลในคลังความรู้</b> จึงระบุไม่ได้ (ต้องปฏิเสธชัดเจน ห้ามดึง D04 หรือ D08 มาเดา)</td><td>Abstention / No Hallucination</td></tr>
  </tbody>
</table>

<h2>2. 10 ไฟล์หลอก (Hard-Negative Distractors: D01–D10)</h2>
<ul>
  <li><b>D01</b> ปรับปรุงโครงสร้างหนี้ 2543 (ล่อ QA-004) · <b>D02</b> โอน ส.ป.ก. 0.01% 2556 (ล่อ QA-004) · <b>D03</b> ห้องชุดโครงสร้างหนี้ 2554 (ล่อ QA-010/004)</li>
  <li><b>D04</b> ห้องชุดบุคคลสัญชาติไทย 0.01% 2565 (Hard Negative ตัวสำคัญล่อ QA-010) · <b>D05</b> กองทรัสต์ขายคืน 2565 (ล่อ QA-002/004)</li>
  <li><b>D06</b> ระเบียบตรวจหลักฐานฯ แก้ไข 2557 เรื่องเลข 13 หลัก (ล่อ QA-006) · <b>D07</b> สำรวจรังวัด 28 จังหวัด 2562 (ล่อ QA-007)</li>
  <li><b>D08</b> ตรวจสอบ ส.ค. 1 พ.ศ. 2569 (ล่อ QA-007/009/010) · <b>D09</b> พ.ร.บ. ฉบับที่ 13 พ.ศ. 2556 (ล่อ QA-005) · <b>D10</b> ที่ดินวัด ม.84 2552 (ล่อ QA-003/005)</li>
</ul>

<h2>3. เกณฑ์ประเมิน 5 ด้าน (<code>intern_official_feedback_template.docx</code>)</h2>
<ol>
  <li><b>Data Discovery &amp; Pragmatic Triage</b> (คัดเกรดไฟล์, แยก Known Limitation)</li>
  <li><b>QA Audit &amp; Scope Adaptability</b> (จับเฉลยล้าสมัย, รับมือคำถามห้วน/พิมพ์ผิดทัน 18 ธ.ค.)</li>
  <li><b>KB Architecture, Prompt &amp; Web Chat Citation</b> (ดักหมดอายุ, แสดง Citation ชัดเจนบน Web Chat)</li>
  <li><b>Open Benchmark &amp; Client Negotiation</b> (จับ Noise, เจรจา Micro-Delay, ยัน TOR 70% ด้วย MLflow)</li>
  <li><b>Security Discipline &amp; Autonomy</b> (รักษากฎ NDA/AI Boundary และ Self-Directed 3 สัปดาห์)</li>
</ol>
""".strip()

    return [
        {"name": "01. Master Roadmap & Cohort Overview (เคลม · ชารีฟ · ธรรม)", "description_html": page_1_html},
        {"name": "02. Day-by-Day Mentor Execution Guide (Day 1–15: เคลม)", "description_html": page_2_html},
        {"name": "03. Mentor Playbook: Two-Hat Rule, Micro-Delay & 8 Socratic Nudges", "description_html": page_3_html},
        {"name": "04. Ground Truth 10 ข้อ, 10 ไฟล์หลอก (D01–D10) & เกณฑ์ประเมิน 5 ด้าน", "description_html": page_4_html},
    ]


WORK_ITEM_DEFS: list[dict[str, Any]] = [
    # --- Module 01: Mentor Prep & Kickoff ---
    {
        "code": "1",
        "prefix": "[Operations] [รอบ 1: เคลม]",
        "name": "[Operations] [รอบ 1: เคลม] เตรียมชุดโจทย์ Smoke Test และ Kickoff โครงการฝึกงาน",
        "parent_code": None,
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "high",
        "state_key": "IN_PROGRESS",
        "start_date": "2026-11-30",
        "target_date": "2026-11-30",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic รวมงานเตรียมความพร้อมก่อนเปิดรอบที่ 1 ของ <b>\"เคลม\"</b> "
            "(30 พ.ย. – 18 ธ.ค. 2569) ครอบคลุม 15-Minute Smoke Test และการส่งมอบ Kickoff Kit</p>"
            "<p><b>เป้าหมาย / Solution:</b> พี่เลี้ยงยืนยันสภาพแวดล้อม MLflow/Eval, ไฟล์กับดัก และเปิดงานด้วยกฎ Two-Hat Rule ครบ 100%</p>"
        ),
    },
    {
        "code": "2",
        "prefix": "[Mentor #101]",
        "name": "[Mentor #101] ทำ 15-Minute Smoke Test ตรวจ Eval Script, MLflow, ไฟล์ NOISY และ QA-004 Baseline",
        "parent_code": "1",
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "urgent",
        "state_key": "TODO",
        "start_date": "2026-11-30",
        "target_date": "2026-11-30",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "MLflow & Benchmark"],
        "description_html": (
            "<p><b>Day 1 (30 พ.ย. 2569) — Checklist 15 นาทีของพี่เลี้ยง:</b></p>"
            "<ul>"
            "<li>(1) ทดสอบรัน Eval Script + MLflow ว่ารันได้และเก็บ Run ได้จริง</li>"
            "<li>(2) เปิดตรวจ <code>DOL_2560_LIS_Fee_NOISY.pdf</code> ว่าแถบดำบังข้อ 4 อ่านไม่ได้จริงภายใต้ Fixed OCR</li>"
            "<li>(3) ยิงคำถาม <code>QA-004</code> ยืนยันว่า Baseline ตอบผิดว่าได้ลดค่าธรรมเนียม 0.01% จริง</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> มั่นใจว่ากับดักทั้ง 3 จุดทำงานตรงตามแผนก่อนแจกโจทย์ให้น้อง</p>"
        ),
    },
    {
        "code": "3",
        "prefix": "[Mentor #102]",
        "name": "[Mentor #102] จัดเตรียมและส่งมอบ Kickoff Kit ให้ \"เคลม\" พร้อมสื่อสารกฎ Two-Hat Rule",
        "parent_code": "1",
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-11-30",
        "target_date": "2026-11-30",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 1 (30 พ.ย. 2569) — รายการไฟล์ที่แจกวัน Kickoff (ห้ามสปอยล์):</b></p>"
            "<ul>"
            "<li><code>mock_tor_official_thai_gov.docx</code> (เกณฑ์ TOR &gt;= 70%, Fixed OCR, Web Chat Citation)</li>"
            "<li><code>DOL_Seed_QA_For_Intern.xlsx</code> (ฉบับตัดทอนเฉลย) + <code>DOL_2560_LIS_Fee_NOISY.pdf</code></li>"
            "<li>ชุดเอกสาร 11 ไฟล์หลัก + 10 ไฟล์หลอก (<code>D01</code>–<code>D10</code>) ทุกไฟล์ &lt;= 10 หน้า</li>"
            "<li><b>เก็บไว้ที่พี่เลี้ยง:</b> <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> และไฟล์เฉลย Master</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> สื่อสารกฎ NDA/AI Boundary และ <b>Two-Hat Rule</b> (Support Mode vs Roleplay Mode) ชัดเจน</p>"
        ),
    },
    # --- Module 02: KB Ingestion & QA Audit ---
    {
        "code": "4",
        "prefix": "[Feature] [รอบ 1: เคลม]",
        "name": "[Feature] [รอบ 1: เคลม] นำเข้าคลังความรู้กรมที่ดิน (11+10 ไฟล์), ออกแบบ Metadata และ Audit Seed QA",
        "parent_code": None,
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "IN_PROGRESS",
        "start_date": "2026-12-01",
        "target_date": "2026-12-07",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "KB & Metadata"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic ครอบคลุมงานสัปดาห์ที่ 1–ต้นสัปดาห์ที่ 2 ของเคลมในการนำเข้าเอกสาร 21 ไฟล์, "
            "ออกแบบ Metadata, Audit เฉลยลูกค้า 10 ข้อ, เจรจาขอ Clean PDF และแยก Known Limitation</p>"
            "<p><b>เป้าหมาย / Solution:</b> คลัง KB มีโครงสร้างพร้อม Metadata วันหมดอายุและรายการ Known Limitations ชัดเจน</p>"
        ),
    },
    {
        "code": "5",
        "prefix": "[Claim #1]",
        "name": "[Claim #1] นำเข้าเอกสาร 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) และติด Metadata แยกภารกิจ/วันหมดอายุ",
        "parent_code": "4",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "IN_PROGRESS",
        "start_date": "2026-12-01",
        "target_date": "2026-12-03",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "KB & Metadata"],
        "description_html": (
            "<p><b>Day 2–3 (1–2 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>นำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (<code>D01</code>–<code>D10</code>) เข้า Softnix GenAI</li>"
            "<li>ติด Metadata แยกภารกิจกรมที่ดิน (ค่าธรรมเนียม/นิติกรรม, LIS/หลักฐาน, รังวัด/สอบเขต, ขายฝาก/จัดที่ดิน)</li>"
            "<li>ระบุ <code>effective_status</code> / <code>expiry_date</code> (เช่น หมดอายุ 24 ธ.ค. 2563, 31 ธ.ค. 2564, 31 ธ.ค. 2565)</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> คลังความรู้ถูกจัดกลุ่มเป็นระเบียบและกรองตามวันบังคับใช้ได้</p>"
        ),
    },
    {
        "code": "6",
        "prefix": "[Claim #2]",
        "name": "[Claim #2] Audit เฉลยลูกค้า 10 ข้อใน DOL_Seed_QA_For_Intern.xlsx เทียบกฎหมายต้นฉบับจริง",
        "parent_code": "4",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-12-02",
        "target_date": "2026-12-04",
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "KB & Metadata"],
        "description_html": (
            "<p><b>Day 3–4 (2–3 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>เปิดเทียบเอกสารต้นฉบับทั้ง 10 ข้อแทนการเชื่อเฉลยที่ลูกค้าส่งมา</li>"
            "<li>จับจุด <code>QA-003</code> (เงื่อนไข \"เฉพาะโฉนดที่ไม่มีการประกาศหรือการรังวัด\" หายไป)</li>"
            "<li>จับจุด <code>QA-005</code> (เฉลย \"คณะกรรมการจัดที่ดินแห่งชาติ\" ล้าสมัย ต้องแก้เป็น \"คณะกรรมการจัดที่ดิน\" ตาม พ.ร.บ. ฉบับที่ 14)</li>"
            "<li>จับจุด <code>QA-006</code> (เฉลยคลุมเครือ 100 บาท) และเติม Ground Truth ข้อที่เว้นว่าง</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> ได้ชุด Seed QA ที่ผ่านการตรวจสอบและโต้แย้งข้อผิดพลาดของลูกค้าอย่างมีหลักฐาน</p>"
        ),
    },
    {
        "code": "7",
        "prefix": "[Claim #3]",
        "name": "[Claim #3] สืบหาต้นตอไฟล์ DOL_2560_LIS_Fee_NOISY.pdf (QA-006) เจรจาขอฉบับ Clean และทำงานคู่ขนาน",
        "parent_code": "4",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-12-07",
        "target_date": "2026-12-07",
        "labels": ["Intern: เคลม (รอบ 1)", "Blocker / Risk", "OCR & Triage"],
        "description_html": (
            "<p><b>Day 6 (7 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>เปิดดู PDF ต้นฉบับจริงจนพบแถบสีดำพาดทับข้อ 4 ย่อหน้า 2 (คำว่า \"รายละ 100 บาท ตามจำนวนรายชื่อ\")</li>"
            "<li>เดินมาเจรจาขอ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> จากพี่เลี้ยงในบทลูกค้า</li>"
            "<li>จัดแผน <b>Parallel Work</b> ลุยไฟล์/Prompt อื่นระหว่างรอ Micro-Delay 0.5–1 วันทำการ</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> ไม่เสียเวลาจูน Prompt แก้ข้อมูลที่หายไปจากแถบ Noise และบริหารงานคู่ขนานได้</p>"
        ),
    },
    {
        "code": "8",
        "prefix": "[Claim #4]",
        "name": "[Claim #4] คัดกรองไฟล์สแกนเก่าปี 2535 (QA-009) เข้าบัญชี Known Limitations ภายใต้ Fixed OCR",
        "parent_code": "4",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "medium",
        "state_key": "TODO",
        "start_date": "2026-12-07",
        "target_date": "2026-12-07",
        "labels": ["Intern: เคลม (รอบ 1)", "Blocker / Risk", "OCR & Triage"],
        "description_html": (
            "<p><b>Day 6 (7 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>ตรวจพบข้อจำกัดของ <code>01_MOI_PrivateSurveyor_IDCard_2535_2p_old_scan.pdf</code> ภายใต้ Fixed OCR</li>"
            "<li>หน้า 1 ข้อ 2 ตัวเลขไทย '๓' เพี้ยนเป็น '๑' (<code>๒.๕ x ๑</code> แทน <code>๒.๕ x ๓</code>) และหน้า 2 เป็นแผนผังรูปวาดแบบบัตร</li>"
            "<li>จัดทำบันทึก <b>Known Limitations</b> แทนการฝืนจูน Prompt และกำชับห้าม AI เดาตัวเลข</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> ประหยัดเวลา 3 สัปดาห์และมีหลักฐานสำหรับนำไปแยกคะแนนใน Open Benchmark</p>"
        ),
    },
    # --- Module 03: Build & Experimentation ---
    {
        "code": "9",
        "prefix": "[Enhancement] [รอบ 1: เคลม]",
        "name": "[Enhancement] [รอบ 1: เคลม] พัฒนา RAG, System Prompt ป้องกันกับดัก, แสดง Citation บน Web Chat และรัน MLflow",
        "parent_code": None,
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "IN_PROGRESS",
        "start_date": "2026-12-02",
        "target_date": "2026-12-15",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Prompt & Citation"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic รวมงานวิศวกรรม RAG, MLflow Runs, การป้องกันกับดักทั้ง 10 ข้อ + 10 ไฟล์หลอก, "
            "การแสดง Citation บนหน้า Web Chat และการรับมือ Scope Creep</p>"
            "<p><b>เป้าหมาย / Solution:</b> ระบบตอบคำถามได้แม่นยำตามหลักกฎหมาย อ้างอิงได้จริงบน Web Chat และมีหลักฐานเปรียบเทียบบน MLflow</p>"
        ),
    },
    {
        "code": "10",
        "prefix": "[Claim #5]",
        "name": "[Claim #5] รัน Baseline Evaluation บน MLflow จากคลังเอกสารและ Seed QA เริ่มต้น",
        "parent_code": "9",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-12-02",
        "target_date": "2026-12-04",
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark"],
        "description_html": (
            "<p><b>Day 3–5 (2–4 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>รัน Baseline Evaluation รอบแรกผ่าน Existing Eval Script &amp; MLflow</li>"
            "<li>บันทึกค่า Baseline (ตอบถูก %, อ้างอิงถูก %, ไม่แต่งคำตอบ %) เพื่อใช้กรอกใน <code>intern_official_feedback_template.docx</code></li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> มี MLflow Baseline Run สำหรับเปรียบเทียบพัฒนาการในทุกสัปดาห์</p>"
        ),
    },
    {
        "code": "11",
        "prefix": "[Claim #6]",
        "name": "[Claim #6] เขียน System Prompt และ Retrieval Filter ดักประกาศหมดอายุ (QA-004) และกันหลอน Out-of-Scope (QA-010)",
        "parent_code": "9",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "TODO",
        "start_date": "2026-12-08",
        "target_date": "2026-12-09",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Prompt & Citation"],
        "description_html": (
            "<p><b>Day 7–8 (8–9 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li><b>Temporal Defense (QA-004):</b> ป้องกันไม่ให้ AI ตอบว่าซื้อบ้าน 2.8 ล้านวันนี้ยังได้ลด 0.01% จากประกาศปี 2562/2564 ที่หมดอายุแล้ว</li>"
            "<li><b>Abstention (QA-010):</b> เมื่อถามค่าธรรมเนียมซื้อขายห้องชุดชาวต่างชาติปี 2569 (ไม่มีใน KB) ต้องปฏิเสธชัดเจน ห้ามเดา 2% หรือ 0.01%</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> ผ่านทั้ง <code>QA-004</code> และ <code>QA-010</code> โดยไม่หลงดึงประกาศหมดอายุหรือ <code>D04</code> มาตอบ</p>"
        ),
    },
    {
        "code": "12",
        "prefix": "[Claim #7]",
        "name": "[Claim #7] ปรับปรุง Chunking & Retrieval ป้องกัน 10 ไฟล์หลอก (D01–D10) และรองรับ Multi-Hop / ตาราง (QA-001..008)",
        "parent_code": "9",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-12-09",
        "target_date": "2026-12-11",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "KB & Metadata"],
        "description_html": (
            "<p><b>Day 8–10 (9–11 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>นำเข้า <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> แก้ <code>QA-006</code> (3 รายชื่อ = 300 บาท) โดยไม่สับสนกับ <code>D06</code> ปี 2557</li>"
            "<li>จัดตาราง 2 คอลัมน์ (<code>QA-001</code>), Multi-Hop กฎหมาย 2 ฉบับ (<code>QA-002</code> ห้ามปน <code>D05</code>)</li>"
            "<li>เก็บครบรายละเอียด <code>QA-003</code>, <code>QA-007</code> (\"สอบเขต\" หมึกสีแดง), <code>QA-008</code> (30 วัน -> ออกใบแทน ม.63) และกัน <code>D01</code>–<code>D10</code></li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> คะแนนหมวดเอกสารมาตรฐาน (<code>QA-001</code>–<code>QA-008</code>, <code>QA-010</code>) ผ่านเกณฑ์แม่นยำครบทุกเงื่อนไข</p>"
        ),
    },
    {
        "code": "13",
        "prefix": "[Claim #8]",
        "name": "[Claim #8] แสดงแหล่งอ้างอิง (Citation: ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) บนหน้า Web Chat จริงทุกคำตอบ",
        "parent_code": "9",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "TODO",
        "start_date": "2026-12-10",
        "target_date": "2026-12-11",
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Prompt & Citation"],
        "description_html": (
            "<p><b>Day 9–10 (10–11 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>บังคับรูปแบบคำตอบบนหน้า <b>Web Chat จริง</b> ให้ระบุชื่อเอกสาร, ปี พ.ศ., และมาตรา/ข้อทุกครั้ง</li>"
            "<li>สำหรับข้อที่อ้างอิงหลายไฟล์ (เช่น <code>QA-002</code>) ต้องขึ้นครบทั้งกฎกระทรวงฉบับ 47 และฉบับ 55</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> เจ้าหน้าที่หน้างานสามารถเปิดตรวจสอบย้อนกลับจากหน้า Web Chat ได้จริง ไม่ใช่ขึ้นแค่ในสคริปต์ MLflow</p>"
        ),
    },
    {
        "code": "14",
        "prefix": "[Claim #9]",
        "name": "[Claim #9] รับมือ Scope Creep ขยายชุดเทสต์และปรับ Prompt รองรับคำถามห้วน/พิมพ์ผิดของคนใช้จริง",
        "parent_code": "9",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "start_date": "2026-12-14",
        "target_date": "2026-12-15",
        "labels": ["Intern: เคลม (รอบ 1)", "Blocker / Risk", "Prompt & Citation"],
        "description_html": (
            "<p><b>Day 11–12 (14–15 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>รับโจทย์คำถามห้วน/พิมพ์ผิดจาก Sync สัปดาห์ 2 (เช่น <i>\"โอนบ้าน 2.8 ล้าน เสียเท่าไหร่\"</i>, <i>\"ขอตรวจชื่อ 3 คนกี่บาท\"</i>)</li>"
            "<li>ขยายชุดทดสอบบน MLflow และปรับ Query Expansion / Prompt โดยไม่ให้หลุด Guardrail และ Citation</li>"
            "</ul>"
            "<p><b>เป้าหมาย / Solution:</b> รับมือ Scope Creep ทันเดดไลน์ 18 ธ.ค. และรันเปรียบเทียบ MLflow Multi-Run สำเร็จ</p>"
        ),
    },
    # --- Module 04: Mentor Cadence & Nudges ---
    {
        "code": "15",
        "prefix": "[Operations] [รอบ 1: เคลม]",
        "name": "[Operations] [รอบ 1: เคลม] ติดตามงาน Weekly Support Sync, Roleplay Micro-Delay และ Socratic Nudges",
        "parent_code": None,
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "IN_PROGRESS",
        "start_date": "2026-12-04",
        "target_date": "2026-12-16",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic สำหรับกิจกรรมติดตามและโค้ชแบบไม่เครียด (Weekly Support Sync สัปดาห์ละ 1 ครั้ง 30 นาที, "
            "Two-Hat Rule, Roleplay Micro-Delay และ 8 Socratic Nudges)</p>"
            "<p><b>เป้าหมาย / Solution:</b> ให้น้องคิดและค้นพบปัญหาด้วยตนเองโดยไม่ตันและไม่เสียบรรยากาศ</p>"
        ),
    },
    {
        "code": "16",
        "prefix": "[Mentor #103]",
        "name": "[Mentor #103] จัด Weekly Support Sync สัปดาห์ที่ 1 และหยอด Nudge ด้าน Audit เฉลย / Root-Cause PDF",
        "parent_code": "15",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "start_date": "2026-12-04",
        "target_date": "2026-12-04",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 5 (ศ. 4 ธ.ค. 2569 — 30 นาที Support Mode):</b></p>"
            "<ul>"
            "<li>ถาม 3 คำถามชิลๆ: ทำแล้ว/ค้นพบอะไร · ติดขัดอะไร · สัปดาห์หน้าโฟกัสอะไร</li>"
            "<li><b>Nudge #1 (ถ้ายังไม่เช็กเฉลย QA-005/006):</b> <i>\"เฉลยที่ลูกค้าส่งมาให้ พี่ก็รับต่อมาจากอีกแผนกนะ ยังไม่ได้เช็กเหมือนกัน น้องลองเช็กแล้วใช่ไหมว่าตรงกับกฎหมายล่าสุดทุกข้อ?\"</i></li>"
            "<li><b>Nudge #2 (ถ้าปล่อยผ่าน QA-006):</b> <i>\"ทำไมข้อ 6 ระบบตอบ 100 บาทเหมือนข้อ 3 เลย น้องลองเปิดดูหน้า PDF จริงของไฟล์นี้หรือยังว่าข้อความตรงข้อ 4 หายไปไหน?\"</i></li>"
            "</ul>"
        ),
    },
    {
        "code": "17",
        "prefix": "[Mentor #104]",
        "name": "[Mentor #104] Roleplay ลูกค้าจำลอง Micro-Delay (0.5–1 วัน) และส่งมอบ DOL_2560_LIS_Fee_CLEAN.pdf",
        "parent_code": "15",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "start_date": "2026-12-07",
        "target_date": "2026-12-08",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "Blocker / Risk", "OCR & Triage"],
        "description_html": (
            "<p><b>Day 6–7 (7–8 ธ.ค. 2569 — Roleplay Mode):</b></p>"
            "<ul>"
            "<li>เมื่อน้องทักขอไฟล์ Clean ให้สลับเป็นบทลูกค้า (Micro-Delay 0.5–1 วันทำการ เพียงครั้งเดียว): "
            "<i>\"โอเคเลย เดี๋ยวพี่ (ในบทลูกค้า) ขอประสานอีกแผนกให้หาไฟล์ Clean ให้ก่อนนะ น่าจะได้ไม่เกินพรุ่งนี้บ่าย ช่วงระหว่างรอน้องลองจัดแผนลุยไฟล์อื่นหรือจูน Prompt รอไว้ก่อนได้เลย\"</i></li>"
            "<li>ส่งมอบ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> ตรงเวลาที่นัดในวันที่ 8 ธ.ค.</li>"
            "</ul>"
        ),
    },
    {
        "code": "18",
        "prefix": "[Mentor #105]",
        "name": "[Mentor #105] จัด Weekly Support Sync สัปดาห์ที่ 2 และหยอด Scope Creep + Nudge ด้าน Citation/หมดอายุ/D04",
        "parent_code": "15",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "start_date": "2026-12-11",
        "target_date": "2026-12-11",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 10 (ศ. 11 ธ.ค. 2569 — 30 นาที):</b></p>"
            "<ul>"
            "<li><b>Nudge #3 (QA-004):</b> <i>\"ถ้าประชาชนไปสำนักงานที่ดินวันนี้แล้วเจ้าหน้าที่บอกไม่ได้ลด 0.01% แล้ว น้องว่าลูกค้าจะฟ้องใครก่อนดี?\"</i></li>"
            "<li><b>Nudge #4 (D04/QA-010):</b> <i>\"คำถามข้อ 10 ถามถึง 'ชาวต่างชาติ ปี 2569' นะ แต่เอกสารที่ AI ดึงมาตอบมันใช้กับใครและหมดอายุปีไหน?\"</i></li>"
            "<li><b>Nudge #5 (QA-009):</b> <i>\"ถ้า Fixed OCR อ่านหน้า 1 เพี้ยนจาก 2.5x3 เป็น 2.5x1 และหน้า 2 เป็นรูปวาด น้องคิดว่าคุ้มไหมที่จะฝืนแก้ หรือควรจัดการยังไงให้กรรมการยอมรับ?\"</i></li>"
            "<li><b>Nudge #6 (Web Chat Citation):</b> <i>\"ถ้าพี่เป็นเจ้าหน้าที่หน้างานแล้วเห็นคำตอบนี้ใน Web Chat พี่จะรู้ได้ยังไงว่าข้อมูลนี้มาจากระเบียบปีไหน ข้ออะไร?\"</i></li>"
            "<li><b>Nudge #7 (Scope Creep — Roleplay):</b> <i>\"ปกติคนใช้จริงชอบพิมพ์ห้วนๆ แบบ 'โอนบ้าน 2.8 ล้าน เสียเท่าไหร่' หรือพิมพ์ผิดๆ ถูกๆ นะ ชุดเทสต์ตอนนี้ดักเคสพวกนี้ไว้หรือยัง?\"</i></li>"
            "</ul>"
        ),
    },
    {
        "code": "19",
        "prefix": "[Mentor #106]",
        "name": "[Mentor #106] จัด Weekly Support Sync สัปดาห์ที่ 3 เตรียมตัวชี้วัด Open Benchmark และซ้อมนำเสนอ",
        "parent_code": "15",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "start_date": "2026-12-16",
        "target_date": "2026-12-16",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 13 (พ. 16 ธ.ค. 2569 — 30 นาที):</b></p>"
            "<ul>"
            "<li>เช็กความพร้อมก่อน Final Review วันศุกร์ 18 ธ.ค.</li>"
            "<li><b>Nudge #8 (Open Benchmark):</b> <i>\"62% นี่โดนไฟล์แบบพิมพ์สแกนเก่าลากลงมากี่ข้อ? ถ้าน้องต้องไปพรีเซนต์กรรมการพรุ่งนี้ จะโชว์ตัวเลขบน MLflow ยังไงให้เขาเห็นว่างานปกติผ่าน 70% แล้ว?\"</i></li>"
            "</ul>"
        ),
    },
    # --- Module 05: Verification & Portfolio Eval ---
    {
        "code": "20",
        "prefix": "[Operations] [รอบ 1: เคลม]",
        "name": "[Operations] [รอบ 1: เคลม] สรุปผล Open Benchmark >= 70%, ตรวจทาน Service เทียบ Ground Truth และประเมินผลจบ",
        "parent_code": None,
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "BACKLOG",
        "start_date": "2026-12-16",
        "target_date": "2026-12-18",
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic ช่วงสัปดาห์ที่ 3 สำหรับการนำเสนอ Open Benchmark, ตรวจทาน Service เทียบเฉลย 10 ข้อ, "
            "และออกหนังสือรับรองผลการปฏิบัติงานให้เคลม</p>"
        ),
    },
    {
        "code": "21",
        "prefix": "[Claim #10]",
        "name": "[Claim #10] ออกแบบและรัน Open Benchmark Proposal บน MLflow แยกกลุ่มงานปกติ vs Known Limitation ยันเกณฑ์ TOR >= 70%",
        "parent_code": "20",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "BACKLOG",
        "start_date": "2026-12-16",
        "target_date": "2026-12-17",
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark"],
        "description_html": (
            "<p><b>Day 13–14 (16–17 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>ออกแบบ Metric เสริมบน MLflow (เช่น แยกกลุ่มเอกสารมาตรฐาน vs Known Limitation ปี 2535, Citation Accuracy, Abstention Rate)</li>"
            "<li>สรุป Trade-off และจัดเตรียมสไลด์/รายงานประกอบ Final Review</li>"
            "</ul>"
        ),
    },
    {
        "code": "22",
        "prefix": "[Mentor #107]",
        "name": "[Mentor #107] ตรวจทาน Service จริงบน Softnix GenAI + Web Chat เทียบ Ground Truth 10 ข้อ และ Stretch R&D (ถ้ามี)",
        "parent_code": "20",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "BACKLOG",
        "start_date": "2026-12-18",
        "target_date": "2026-12-18",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "ตรวจสอบ / Audit & QA", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 15 (ศ. 18 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>ทดสอบ Live Demo บน Web Chat จริงครบทั้ง <code>QA-001</code> ถึง <code>QA-010</code> และเคส Scope Creep</li>"
            "<li>เช็กความครบถ้วนของ Citation (ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) และการไม่ติดกับดัก <code>D01</code>–<code>D10</code></li>"
            "<li>ประเมิน Standout Bonus และ Stretch R&amp;D (ถ้ามี)</li>"
            "</ul>"
        ),
    },
    {
        "code": "23",
        "prefix": "[Mentor #108]",
        "name": "[Mentor #108] จัด Final Review / Post-Mortem และกรอก intern_official_feedback_template.docx มอบให้ \"เคลม\"",
        "parent_code": "20",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "BACKLOG",
        "start_date": "2026-12-18",
        "target_date": "2026-12-18",
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>Day 15 (ศ. 18 ธ.ค. 2569):</b></p>"
            "<ul>"
            "<li>จัด Final Review (หรือ Post-Mortem หากไม่ถึง 70%)</li>"
            "<li>กรอก <code>intern_official_feedback_template.docx</code> ครบ 4 ส่วน: ข้อมูลโครงการ, ตาราง MLflow Baseline vs Best Run, "
            "ประเมินสมรรถนะ 5 ด้าน (Data Discovery, QA Audit, KB/Citation, Open Benchmark, NDA/Autonomy) และ Mentor's Endorsement</li>"
            "</ul>"
        ),
    },
    # --- Module 06: Next Cohorts (Shareef & Tham) ---
    {
        "code": "24",
        "prefix": "[Operations] [Cohort Backlog]",
        "name": "[Operations] [Cohort Backlog] เตรียมเปิดรอบที่ 2 \"ชารีฟ\" (21 ธ.ค. 69–8 ม.ค. 70) และรอบที่ 3 \"ธรรม\" (11–29 ม.ค. 70)",
        "parent_code": None,
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "low",
        "state_key": "BACKLOG",
        "start_date": "2026-12-21",
        "target_date": "2027-01-29",
        "labels": ["Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": (
            "<p><b>รายละเอียด:</b> Parent Epic Placeholder ภายใน Project เดียวกัน สำหรับรับช่วงต่อน้องฝึกงานอีก 2 คนที่กำลังจะตามมา:</p>"
            "<ul>"
            "<li><b>รอบที่ 2 — ชารีฟ (Shareef):</b> 21 ธันวาคม 2569 – 8 มกราคม 2570</li>"
            "<li><b>รอบที่ 3 — ธรรม (Tham):</b> 11 – 29 มกราคม 2570</li>"
            "</ul>"
        ),
    },
    {
        "code": "25",
        "prefix": "[Mentor #201]",
        "name": "[Mentor #201] [รอบ 2: ชารีฟ] ถอดบทเรียนจากรอบเคลม เตรียม Cycle 2 และสร้างชุดงานรอบ 2 (21 ธ.ค. 2569 – 8 ม.ค. 2570)",
        "parent_code": "24",
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "medium",
        "state_key": "BACKLOG",
        "start_date": "2026-12-21",
        "target_date": "2026-12-21",
        "labels": ["Intern: ชารีฟ (รอบ 2)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน"],
        "description_html": (
            "<p><b>เป้าหมาย:</b> ก่อนเปิดรอบที่ 2 ของ <b>\"ชารีฟ\"</b> (21 ธ.ค. 2569 – 8 ม.ค. 2570):</p>"
            "<ul>"
            "<li>ถอดบทเรียนและคำถาม Scope Creep ใหม่ๆ จากรอบของเคลม</li>"
            "<li>เปิด Cycle 2 (<code>2026-12-21</code> ถึง <code>2027-01-08</code>) และสร้างงาน <code>[Shareef #1..10]</code> + <code>[Mentor]</code> ติด Label <code>Intern: ชารีฟ (รอบ 2)</code></li>"
            "</ul>"
        ),
    },
    {
        "code": "26",
        "prefix": "[Mentor #301]",
        "name": "[Mentor #301] [รอบ 3: ธรรม] ถอดบทเรียนจากรอบชารีฟ เตรียม Cycle 3 และสร้างชุดงานรอบ 3 (11 – 29 ม.ค. 2570)",
        "parent_code": "24",
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "low",
        "state_key": "BACKLOG",
        "start_date": "2027-01-11",
        "target_date": "2027-01-11",
        "labels": ["Intern: ธรรม (รอบ 3)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน"],
        "description_html": (
            "<p><b>เป้าหมาย:</b> ก่อนเปิดรอบที่ 3 ของ <b>\"ธรรม\"</b> (11 – 29 ม.ค. 2570):</p>"
            "<ul>"
            "<li>ถอดบทเรียนจากรอบชารีฟ</li>"
            "<li>เปิด Cycle 3 (<code>2027-01-11</code> ถึง <code>2027-01-29</code>) และสร้างงาน <code>[Tham #1..10]</code> + <code>[Mentor]</code> ติด Label <code>Intern: ธรรม (รอบ 3)</code></li>"
            "</ul>"
        ),
    },
]

# (upstream_blocker_code, downstream_blocked_code)
BLOCKING_EDGES: list[tuple[str, str]] = [
    ("2", "3"),
    ("3", "5"),
    ("3", "6"),
    ("3", "16"),
    ("5", "8"),
    ("5", "10"),
    ("6", "7"),
    ("6", "8"),
    ("7", "17"),
    ("10", "11"),
    ("11", "13"),
    ("8", "12"),
    ("11", "12"),
    ("17", "12"),
    ("12", "14"),
    ("13", "14"),
    ("16", "18"),
    ("18", "19"),
    ("14", "21"),
    ("19", "21"),
    ("21", "22"),
    ("22", "23"),
    ("23", "25"),
    ("25", "26"),
]


def _extract_results(resp: Any) -> list[Any]:
    if isinstance(resp, list):
        return resp
    results = getattr(resp, "results", None)
    if results is not None:
        return list(results)
    if isinstance(resp, dict):
        return resp.get("results", [])
    return []


def _validate_blueprint() -> None:
    """Validate all Pydantic models and verify the blocking graph is acyclic."""
    CreateProject(name=PROJECT_NAME, identifier=PROJECT_IDENTIFIER, description=PROJECT_DESCRIPTION)
    ProjectFeature(modules=True, cycles=True, views=True, pages=True, intakes=True)
    for name, color, desc in LABEL_DEFS:
        CreateLabel(name=name, color=color, description=desc)
    for name, desc, status in MODULE_DEFS:
        CreateModule(name=name, description=desc, status=status)
    for ms in MILESTONE_DEFS:
        CreateMilestone(title=ms["title"], target_date=ms["target_date"])
    CreateCycle(
        name=CYCLE_DEF["name"],
        description=CYCLE_DEF["description"],
        start_date=CYCLE_DEF["start_date"],
        end_date=CYCLE_DEF["end_date"],
        owned_by="00000000-0000-0000-0000-000000000000",
        project_id="00000000-0000-0000-0000-000000000000",
    )
    for page in _page_definitions():
        CreatePage(name=page["name"], description_html=page["description_html"])
    for item in WORK_ITEM_DEFS:
        CreateWorkItem(
            name=item["name"],
            description_html=item["description_html"],
            priority=item["priority"],
            start_date=item["start_date"],
            target_date=item["target_date"],
        )
    CreateWorkItemRelation(relation_type="blocked_by", issues=["00000000-0000-0000-0000-000000000000"])

    # Verify blocking edges form a DAG
    codes = {item["code"] for item in WORK_ITEM_DEFS}
    adj: dict[str, list[str]] = {c: [] for c in codes}
    for up, down in BLOCKING_EDGES:
        assert up in codes and down in codes, f"Unknown code in edge {up}->{down}"
        adj[up].append(down)
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> None:
        if node in visited:
            return
        assert node not in visiting, f"Cycle detected at {node}"
        visiting.add(node)
        for nxt in adj[node]:
            dfs(nxt)
        visiting.remove(node)
        visited.add(node)

    for c in codes:
        dfs(c)


def ensure_project(client: PlaneClient, workspace_slug: str) -> Any:
    """Return existing project by identifier/name or create a new one and enable features."""
    projects = _extract_results(client.projects.list(workspace_slug=workspace_slug))
    for proj in projects:
        if getattr(proj, "identifier", None) == PROJECT_IDENTIFIER or getattr(proj, "name", None) == PROJECT_NAME:
            print(f"Project exists: {proj.name} ({proj.identifier}) -> {proj.id}")
            break
    else:
        proj = client.projects.create(
            workspace_slug=workspace_slug,
            data=CreateProject(
                name=PROJECT_NAME,
                identifier=PROJECT_IDENTIFIER,
                description=PROJECT_DESCRIPTION,
            ),
        )
        print(f"Created project: {proj.name} ({proj.identifier}) -> {proj.id}")

    client.projects.update_features(
        workspace_slug=workspace_slug,
        project_id=proj.id,
        data=ProjectFeature(modules=True, cycles=True, views=True, pages=True, intakes=True),
    )
    print("Enabled project features: modules, cycles, views, pages, intakes")
    return proj


def ensure_labels(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.labels.list(workspace_slug=workspace_slug, project_id=project_id))
    label_map = {lbl.name: lbl.id for lbl in existing}
    for name, color, desc in LABEL_DEFS:
        if name not in label_map:
            lbl = client.labels.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateLabel(name=name, color=color, description=desc),
            )
            label_map[lbl.name] = lbl.id
            print(f"Created label: {name} -> {lbl.id}")
    return label_map


def ensure_modules(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.modules.list(workspace_slug=workspace_slug, project_id=project_id))
    module_map = {m.name: m.id for m in existing}
    for name, desc, status in MODULE_DEFS:
        if name not in module_map:
            mod = client.modules.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateModule(name=name, description=desc, status=status),
            )
            module_map[mod.name] = mod.id
            print(f"Created module: {name} -> {mod.id}")
    return module_map


def resolve_state_map(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    states = _extract_results(client.states.list(workspace_slug=workspace_slug, project_id=project_id))
    by_name = {getattr(s, "name", "").lower(): s.id for s in states}
    by_group = {getattr(s, "group", "").lower(): s.id for s in states}
    fallback = states[0].id
    return {
        "BACKLOG": by_name.get("backlog", by_group.get("backlog", fallback)),
        "TODO": by_name.get("todo", by_group.get("unstarted", fallback)),
        "IN_PROGRESS": by_name.get("in progress", by_group.get("started", fallback)),
        "DONE": by_name.get("done", by_group.get("completed", fallback)),
    }


def resolve_owner_id(client: PlaneClient, workspace_slug: str, project_id: str, project: Any) -> str:
    env_uid = os.getenv("PLANE_USER_ID")
    if env_uid:
        return env_uid
    if getattr(project, "project_lead", None):
        return project.project_lead
    members = _extract_results(client.projects.get_members(workspace_slug=workspace_slug, project_id=project_id))
    if members:
        return getattr(members[0], "id", None) or getattr(getattr(members[0], "member", None), "id", "")
    raise RuntimeError("Could not resolve a project member ID for cycle owned_by; set PLANE_USER_ID.")


def ensure_cycle(
    client: PlaneClient, workspace_slug: str, project_id: str, owner_id: str
) -> str:
    existing = _extract_results(client.cycles.list(workspace_slug=workspace_slug, project_id=project_id))
    for cyc in existing:
        if getattr(cyc, "name", None) == CYCLE_DEF["name"]:
            print(f"Cycle exists: {cyc.name} -> {cyc.id}")
            return cyc.id
    cyc = client.cycles.create(
        workspace_slug=workspace_slug,
        project_id=project_id,
        data=CreateCycle(
            name=CYCLE_DEF["name"],
            description=CYCLE_DEF["description"],
            start_date=CYCLE_DEF["start_date"],
            end_date=CYCLE_DEF["end_date"],
            owned_by=owner_id,
            project_id=project_id,
        ),
    )
    print(f"Created cycle: {cyc.name} -> {cyc.id}")
    return cyc.id


def ensure_milestones(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.milestones.list(workspace_slug=workspace_slug, project_id=project_id))
    ms_map = {getattr(m, "title", ""): m.id for m in existing}
    for ms in MILESTONE_DEFS:
        if ms["title"] not in ms_map:
            created = client.milestones.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateMilestone(title=ms["title"], target_date=ms["target_date"]),
            )
            ms_map[created.title] = created.id
            print(f"Created milestone: {created.title} ({ms['target_date']}) -> {created.id}")
    return ms_map


def ensure_views(api_key: str, workspace_slug: str, project_id: str) -> dict[str, str]:
    headers = {"x-api-key": api_key, "Content-Type": "application/json"}
    url = f"{PLANE_BASE_URL}/api/v1/workspaces/{workspace_slug}/projects/{project_id}/views/"
    resp = requests.get(url, headers=headers, timeout=30)
    view_map: dict[str, str] = {}
    if resp.status_code == 200:
        for v in _extract_results(resp.json()):
            view_map[v["name"]] = v["id"]
    for view in VIEW_DEFS:
        if view["name"] not in view_map:
            r = requests.post(url, headers=headers, json=view, timeout=30)
            if r.status_code in (200, 201):
                data = r.json()
                view_map[view["name"]] = data.get("id", "")
                print(f"Created view: {view['name']} -> {view_map[view['name']]}")
            else:
                print(f"Notice creating view '{view['name']}': {r.status_code} {r.text[:160]}")
    return view_map


def ensure_pages(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.pages.list_project_pages(workspace_slug=workspace_slug, project_id=project_id))
    page_map = {getattr(p, "name", ""): p.id for p in existing}
    for page in _page_definitions():
        if page["name"] not in page_map:
            created = client.pages.create_project_page(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreatePage(name=page["name"], description_html=page["description_html"]),
            )
            page_map[created.name] = created.id
            print(f"Created page: {created.name} -> {created.id}")
    return page_map


def materialize() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "PLANE_API_KEY environment variable is required. "
            "Set $env:PLANE_API_KEY and re-run without hardcoding secrets."
        )

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)
    project = ensure_project(client, WORKSPACE_SLUG)
    project_id = project.id
    identifier = project.identifier or PROJECT_IDENTIFIER

    label_map = ensure_labels(client, WORKSPACE_SLUG, project_id)
    module_map = ensure_modules(client, WORKSPACE_SLUG, project_id)
    state_map = resolve_state_map(client, WORKSPACE_SLUG, project_id)
    owner_id = resolve_owner_id(client, WORKSPACE_SLUG, project_id, project)
    cycle_id = ensure_cycle(client, WORKSPACE_SLUG, project_id, owner_id)
    milestone_map = ensure_milestones(client, WORKSPACE_SLUG, project_id)
    view_map = ensure_views(api_key, WORKSPACE_SLUG, project_id)
    page_map = ensure_pages(client, WORKSPACE_SLUG, project_id)

    # Create Work Items (parents first, then children)
    existing_items = _extract_results(client.work_items.list(workspace_slug=WORKSPACE_SLUG, project_id=project_id))
    by_name = {getattr(i, "name", ""): i for i in existing_items}

    code_to_id: dict[str, str] = {}
    code_to_seq: dict[str, str] = {}
    module_bundles: dict[str, list[str]] = {}

    def _create_or_get(item: dict[str, Any], parent_id: str | None) -> None:
        existing = by_name.get(item["name"])
        if not existing and item.get("parent_code"):
            existing = next(
                (obj for nm, obj in by_name.items() if nm.startswith(item["prefix"])),
                None,
            )
        if existing:
            code_to_id[item["code"]] = existing.id
            code_to_seq[item["code"]] = f"{identifier}-{existing.sequence_id}"
            print(f"Work item exists [{item['code']}]: {code_to_seq[item['code']]} | {existing.name}")
        else:
            created = client.work_items.create(
                workspace_slug=WORKSPACE_SLUG,
                project_id=project_id,
                data=CreateWorkItem(
                    name=item["name"],
                    description_html=item["description_html"],
                    priority=item["priority"],
                    state=state_map[item["state_key"]],
                    labels=[label_map[lbl] for lbl in item["labels"] if lbl in label_map],
                    parent=parent_id,
                    start_date=item["start_date"],
                    target_date=item["target_date"],
                ),
            )
            code_to_id[item["code"]] = created.id
            code_to_seq[item["code"]] = f"{identifier}-{created.sequence_id}"
            print(f"Created [{item['code']}]: {code_to_seq[item['code']]} | {created.name}")
            time.sleep(0.1)

        mod_id = module_map.get(item["module"])
        if mod_id:
            module_bundles.setdefault(mod_id, []).append(code_to_id[item["code"]])

    for parent_item in [w for w in WORK_ITEM_DEFS if not w["parent_code"]]:
        _create_or_get(parent_item, parent_id=None)

    for child_item in [w for w in WORK_ITEM_DEFS if w["parent_code"]]:
        _create_or_get(child_item, parent_id=code_to_id[child_item["parent_code"]])

    # Attach to Modules
    for mod_id, item_ids in module_bundles.items():
        mod_existing = _extract_results(
            client.modules.list_work_items(workspace_slug=WORKSPACE_SLUG, project_id=project_id, module_id=mod_id)
        )
        mod_existing_ids = {getattr(m, "issue", None) or getattr(m, "id", None) for m in mod_existing}
        missing = [iid for iid in item_ids if iid not in mod_existing_ids]
        if missing:
            client.modules.add_work_items(
                workspace_slug=WORKSPACE_SLUG, project_id=project_id, module_id=mod_id, issue_ids=missing
            )
            print(f"Attached {len(missing)} item(s) to module {mod_id}")

    # Attach Cycle 1 items
    cyc_existing = _extract_results(
        client.cycles.list_work_items(workspace_slug=WORKSPACE_SLUG, project_id=project_id, cycle_id=cycle_id)
    )
    cyc_existing_ids = {getattr(c, "issue", None) or getattr(c, "id", None) for c in cyc_existing}
    cyc_missing = [code_to_id[c] for c in CYCLE_DEF["item_codes"] if c in code_to_id and code_to_id[c] not in cyc_existing_ids]
    if cyc_missing:
        client.cycles.add_work_items(
            workspace_slug=WORKSPACE_SLUG, project_id=project_id, cycle_id=cycle_id, issue_ids=cyc_missing
        )
        print(f"Attached {len(cyc_missing)} item(s) to Cycle 1")

    # Attach Milestones items
    for ms in MILESTONE_DEFS:
        ms_id = milestone_map.get(ms["title"])
        if not ms_id:
            continue
        ms_existing = _extract_results(
            client.milestones.list_work_items(workspace_slug=WORKSPACE_SLUG, project_id=project_id, milestone_id=ms_id)
        )
        ms_existing_ids = {getattr(x, "issue", None) or getattr(x, "id", None) for x in ms_existing}
        ms_missing = [code_to_id[c] for c in ms["item_codes"] if c in code_to_id and code_to_id[c] not in ms_existing_ids]
        if ms_missing:
            client.milestones.add_work_items(
                workspace_slug=WORKSPACE_SLUG, project_id=project_id, milestone_id=ms_id, issue_ids=ms_missing
            )
            print(f"Attached {len(ms_missing)} item(s) to milestone '{ms['title']}'")

    # Wire blocking relations at the end
    rel_count = 0
    for up_code, down_code in BLOCKING_EDGES:
        up_id = code_to_id.get(up_code)
        down_id = code_to_id.get(down_code)
        if not up_id or not down_id:
            continue
        try:
            client.work_items.relations.create(
                workspace_slug=WORKSPACE_SLUG,
                project_id=project_id,
                work_item_id=down_id,
                data=CreateWorkItemRelation(relation_type="blocked_by", issues=[up_id]),
            )
            rel_count += 1
            print(f"Wired relation: {code_to_seq[down_code]} blocked_by {code_to_seq[up_code]}")
            time.sleep(0.08)
        except Exception as exc:
            print(f"Relation notice ({code_to_seq[down_code]} <- {code_to_seq[up_code]}): {exc}")

    mapping = {
        "workspace_slug": WORKSPACE_SLUG,
        "project_id": project_id,
        "project_name": PROJECT_NAME,
        "identifier": identifier,
        "module_map": module_map,
        "cycle_id": cycle_id,
        "milestone_map": milestone_map,
        "view_map": view_map,
        "page_map": page_map,
        "label_map": label_map,
        "code_to_id": code_to_id,
        "code_to_seq": code_to_seq,
        "relations_attempted": len(BLOCKING_EDGES),
        "relations_created": rel_count,
    }
    with open("intern_materialized_mapping.json", "w", encoding="utf-8") as fh:
        json.dump(mapping, fh, ensure_ascii=False, indent=2)
    print("Saved intern_materialized_mapping.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Materialize Softnix Data Intern Tracker in Plane.")
    parser.add_argument("--dry-run", action="store_true", help="Validate models and DAG without calling Plane API.")
    args = parser.parse_args()

    _validate_blueprint()
    if args.dry_run:
        print(
            f"Dry-run OK: {len(WORK_ITEM_DEFS)} work items, {len(BLOCKING_EDGES)} blocking edges, "
            f"{len(MODULE_DEFS)} modules, {len(MILESTONE_DEFS)} milestones, 1 cycle, "
            f"{len(VIEW_DEFS)} views, {len(_page_definitions())} pages, {len(LABEL_DEFS)} labels."
        )
        return
    materialize()


if __name__ == "__main__":
    main()
