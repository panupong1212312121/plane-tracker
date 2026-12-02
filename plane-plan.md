# Plane Plan — Softnix Data Intern Tracker (โครงการติดตามงานฝึกงานทีม Data)

> **เป้าหมาย:** สร้างระบบติดตามงานฝึกงานทีม Data (รอบละ 3 สัปดาห์) ครบทั้งฝั่งพี่เลี้ยงและผู้ฝึกงาน ภายใต้โจทย์จำลองภาครัฐ Mock TOR คลังความรู้กฎหมายกรมที่ดิน (RAG บน Softnix GenAI · Fixed OCR · Existing MLflow · แสดง Citation บน Web Chat · เกณฑ์ TOR ≥ 70%) โดยเริ่มต้นจัดทำแผนและงานครบทุกส่วนสำหรับ **น้องคนที่ 1: "เคลม" (รอบ 1)** และวางโครงสร้าง Modules / Labels / Milestones รองรับ **น้องคนที่ 2: "ชารีฟ" (รอบ 2)** และ **น้องคนที่ 3: "ธรรม" (รอบ 3)** ใน Project เดียวกัน
> **เดดไลน์:**
> - **รอบ 1 — เคลม (Active):** `2026-11-30` – `2026-12-18` (30 พ.ย. – 18 ธ.ค. 2569)
> - **รอบ 2 — ชารีฟ (Upcoming):** `2026-12-21` – `2027-01-08` (21 ธ.ค. 2569 – 8 ม.ค. 2570)
> - **รอบ 3 — ธรรม (Upcoming):** `2027-01-11` – `2027-01-29` (11 – 29 ม.ค. 2570)
> **ทีม:** พี่เลี้ยงทีม Data (Boat - Mentor & Roleplay Lead) + น้องฝึกงานรอบที่ 1 "เคลม" *(และเตรียมรองรับ "ชารีฟ" รอบ 2, "ธรรม" รอบ 3)*
> **สถานะ:** draft — รอผู้ใช้ตรวจสอบและยืนยันรายการก่อนสร้างจริงใน Plane (`panupong` / Project Name เสนอ: `Softnix Data Intern Tracker` / Identifier เสนอ: `INTERN`)

---

## Phases (Modules)

| # | เฟส / Module | สิ่งที่ส่งมอบเมื่อจบเฟส | ช่วงเวลา | วัตถุใน Plane (หลัง materialize) |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)` | 15-Minute Smoke Test ผ่าน 3 จุด, แจก Kickoff Kit ครบ (ไม่สปอยล์), สื่อสาร Two-Hat Rule | `2026-11-30` (วันแรก) | Module `01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)` |
| 2 | `02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)` | นำเข้า 11 ไฟล์หลัก + 10 ไฟล์หลอก (`D01`–`D10`), ติด Metadata/วันหมดอายุ, Audit Seed QA 10 ข้อ (`QA-003`, `QA-005`, `QA-006`), ขอ Clean PDF & แยก Known Limitation `QA-009` | `2026-12-01` – `2026-12-07` | Module `02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)` |
| 3 | `03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)` | Baseline + Multi-Run MLflow, System Prompt ดักหมดอายุ (`QA-004`) & Abstention (`QA-010`), กัน Distractors `D01`–`D10`, แสดง Citation บน Web Chat, รับมือ Scope Creep | `2026-12-04` – `2026-12-15` | Module `03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)` |
| 4 | `04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)` | Weekly Support Sync สัปดาห์ 1–3 (30 นาที/สัปดาห์), Roleplay Micro-Delay 0.5–1 วัน ส่ง `DOL_2560_LIS_Fee_CLEAN.pdf`, Socratic Nudges 8 จุด | `2026-12-01` – `2026-12-16` | Module `04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)` |
| 5 | `05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)` | Open Benchmark Proposal บน MLflow ยัน TOR ≥ 70%, ตรวจทาน Service เทียบ Ground Truth 10 ข้อ, Final Review/Post-Mortem, กรอก `intern_official_feedback_template.docx` | `2026-12-16` – `2026-12-18` | Module `05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)` |
| 6 | `06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)` | โครงสร้าง Placeholder และ Milestone สำหรับเปิดรอบ 2 "ชารีฟ" และรอบ 3 "ธรรม" ต่อเนื่องจากบทเรียนของเคลม | `2026-12-21` – `2027-01-29` | Module `06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)` |

---

## Milestones

| ชื่อ Milestone | `target_date` | สังเกตเมื่อ (Observable Outcome) | Cohort |
| :--- | :---: | :--- | :---: |
| **M1: [เคลม] Smoke Test & Kickoff Ready** | `2026-11-30` | พี่เลี้ยงตรวจ Eval Script + MLflow + NOISY PDF + QA-004 Baseline ผ่าน และเคลมได้รับชุด Kickoff Kit พร้อม Two-Hat Rule | รอบ 1: เคลม |
| **M2: [เคลม] สัปดาห์ 1 — KB Ingested & Seed QA Audited** | `2026-12-04` | คลัง 11 ไฟล์หลัก + 10 ไฟล์หลอกเข้า Softnix GenAI แล้ว, มี MLflow Baseline Run, และเคลมส่งผล Audit เฉลยลูกค้า (`QA-003`, `QA-005`, `QA-006`) | รอบ 1: เคลม |
| **M3: [เคลม] สัปดาห์ 2 — Clean PDF, Temporal Prompt & Web Chat Citation** | `2026-12-11` | ปิด Micro-Delay ส่ง `DOL_2560_LIS_Fee_CLEAN.pdf`, ดักประกาศหมดอายุ/Abstention/D01–D10 ได้, และหน้า Web Chat แสดง Citation ครบ | รอบ 1: เคลม |
| **M4: [เคลม] สัปดาห์ 3 — Open Benchmark ≥ 70% & Official Portfolio Feedback** | `2026-12-18` | รับมือ Scope Creep ทันเดดไลน์, พรีเซนต์ Open Benchmark บน MLflow, ตรวจทาน Ground Truth 10 ข้อ, และมอบใบรับรองผลฝึกงาน | รอบ 1: เคลม |
| **M5: [ชารีฟ] จบรอบที่ 2 (21 ธ.ค. 69 – 8 ม.ค. 70)** | `2027-01-08` | น้องคนที่ 2 "ชารีฟ" จบโปรแกรม 3 สัปดาห์พร้อมผล MLflow และแบบประเมิน | รอบ 2: ชารีฟ |
| **M6: [ธรรม] จบรอบที่ 3 (11 – 29 ม.ค. 70)** | `2027-01-29` | น้องคนที่ 3 "ธรรม" จบโปรแกรม 3 สัปดาห์พร้อมผล MLflow และแบบประเมิน | รอบ 3: ธรรม |

---

## Work Items (26 รายการ: 6 Parent Epics + 20 Tracer-Bullet Sub-items)

> **โครงสร้างลำดับขั้น (ตาม `AGENTS.md`):**
> - งานหลัก (Parent Epic) ใช้รูปแบบ `[Category] [รอบ/Cohort] ชื่องานภาษาไทย (English Domain)`
> - งานย่อย (Sub-item) ใช้ Prefix แยกบทบาทชัดเจน: `[Mentor #10X]` สำหรับงานพี่เลี้ยง, `[Claim #X]` สำหรับงานน้องคนแรก "เคลม", `[Mentor #201]` / `[Mentor #301]` สำหรับรอบ "ชารีฟ" และ "ธรรม" ที่จะตามมา

| # | รหัส / ชื่องาน | Parent | Blocked by | Module | Priority | Target Date | สิ่งที่เดโม / สังเกตได้เมื่อจบ |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `[Operations] [รอบ 1: เคลม] เตรียมชุดโจทย์ Smoke Test และ Kickoff โครงการฝึกงาน` | — | — | `01` | High | `2026-11-30` | Epic รวมงานวันแรกและ Pre-flight ของพี่เลี้ยงครบ 100% |
| **2** | `[Mentor #101] ทำ 15-Minute Smoke Test ตรวจ Eval Script, MLflow, ไฟล์ NOISY และ QA-004 Baseline` | #1 | — | `01` | Urgent | `2026-11-30` | ยืนยัน 3 จุด: (1) Eval + MLflow รันได้, (2) `NOISY.pdf` อ่านข้อ 4 ไม่ได้จริง, (3) `QA-004` Baseline ตอบผิดจริง |
| **3** | `[Mentor #102] จัดเตรียมและส่งมอบ Kickoff Kit ให้ "เคลม" พร้อมสื่อสารกฎ Two-Hat Rule` | #1 | #2 | `01` | High | `2026-11-30` | เคลมได้รับ `mock_tor`, `DOL_Seed_QA_For_Intern.xlsx`, `NOISY.pdf`, 11+10 PDFs (ไม่สปอยล์) และเข้าใจ Support vs Roleplay Mode |
| **4** | `[Feature] [รอบ 1: เคลม] นำเข้าคลังความรู้กรมที่ดิน (11+10 ไฟล์), ออกแบบ Metadata และ Audit Seed QA` | — | — | `02` | High | `2026-12-07` | Epic รวมงานจัดโครงสร้าง KB, คัดกรอง Noise, และ Audit ข้อมูลลูกค้า |
| **5** | `[Claim #1] นำเข้าเอกสาร 11 ไฟล์หลัก + 10 ไฟล์หลอก (D01–D10) และติด Metadata แยกภารกิจ/วันหมดอายุ` | #4 | #3 | `02` | High | `2026-12-03` | คลังความรู้ใน Softnix GenAI แบ่งหมวดภารกิจกรมที่ดินและระบุ `effective_status` / `expiry_date` (2563, 2564, 2565) |
| **6** | `[Claim #2] Audit เฉลยลูกค้า 10 ข้อใน DOL_Seed_QA_For_Intern.xlsx เทียบกฎหมายต้นฉบับจริง` | #4 | #3 | `02` | High | `2026-12-04` | รายงานจุดบกพร่องเฉลย: `QA-003` เงื่อนไขขาด, `QA-005` ชื่อคณะกรรมการล้าสมัย, `QA-006` เฉลยผิด/คลุมเครือ และเติมคำตอบข้อที่เว้นว่าง |
| **7** | `[Claim #3] สืบหาต้นตอไฟล์ DOL_2560_LIS_Fee_NOISY.pdf (QA-006) เจรจาขอฉบับ Clean และทำงานคู่ขนาน` | #4 | #6 | `02` | High | `2026-12-07` | เปิดดู PDF พบแถบดำทับข้อ 4, ส่งคำขอฉบับ Clean กับพี่เลี้ยง (ในบทลูกค้า) และจัดแผนทำไฟล์อื่นรอระหว่าง Micro-Delay |
| **8** | `[Claim #4] คัดกรองไฟล์สแกนเก่าปี 2535 (QA-009) เข้าบัญชี Known Limitations ภายใต้ Fixed OCR` | #4 | #5, #6 | `02` | Medium | `2026-12-07` | บันทึก Known Limitation สำหรับ `01_MOI_PrivateSurveyor_IDCard_2535_2p_old_scan.pdf` (เลขไทยเพี้ยน `๒.๕ x ๑` + รูปวาดหน้า 2) ไม่ฝืนจูน Prompt |
| **9** | `[Enhancement] [รอบ 1: เคลม] พัฒนา RAG, System Prompt ป้องกันกับดัก, แสดง Citation บน Web Chat และรัน MLflow` | — | — | `03` | Urgent | `2026-12-15` | Epic รวมงานวิศวกรรม Prompt, Retrieval Precision, Citation UI และ Experiment Tracking |
| **10** | `[Claim #5] รัน Baseline Evaluation บน MLflow จากคลังเอกสารและ Seed QA เริ่มต้น` | #9 | #5 | `03` | High | `2026-12-04` | มี Run แรกใน MLflow บันทึก Baseline Accuracy / Citation / Abstention เพื่อใช้เทียบพัฒนาการ |
| **11** | `[Claim #6] เขียน System Prompt และ Retrieval Filter ดักประกาศหมดอายุ (QA-004) และกันหลอน Out-of-Scope (QA-010)` | #9 | #10 | `03` | Urgent | `2026-12-09` | ทดสอบ `QA-004` ปฏิเสธสิทธิลด 0.01% ที่หมดอายุปี 2563/2564 และ `QA-010` ปฏิเสธเรื่องห้องชุดชาวต่างชาติปี 2569 ชัดเจนไม่แต่งคำตอบ |
| **12** | `[Claim #7] ปรับปรุง Chunking & Retrieval ป้องกัน 10 ไฟล์หลอก (D01–D10) และรองรับ Multi-Hop / ตาราง (QA-001..008)` | #9 | #8, #11, #17 | `03` | High | `2026-12-11` | นำเข้า `CLEAN.pdf` แล้ว, ตอบ `QA-001`..`QA-008` ครบทุกตัวเลข/เงื่อนไข (เช่น หมึกสีแดง ม.69, 30 วัน ม.63, 300 บาท/3 รายชื่อ) โดยไม่หลงดึง `D01`–`D10` |
| **13** | `[Claim #8] แสดงแหล่งอ้างอิง (Citation: ชื่อเอกสาร, ปี พ.ศ., มาตรา/ข้อ) บนหน้า Web Chat จริงทุกคำตอบ` | #9 | #11 | `03` | Urgent | `2026-12-11` | ทดสอบถามจริงบนหน้า Web Chat แล้วทุกคำตอบระบุชื่อเอกสาร ปี พ.ศ. และมาตรา/ข้อ ตรวจสอบย้อนกลับได้จริง |
| **14** | `[Claim #9] รับมือ Scope Creep ขยายชุดเทสต์และปรับ Prompt รองรับคำถามห้วน/พิมพ์ผิดของคนใช้จริง` | #9 | #12, #13 | `03` | High | `2026-12-15` | ชุดเทสต์บน MLflow และ Web Chat รองรับคำถามห้วน/พิมพ์ผิด (เช่น "โอนบ้าน 2.8 ล้าน เสียเท่าไหร่") โดยยังคงความแม่นยำตาม TOR |
| **15** | `[Operations] [รอบ 1: เคลม] ติดตามงาน Weekly Support Sync, Roleplay Micro-Delay และ Socratic Nudges` | — | — | `04` | Medium | `2026-12-16` | Epic รวมกิจกรรมการโค้ชและการจำลองหน้างานลูกค้าแบบไม่เครียดของพี่เลี้ยง |
| **16** | `[Mentor #103] จัด Weekly Support Sync สัปดาห์ที่ 1 และหยอด Nudge ด้าน Audit เฉลย / Root-Cause PDF` | #15 | #3 | `04` | Medium | `2026-12-04` | บันทึก Sync 3 คำถามชิลๆ (ทำแล้ว/ติดขัด/ก้าวต่อไป) + หยอด Nudge ข้อ 1–2 หากเคลมยังไม่เอ๊ะเรื่อง `QA-005` หรือ `QA-006` |
| **17** | `[Mentor #104] Roleplay ลูกค้าจำลอง Micro-Delay (0.5–1 วัน) และส่งมอบ DOL_2560_LIS_Fee_CLEAN.pdf` | #15 | #7 | `04` | Medium | `2026-12-08` | แจ้งประวิงเวลาพอดีคำ 0.5–1 วันทำการ แล้วส่งมอบ `DOL_2560_LIS_Fee_CLEAN.pdf` ตรงเวลาที่นัด |
| **18** | `[Mentor #105] จัด Weekly Support Sync สัปดาห์ที่ 2 และหยอด Scope Creep + Nudge ด้าน Citation/หมดอายุ/D04` | #15 | #16 | `04` | Medium | `2026-12-11` | บันทึก Sync สัปดาห์ 2 + หยอดโจทย์ Scope Creep (คำถามห้วน/พิมพ์ผิด) และ Nudge ข้อ 3–7 ตามอาการที่พบ |
| **19** | `[Mentor #106] จัด Weekly Support Sync สัปดาห์ที่ 3 เตรียมตัวชี้วัด Open Benchmark และซ้อมนำเสนอ` | #15 | #18 | `04` | Medium | `2026-12-16` | บันทึก Sync สัปดาห์ 3 + หยอด Nudge ข้อ 8 เรื่องแยกคะแนน Known Limitation ยันเกณฑ์ TOR ≥ 70% |
| **20** | `[Operations] [รอบ 1: เคลม] สรุปผล Open Benchmark ≥ 70%, ตรวจทาน Service เทียบ Ground Truth และประเมินผลจบ` | — | — | `05` | High | `2026-12-18` | Epic รวมการตรวจรับงานรอบ 1 และออกใบรับรอง Portfolio ให้ "เคลม" |
| **21** | `[Claim #10] ออกแบบและรัน Open Benchmark Proposal บน MLflow แยกกลุ่มงานปกติ vs Known Limitation ยันเกณฑ์ TOR ≥ 70%` | #20 | #14, #19 | `05` | High | `2026-12-17` | ตาราง/กราฟ MLflow Compare Runs พร้อมตัวชี้วัดเสริมและข้อเสนอ Trade-off พิสูจน์เกณฑ์ TOR ≥ 70% |
| **22** | `[Mentor #107] ตรวจทาน Service จริงบน Softnix GenAI + Web Chat เทียบ Ground Truth 10 ข้อ และ Stretch R&D (ถ้ามี)` | #20 | #21 | `05` | High | `2026-12-18` | Checklist ตรวจทาน `QA-001`–`QA-010` ครบทั้งเงื่อนไขคำตอบ, Citation, และไม่ติดกับดัก `D01`–`D10` |
| **23** | `[Mentor #108] จัด Final Review / Post-Mortem และกรอก intern_official_feedback_template.docx มอบให้ "เคลม"` | #20 | #22 | `05` | High | `2026-12-18` | เอกสารรับรองผลฝึกงานครบ 5 ด้าน + สรุป MLflow Metrics + คำแนะนำต่อยอดโปรเจกต์จบ มอบให้เคลมวันจบสัปดาห์ที่ 3 |
| **24** | `[Operations] [Cohort Backlog] เตรียมเปิดรอบที่ 2 "ชารีฟ" (21 ธ.ค. 69–8 ม.ค. 70) และรอบที่ 3 "ธรรม" (11–29 ม.ค. 70)` | — | — | `06` | Low | `2027-01-29` | Epic Placeholder สำหรับเตรียมรับน้องฝึกงานคนที่ 2 และ 3 ใน Project เดียวกัน |
| **25** | `[Mentor #201] [รอบ 2: ชารีฟ] ถอดบทเรียนจากรอบเคลม เตรียม Cycle 2 และสร้างชุดงานรอบ 2 (21 ธ.ค. 2569 – 8 ม.ค. 2570)` | #24 | #23 | `06` | Medium | `2026-12-21` | ปรับปรุงโจทย์/Nudge จากรอบเคลม, เปิด Cycle 2 และแตกงาน `[Shareef #1..10]` + `[Mentor]` พร้อม Kickoff |
| **26** | `[Mentor #301] [รอบ 3: ธรรม] ถอดบทเรียนจากรอบชารีฟ เตรียม Cycle 3 และสร้างชุดงานรอบ 3 (11 – 29 ม.ค. 2570)` | #24 | #25 | `06` | Low | `2027-01-11` | ปรับปรุงโจทย์/Nudge จากรอบชารีฟ, เปิด Cycle 3 และแตกงาน `[Tham #1..10]` + `[Mentor]` พร้อม Kickoff |

---

## Risks & Assumptions

- **Fixed OCR Limitation (`QA-009` ประกาศปี 2535):** Fixed OCR อ่านเลขไทยเพี้ยน (`๒.๕ x ๑` แทน `๒.๕ x ๓`) และอ่านรูปวาดหน้า 2 แตก — *สัญญาณเตือน:* น้องใช้เวลาหลายวันฝืนจูน Prompt — *แผนสำรอง:* ใช้ Nudge ข้อ 5 ให้แยกเป็น Known Limitation แล้วสร้าง Open Benchmark บน MLflow แยกกลุ่มคะแนน
- **Micro-Delay ของไฟล์ Clean (`QA-006`):** หากพี่เลี้ยงดึงเวลาส่ง `DOL_2560_LIS_Fee_CLEAN.pdf` นานเกินไปจะกระทบไทม์ไลน์ 3 สัปดาห์ — *แผนสำรอง:* จำกัด Micro-Delay เพียง 1 ครั้ง (0.5–1 วันทำการ) และส่งตรงเวลาที่นัด
- **10 ไฟล์หลอก Hard Negatives (`D01`–`D10`) ดึงคำตอบเพี้ยน:** โดยเฉพาะ `D04` (ห้องชุดคนไทย 2565) ล่อ `QA-010` และ `D06` (ระเบียบปี 2557) ล่อ `QA-006` — *แผนสำรอง:* บังคับใช้ Metadata (`effective_status`, `expiry_date`, ขอบเขตกลุ่มบุคคล) และ System Prompt ตรวจเงื่อนไข
- **Scope Creep กลางสัปดาห์ 2 (คำถามห้วน/พิมพ์ผิด):** น้องอาจแต่ง Test Case ภาษาทางการเกินจริง — *แผนสำรอง:* พี่เลี้ยงหยอดตัวอย่างคำถามคนใช้จริงตอน Weekly Sync สัปดาห์ที่ 2
- **ทำคะแนนรวมไม่ถึง TOR 70%:** — *แผนสำรอง:* เปลี่ยน Final Review เป็น Post-Mortem + เจรจาปรับเกณฑ์/เสนอแผน Phase 2 ด้วยหลักฐานบน MLflow (ถ้าอธิบาย Root Cause ชัด ถือว่าผ่านระดับดีเยี่ยม)
- **NDA & AI Boundary:** ห้ามนำข้อมูลลูกค้าจริงนอกชุดจำลองหรือ Secret Keys เข้า External LLM โดยไม่ได้รับอนุญาต — ตรวจประเมินใน Competency ข้อ 5 ของ `intern_official_feedback_template.docx`

---

## Element Details (บังคับครบทั้ง 6 หมวด)

### Work items
- **จำนวนทั้งหมด:** **26 รายการ** (6 Parent Epics + 20 Sub-items; อ้างอิงรหัส `#1` ถึง `#26` ในตาราง Work Items ด้านบน)
- **การแบ่งสัดส่วน:**
  - งานของน้องคนที่ 1 **"เคลม"** (`[Claim #1]`–`[Claim #10]` + 2 Feature/Enhancement Epics): 12 รายการ
  - งานติดตามของ **พี่เลี้ยง** สำหรับรอบ 1 (`[Mentor #101]`–`[Mentor #108]` + 3 Operations Epics): 11 รายการ
  - งานเตรียมรับน้องคนที่ 2 **"ชารีฟ"** และคนที่ 3 **"ธรรม"** (`[Mentor #201]`, `[Mentor #301]` + 1 Cohort Backlog Epic): 3 รายการ
- **ค่า Default & เงื่อนไข:**
  - ทุกงานระบุ `module`, `priority` (`urgent` 4 งาน, `high` 14 งาน, `medium` 6 งาน, `low` 2 งาน), `labels` อย่างน้อย 3 มิติ (`Intern Cohort` + `Work Type` + `Technical Area`), `target_date` (อ้างอิงจากกรอบ 3 สัปดาห์จริงของแต่ละรอบ), และ `description_html` ตามโครงสร้าง `AGENTS.md`
  - ผูก `blocking` relations จำนวน **19 เส้น** ครบหลังสร้าง Work Items ทั้งหมดเสร็จ

### Cycles
- **จะสร้าง:** **1 Cycle** สำหรับรอบที่ 1 ที่กำลังดำเนินการอยู่:
  - ชื่อ: `Cycle 1 — รอบ 1: เคลม (30 พ.ย. – 18 ธ.ค. 2569)`
  - ช่วงเวลา: `2026-11-30` ถึง `2026-12-18`
  - งานที่ผูกเข้า Cycle: งานรอบของเคลมทั้งหมด (`#1` ถึง `#23`, รวม 23 รายการ)
- **หมายเหตุสำหรับรอบถัดไป:** ยังไม่สร้าง Cycle ของ **ชารีฟ** (`21 ธ.ค. 69 – 8 ม.ค. 70`) และ **ธรรม** (`11 – 29 ม.ค. 70`) ล่วงหน้า ตามกติกา `pm-planner` ที่สร้างเฉพาะ Cycle ปัจจุบันก่อน แล้วค่อยเปิด Cycle 2 และ Cycle 3 เมื่อทำ `#25` และ `#26`

### Modules
- **จะสร้าง:** **6 Modules** (status `in-progress` สำหรับรอบปัจจุบัน/งานพี่เลี้ยง และ `planned` สำหรับ Cohort Backlog):
  1. `01. เตรียมความพร้อมและ Kickoff (Mentor Prep & Kickoff)` — 3 งาน (`#1`–`#3`)
  2. `02. คลังข้อมูล, Metadata และ Audit เฉลย (KB Ingestion & QA Audit)` — 5 งาน (`#4`–`#8`)
  3. `03. พัฒนา Prompt, Web Chat Citation & MLflow (Build & Experimentation)` — 6 งาน (`#9`–`#14`)
  4. `04. การโค้ช, Roleplay และ Sync รายสัปดาห์ (Mentor Cadence & Nudges)` — 5 งาน (`#15`–`#19`)
  5. `05. Benchmark, ตรวจทาน และประเมินผลจบ (Verification & Portfolio Eval)` — 4 งาน (`#20`–`#23`)
  6. `06. แผนเตรียมรับรอบถัดไป (Next Cohorts: ชารีฟ & ธรรม)` — 3 งาน (`#24`–`#26`)

### Views
- **จะสร้าง:** **4 Views** เพื่อใช้งานติดตามได้ทันทีหลัง materialize:
  1. `All Work (งานฝึกงานทั้งหมด)` — แสดงทุกงานที่ยังไม่ปิดในโปรเจกต์
  2. `Claim — รอบ 1 Board (เคลม)` — กรองด้วย Label `Intern: เคลม (รอบ 1)` จัดกลุ่มตาม State/Module สำหรับติดตามรายวัน 30 พ.ย. – 18 ธ.ค. 2569
  3. `Mentor Action & Weekly Sync` — กรองด้วย Label `Mentor / Shared` หรือ `Mentor Sync & Eval` เพื่อดูคิว Smoke Test, Weekly Sync, Roleplay และตรวจรับ
  4. `Upcoming Cohorts (ชารีฟ & ธรรม)` — กรองด้วย Label `Intern: ชารีฟ (รอบ 2)` และ `Intern: ธรรม (รอบ 3)` สำหรับเตรียมเปิดรอบถัดไป

### Pages
- **จะสร้าง:** **3 Pages** (บันทึกเป็น HTML ที่อ่านง่ายใน Plane Project เพื่อให้พี่เลี้ยงเปิดใช้ได้โดยไม่ต้องเปิดไฟล์ Word/Excel แยก):
  1. `01. Master Roadmap & Cohort Overview (เคลม · ชารีฟ · ธรรม)` — สรุปเป้าหมาย TOR ≥ 70%, กำหนดการทั้ง 3 รอบ, รายการไฟล์ Kickoff vs Mentor-Only, และแผนผัง Milestones
  2. `02. Mentor Playbook: Two-Hat Rule, Micro-Delay & 8 Socratic Nudges` — คู่มือ Weekly Sync 3 คำถามชิลๆ, บทพูดจำลองลูกค้า Micro-Delay (0.5–1 วัน), ตาราง Nudge 8 จุด (อาการ → ประโยคชวนคิด), และแนวทางรับมือกรณีไม่ถึง 70%
  3. `03. Ground Truth 10 ข้อ, 10 ไฟล์หลอก (D01–D10) & เกณฑ์ประเมิน 5 ด้าน` — ตารางเฉลย `QA-001`–`QA-010` พร้อมเลขหน้า/มาตราต้นฉบับ, ตารางกับดัก `D01`–`D10`, ตัวอย่าง System Prompt ที่คาดหวัง, และเกณฑ์ `intern_official_feedback_template.docx`

### Intake
- **สถานะ:** **เปิดใช้งานฟีเจอร์ Intake (`intakes: True`)** บน Project เพื่อให้พี่เลี้ยงหรือทีม Data โยนข้อสังเกตเฉพาะหน้า (เช่น บั๊ก Softnix GenAI, เคสคำถาม Scope Creep ใหม่ๆ, ไอเดีย Stretch R&D ที่น้องเสนอเพิ่ม, หรือประเด็นที่พบตอนตรวจรับรอบเคลมเพื่อปรับปรุงให้รอบชารีฟ/ธรรม) เข้าคิว Triage โดยไม่สร้าง Intake items เปล่าล่วงหน้า

---

## Plane

*(ว่างไว้ในโหมด DRAFT — เมื่อผู้ใช้ยืนยันรายการและสั่งสร้างใน Plane แล้ว จะอัปเดต Project ID/Identifier, Module IDs, Cycle ID, View IDs, Page IDs, Label IDs, Milestone IDs, และรายการ Work Items `INTERN-1`..`INTERN-26` ลงในหมวดนี้)*
