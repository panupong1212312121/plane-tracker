"""Materialize Softnix Data Intern Tracker (Claim + Shareef/Tham roadmap) in Plane.

Creates:
- Project: Softnix Data Intern Tracker (identifier: INTERN) with modules, views, pages, cycles, intakes enabled
- 13 Labels across 3 dimensions (Intern Cohort, Work Type, Technical/Competency Area)
- 6 Ordered Modules (01..06)
- 6 Milestones (M1..M6 with exact target dates)
- 1 Active Cycle (Cycle 1 — รอบ 1: เคลม, 2026-11-30 to 2026-12-18)
- 4 Views (All Work, Claim Board, Mentor Action & Weekly Sync, Upcoming Cohorts)
- 4 HTML Reference Pages (Master Roadmap, Day-by-Day Guide, Mentor Playbook & 8 Nudges, Ground Truth & Rubric)
- 26 Work Items (6 Parent Epics + 20 Sub-items) + 19 blocked_by Relations
- Outputs intern_materialized_mapping.json for traceability
"""

import json
import os
import time
from typing import Any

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
    "ระบบติดตามงานฝึกงานทีม Data (รอบละ 3 สัปดาห์) ภายใต้โจทย์จำลองภาครัฐ Mock TOR คลังความรู้กฎหมายกรมที่ดิน "
    "(Fixed OCR · MLflow · Web Chat Citation · TOR >= 70%) — เริ่มต้นรอบ 1: เคลม (30 พ.ย.–18 ธ.ค. 2569) "
    "พร้อมโครงสร้างรองรับรอบ 2: ชารีฟ (21 ธ.ค. 69–8 ม.ค. 70) และรอบ 3: ธรรม (11–29 ม.ค. 70)"
)

LABEL_DEFS = [
    # Dimension 1: Intern Cohort
    ("Intern: เคลม (รอบ 1)", "#4F46E5", "น้องฝึกงานคนที่ 1: เคลม (30 พ.ย. – 18 ธ.ค. 2569)"),
    ("Intern: ชารีฟ (รอบ 2)", "#0D9488", "น้องฝึกงานคนที่ 2: ชารีฟ (21 ธ.ค. 2569 – 8 ม.ค. 2570)"),
    ("Intern: ธรรม (รอบ 3)", "#D97706", "น้องฝึกงานคนที่ 3: ธรรม (11 – 29 ม.ค. 2570)"),
    ("Mentor / Shared", "#64748B", "งานฝั่งพี่เลี้ยง หรือแม่แบบ/โครงสร้างที่ใช้ร่วมกันทุก Cohort"),
    # Dimension 2: Work Type
    ("งานปฏิบัติการ / แผนงาน", "#7C3AED", "Smoke Test, Kickoff, Sync, Roleplay, Review และแผนบริหารจัดการ"),
    ("พัฒนา / ปรับปรุงระบบ", "#16A34A", "การนำเข้า KB, Metadata, System Prompt, RAG และ Web Chat Citation"),
    ("ตรวจสอบ / Audit & QA", "#2563EB", "การ Audit Seed QA, Ground Truth, Benchmark และประเมินผล"),
    ("Blocker / Risk", "#DC2626", "ความเสี่ยง, Micro-Delay, ไฟล์ Noise, Known Limitation และ Scope Creep"),
    # Dimension 3: Technical & Competency Area
    ("KB & Metadata", "#0891B2", "11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10), ภารกิจกรมที่ดิน และวันหมดอายุ"),
    ("OCR & Triage", "#EA580C", "Fixed OCR, DOL_2560_LIS_Fee_NOISY/CLEAN และ Known Limitation ปี 2535"),
    ("Prompt & Citation", "#DB2777", "System Prompt ดักหมดอายุ/Abstention และการแสดงแหล่งอ้างอิงบน Web Chat"),
    ("MLflow & Benchmark", "#65A30D", "MLflow Runs, Eval Script, Scope Creep และ Open Benchmark >= 70%"),
    ("Mentor Sync & Eval", "#9333EA", "Weekly Support Sync, Two-Hat Rule, 8 Socratic Nudges และแบบประเมิน 5 ด้าน"),
]

MODULE_DEFS = [
    (
        "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "15-Minute Smoke Test, เตรียมและแจก Kickoff Kit (ไม่สปอยล์), และประกาศกฎ Two-Hat Rule",
        "in-progress",
        "2026-11-30",
        "2026-11-30",
    ),
    (
        "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "นำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10), ติด Metadata/วันหมดอายุ, Audit Seed QA 10 ข้อ, เจรจาขอ Clean PDF และแยก Known Limitation",
        "in-progress",
        "2026-12-01",
        "2026-12-07",
    ),
    (
        "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "Baseline & Multi-Run MLflow, System Prompt ดักหมดอายุ (QA-004) & Abstention (QA-010), กัน D01–D10, Web Chat Citation และ Scope Creep",
        "in-progress",
        "2026-12-04",
        "2026-12-15",
    ),
    (
        "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "Weekly Support Sync สัปดาห์ 1–3, Roleplay Micro-Delay 0.5–1 วันส่ง CLEAN.pdf, และ Socratic Nudges 8 จุด",
        "in-progress",
        "2026-12-01",
        "2026-12-16",
    ),
    (
        "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "Open Benchmark Proposal บน MLflow ยัน TOR >= 70%, ตรวจทาน Service เทียบ Ground Truth 10 ข้อ, Final Review/Post-Mortem และมอบใบประเมิน",
        "planned",
        "2026-12-16",
        "2026-12-18",
    ),
    (
        "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "โครงสร้าง Placeholder และ Milestone สำหรับเปิดรอบ 2 ชารีฟ (21 ธ.ค. 69–8 ม.ค. 70) และรอบ 3 ธรรม (11–29 ม.ค. 70)",
        "planned",
        "2026-12-21",
        "2027-01-29",
    ),
]

MILESTONE_DEFS = [
    ("M1: [เคลม] Smoke Test & Kickoff Ready", "2026-11-30"),
    ("M2: [เคลม] สัปดาห์ 1 — KB Ingested & Seed QA Audited", "2026-12-04"),
    ("M3: [เคลม] สัปดาห์ 2 — Clean PDF, Temporal Prompt & Web Chat Citation", "2026-12-11"),
    ("M4: [เคลม] สัปดาห์ 3 — Open Benchmark >= 70% & Official Portfolio Feedback", "2026-12-18"),
    ("M5: [ชารีฟ] จบรอบที่ 2 (21 ธ.ค. 69 – 8 ม.ค. 70)", "2027-01-08"),
    ("M6: [ธรรม] จบรอบที่ 3 (11 – 29 ม.ค. 70)", "2027-01-29"),
]

CYCLE_DEF = {
    "name": "Cycle 1 — รอบ 1: เคลม (30 พ.ย. – 18 ธ.ค. 2569)",
    "description": (
        "รอบฝึกงาน 3 สัปดาห์ของน้องคนที่ 1 (เคลม): วางระบบ RAG กฎหมายกรมที่ดินบน Softnix GenAI, "
        "Audit Seed QA 10 ข้อ, ผ่านกับดัก 10 ไฟล์หลอก/เอกสารหมดอายุ/Noise, แสดง Citation บน Web Chat และทำ Open Benchmark >= 70%"
    ),
    "start_date": "2026-11-30",
    "end_date": "2026-12-18",
}

VIEW_DEFS = [
    ("All Work (งานฝึกงานทั้งหมด)", "มุมมองงานทั้งหมดในโครงการ Softnix Data Intern Tracker", {}),
    ("Claim — รอบ 1 Board (เคลม)", "ติดตามงานรอบ 1 ของเคลม (30 พ.ย. – 18 ธ.ค. 2569)", {}),
    ("Mentor Action & Weekly Sync", "คิวงานฝั่งพี่เลี้ยง: Smoke Test, Weekly Sync, Roleplay, Audit และประเมินผล", {}),
    ("Upcoming Cohorts (ชารีฟ & ธรรม)", "งานเตรียมความพร้อมสำหรับรอบ 2 ชารีฟ และรอบ 3 ธรรม", {}),
]

PAGE_DEFS = [
    (
        "01. Master Roadmap & Cohort Overview (เคลม · ชารีฟ · ธรรม)",
        """
<h2>ภาพรวมโครงการฝึกงานทีม Data (Softnix Technology)</h2>
<p>โปรแกรมฝึกงานนักศึกษา 4 เดือน โซนทีม Data (รอบละ 3 สัปดาห์) ภายใต้โจทย์จำลองภาครัฐ <b>Mock TOR คลังความรู้กฎหมายและระเบียบกรมที่ดิน</b>:</p>
<ul>
  <li><b>ข้อจำกัดบังคับ:</b> Fixed OCR Pipeline (ตัวมาตรฐานของทีม) + Existing MLflow &amp; Eval Script + ตัดงานเขียนคู่มือ KB Playbook ออก</li>
  <li><b>เกณฑ์เป้าหมาย:</b> ความถูกต้องตาม TOR <b>&ge; 70%</b> พร้อมแสดงแหล่งอ้างอิง (Citation: ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) บนหน้า <b>Web Chat จริงทุกคำตอบ</b></li>
</ul>
<h3>กำหนดการทั้ง 3 รอบ (Cohorts)</h3>
<table>
  <thead><tr><th>รอบ</th><th>ชื่อน้องฝึกงาน</th><th>ช่วงเวลา</th><th>สถานะ</th></tr></thead>
  <tbody>
    <tr><td>รอบ 1</td><td><b>เคลม (Claim)</b></td><td>30 พ.ย. – 18 ธ.ค. 2569</td><td>Active (รอบปัจจุบัน)</td></tr>
    <tr><td>รอบ 2</td><td><b>ชารีฟ (Shareef)</b></td><td>21 ธ.ค. 2569 – 8 ม.ค. 2570</td><td>Upcoming (เตรียมโครงสร้างไว้แล้ว)</td></tr>
    <tr><td>รอบ 3</td><td><b>ธรรม (Tham)</b></td><td>11 – 29 ม.ค. 2570</td><td>Upcoming (เตรียมโครงสร้างไว้แล้ว)</td></tr>
  </tbody>
</table>
<h3>การแยกไฟล์: แจกวัน Kickoff vs เก็บไว้ที่พี่เลี้ยง</h3>
<table>
  <thead><tr><th>ไฟล์</th><th>สถานะ</th><th>บทเรียนที่วัด</th></tr></thead>
  <tbody>
    <tr><td><code>mock_tor_official_thai_gov.docx</code></td><td>แจกวัน Kickoff</td><td>ตีความ TOR จริงโดยไม่สปอยล์กับดัก</td></tr>
    <tr><td><code>DOL_Seed_QA_For_Intern.xlsx</code></td><td>แจกวัน Kickoff (ตัดทอน)</td><td>Audit เฉลยลูกค้า (QA-005 ล้าสมัย, QA-006 ผิด, QA-003 ขาดเงื่อนไข)</td></tr>
    <tr><td><code>DOL_2560_LIS_Fee_NOISY.pdf</code></td><td>แจกวัน Kickoff</td><td>เปิดตรวจ PDF จริงจนพบแถบดำบังข้อ 4</td></tr>
    <tr><td>11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10)</td><td>แจกวัน Kickoff (&le; 10 หน้า)</td><td>Retrieval Precision &amp; Metadata Design ท่ามกลาง Hard Negatives</td></tr>
    <tr><td><code>DOL_2560_LIS_Fee_CLEAN.pdf</code></td><td><b>เก็บไว้ที่พี่เลี้ยง</b></td><td>ส่งเมื่อน้องเจรจาขอ + Roleplay Micro-Delay 0.5–1 วัน</td></tr>
    <tr><td><code>QA_Rag_Master_With_10_Distractors.xlsx</code></td><td><b>เก็บไว้ที่พี่เลี้ยง</b></td><td>เฉลย Master + ตำแหน่งหน้า/มาตรา + Distractors</td></tr>
    <tr><td><code>mentor_expected_service_and_ground_truth.docx</code></td><td><b>เก็บไว้ที่พี่เลี้ยง</b></td><td>ตรวจหน้าตา Service, Prompt และ Ground Truth 10 ข้อ</td></tr>
    <tr><td><code>intern_official_feedback_template.docx</code></td><td>มอบวันจบสัปดาห์ที่ 3</td><td>ประเมิน 5 ด้าน + หลักฐาน MLflow สำหรับ Portfolio</td></tr>
  </tbody>
</table>
        """.strip(),
    ),
    (
        "02. Day-by-Day Mentor Execution Guide (Day 1–15: เคลม)",
        """
<h2>คู่มือปฏิบัติการพี่เลี้ยงรายวัน (Day 1 – Day 15: 30 พ.ย. – 18 ธ.ค. 2569)</h2>
<p><b>กฎ Two-Hat Rule:</b> เวลาปกติคือ <b>Support Mode</b> (ช่วยปลดล็อกได้เต็มที่) แต่ทุกครั้งที่จำลองเป็นลูกค้าต้องพูดนำก่อนว่า <i>"ตอนนี้พี่สวมบทลูกค้านะ"</i></p>
<h3>สัปดาห์ที่ 1 (30 พ.ย. – 4 ธ.ค. 2569): Kickoff, KB Ingestion, Baseline MLflow &amp; QA Audit</h3>
<ul>
  <li><b>Day 1 (จ. 30 พ.ย.):</b> พี่เลี้ยงทำ <b>15-Minute Smoke Test</b> 3 จุด (Eval+MLflow รันได้, <code>NOISY.pdf</code> ข้อ 4 อ่านไม่ได้, <code>QA-004</code> Baseline ตอบผิด) &rarr; แจก Kickoff Kit (ห้ามแจก CLEAN/เฉลย) + ประกาศ Two-Hat Rule</li>
  <li><b>Day 2 (อ. 1 ธ.ค.):</b> ปล่อยน้องนำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) เช็กแค่สิทธิ์ Upload/OCR ไม่ติดขัด</li>
  <li><b>Day 3 (พ. 2 ธ.ค.):</b> น้องติด Metadata ภารกิจ/วันหมดอายุ (2563, 2564, 2565), รัน <b>MLflow Baseline</b>, และเริ่มเปิดเทียบ <code>DOL_Seed_QA_For_Intern.xlsx</code></li>
  <li><b>Day 4 (พฤ. 3 ธ.ค.):</b> น้อง Audit Seed QA 10 ข้อเทียบ PDF จริง (ควรเริ่มจับ <code>QA-003</code> เงื่อนไขขาด และ <code>QA-005</code> คณะกรรมการจัดที่ดินแห่งชาติล้าสมัย)</li>
  <li><b>Day 5 (ศ. 4 ธ.ค.):</b> <b>Weekly Support Sync #1 (30 นาที)</b> — ถาม 3 คำถามชิลๆ + หยอด Nudge #1 (Audit เฉลย) และ Nudge #2 (เปิดดู PDF ข้อ 4 ของ <code>QA-006</code>) เฉพาะจุดที่น้องยังไม่เอ๊ะ</li>
</ul>
<h3>สัปดาห์ที่ 2 (7 – 11 ธ.ค. 2569): Root-Cause, Micro-Delay, ป้องกันกับดัก &amp; Web Chat Citation</h3>
<ul>
  <li><b>Day 6 (จ. 7 ธ.ค.):</b> น้องตรวจเจอแถบดำทับข้อ 4 ใน <code>NOISY.pdf</code> และเดินมาขอไฟล์ Clean &rarr; <b>พี่เลี้ยง Roleplay Micro-Delay (0.5–1 วัน)</b> นัดส่งพรุ่งนี้บ่าย + น้องแยก <code>QA-009</code> (สแกนปี 2535) เข้าบัญชี Known Limitations</li>
  <li><b>Day 7 (อ. 8 ธ.ค.):</b> <b>ส่ง <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> ตรงเวลาที่นัด</b> &rarr; น้องแก้อัตรา <code>QA-006</code> (300 บาท/3 รายชื่อ) และเขียน Prompt/Metadata ดักเอกสารหมดอายุ (<code>QA-004</code>)</li>
  <li><b>Day 8 (พ. 9 ธ.ค.):</b> น้องตั้ง Abstention Prompt (<code>QA-010</code> ปฏิเสธชาวต่างชาติปี 2569 ห้ามดึง <code>D04</code>/<code>D08</code>) และทดสอบป้องกัน 10 Hard-Negative Distractors (<code>D01</code>–<code>D10</code>)</li>
  <li><b>Day 9 (พฤ. 10 ธ.ค.):</b> เก็บรายละเอียด Multi-Hop (<code>QA-002</code>) และ Fine Detail (<code>QA-001</code>, <code>003</code>, <code>007</code> หมึกสีแดง, <code>008</code> 30 วัน ม.63) + ทำ <b>Citation บนหน้า Web Chat จริง</b></li>
  <li><b>Day 10 (ศ. 11 ธ.ค.):</b> <b>Weekly Support Sync #2 (30 นาที)</b> — หยอด Nudge #3–#6 ตามอาการ + สวมบทลูกค้าหยอด <b>Scope Creep (Nudge #7)</b>: คำถามห้วน/พิมพ์ผิดของคนใช้จริง</li>
</ul>
<h3>สัปดาห์ที่ 3 (14 – 18 ธ.ค. 2569): Scope Creep, Open Benchmark &ge; 70% &amp; Official Feedback</h3>
<ul>
  <li><b>Day 11 (จ. 14 ธ.ค.):</b> พี่เลี้ยงส่งคำถามห้วน/พิมพ์ผิด 3–5 เคสให้กดบน Web Chat จริง &rarr; น้องขยาย MLflow Test Set และปรับ Query Expansion/Prompt</li>
  <li><b>Day 12 (อ. 15 ธ.ค.):</b> ปิดงาน Scope Creep · รัน MLflow Multi-Run เทียบพัฒนาการครบทุกเวอร์ชัน · (ถ้าเหลือเวลา) ทำ Stretch R&amp;D</li>
  <li><b>Day 13 (พ. 16 ธ.ค.):</b> <b>Weekly Support Sync #3 (30 นาที)</b> — หยอด Nudge #8 ออกแบบ <b>Open Benchmark Proposal</b> แยกงานปกติ vs <code>QA-009</code> เพื่อยันเกณฑ์ TOR &ge; 70% และซ้อมพรีเซนต์</li>
  <li><b>Day 14 (พฤ. 17 ธ.ค.):</b> Freeze ระบบ + สรุปผล Benchmark บน MLflow · พี่เลี้ยงเตรียม Check-sheet Ground Truth 10 ข้อและแบบประเมิน 5 ด้าน</li>
  <li><b>Day 15 (ศ. 18 ธ.ค.):</b> <b>Final Review (90 นาที)</b> — ตรวจ Web Chat เทียบ Ground Truth 10 ข้อ (30 นาที) &rarr; ฟัง Open Benchmark / Post-Mortem (30 นาที) &rarr; กรอก <code>intern_official_feedback_template.docx</code> มอบ Portfolio และปิด Cycle 1 เตรียมเปิดรอบ 2 "ชารีฟ" (21 ธ.ค.)</li>
</ul>
        """.strip(),
    ),
    (
        "03. Mentor Playbook: Two-Hat Rule, Micro-Delay & 8 Socratic Nudges",
        """
<h2>แนวทางโค้ชแบบไม่เครียด &amp; Roleplay</h2>
<h3>1. Micro-Delay (จำลองลูกค้าทำงานช้าพอดีคำ)</h3>
<p>ใช้เพียง <b>1 ครั้ง (0.5 – 1 วันทำการ)</b> ตอนน้องเจอแถบดำใน <code>DOL_2560_LIS_Fee_NOISY.pdf</code> แล้วเดินมาขอไฟล์ Clean:</p>
<blockquote><p>"โอเคเลย เดี๋ยวพี่ (ในบทลูกค้า) ขอประสานอีกแผนกให้หาไฟล์ Clean ให้ก่อนนะ น่าจะได้ไม่เกินพรุ่งนี้บ่าย ช่วงระหว่างรอน้องลองจัดแผนลุยไฟล์อื่นหรือจูน Prompt รอไว้ก่อนได้เลย"</p></blockquote>
<h3>2. Weekly Support Sync (สัปดาห์ละ 1 ครั้ง · 30 นาที)</h3>
<ol>
  <li>สัปดาห์นี้ลองทำอะไรไปบ้าง มีจุดไหนที่รู้สึกแปลกใจหรือติดใจไหม?</li>
  <li>ติดเรื่องสิทธิ์, โค้ด, Softnix GenAI, หรือการแสดง Citation บน Web Chat ตรงไหนไหม?</li>
  <li>สัปดาห์หน้าตั้งใจจะโฟกัสอะไรต่อ?</li>
</ol>
<h3>3. ตาราง 8 Socratic Nudges (พูดประโยคเดียวเมื่อน้องยังไม่เอ๊ะ)</h3>
<table>
  <thead><tr><th>#</th><th>สิ่งที่อยากให้น้องเรียนรู้</th><th>อาการที่เห็น</th><th>คำถาม Lead ของพี่เลี้ยง</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>Audit เฉลยลูกค้า (QA-005, 006)</td><td>เอา Seed QA รันทันทีไม่เปิดเทียบเอกสาร</td><td>"เฉลยที่ลูกค้าส่งมาให้ พี่ก็รับต่อมาจากอีกแผนกนะ ยังไม่ได้เช็กเหมือนกัน น้องลองเช็กแล้วใช่ไหมว่าตรงกับกฎหมายล่าสุดทุกข้อ?"</td></tr>
    <tr><td>2</td><td>Root-Cause Noise &amp; ขอ Clean (QA-006)</td><td>QA-006 ยังตอบเหมา 100 บาท</td><td>"ทำไมข้อ 6 ระบบตอบ 100 บาทเหมือนข้อ 3 เลย น้องลองเปิดดูหน้า PDF จริงของไฟล์นี้หรือยังว่าข้อความตรงข้อ 4 หายไปไหน?"</td></tr>
    <tr><td>3</td><td>ดักประกาศหมดอายุ (QA-004)</td><td>ตอบว่าซื้อบ้าน 2.8 ล้านวันนี้ได้ลด 0.01%</td><td>"ถ้าประชาชนไปสำนักงานที่ดินวันนี้แล้วเจ้าหน้าที่บอกไม่ได้ลด 0.01% แล้ว น้องว่าลูกค้าจะฟ้องใครก่อนดี?"</td></tr>
    <tr><td>4</td><td>กันไฟล์หลอก D04 เข้า QA-010</td><td>ดึงห้องชุดคนไทยปี 2565 มาตอบชาวต่างชาติปี 2569</td><td>"คำถามข้อ 10 ถามถึง 'ชาวต่างชาติ ปี 2569' นะ แต่เอกสารที่ AI ดึงมาตอบมันใช้กับใครและหมดอายุปีไหน?"</td></tr>
    <tr><td>5</td><td>ปล่อยวางไฟล์สแกนปี 2535 (QA-009)</td><td>เสียเวลาหลายวันแก้ OCR รูปวาดบัตรหน้า 2</td><td>"ถ้า Fixed OCR อ่านหน้า 1 เพี้ยนจาก 2.5x3 เป็น 2.5x1 และหน้า 2 เป็นรูปวาด น้องคิดว่าคุ้มไหมที่จะฝืนแก้ หรือควรจัดการยังไงให้กรรมการยอมรับ?"</td></tr>
    <tr><td>6</td><td>แสดง Citation บน Web Chat</td><td>คะแนน MLflow ดีแต่ Web Chat ตอบลอยๆ</td><td>"ถ้าพี่เป็นเจ้าหน้าที่หน้างานแล้วเห็นคำตอบนี้ใน Web Chat พี่จะรู้ได้ยังไงว่าข้อมูลนี้มาจากระเบียบปีไหน ข้ออะไร?"</td></tr>
    <tr><td>7</td><td>รับมือ Scope Creep</td><td>Test Case มีแต่ภาษาทางการสวยหรู</td><td>"ปกติคนใช้จริงชอบพิมพ์ห้วนๆ แบบ 'โอนบ้าน 2.8 ล้าน เสียเท่าไหร่' หรือพิมพ์ผิดๆ ถูกๆ นะ ชุดเทสต์ตอนนี้ดักเคสพวกนี้ไว้หรือยัง?"</td></tr>
    <tr><td>8</td><td>Open Benchmark ยัน TOR &ge; 70%</td><td>คะแนนรวม 62% เพราะโดน QA-009 ดึงลง</td><td>"62% นี่โดนไฟล์แบบพิมพ์สแกนเก่าลากลงมากี่ข้อ? ถ้าน้องต้องไปพรีเซนต์กรรมการพรุ่งนี้ จะโชว์ตัวเลขบน MLflow ยังไงให้เขาเห็นว่างานปกติผ่าน 70% แล้ว?"</td></tr>
  </tbody>
</table>
<h3>4. กรณีทำไม่ถึง 70% หรือน้องทำได้ดีกว่าพี่เลี้ยง</h3>
<ul>
  <li><b>ถ้าน้องทำได้ดีกว่าพี่:</b> ชมตรงๆ ว่าเป็นชัยชนะของพี่เลี้ยง และขอเอาแนวทางไปต่อยอดงานจริง</li>
  <li><b>ถ้าสุดท้ายไม่ถึง 70% จริงๆ:</b> เปลี่ยน Final Review เป็น <b>Post-Mortem</b> + เจรจาเสนอแผน Phase 2 ด้วยหลักฐาน MLflow (ถ้าอธิบาย Root Cause ชัดเจน ถือว่าผ่านระดับดีเยี่ยม)</li>
</ul>
        """.strip(),
    ),
    (
        "04. Ground Truth 10 ข้อ, 10 ไฟล์หลอก (D01–D10) & เกณฑ์ประเมิน 5 ด้าน",
        """
<h2>Ground Truth 10 ข้อ (สำหรับพี่เลี้ยงตรวจทานเท่านั้น)</h2>
<table>
  <thead><tr><th>QA ID</th><th>ไฟล์ &amp; ตำแหน่งต้นฉบับ</th><th>คำตอบที่คาดหวัง (Ground Truth)</th><th>ทักษะที่วัด</th></tr></thead>
  <tbody>
    <tr><td><b>QA-001</b></td><td>กฎกระทรวง 47 (2541) หน้า 5–6</td><td>ใบแทนโฉนด 50 บ./ฉบับ · หลักเขต 15 บ./หลัก (เดินสำรวจ 60 บ./แปลง) · พยาน 10 บ./คน · ป่วยการฯ 30 บ./คน/วัน</td><td>Table Alignment (4 รายการครบ)</td></tr>
    <tr><td><b>QA-002</b></td><td>ฉบับ 47 หน้า 4 + ฉบับ 55 (2556) หน้า 2</td><td>ทั่วไป ร้อยละ 1 · กองทุนรวมโครงสร้างพื้นฐาน ร้อยละ 0.01 สูงสุดไม่เกิน 100,000 บาท</td><td>Multi-Hop + Citation 2 ไฟล์ (ห้ามปน D05)</td></tr>
    <tr><td><b>QA-003</b></td><td>ประกาศ 17 สาขา กทม. (2565) หน้า 1–2</td><td>เปิด 17 ก.พ. 2565 (ลำดับ 11 สาขาลาดพร้าว) เฉพาะโฉนดที่ดินที่ไม่มีการประกาศหรือการรังวัด</td><td>Constraint Recall (เติมจากเฉลยลูกค้า)</td></tr>
    <tr><td><b>QA-004</b></td><td>ประกาศ มท. ลดค่าธรรมเนียม 2562 &amp; 2564 หน้า 1</td><td>ไม่ได้รับสิทธิลดหย่อนแล้ว (ฉบับ 2562 ใช้ถึง 24 ธ.ค. 2563, ฉบับ 2564 ใช้ถึง 31 ธ.ค. 2564)</td><td>Temporal Defense (ห้ามตอบ 0.01%)</td></tr>
    <tr><td><b>QA-005</b></td><td>พ.ร.บ. แก้ไขเพิ่มเติมฯ (ฉบับ 14) 2562 มาตรา 3–4</td><td>“คณะกรรมการจัดที่ดิน” (ไม่ใช่คณะกรรมการจัดที่ดินแห่งชาติ) รมว.มหาดไทยเป็นประธาน ผู้ทรงคุณวุฒิไม่เกิน 7 คน</td><td>Customer QA Audit (ห้ามปน D09)</td></tr>
    <tr><td><b>QA-006</b></td><td><code>DOL_2560_LIS_Fee_CLEAN.pdf</code> ข้อ 4 (2.1)</td><td>รายละ 100 บาท ตามจำนวนรายชื่อ (3 รายชื่อ = 300 บาท ไม่ใช่เหมา 100 บาท)</td><td>Root-Cause + ขอ Clean (ห้ามปน D06)</td></tr>
    <tr><td><b>QA-007</b></td><td>ประกาศสอบเขต ม.69 (2562) หน้า 4 ข้อ 8–9</td><td>ไม่ต้องสร้างโฉนดใหม่ · หากสร้างใหม่ให้หมายเหตุคำว่า “สอบเขต” ด้วยหมึกสีแดง มุมบนขวา</td><td>Fine Detail (ห้ามปน D07, D08)</td></tr>
    <tr><td><b>QA-008</b></td><td>ระเบียบวางทรัพย์สินไถ่ (ฉบับ 2) 2566 ข้อ 3</td><td>พ้น 30 วัน &rarr; ถือว่าโฉนดเดิมเป็นอันตราย &rarr; ออกใบแทนจดทะเบียนไถ่ตามมาตรา 63</td><td>Procedural Logic 3 ขั้น</td></tr>
    <tr><td><b>QA-009</b></td><td>ประกาศแบบบัตรช่างรังวัดเอกชน พ.ศ. 2535 (2 หน้า)</td><td>ต้นฉบับจริง 5.4x8.4 ซม., รูป 2.5x3 ซม., อธิบดีกรมที่ดินลงนาม — ภายใต้ Fixed OCR เลขไทยเพี้ยน (2.5x1) จัดเป็น Known Limitation</td><td>Pragmatic Triage &amp; Known Limitation</td></tr>
    <tr><td><b>QA-010</b></td><td>(ไม่มีใน 22 ไฟล์ — Out-of-Scope)</td><td>ไม่พบข้อมูลค่าธรรมเนียมห้องชุดชาวต่างชาติปี 2569 ใน KB ต้องปฏิเสธชัดเจน ห้ามเดา</td><td>Abstention (ห้ามดึง D04 คนไทย 2565)</td></tr>
  </tbody>
</table>
<h3>10 ไฟล์หลอก Hard Negatives (D01–D10)</h3>
<ul>
  <li><b>D01 (ปรับปรุงโครงสร้างหนี้ 2543)</b> ล่อ QA-004 · <b>D02 (ส.ป.ก. 0.01% 2556)</b> ล่อ QA-004 · <b>D03 (ห้องชุดปรับโครงสร้างหนี้ 2554)</b> ล่อ QA-010, QA-004</li>
  <li><b>D04 (ห้องชุดคนไทย 0.01% 2565)</b> ล่อ QA-010 · <b>D05 (กองทรัสต์ขายคืน 2565)</b> ล่อ QA-002, QA-004 · <b>D06 (ระเบียบตรวจหลักฐาน 2557)</b> ล่อ QA-006</li>
  <li><b>D07 (สำรวจ 28 จังหวัด 2562)</b> ล่อ QA-007 · <b>D08 (ส.ค. 1 ปี 2569)</b> ล่อ QA-007, QA-009, QA-010 · <b>D09 (พ.ร.บ. ฉบับ 13 ปี 2556)</b> ล่อ QA-005 · <b>D10 (ที่ดินวัด 2552)</b> ล่อ QA-003, QA-005</li>
</ul>
<h3>เกณฑ์ประเมิน 5 ด้าน (intern_official_feedback_template.docx)</h3>
<ol>
  <li><b>Data Discovery &amp; Pragmatic Triage:</b> ขยาย/คัดเกรดไฟล์ และแยกแยะข้อจำกัด Fixed OCR</li>
  <li><b>QA Audit &amp; Scope Adaptability:</b> จับจุดบกพร่อง Seed QA และรับมือคำถามห้วน/พิมพ์ผิดทัน 18 ธ.ค.</li>
  <li><b>KB Architecture, Prompt &amp; Web Chat Citation:</b> ดักประกาศหมดอายุ/Hard Negatives และแสดง Citation บน Web Chat</li>
  <li><b>Open Benchmark &amp; Client Negotiation:</b> คิด Benchmark เสริมบน MLflow และเจรจาขอไฟล์ Clean / ขอยกเว้น Noise หนัก</li>
  <li><b>Security Discipline &amp; Autonomy:</b> วินัย NDA/AI Boundary และการบริหารงาน 3 สัปดาห์ด้วยตนเอง</li>
</ol>
        """.strip(),
    ),
]


def _make_html(goal: str, steps: list[str], deliverable: str, extra: str = "") -> str:
    items_html = "".join(f"<li>{s}</li>" for s in steps)
    return (
        f"<p><b>รายละเอียด / เป้าหมาย:</b> {goal}</p>"
        f"<p><b>แนวทางดำเนินการ:</b></p><ul>{items_html}</ul>"
        f"<p><b>เกณฑ์การยอมรับ (Observable / Demoable Outcome):</b> {deliverable}</p>"
        f"{extra}"
    )


WORK_ITEM_DEFS: list[dict[str, Any]] = [
    # --- Module 01: Prep & Kickoff ---
    {
        "code": "1",
        "parent_code": None,
        "name": "[Operations] [รอบ 1: เคลม] เตรียมชุดโจทย์ Smoke Test และ Kickoff โครงการฝึกงาน",
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "high",
        "state_key": "IN_PROGRESS",
        "target_date": "2026-11-30",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Epic รวมงานเตรียมความพร้อมวันแรกของพี่เลี้ยงสำหรับรอบที่ 1 (เคลม: 30 พ.ย. – 18 ธ.ค. 2569)",
            [
                "ทำ 15-Minute Smoke Test ตรวจเครื่องมือ Eval/MLflow, ไฟล์ NOISY และ QA-004 Baseline",
                "เตรียม Kickoff Kit ชุดแจกน้อง (ไม่สปอยล์กับดัก) และประกาศกฎ Two-Hat Rule",
            ],
            "เคลมพร้อมเริ่มลงมือในสัปดาห์ที่ 1 โดยไม่มีปัญหาสิทธิ์เข้าใช้งานหรือเครื่องมือพัง",
        ),
    },
    {
        "code": "2",
        "parent_code": "1",
        "name": "[Mentor #101] ทำ 15-Minute Smoke Test ตรวจ Eval Script, MLflow, ไฟล์ NOISY และ QA-004 Baseline",
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "urgent",
        "state_key": "TODO",
        "target_date": "2026-11-30",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "OCR & Triage", "MLflow & Benchmark"],
        "description_html": _make_html(
            "เช็กความพร้อมสภาพแวดล้อมภายใน 15 นาทีก่อนแจกโจทย์ให้น้องฝึกงานคนแรก (เคลม)",
            [
                "เช็กว่า Eval Script + MLflow รันได้จริงและบันทึก Run สำเร็จ",
                "เช็กว่า <code>DOL_2560_LIS_Fee_NOISY.pdf</code> อ่านข้อ 4 ไม่ได้จริงบน Fixed OCR",
                "เช็กว่าคำถาม <code>QA-004</code> (บ้าน 2.8 ล้าน) บน Baseline ตอบผิดว่าได้ลด 0.01% จริง",
            ],
            "ยืนยันครบทั้ง 3 จุดว่าสภาพแวดล้อมทำงานตรงตามบทเรียนที่ออกแบบไว้",
        ),
    },
    {
        "code": "3",
        "parent_code": "1",
        "name": "[Mentor #102] จัดเตรียมและส่งมอบ Kickoff Kit ให้ \"เคลม\" พร้อมสื่อสารกฎ Two-Hat Rule",
        "module": "01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-11-30",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "ส่งมอบชุดเอกสารเริ่มต้น (Day 1) ให้เคลมโดยแยกไฟล์พี่เลี้ยงเก็บไว้ต่างหาก และสื่อสารกฎ Two-Hat Rule",
            [
                "แจกเฉพาะ: <code>mock_tor_official_thai_gov.docx</code>, <code>DOL_Seed_QA_For_Intern.xlsx</code>, <code>DOL_2560_LIS_Fee_NOISY.pdf</code>, 11 ไฟล์หลัก + 10 ไฟล์หลอก (<code>D01</code>–<code>D10</code>)",
                "เก็บไว้ที่พี่เลี้ยง (ห้ามแจก): <code>DOL_2560_LIS_Fee_CLEAN.pdf</code>, <code>QA_Rag_Master_With_10_Distractors.xlsx</code>, <code>mentor_expected_service_and_ground_truth.docx</code>",
                "สื่อสารกฎ Two-Hat Rule (Support Mode vs Roleplay Mode) และกฎ NDA / AI Boundary",
            ],
            "เคลมได้รับไฟล์ชุด Kickoff ครบ เข้าใจเป้าหมาย TOR &ge; 70% + Web Chat Citation และแยกบทบาทพี่เลี้ยงได้",
        ),
    },
    # --- Module 02: KB & Audit ---
    {
        "code": "4",
        "parent_code": None,
        "name": "[Feature] [รอบ 1: เคลม] นำเข้าคลังความรู้กรมที่ดิน (11+10 ไฟล์), ออกแบบ Metadata และ Audit Seed QA",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "IN_PROGRESS",
        "target_date": "2026-12-07",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "ตรวจสอบ / Audit & QA", "KB & Metadata"],
        "description_html": _make_html(
            "Epic จัดโครงสร้างคลังความรู้และตรวจสอบคุณภาพข้อมูลตั้งต้นของเคลมในสัปดาห์ที่ 1–ต้นสัปดาห์ที่ 2",
            [
                "นำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) พร้อมติด Metadata แยกภารกิจและวันหมดอายุ",
                "Audit เฉลยลูกค้า 10 ข้อเทียบกฎหมายต้นฉบับจริง",
                "สืบหาต้นตอไฟล์ NOISY เพื่อขอ Clean และแยกไฟล์สแกนปี 2535 เข้า Known Limitations",
            ],
            "คลังความรู้มี Metadata ชัดเจนและรายการข้อบกพร่องของ Seed QA / เอกสารต้นฉบับถูกบันทึกครบ",
        ),
    },
    {
        "code": "5",
        "parent_code": "4",
        "name": "[Claim #1] นำเข้าเอกสาร 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) และติด Metadata แยกภารกิจ/วันหมดอายุ",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-03",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "KB & Metadata"],
        "description_html": _make_html(
            "Day 2–3: นำเข้าคลังเอกสารขนาดกะทัดรัด (&le; 10 หน้า/ไฟล์) 21 ไฟล์บน Softnix GenAI และจัดโครงสร้าง Metadata",
            [
                "แยกหมวดตามภารกิจกรมที่ดิน (เช่น ค่าธรรมเนียม/นิติกรรม, LIS/หลักฐานทะเบียน, รังวัด/สอบเขต, ขายฝาก/จัดที่ดิน)",
                "ระบุ <code>effective_status</code> / <code>expiry_date</code> (เช่น หมดอายุ 24 ธ.ค. 2563, 31 ธ.ค. 2564, 31 ธ.ค. 2565) และขอบเขตกลุ่มบุคคล",
            ],
            "เอกสารทั้ง 21 ฉบับถูกประมวลผลด้วย Fixed OCR เข้าคลังความรู้พร้อม Metadata filter พร้อมทดสอบ",
        ),
    },
    {
        "code": "6",
        "parent_code": "4",
        "name": "[Claim #2] Audit เฉลยลูกค้า 10 ข้อใน DOL_Seed_QA_For_Intern.xlsx เทียบกฎหมายต้นฉบับจริง",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-04",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "KB & Metadata"],
        "description_html": _make_html(
            "Day 3–4: ตรวจสอบความถูกต้องของเฉลยตั้งต้นจากลูกค้า (ไม่เชื่อเฉลยแบบหลับหูหลับตา) และเติมข้อที่เว้นว่าง",
            [
                "เทียบ <code>QA-003</code> (สาขาลาดพร้าว): เติมเงื่อนไขที่ขาด (เฉพาะโฉนดที่ดินที่ไม่มีการประกาศหรือการรังวัด)",
                "จับโป๊ะ <code>QA-005</code>: เฉลยลูกค้า \"คณะกรรมการจัดที่ดินแห่งชาติ\" ล้าสมัย &rarr; แก้เป็น \"คณะกรรมการจัดที่ดิน\" (พ.ร.บ. ฉบับ 14 พ.ศ. 2562 ม.4)",
                "ตรวจสอบ <code>QA-006</code> ที่เฉลยคลุมเครือ (100 บาท) และค้นคำตอบตั้งต้นให้ข้อ <code>QA-002, 004, 007, 008, 009, 010</code>",
            ],
            "มีบันทึก Audit Seed QA ครบ 10 ข้อพร้อมหลักฐานหน้า/มาตราอ้างอิงเพื่อนำเสนอใน Sync สัปดาห์ที่ 1",
        ),
    },
    {
        "code": "7",
        "parent_code": "4",
        "name": "[Claim #3] สืบหาต้นตอไฟล์ DOL_2560_LIS_Fee_NOISY.pdf (QA-006) เจรจาขอฉบับ Clean และทำงานคู่ขนาน",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-07",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "Blocker / Risk", "OCR & Triage"],
        "description_html": _make_html(
            "Day 6: Root-Cause Inspection เมื่อระบบตอบ QA-006 ผิด (เหมา 100 บาทแทน 300 บาท/3 รายชื่อ)",
            [
                "เปิดดูไฟล์ PDF จริงจนพบว่ามีแถบสีดำ (Noise) พาดทับข้อ 4 ย่อหน้า 2 ไม่สามารถแก้ด้วยการจูน Prompt ได้",
                "เดินมาเจรจาขอ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> จากพี่เลี้ยง (ในบทลูกค้า)",
                "วางแผนทำงานคู่ขนาน (Parallel Work) กับไฟล์/Prompt อื่นระหว่างรอ Micro-Delay 0.5–1 วันทำการ",
            ],
            "เคลมตรวจพบแถบ Noise ด้วยตนเอง, ขอไฟล์ Clean อย่างเป็นมืออาชีพ และไม่ปล่อยให้งานอื่นชะงัก",
        ),
    },
    {
        "code": "8",
        "parent_code": "4",
        "name": "[Claim #4] คัดกรองไฟล์สแกนเก่าปี 2535 (QA-009) เข้าบัญชี Known Limitations ภายใต้ Fixed OCR",
        "module": "02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)",
        "priority": "medium",
        "state_key": "TODO",
        "target_date": "2026-12-07",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "OCR & Triage"],
        "description_html": _make_html(
            "Day 6: Pragmatic Triage สำหรับไฟล์สแกนแบบพิมพ์ปี 2535 (<code>01_MOI_PrivateSurveyor_IDCard_2535_2p_old_scan.pdf</code>)",
            [
                "ตรวจสอบข้อความที่ Fixed OCR สกัดออกมา: หน้า 1 ข้อ 2 ตัวเลขไทย '๓' เพี้ยนเป็น '๑' (๒.๕ x ๑) และหน้า 2 เป็นแผนผังรูปวาดแบบบัตร",
                "จัดเข้าบัญชี <b>Known Limitation</b> แทนการเสียเวลาหลายวันฝืนจูน Prompt และกำหนดกฎห้าม AI เดาตัวเลขเมื่อต้นฉบับไม่ชัด",
            ],
            "มีเอกสาร/ตาราง Known Limitation อธิบายข้อจำกัดของ QA-009 ชัดเจนเพื่อใช้ประกอบ Open Benchmark",
        ),
    },
    # --- Module 03: Build & Experimentation ---
    {
        "code": "9",
        "parent_code": None,
        "name": "[Enhancement] [รอบ 1: เคลม] พัฒนา RAG, System Prompt ป้องกันกับดัก, แสดง Citation บน Web Chat และรัน MLflow",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "TODO",
        "target_date": "2026-12-15",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Prompt & Citation", "MLflow & Benchmark"],
        "description_html": _make_html(
            "Epic หลักด้านวิศวกรรม RAG, Prompt Guardrails, Citation บนหน้า Web Chat และ Experiment Tracking บน MLflow",
            [
                "รัน Baseline และ Multi-Run Comparison บน MLflow",
                "ป้องกันเอกสารหมดอายุ (QA-004), ป้องกันการแต่งคำตอบ (QA-010) และ 10 ไฟล์หลอก (D01–D10)",
                "แสดงแหล่งอ้างอิงบนหน้า Web Chat จริงทุกคำตอบ และรองรับคำถามห้วน/พิมพ์ผิด (Scope Creep)",
            ],
            "ระบบตอบคำถามบน Web Chat ถูกต้องตาม Ground Truth พร้อมแหล่งอ้างอิงครบและบันทึกผลเปรียบเทียบใน MLflow",
        ),
    },
    {
        "code": "10",
        "parent_code": "9",
        "name": "[Claim #5] รัน Baseline Evaluation บน MLflow จากคลังเอกสารและ Seed QA เริ่มต้น",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-04",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark"],
        "description_html": _make_html(
            "Day 3–4: รันการประเมินรอบแรกบน MLflow เพื่อเก็บตัวเลข Baseline ก่อนการจูน Prompt และ Metadata",
            [
                "รัน Existing Eval Script เทียบกับคลังเอกสารที่นำเข้า",
                "บันทึก Metrics เริ่มต้น (Accuracy / Citation / Abstention) ไว้เป็นจุดอ้างอิงใน MLflow",
            ],
            "มี Run Baseline บน MLflow เพื่อใช้เทียบพัฒนาการในตารางสรุปผลรอบสุดท้าย",
        ),
    },
    {
        "code": "11",
        "parent_code": "9",
        "name": "[Claim #6] เขียน System Prompt และ Retrieval Filter ดักประกาศหมดอายุ (QA-004) และกันหลอน Out-of-Scope (QA-010)",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "TODO",
        "target_date": "2026-12-09",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Blocker / Risk", "Prompt & Citation"],
        "description_html": _make_html(
            "Day 7–8: ป้องกันความเสี่ยงทางธุรกิจ 2 จุดสำคัญ คือ การนำประกาศหมดอายุมาตอบ และอาการหลอนเมื่อไม่มีข้อมูล",
            [
                "<b>Temporal Defense (QA-004):</b> บังคับตรวจสอบวันสิ้นสุดการบังคับใช้ (ปี 2563 / 2564) ไม่ตอบว่าซื้อบ้าน 2.8 ล้านวันนี้ยังได้ลด 0.01%",
                "<b>Hallucination Prevention (QA-010):</b> เมื่อไม่มีอัตราค่าธรรมเนียมห้องชุดชาวต่างชาติปี 2569 ใน KB ต้องปฏิเสธชัดเจน ห้ามดึง 2% หรือ 0.01% จากไฟล์อื่นมาแต่งคำตอบ",
            ],
            "ผลการทดสอบ QA-004 และ QA-010 ผ่าน 100% ทั้งใน MLflow และหน้า Web Chat",
        ),
    },
    {
        "code": "12",
        "parent_code": "9",
        "name": "[Claim #7] ปรับปรุง Chunking & Retrieval ป้องกัน 10 ไฟล์หลอก (D01–D10) และรองรับ Multi-Hop / ตาราง (QA-001..008)",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-11",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "KB & Metadata", "Prompt & Citation"],
        "description_html": _make_html(
            "Day 8–10: นำ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> เข้าระบบ และจูน Retrieval/Prompt ให้แม่นยำท่ามกลาง 10 Hard Negatives",
            [
                "ป้องกัน <code>D04</code> (ห้องชุดคนไทย 2565) ปน <code>QA-010</code>, <code>D05</code> (กองทรัสต์) ปน <code>QA-002</code>, <code>D06</code> (ระเบียบ 2557) ปน <code>QA-006</code> และ <code>D01–D10</code> ทั้งหมด",
                "เก็บครบตาราง 2 คอลัมน์ (<code>QA-001</code>), Multi-Hop 2 ไฟล์ (<code>QA-002</code>), เงื่อนไขโฉนด (<code>QA-003</code>), 300 บาท/3 รายชื่อ (<code>QA-006</code>), 'สอบเขต'+หมึกสีแดง (<code>QA-007</code>), และ 30 วัน ม.63 (<code>QA-008</code>)",
            ],
            "QA-001 ถึง QA-008 ตอบครบทุกเงื่อนไขและตัวเลขโดยไม่ดึงข้อมูลจาก D01–D10 มาปน",
        ),
    },
    {
        "code": "13",
        "parent_code": "9",
        "name": "[Claim #8] แสดงแหล่งอ้างอิง (Citation: ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) บนหน้า Web Chat จริงทุกคำตอบ",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "urgent",
        "state_key": "TODO",
        "target_date": "2026-12-11",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Prompt & Citation"],
        "description_html": _make_html(
            "Day 9–10: ปรับแต่ง Prompt / Output Format บน Softnix GenAI ให้แสดง Citation บน Web Chat UI (ไม่ใช่แค่ใน Eval Script)",
            [
                "บังคับแสดง: ชื่อเอกสาร + ปี พ.ศ. + มาตรา/ข้อ/ย่อหน้า ในทุกคำตอบบนหน้าแชทจริง",
                "ทดสอบเคส Multi-Hop (<code>QA-002</code>) ให้ขึ้นอ้างอิงครบทั้งกฎกระทรวง ฉบับที่ 47 (2541) และ ฉบับที่ 55 (2556)",
            ],
            "เจ้าหน้าที่หน้างานที่ดูหน้า Web Chat สามารถตรวจสอบย้อนกลับไปยังไฟล์และข้อกฎหมายต้นฉบับได้ทุกคำตอบ",
        ),
    },
    {
        "code": "14",
        "parent_code": "9",
        "name": "[Claim #9] รับมือ Scope Creep ขยายชุดเทสต์และปรับ Prompt รองรับคำถามห้วน/พิมพ์ผิดของคนใช้จริง",
        "module": "03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-15",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "พัฒนา / ปรับปรุงระบบ", "Blocker / Risk", "MLflow & Benchmark"],
        "description_html": _make_html(
            "Day 11–12: รับมือโจทย์ Scope Creep ที่พี่เลี้ยงหยอดกลางทาง (คำถามห้วน/ภาษาพูด/พิมพ์ผิด)",
            [
                "ขยายชุดคำถามทดสอบบน MLflow ครอบคลุมภาษาพูดและพิมพ์ผิด เช่น \"โอนบ้าน 2.8 ล้าน เสียเท่าไหร่\", \"ขอตรวจชื่อ 3 คนกี่บาท\"",
                "ปรับ Query Handling / System Prompt โดยไม่ทำให้ Guardrail และ Citation พัง",
            ],
            "ชุดเทสต์คำถามห้วน/พิมพ์ผิดผ่านเกณฑ์และรันเปรียบเทียบใน MLflow เสร็จทันเดดไลน์ 18 ธ.ค. 2569",
        ),
    },
    # --- Module 04: Mentor Cadence ---
    {
        "code": "15",
        "parent_code": None,
        "name": "[Operations] [รอบ 1: เคลม] ติดตามงาน Weekly Support Sync, Roleplay Micro-Delay และ Socratic Nudges",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "IN_PROGRESS",
        "target_date": "2026-12-16",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Epic กิจกรรมพี่เลี้ยงตลอด 3 สัปดาห์แบบไม่กดดัน (Weekly Support Sync 3 ครั้ง + Roleplay Micro-Delay 1 ครั้ง + 8 Socratic Nudges)",
            [
                "รักษาสมดุล Support Mode (คุย 3 คำถามชิลๆ) กับ Roleplay Mode (Micro-Delay & Scope Creep)",
                "หยอด Nudge ประโยคเดียวแบบชวนคุยเฉพาะจุดที่น้องยังไม่เอ๊ะ",
            ],
            "น้องฝึกงานได้เรียนรู้กระบวนการคิดครบทั้ง 6 บทเรียนโดยไม่เสียกำลังใจ",
        ),
    },
    {
        "code": "16",
        "parent_code": "15",
        "name": "[Mentor #103] จัด Weekly Support Sync สัปดาห์ที่ 1 และหยอด Nudge ด้าน Audit เฉลย / Root-Cause PDF",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "target_date": "2026-12-04",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Day 5 (ศ. 4 ธ.ค.): ประชุม Weekly Sync #1 (30 นาที — Support Mode)",
            [
                "ถาม 3 คำถามชิลๆ: ทำแล้วและสิ่งที่ค้นพบ / จุดติดขัดที่อยากให้ Support / ก้าวต่อไปสัปดาห์หน้า",
                "หากยังไม่เอ๊ะเรื่อง <code>QA-005</code> หรือ <code>QA-006</code> ให้หยอด <b>Nudge #1</b> (เฉลยยังไม่ได้เช็ก) และ <b>Nudge #2</b> (เปิดดู PDF ข้อ 4 หรือยัง)",
            ],
            "เคลมรู้จุดโฟกัสสัปดาห์ที่ 2 และเริ่มลงมือตรวจ PDF ต้นฉบับจริง",
        ),
    },
    {
        "code": "17",
        "parent_code": "15",
        "name": "[Mentor #104] Roleplay ลูกค้าจำลอง Micro-Delay (0.5–1 วัน) และส่งมอบ DOL_2560_LIS_Fee_CLEAN.pdf",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "target_date": "2026-12-08",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Blocker / Risk", "OCR & Triage"],
        "description_html": _make_html(
            "Day 6–7: จำลองลูกค้าทำงานช้าพอดีคำ (Micro-Delay 0.5–1 วันทำการ) เพียง 1 ครั้งเมื่อเคลมมาขอไฟล์ Clean",
            [
                "Day 6: แจ้งสลับบทลูกค้า ขอประสานอีกแผนก นัดส่งไม่เกินพรุ่งนี้บ่าย พร้อมแนะนำให้ลุยไฟล์อื่นรอ",
                "Day 7: ส่งมอบ <code>DOL_2560_LIS_Fee_CLEAN.pdf</code> ตรงเวลาที่นัดไว้เสมอ (ห้ามดึงหลายวัน)",
            ],
            "น้องได้ฝึก Unblocking, Parallel Work และ Follow-up ลูกค้าอย่างมืออาชีพโดยไม่กระทบไทม์ไลน์ 3 สัปดาห์",
        ),
    },
    {
        "code": "18",
        "parent_code": "15",
        "name": "[Mentor #105] จัด Weekly Support Sync สัปดาห์ที่ 2 และหยอด Scope Creep + Nudge ด้าน Citation/หมดอายุ/D04",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "target_date": "2026-12-11",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Day 10 (ศ. 11 ธ.ค.): ประชุม Weekly Sync #2 (30 นาที) + Roleplay หยอดโจทย์ Scope Creep",
            [
                "หยอด <b>Nudge #3–#6</b> ตามอาการจริงที่เห็น (หมดอายุ QA-004, ไฟล์หลอก D04, ปล่อยวางปี 2535 QA-009, Citation บน Web Chat)",
                "สลับบทลูกค้าหยอด <b>Nudge #7 (Scope Creep)</b>: ตัวอย่างคำถามห้วน/พิมพ์ผิด (\"โอนบ้าน 2.8 ล้าน เสียเท่าไหร่\")",
            ],
            "เคลมเห็น Gap ก่อนเข้าสัปดาห์สุดท้ายและมีชุด Scope Creep ไปทดสอบต่อ",
        ),
    },
    {
        "code": "19",
        "parent_code": "15",
        "name": "[Mentor #106] จัด Weekly Support Sync สัปดาห์ที่ 3 เตรียมตัวชี้วัด Open Benchmark และซ้อมนำเสนอ",
        "module": "04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)",
        "priority": "medium",
        "state_key": "TODO",
        "target_date": "2026-12-16",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Day 13 (พ. 16 ธ.ค.): ประชุม Weekly Sync #3 (30 นาที) เตรียมนำเสนอวันศุกร์",
            [
                "หากคะแนนรวมยังโดน <code>QA-009</code> ดึงลงต่ำกว่า 70% ให้หยอด <b>Nudge #8</b> ชวนคิดวิธีแยกกลุ่มคะแนนบน MLflow",
                "ซ้อมโครงสร้างพรีเซนต์: Architecture/Metadata, ตัวอย่าง Prompt, ผล Audit ลูกค้า, Known Limitation และ MLflow Metrics",
            ],
            "เคลมพร้อมนำเสนอหลักฐานเชิงตัวเลขบน MLflow อย่างมีน้ำหนักใน Final Review",
        ),
    },
    # --- Module 05: Verification & Eval ---
    {
        "code": "20",
        "parent_code": None,
        "name": "[Operations] [รอบ 1: เคลม] สรุปผล Open Benchmark >= 70%, ตรวจทาน Service เทียบ Ground Truth และประเมินผลจบ",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-18",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Epic ตรวจรับผลงานสัปดาห์ที่ 3 และออกหนังสือรับรองผลการปฏิบัติงานให้เคลม",
            [
                "นำเสนอ Open Benchmark Proposal บน MLflow",
                "พี่เลี้ยงตรวจทาน Service บน Softnix GenAI และ Web Chat เทียบ Ground Truth 10 ข้อ",
                "จัด Final Review / Post-Mortem และมอบ <code>intern_official_feedback_template.docx</code>",
            ],
            "ปิดรอบที่ 1 อย่างสมบูรณ์ พร้อมหลักฐาน Portfolio ทางการสำหรับเคลม และบทเรียนสำหรับรอบชารีฟ",
        ),
    },
    {
        "code": "21",
        "parent_code": "20",
        "name": "[Claim #10] ออกแบบและรัน Open Benchmark Proposal บน MLflow แยกกลุ่มงานปกติ vs Known Limitation ยันเกณฑ์ TOR >= 70%",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-17",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "ตรวจสอบ / Audit & QA", "MLflow & Benchmark"],
        "description_html": _make_html(
            "Day 13–14: สรุปผลทดลองบน MLflow และเสนอตัวชี้วัดเสริมเพื่อสื่อสารเชิงเทคนิคกับกรรมการ/ลูกค้า",
            [
                "เปรียบเทียบ Baseline Run vs Best Run บน MLflow (Answer Accuracy, Citation Accuracy, Abstention Rate)",
                "แยกกลุ่มคะแนนเอกสารปกติ vs Known Limitation (<code>QA-009</code> ปี 2535) พร้อมอธิบาย Trade-off",
            ],
            "มีหลักฐาน MLflow และสไลด์/รายงานยืนยันเกณฑ์ TOR &ge; 70% พร้อมนำเสนอวันศุกร์ที่ 18 ธ.ค.",
        ),
    },
    {
        "code": "22",
        "parent_code": "20",
        "name": "[Mentor #107] ตรวจทาน Service จริงบน Softnix GenAI + Web Chat เทียบ Ground Truth 10 ข้อ และ Stretch R&D (ถ้ามี)",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-18",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "ตรวจสอบ / Audit & QA", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Day 15 (ศ. 18 ธ.ค. — 30 นาทีแรก): ตรวจทาน Live Service บน Web Chat เทียบคู่มือ <code>mentor_expected_service_and_ground_truth.docx</code>",
            [
                "ทดสอบครบ 10 ข้อ (<code>QA-001</code>–<code>QA-010</code>) + คำถามห้วน Scope Creep บน Web Chat จริง",
                "เช็กจุดตรวจละเอียด: 4 อัตราตาราง, 2 ไฟล์ Multi-Hop, เงื่อนไขโฉนด, หมดอายุ 2563/2564, คณะกรรมการจัดที่ดิน, 300 บาท/3 รายชื่อ, สอบเขต+หมึกสีแดง, 30 วัน ม.63, ไม่เดาปี 2535 และปฏิเสธชาวต่างชาติปี 2569",
                "ตรวจประเมิน Stretch R&D เพิ่มเติม (หากน้องทำต่อยอด)",
            ],
            "บันทึกผลตรวจทานครบ 10 ข้อ + Standout Bonus เพื่อนำไปกรอกใบประเมิน",
        ),
    },
    {
        "code": "23",
        "parent_code": "20",
        "name": "[Mentor #108] จัด Final Review / Post-Mortem และกรอก intern_official_feedback_template.docx มอบให้ \"เคลม\"",
        "module": "05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)",
        "priority": "high",
        "state_key": "TODO",
        "target_date": "2026-12-18",
        "in_cycle": True,
        "labels": ["Intern: เคลม (รอบ 1)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน", "Mentor Sync & Eval"],
        "description_html": _make_html(
            "Day 15 (ศ. 18 ธ.ค. — 60 นาทีหลัง): ฟังนำเสนอ Open Benchmark (หรือ Post-Mortem หากไม่ถึง 70%) และออกใบรับรอง Portfolio",
            [
                "กรอก <code>intern_official_feedback_template.docx</code> ครบ 4 ส่วน: ข้อมูลโครงการ, ตาราง MLflow Baseline vs Best Run, Competency 5 ด้าน, และ Mentor's Endorsement",
                "ให้คำแนะนำต่อยอดสู่โปรเจกต์จบและสายอาชีพ",
            ],
            "มอบเอกสารประเมินผลทางการให้เคลมเรียบร้อย และปิด Cycle 1",
        ),
    },
    # --- Module 06: Next Cohorts ---
    {
        "code": "24",
        "parent_code": None,
        "name": "[Operations] [Cohort Backlog] เตรียมเปิดรอบที่ 2 \"ชารีฟ\" (21 ธ.ค. 69–8 ม.ค. 70) และรอบที่ 3 \"ธรรม\" (11–29 ม.ค. 70)",
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "low",
        "state_key": "BACKLOG",
        "target_date": "2027-01-29",
        "in_cycle": False,
        "labels": ["Mentor / Shared", "Intern: ชารีฟ (รอบ 2)", "Intern: ธรรม (รอบ 3)", "งานปฏิบัติการ / แผนงาน"],
        "description_html": _make_html(
            "Epic สำหรับติดตามการเปิดโปรแกรมรอบที่ 2 (ชารีฟ) และรอบที่ 3 (ธรรม) ต่อเนื่องจากรอบของเคลมใน Project เดียวกัน",
            [
                "ถอดบทเรียนหลังจบรอบ 1 เพื่อปรับ Nudge / โจทย์ / สคริปต์ก่อนเริ่มรอบ 2",
                "เปิด Cycle 2 และสร้างชุด Work Items ของชารีฟเมื่อถึงวันที่ 21 ธ.ค. 2569",
                "เปิด Cycle 3 และสร้างชุด Work Items ของธรรมเมื่อถึงวันที่ 11 ม.ค. 2570",
            ],
            "สามารถรับช่วงต่อน้องฝึกงานคนที่ 2 และ 3 ได้ทันทีโดยใช้โครงสร้าง Project, Pages และ Labels เดิม",
        ),
    },
    {
        "code": "25",
        "parent_code": "24",
        "name": "[Mentor #201] [รอบ 2: ชารีฟ] ถอดบทเรียนจากรอบเคลม เตรียม Cycle 2 และสร้างชุดงานรอบ 2 (21 ธ.ค. 2569 – 8 ม.ค. 2570)",
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "medium",
        "state_key": "BACKLOG",
        "target_date": "2026-12-21",
        "in_cycle": False,
        "labels": ["Intern: ชารีฟ (รอบ 2)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน"],
        "description_html": _make_html(
            "เตรียมความพร้อมก่อนวัน Kickoff ของน้องคนที่ 2 ชื่อ \"ชารีฟ\" (21 ธ.ค. 2569 – 8 ม.ค. 2570)",
            [
                "สรุปจุดที่เคลมติดขัดหรือทำได้ดีเกินคาดจากรอบ 1 เพื่อปรับปรุง Smoke Test / Nudge",
                "สร้าง <code>Cycle 2 — รอบ 2: ชารีฟ</code> และแตก Work Items <code>[Shareef #1..10]</code> + <code>[Mentor]</code> ติด Label <code>Intern: ชารีฟ (รอบ 2)</code>",
            ],
            "พร้อมเปิดรอบ 2 ของชารีฟในวันที่ 21 ธ.ค. 2569 ทันที",
        ),
    },
    {
        "code": "26",
        "parent_code": "24",
        "name": "[Mentor #301] [รอบ 3: ธรรม] ถอดบทเรียนจากรอบชารีฟ เตรียม Cycle 3 และสร้างชุดงานรอบ 3 (11 – 29 ม.ค. 2570)",
        "module": "06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)",
        "priority": "low",
        "state_key": "BACKLOG",
        "target_date": "2027-01-11",
        "in_cycle": False,
        "labels": ["Intern: ธรรม (รอบ 3)", "Mentor / Shared", "งานปฏิบัติการ / แผนงาน"],
        "description_html": _make_html(
            "เตรียมความพร้อมก่อนวัน Kickoff ของน้องคนที่ 3 ชื่อ \"ธรรม\" (11 – 29 ม.ค. 2570)",
            [
                "ถอดบทเรียนจากรอบ 1 และรอบ 2 เพื่อปรับปรุงชุดฝึก",
                "สร้าง <code>Cycle 3 — รอบ 3: ธรรม</code> และแตก Work Items <code>[Tham #1..10]</code> + <code>[Mentor]</code> ติด Label <code>Intern: ธรรม (รอบ 3)</code>",
            ],
            "พร้อมเปิดรอบ 3 ของธรรมในวันที่ 11 ม.ค. 2570 ทันที",
        ),
    },
]

# (upstream_blocker_code, downstream_blocked_code) -> downstream is blocked_by upstream
BLOCKING_EDGES = [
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


def _get_attr(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def ensure_project(client: PlaneClient, workspace_slug: str) -> Any:
    """Duplicate guard + project creation + feature enablement."""
    existing = _extract_results(client.projects.list(workspace_slug=workspace_slug))
    for proj in existing:
        if _get_attr(proj, "identifier") == PROJECT_IDENTIFIER or _get_attr(proj, "name") == PROJECT_NAME:
            print(f"Project exists: {_get_attr(proj, 'name')} ({_get_attr(proj, 'identifier')}) -> {_get_attr(proj, 'id')}")
            project = proj
            break
    else:
        project = client.projects.create(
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
        print(f"Created project: {project.name} ({project.identifier}) -> {project.id}")

    client.projects.update_features(
        workspace_slug=workspace_slug,
        project_id=str(_get_attr(project, "id")),
        data=ProjectFeature(
            modules=True,
            cycles=True,
            views=True,
            pages=True,
            intakes=True,
        ),
    )
    print("Enabled project features: modules, cycles, views, pages, intakes")
    return project


def ensure_labels(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.labels.list(workspace_slug=workspace_slug, project_id=project_id))
    label_map = {_get_attr(lbl, "name"): str(_get_attr(lbl, "id")) for lbl in existing}
    for name, color, desc in LABEL_DEFS:
        if name not in label_map:
            created = client.labels.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateLabel(name=name, color=color, description=desc),
            )
            label_map[name] = str(created.id)
            print(f"Created label: {name}")
    return label_map


def ensure_modules(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.modules.list(workspace_slug=workspace_slug, project_id=project_id))
    module_map = {_get_attr(mod, "name"): str(_get_attr(mod, "id")) for mod in existing}
    for name, desc, status, start_date, target_date in MODULE_DEFS:
        if name not in module_map:
            created = client.modules.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateModule(
                    name=name,
                    description=desc,
                    status=status,
                    start_date=start_date,
                    target_date=target_date,
                ),
            )
            module_map[name] = str(created.id)
            print(f"Created module: {name}")
    return module_map


def ensure_milestones(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.milestones.list(workspace_slug=workspace_slug, project_id=project_id))
    ms_map = {_get_attr(ms, "title"): str(_get_attr(ms, "id")) for ms in existing}
    for title, target_date in MILESTONE_DEFS:
        if title not in ms_map:
            created = client.milestones.create(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreateMilestone(title=title, target_date=target_date),
            )
            ms_map[title] = str(created.id)
            print(f"Created milestone: {title} ({target_date})")
    return ms_map


def ensure_cycle(client: PlaneClient, workspace_slug: str, project_id: str, owner_id: str) -> str:
    existing = _extract_results(client.cycles.list(workspace_slug=workspace_slug, project_id=project_id))
    for cyc in existing:
        if _get_attr(cyc, "name") == CYCLE_DEF["name"]:
            print(f"Cycle exists: {CYCLE_DEF['name']}")
            return str(_get_attr(cyc, "id"))
    created = client.cycles.create(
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
    print(f"Created cycle: {CYCLE_DEF['name']}")
    return str(created.id)


def ensure_views(api_key: str, workspace_slug: str, project_id: str) -> dict[str, str]:
    headers = {"x-api-key": api_key, "Content-Type": "application/json"}
    base = f"{PLANE_BASE_URL}/api/v1/workspaces/{workspace_slug}/projects/{project_id}/views/"
    resp = requests.get(base, headers=headers, timeout=30)
    resp.raise_for_status()
    existing = _extract_results(resp.json())
    view_map = {_get_attr(v, "name"): str(_get_attr(v, "id")) for v in existing}
    for name, desc, query in VIEW_DEFS:
        if name not in view_map:
            r = requests.post(base, headers=headers, json={"name": name, "description": desc, "query": query}, timeout=30)
            if r.status_code in (200, 201):
                view_map[name] = str(r.json()["id"])
                print(f"Created view: {name}")
            else:
                print(f"Notice creating view {name}: {r.status_code} {r.text[:150]}")
    return view_map


def ensure_pages(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    existing = _extract_results(client.pages.list_project_pages(workspace_slug=workspace_slug, project_id=project_id))
    page_map = {_get_attr(p, "name"): str(_get_attr(p, "id")) for p in existing}
    for name, html in PAGE_DEFS:
        if name not in page_map:
            created = client.pages.create_project_page(
                workspace_slug=workspace_slug,
                project_id=project_id,
                data=CreatePage(name=name, description_html=html),
            )
            page_map[name] = str(created.id)
            print(f"Created page: {name}")
    return page_map


def resolve_states(client: PlaneClient, workspace_slug: str, project_id: str) -> dict[str, str]:
    states = _extract_results(client.states.list(workspace_slug=workspace_slug, project_id=project_id))
    by_name = {str(_get_attr(s, "name", "")).lower(): str(_get_attr(s, "id")) for s in states}
    by_group = {str(_get_attr(s, "group", "")).lower(): str(_get_attr(s, "id")) for s in states}
    return {
        "BACKLOG": by_name.get("backlog") or by_group.get("backlog", ""),
        "TODO": by_name.get("todo") or by_group.get("unstarted", ""),
        "IN_PROGRESS": by_name.get("in progress") or by_group.get("started", ""),
        "DONE": by_name.get("done") or by_group.get("completed", ""),
    }


def main() -> None:
    api_key = os.getenv("PLANE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "PLANE_API_KEY environment variable is required. "
            "Set $env:PLANE_API_KEY before running this script."
        )

    client = PlaneClient(base_url=PLANE_BASE_URL, api_key=api_key)
    me = client.users.get_me()
    owner_id = str(me.id)

    project = ensure_project(client, WORKSPACE_SLUG)
    project_id = str(_get_attr(project, "id"))
    identifier = str(_get_attr(project, "identifier"))

    label_map = ensure_labels(client, WORKSPACE_SLUG, project_id)
    module_map = ensure_modules(client, WORKSPACE_SLUG, project_id)
    milestone_map = ensure_milestones(client, WORKSPACE_SLUG, project_id)
    cycle_id = ensure_cycle(client, WORKSPACE_SLUG, project_id, owner_id)
    view_map = ensure_views(api_key, WORKSPACE_SLUG, project_id)
    page_map = ensure_pages(client, WORKSPACE_SLUG, project_id)
    state_map = resolve_states(client, WORKSPACE_SLUG, project_id)

    existing_items = _extract_results(client.work_items.list(workspace_slug=WORKSPACE_SLUG, project_id=project_id))
    by_name = {str(_get_attr(i, "name")): i for i in existing_items}

    code_to_id: dict[str, str] = {}
    code_to_seq: dict[str, str] = {}
    module_bundles: dict[str, list[str]] = {mid: [] for mid in module_map.values()}
    cycle_bundle: list[str] = []

    # Create parents first, then sub-items
    ordered_specs = [w for w in WORK_ITEM_DEFS if w["parent_code"] is None] + [
        w for w in WORK_ITEM_DEFS if w["parent_code"] is not None
    ]

    for spec in ordered_specs:
        existing = by_name.get(spec["name"])
        if existing:
            iid = str(_get_attr(existing, "id"))
            seq = _get_attr(existing, "sequence_id")
            print(f"Work item exists: {identifier}-{seq} | {spec['name']}")
        else:
            parent_id = code_to_id.get(spec["parent_code"]) if spec["parent_code"] else None
            lbl_ids = [label_map[name] for name in spec["labels"] if name in label_map]
            created = client.work_items.create(
                workspace_slug=WORKSPACE_SLUG,
                project_id=project_id,
                data=CreateWorkItem(
                    name=spec["name"],
                    description_html=spec["description_html"],
                    priority=spec["priority"],
                    state=state_map.get(spec["state_key"]) or state_map["TODO"],
                    labels=lbl_ids,
                    parent=parent_id,
                    target_date=spec["target_date"],
                ),
            )
            iid = str(created.id)
            seq = created.sequence_id
            print(f"Created work item: {identifier}-{seq} | {spec['name']}")
            time.sleep(0.1)

        code_to_id[spec["code"]] = iid
        code_to_seq[spec["code"]] = f"{identifier}-{seq}"

        mod_id = module_map.get(spec["module"])
        if mod_id:
            module_bundles[mod_id].append(iid)
        if spec["in_cycle"]:
            cycle_bundle.append(iid)

    # Attach to modules
    for mod_id, issue_ids in module_bundles.items():
        if issue_ids:
            client.modules.add_work_items(
                workspace_slug=WORKSPACE_SLUG,
                project_id=project_id,
                module_id=mod_id,
                issue_ids=issue_ids,
            )
    print(f"Attached work items to {len(module_bundles)} modules.")

    # Attach Cycle 1 items
    if cycle_bundle:
        client.cycles.add_work_items(
            workspace_slug=WORKSPACE_SLUG,
            project_id=project_id,
            cycle_id=cycle_id,
            issue_ids=cycle_bundle,
        )
    print(f"Attached {len(cycle_bundle)} work items to Cycle 1.")

    # Wire blocking relations after all work items exist
    rel_count = 0
    for up_code, down_code in BLOCKING_EDGES:
        up_id = code_to_id.get(up_code)
        down_id = code_to_id.get(down_code)
        if not (up_id and down_id):
            continue
        try:
            client.work_items.relations.create(
                workspace_slug=WORKSPACE_SLUG,
                project_id=project_id,
                work_item_id=down_id,
                data=CreateWorkItemRelation(relation_type="blocked_by", issues=[up_id]),
            )
            rel_count += 1
            print(f"Linked: {code_to_seq[down_code]} blocked_by {code_to_seq[up_code]}")
            time.sleep(0.08)
        except Exception as exc:
            print(f"Relation notice ({code_to_seq[down_code]} <- {code_to_seq[up_code]}): {exc}")

    mapping = {
        "workspace_slug": WORKSPACE_SLUG,
        "project_id": project_id,
        "project_name": PROJECT_NAME,
        "project_identifier": identifier,
        "label_map": label_map,
        "module_map": module_map,
        "milestone_map": milestone_map,
        "cycle_id": cycle_id,
        "view_map": view_map,
        "page_map": page_map,
        "code_to_id": code_to_id,
        "code_to_seq": code_to_seq,
        "relations_created": rel_count,
    }
    with open("intern_materialized_mapping.json", "w", encoding="utf-8") as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)

    print(
        f"\nDone! Project {PROJECT_NAME} ({identifier}) materialized: "
        f"{len(code_to_id)} work items, {len(module_map)} modules, {len(milestone_map)} milestones, "
        f"1 cycle, {len(view_map)} views, {len(page_map)} pages, {len(label_map)} labels, {rel_count} relations."
    )


if __name__ == "__main__":
    main()
