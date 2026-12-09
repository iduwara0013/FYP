# Template Distillation: CHAPTERS_1,2,3_THESIS.docx

## Source and intended output

- Source reference: `C:\Users\ASUS\Downloads\CHAPTERS_1,2,3_THESIS.docx`
- Source SHA-256: `2727B8DF966E13FEEF77E4ECD20615568E157E9FA2227ACE7340566458F0D2E5`
- Source is read-only and must remain unchanged.
- Output: `D:\Final year\FYP\docs\AgriLanka_Thesis_Chapters_1_2_3.docx`
- Scope: English-language Chapters 1-3 for the AgriLanka project, using the source as a structural and visual reference.

## Page system

- Paper: A4 portrait, 8.27 x 11.69 inches.
- Margins: 1 inch on all sides.
- One continuous document section unless a landscape figure becomes essential; prefer portrait figures.
- No visible header or footer, matching the reference.
- Page numbering is omitted because the supplied chapters-only reference also omits visible folios.

## Typography and hierarchy

- Primary font: Cambria.
- Body: 12 pt, black, fully justified, approximately 1.15 line spacing, modest paragraph spacing after.
- Chapter labels: bold uppercase, 14 pt, left aligned (`CHAPTER 01`, `CHAPTER 02`, `CHAPTER 03`).
- Chapter titles: bold, 14 pt, left aligned, followed by a small space.
- Level-1 numbered headings: bold, 12 pt, left aligned (for example, `1.1 Background of the Study`).
- Level-2 numbered headings: bold, 12 pt, left aligned (for example, `3.4.1 Data Sources`).
- Headings stay with the following paragraph and do not end a page alone.
- Captions: Cambria 10 pt, centered, sequential by chapter (`Figure 3.1`, `Table 2.1`).

## Content structure

- Chapter 1: Introduction, background, problem statement, research gap, aim, objectives, research questions, significance, scope, limitations, chapter organization.
- Chapter 2: Literature Review, Sri Lankan agricultural context, digital agriculture, yield prediction, price forecasting, supply-demand coordination, farmer-buyer platforms, weather and market data, bilingual/mobile usability, comparative analysis, research gap, conceptual framework, chapter summary, references used in Chapters 1-2.
- Chapter 3: Methodology, Design Science Research and Agile approach, requirements and evidence, data sources, data preparation, two-stage XGBoost modelling, deterministic recommendation scoring, architecture, Firestore design, interface and localization, testing and evaluation, ethics/security, limitations, chapter summary.

## Tables and figures

- Tables span the available text width, use thin dark borders, a light gray header fill, bold header text, and 9-10 pt Cambria where density requires it.
- Figures are centered and sized within the text area; preserve aspect ratio and use high-resolution source assets.
- Use the supplied screenshots as implementation evidence and the supplied diagrams as conceptual design evidence.
- Where a supplied diagram conflicts with the current repository, label it as an earlier conceptual model and explain the implemented architecture in the surrounding text.
- Prefer the current architecture image, use-case diagram, activity diagram, class diagram, sequence diagram, ER diagram, and a compact screenshot plate. Avoid filling the thesis with redundant screenshots.

## Academic and evidence rules

- Use IEEE-style numbered citations and a numbered reference list.
- Use peer-reviewed or official sources for academic and national-context claims.
- Treat repository files, code, screenshots, and diagrams as primary implementation evidence.
- Do not claim field deployment, validated user satisfaction, national market balancing, or production readiness without evidence.
- State clearly that the training dataset is synthetic but anchored to official Sri Lankan statistics, and that field validation remains necessary.
- Distinguish live/authoritative data, derived estimates, demo values, and unavailable values.
- Use `AgriLanka` as the product name; note `Smart Crop Forecasting System` only when identifying legacy diagrams or labels.

## Reusable versus replaceable content

- Reuse: page geometry, typography, heading behavior, paragraph rhythm, table style, caption style, and overall chapter sequence.
- Replace: all original thesis prose, citations, topic-specific tables, figures, and references.
- Preserve no personal or institution-specific details from the reference document.

## Verification contract

- Generate the DOCX from a copy of the reference package or with equivalent preserved document settings.
- Reopen the final DOCX with `python-docx` and verify chapter headings, figure/table captions, references, page size, and margins.
- Render the final DOCX to PDF/PNG with Microsoft Word if the bundled LibreOffice renderer is unavailable.
- Inspect every rendered page for clipped text, overlaps, broken tables, poor image scaling, orphan headings, and unintended blank pages.
- Run the relevant project checks and report only current, reproducible results.
