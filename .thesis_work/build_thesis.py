from __future__ import annotations

import json
import shutil
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image


ROOT = Path(r"D:\Final year\FYP")
SOURCE = Path(r"C:\Users\ASUS\Downloads\CHAPTERS_1,2,3_THESIS.docx")
OUTPUT = ROOT / "docs" / "AgriLanka_Thesis_Chapters_1_2_3.docx"
FIG = Path(r"D:\Final year\ss")
PLATES = ROOT / ".thesis_work" / "figures"
METRICS = json.loads((ROOT / ".thesis_work" / "model_metrics.json").read_text(encoding="utf-8"))


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=90, bottom=80, end=90) -> None:
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tcMar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tcMar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), "4")
        tag.set(qn("w:space"), "0")
        tag.set(qn("w:color"), "808080")


def remove_document_body(doc: Document) -> None:
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)


def set_style_font(style, size: float, bold=False, italic=False) -> None:
    style.font.name = "Cambria"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria")


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    set_style_font(normal, 12)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing = 1.15
    pf.space_after = Pt(6)
    pf.widow_control = True

    for name, size in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)):
        style = doc.styles[name]
        p_pr = style._element.get_or_add_pPr()
        num_pr = p_pr.find(qn("w:numPr"))
        if num_pr is not None:
            p_pr.remove(num_pr)
        set_style_font(style, size, bold=True)
        style.paragraph_format.space_before = Pt(10 if name == "Heading 1" else 8)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.keep_together = True
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    if "Caption Custom" not in [s.name for s in doc.styles]:
        cap = doc.styles.add_style("Caption Custom", WD_STYLE_TYPE.PARAGRAPH)
    else:
        cap = doc.styles["Caption Custom"]
    set_style_font(cap, 10)
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(3)
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.keep_together = True

    if "Reference" not in [s.name for s in doc.styles]:
        ref = doc.styles.add_style("Reference", WD_STYLE_TYPE.PARAGRAPH)
    else:
        ref = doc.styles["Reference"]
    set_style_font(ref, 10.5)
    ref.paragraph_format.left_indent = Inches(0.27)
    ref.paragraph_format.first_line_indent = Inches(-0.27)
    ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    ref.paragraph_format.space_after = Pt(4)


def set_page_layout(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)


def add_text(doc: Document, text: str, *, bold=False, italic=False, align=None,
             first_line=True, space_after=6, keep=False) -> None:
    para = doc.add_paragraph()
    para.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    para.paragraph_format.line_spacing = 1.15
    para.paragraph_format.space_after = Pt(space_after)
    para.paragraph_format.widow_control = True
    para.paragraph_format.keep_together = keep
    if first_line and para.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY:
        para.paragraph_format.first_line_indent = Inches(0.3)
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = "Cambria"
    run.font.size = Pt(12)


def add_heading(doc: Document, text: str, level=2) -> None:
    para = doc.add_paragraph(style=f"Heading {level}")
    para.paragraph_format.keep_with_next = True
    para.add_run(text)


def add_chapter(doc: Document, number: int, title: str) -> None:
    if len(doc.paragraphs) > 1:
        doc.add_page_break()
    p1 = doc.add_paragraph()
    p1.paragraph_format.space_after = Pt(4)
    p1.paragraph_format.keep_with_next = True
    r1 = p1.add_run(f"CHAPTER {number:02d}")
    r1.bold = True; r1.font.name = "Cambria"; r1.font.size = Pt(14)
    p2 = doc.add_paragraph(style="Heading 1")
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(12)
    p2.add_run(title.upper())


def add_bullets(doc: Document, items: list[str], numbered=False) -> None:
    for index, item in enumerate(items, 1):
        para = doc.add_paragraph()
        para.paragraph_format.left_indent = Inches(0.35)
        para.paragraph_format.first_line_indent = Inches(-0.2)
        para.paragraph_format.space_after = Pt(4)
        para.paragraph_format.line_spacing = 1.15
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        prefix = f"{index}. " if numbered else "• "
        run = para.add_run(prefix + item)
        run.font.name = "Cambria"
        run.font.size = Pt(12)


def add_equation(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(8)
    run = para.add_run(text)
    run.font.name = "Cambria Math"
    run.font.size = Pt(12)
    run.italic = True


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths=None,
              font_size=9.5, caption=None) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    table.autofit = True
    hdr = table.rows[0].cells
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    for i, text in enumerate(headers):
        hdr[i].text = text
        set_cell_shading(hdr[i], "D9E2F3")
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = str(text)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, cell in enumerate(row.cells):
            set_cell_margins(cell)
            if widths and i < len(widths):
                cell.width = Inches(widths[i])
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(2)
                para.paragraph_format.line_spacing = 1.0
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for run in para.runs:
                    run.font.name = "Cambria"
                    run.font.size = Pt(font_size)
                    if row is table.rows[0]:
                        run.bold = True
    if caption:
        cp = doc.add_paragraph(caption, style="Caption Custom")
        cp.paragraph_format.keep_with_next = False


def add_figure(doc: Document, path: Path, caption: str, *, max_width=6.25,
               max_height=8.25, page_break=False) -> None:
    if page_break:
        doc.add_page_break()
    with Image.open(path) as image:
        w, h = image.size
    scale = min(max_width / w, max_height / h)
    width = Inches(w * scale)
    height = Inches(h * scale)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(2)
    para.paragraph_format.keep_with_next = True
    para.add_run().add_picture(str(path), width=width, height=height)
    doc.add_paragraph(caption, style="Caption Custom")


def add_toc(doc: Document) -> None:
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    r = title.add_run("TABLE OF CONTENTS")
    r.bold = True
    r.font.name = "Cambria"
    r.font.size = Pt(14)
    p = doc.add_paragraph()
    run = p.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Right-click and select Update Field if page numbers are not visible."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char, instr, separate, placeholder, end])
    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def add_title_page(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("GENERAL SIR JOHN KOTELAWALA DEFENCE UNIVERSITY")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(14)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("FACULTY OF COMPUTING")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(13)
    doc.add_paragraph("\n\n")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("SMART CROP FORECASTING: AN IT FRAMEWORK TO BALANCE SUPPLY AND DEMAND IN AGRICULTURAL MARKETS")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(18)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("AgriLanka")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(16)
    doc.add_paragraph("\n")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("THESIS - CHAPTERS 1, 2 AND 3")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(14)
    doc.add_paragraph("\n\n")
    details = [
        ("Student Name", "HMPI Dissanayaka"),
        ("Index Number", "D/BIT/23/0033"),
        ("Programme", "BSc (Hons) in Information Technology"),
        ("Supervisor", "Dr. (Maj) RMM Pradeep (Retd)"),
        ("Intake", "Intake 40"),
        ("Date", "October 2026"),
    ]
    table = doc.add_table(rows=len(details), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, (label, value) in enumerate(details):
        table.cell(i, 0).text = label
        table.cell(i, 1).text = value
        table.cell(i, 0).width = Inches(1.6)
        table.cell(i, 1).width = Inches(4.1)
        for j, cell in enumerate(table.rows[i].cells):
            cell._tc.get_or_add_tcPr().append(OxmlElement("w:tcBorders"))
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(3)
                for run in para.runs:
                    run.font.name = "Cambria"; run.font.size = Pt(12)
                    if j == 0: run.bold = True
    doc.add_page_break()


def build() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE, OUTPUT)
    doc = Document(OUTPUT)
    remove_document_body(doc)
    set_page_layout(doc)
    configure_styles(doc)
    doc.core_properties.title = "Smart Crop Forecasting: An IT Framework to Balance Supply and Demand in Agricultural Markets"
    doc.core_properties.subject = "AgriLanka thesis chapters 1-3"
    doc.core_properties.author = "HMPI Dissanayaka"

    add_title_page(doc)
    add_toc(doc)

    # CHAPTER 1
    add_chapter(doc, 1, "Introduction")
    add_heading(doc, "1.1 Background of the Study", 2)
    add_text(doc, "Agriculture continues to influence Sri Lanka's food security, rural livelihoods, regional employment and price stability. The Department of Census and Statistics reported that agriculture accounted for 8.3 percent of gross domestic product in 2023 and that agricultural activity grew by 2.6 percent during that year [1]. These national figures show the sector's continuing importance, but they do not by themselves solve the day-to-day planning problem faced by an individual farmer: what crop should be cultivated, on what land area, during which season, and for which expected market condition?")
    add_text(doc, "Farm planning is difficult because the decision precedes the harvest by weeks or months, while weather, production volume and market price can change during that interval. Many smallholders therefore combine experience, recent price observations, advice from neighbouring farmers and extension guidance. Each source is useful, but the resulting decision may be reactive. When many producers respond to the same high price by planting the same crop, supply at harvest can exceed effective demand. Prices then fall, encouraging reduced cultivation in the next cycle and creating a later shortage. This delayed response is consistent with the agricultural cobweb mechanism described in economic literature [2].")
    add_text(doc, "Digital agriculture offers a means of turning fragmented information into timely decisions. Crop-yield research commonly uses rainfall, temperature, soil and crop attributes; however, the usefulness of a model depends on whether its output can be translated into a practical farm decision [3]. A predicted yield alone cannot show whether the crop will be financially attractive. Farmers also need an expected price, an estimate of gross revenue, a view of planned supply and demand, and a route to potential buyers. Market and weather data should be traceable to their sources so that modelled values are not presented as observations.")
    add_text(doc, "AgriLanka was developed to address this integrated decision problem. It is a role-based smart-agriculture platform for farmers, buyers and administrators. The farmer application combines profile and land information, live location-based weather, HARTI market prices, two-stage yield and price prediction, crop recommendations, growing plans and the Trade Hub. The buyer experience supports market monitoring, requirements, farmer discovery and trade workflows. An administrative dashboard exposes operational records and service status. The mobile client is available in English and Sinhala, which improves access for local users.")
    add_text(doc, "The platform does not claim to control or perfectly balance the national agricultural market. Instead, it provides a coordination mechanism within the participating user community. Each confirmed crop plan contributes to a planned-supply estimate; the recommendation service compares that value with an estimated demand baseline and returns a demand gap, competition level, risk indicators and expected gross revenue. This framing supports better informed planting decisions while keeping uncertainty visible.")

    add_heading(doc, "1.2 Problem Statement", 2)
    add_text(doc, "Sri Lankan smallholder farmers lack a single accessible tool that combines farm context, forecast production, expected price, live market information, weather conditions, planned supply, estimated demand and buyer connectivity. Existing information often appears in separate government bulletins, weather services, spreadsheets or specialized analytical systems. A farmer must interpret these sources independently, and the information may arrive too late to influence the cultivation decision.")
    add_text(doc, "Three connected problems result. First, agronomic prediction and market prediction are commonly treated as separate tasks. A yield estimate can be technically accurate but economically unhelpful if the price at harvest is weak. Second, price models built only on time or historical averages may ignore the crop-specific production level that contributes to oversupply. Third, a forecast does not create coordination unless intended cultivation becomes visible and farmers can connect with buyers.")
    add_text(doc, "The implementation problem is also substantial. A usable solution must combine authentication, role-specific profiles, structured operational data, live public information, machine-learning inference, deterministic scoring, bilingual mobile interfaces, intermittent-network handling and administrative oversight. These services must exchange data through stable contracts and must continue to provide clear status information when an external source is unavailable.")
    add_text(doc, "Accordingly, this research addresses the need for an integrated, mobile-oriented decision-support artifact that converts farm, weather, market and planning data into transparent recommendations for Sri Lankan farmers while supporting buyer interaction and preserving a clear distinction between real, estimated, demonstration and unavailable values.")

    add_heading(doc, "1.3 Research Gap", 2)
    add_text(doc, "Research on crop-yield prediction has produced many machine-learning models, and agricultural price-forecasting studies have evaluated statistical, ensemble and deep-learning techniques [3], [4]. Digital extension services and market-information systems also disseminate advice and prices. The gap lies less in the absence of individual algorithms than in the limited integration of these capabilities at the farmer's decision point.")
    add_text(doc, "The literature and available systems rarely connect a farmer's land area, location, season and irrigation context to a two-stage production-and-price estimate, then adjust the recommendation using planned cultivation by other platform users, estimated demand, live wholesale prices, weather suitability, competition and risk. Few solutions complete this chain with a farmer-buyer trading workflow, bilingual delivery and explicit provenance labels for every important value.")
    add_text(doc, "AgriLanka responds with an end-to-end artifact in which prediction, recommendation, planning and trade share a common operational model. A crop's production estimate becomes an input to price estimation through the engineered relative-supply feature. Confirmed plans become a supply signal. The recommendation score is computed deterministically from documented weights, while an optional language model is restricted to explaining the result and cannot change the numerical ranking.")

    add_heading(doc, "1.4 Research Aim", 2)
    add_text(doc, "The aim of this research is to design, implement and evaluate AgriLanka, an integrated information-technology framework that helps Sri Lankan farmers make crop-planning decisions by combining weather-aware yield prediction, price estimation, supply-demand analysis, market information and farmer-buyer interaction through an accessible bilingual application.", first_line=False)

    add_heading(doc, "1.5 Research Objectives", 2)
    add_bullets(doc, [
        "To critically examine crop forecasting, agricultural decision-support and digital market approaches relevant to Sri Lankan smallholder farming.",
        "To develop a reproducible two-stage machine-learning pipeline that predicts production and price from farm, crop, season, regional and market-context features.",
        "To design a demand-aware recommendation mechanism that combines predicted yield, price, expected demand, planned supply, competition, weather suitability, revenue and risk.",
        "To implement role-based farmer, buyer and administrator functions using a mobile frontend, transactional backend, prediction services, agentic recommendation service and managed persistence.",
        "To integrate live or authoritative data sources, including HARTI market bulletins and Open-Meteo weather, while labelling the provenance and status of returned values.",
        "To evaluate the artifact through reproducible model metrics, automated unit and integration checks, static analysis, build verification and structured review of the completed user flows.",
    ])

    add_heading(doc, "1.6 Research Questions", 2)
    add_bullets(doc, [
        "RQ1: How can farm context, weather, historical production and market information be combined to predict expected production and price for a selected crop?",
        "RQ2: How can confirmed cultivation plans and demand estimates be transformed into understandable supply-gap, competition, risk and revenue signals?",
        "RQ3: What software architecture can integrate mobile users, Firestore records, Spring business services, deterministic machine-learning inference and optional agentic explanations?",
        "RQ4: To what extent does the implemented prototype satisfy its functional and technical requirements under the available model and software evaluation evidence?",
    ], numbered=False)

    add_heading(doc, "1.7 Significance of the Study", 2)
    add_heading(doc, "1.7.1 Practical Significance", 3)
    add_text(doc, "For farmers, the artifact brings together information that would otherwise require several sources and technical interpretations. It reports expected production, price per kilogram, relative supply and gross revenue in a mobile form, then places those values within a recommendation and crop-planning workflow. For buyers, it makes farmer profiles, requirements, listings and communication easier to discover. These functions reduce information fragmentation, although they do not remove production or market risk.")
    add_heading(doc, "1.7.2 Academic Significance", 3)
    add_text(doc, "The study demonstrates how design science can connect predictive modelling to a functioning information-system artifact. Its main analytical contribution is the use of a crop-normalized relative-supply feature in a two-stage prediction pipeline and the separation of deterministic scoring from optional language generation. The result is a reproducible design that can be tested, criticized and improved with field data.")
    add_heading(doc, "1.7.3 Institutional and Social Significance", 3)
    add_text(doc, "For extension officers and agricultural institutions, aggregated plans could support earlier visibility into emerging concentration by crop, season and region. For communities, clearer market information and direct farmer-buyer contact may improve coordination. Any institutional use would require representative adoption, governance, security controls and validation beyond the present prototype.")

    add_heading(doc, "1.8 Scope of the Study", 2)
    add_text(doc, "The functional scope covers farmer and buyer registration, profile completion, dashboards, GPS-assisted weather, HARTI price browsing, yield and price prediction, crop recommendations, growing plans, notifications, people discovery, Trade Hub listings and an administrative view. The technical scope covers an Expo/React Native client, a Spring Boot API, Cloud Firestore, a Flask prediction service, a FastAPI recommendation service, optional LLM and Neo4j integrations, and a web-based administration dashboard.")
    add_text(doc, "The modelling scope uses a 20,000-record synthetic but domain-anchored vegetable dataset covering 18 crops, seven districts and the years 2016-2024. The two saved XGBoost pipelines are evaluated on a reproducible 80/20 holdout. HARTI daily bulletins provide live price information and a separate guarded historical price-forecast process. The platform is designed for Sri Lankan conditions and uses rupees, Yala/Maha seasons, local regions and agricultural terminology.")
    add_text(doc, "The research does not include national policy simulation, legally binding commodity contracting, payment transfer, clinically validated crop-disease diagnosis, long-horizon climate-change downscaling or a completed field trial with a statistically representative farmer sample. Gross-revenue estimates do not become profit unless production costs are supplied.")

    add_heading(doc, "1.9 Limitations and Delimitations", 2)
    add_bullets(doc, [
        "The primary yield and price artifacts were trained on synthetic records anchored to official statistics and designed relationships; high holdout performance is not evidence of equivalent field accuracy.",
        "Planned supply represents participating users' confirmed plans and cannot be interpreted as total regional or national supply.",
        "Demand estimation uses a documented fallback chain and may return an estimate rather than an observed buyer requirement.",
        "Live HARTI ingestion depends on public bulletin availability and layout consistency; parser maintenance may be required when formats change.",
        "Generic Spring collection endpoints require verified bearer-token authorization before public deployment, and production CORS, HTTPS and Firestore rules must be hardened.",
        "Trade messaging currently uses periodic refresh, push notifications require a native build, and multi-device offline conflict resolution needs further work.",
        "No completed human-subject usability study is claimed in this thesis section; interface screenshots and functional checks demonstrate implementation rather than adoption outcomes.",
    ])

    add_heading(doc, "1.10 Organization of the Thesis", 2)
    add_text(doc, "Chapter 1 introduces the context, problem, gap, aim, objectives, research questions, significance and boundaries. Chapter 2 reviews the literature and theories related to yield prediction, agricultural prices, market coordination, digital decision support and accessible delivery, then identifies the integrated research gap. Chapter 3 explains the design-science methodology, architecture, data preparation, model pipeline, recommendation logic, implementation technologies, supplied design diagrams, interface evidence, evaluation plan, ethical considerations and threats to validity.")

    # CHAPTER 2
    add_chapter(doc, 2, "Literature Review")
    add_heading(doc, "2.1 Introduction", 2)
    add_text(doc, "This chapter examines the knowledge required to design an integrated crop-planning platform. It begins with the Sri Lankan agricultural and market context, then reviews digital agriculture, machine-learning yield prediction, price forecasting, supply-demand coordination, recommendation methods, public data services, mobile accessibility and farmer-buyer platforms. The review emphasizes the relationship between these topics because AgriLanka is an information-system artifact rather than an isolated prediction model.")

    add_heading(doc, "2.2 Sri Lankan Agriculture and the Planning Problem", 2)
    add_text(doc, "Sri Lankan agriculture includes plantation crops, paddy, field crops, vegetables, fruit, livestock, fisheries and related services. Official national accounts show the sector's economic contribution and substantial variation between activities [1]. Vegetable production is especially exposed to short marketing windows, perishability, regional concentration and rapid price movements. A planting decision therefore contains agronomic, temporal and market uncertainty.")
    add_text(doc, "Public agencies provide valuable data, but the farmer-facing decision remains fragmented. The Department of Agriculture publishes production and agronomic statistics; HARTI publishes daily market-price information and research on agricultural marketing; the Department of Census and Statistics provides national production and economic series; and the Central Bank reports wider economic conditions. These sources operate at different frequencies, formats and levels of aggregation. A digital artifact must therefore preserve source and date, normalize names and units, and degrade gracefully when data cannot be retrieved.")
    add_text(doc, "HARTI research on farmer decision-making and vegetable price volatility identifies the influence of production decisions and market conditions in Sri Lankan vegetable sectors [5]. This local evidence supports a system that does more than show a historical price. The value of a market signal depends on how it changes the cultivation decision before planting or during farm planning.")

    add_heading(doc, "2.3 Market Cycles and the Cobweb Perspective", 2)
    add_text(doc, "The cobweb theorem describes a market in which production responds to an earlier price because supply requires time to adjust [2]. If producers observe a high current price and independently increase planting, harvest-period supply may rise above demand and lower the later price. The low price then discourages the next cycle, potentially producing shortage and a new increase. The pattern can converge, diverge or persist depending on the relative slopes of supply and demand and on expectations.")
    add_text(doc, "The theory should not be treated as a complete model of Sri Lankan agriculture. Prices also respond to quality, transport, imports, weather shocks, market power, storage, holidays and policy. Nevertheless, it gives a useful design principle: a forecast should include a contemporaneous or planned supply signal rather than relying only on the previous price. AgriLanka operationalizes this principle through two related quantities. Relative supply normalizes a farm-level production estimate by the median production of that crop, while the recommendation service calculates the demand gap as expected demand minus planned supply.")
    add_equation(doc, "Relative supply = predicted production / crop-specific median production")
    add_equation(doc, "Demand gap = expected demand - planned supply")
    add_text(doc, "A positive demand gap indicates estimated unmet demand; a negative value indicates potential oversupply. Both values remain decision aids rather than causal forecasts of market equilibrium.")

    add_heading(doc, "2.4 Digital Agriculture and Decision-Support Systems", 2)
    add_text(doc, "Digital agricultural extension uses mobile applications, messaging, decision aids and data services to increase the reach and timeliness of advice. FAO guidance stresses that smartphone services should be designed around user needs, local content, institutional capacity and sustainable data processes [6]. A technically capable application can still fail if it requires excessive input, hides uncertainty or is difficult to use under field conditions.")
    add_text(doc, "Agricultural decision-support systems range from crop simulation packages to market-information portals and farm-management applications. DSSAT and AquaCrop model crop growth in depth, while FAO GIEWS focuses on food and market monitoring [7]-[9]. Such systems demonstrate the value of structured data and repeatable analysis, but their target user, spatial scale and input burden differ from those of a smallholder-facing planning application.")
    add_text(doc, "For AgriLanka, decision support is defined as a transparent sequence: collect minimum farm context, retrieve weather and market information, estimate production and price, calculate deterministic factors, rank candidate crops, explain the result, save a plan and support contact with buyers. This sequence links information quality to an observable action.")

    add_heading(doc, "2.5 Machine Learning for Crop-Yield Prediction", 2)
    add_text(doc, "A systematic review by van Klompenburg, Kassahun and Catal found that temperature, rainfall and soil information are among the most common features in machine-learning yield studies and that researchers use a wide range of algorithms and evaluation procedures [3]. This diversity reflects the dependence of yield on crop, location, weather, soil, management and the scale at which the target is measured.")
    add_text(doc, "Linear models provide interpretability and strong baselines but may not capture interactions such as crop-by-season or irrigation-by-rainfall effects. Random forests reduce variance by combining many decorrelated trees [10]. Gradient boosting builds an additive ensemble that corrects earlier residuals [11]. XGBoost extends boosted trees with regularized objectives, efficient split finding and systems optimizations [12]. These tree-based approaches are well suited to mixed tabular features after categorical encoding.")
    add_text(doc, "Deep-learning and sequence models can be appropriate when large image, sensor or long time-series datasets are available. The present artifact instead uses a moderate synthetic tabular dataset with explicit farm attributes. The model choice must therefore be justified by empirical comparison and the deployment context rather than by algorithm novelty alone. The project records report comparison of linear regression, ridge regression, random forest, gradient boosting and XGBoost, followed by selection of XGBoost for the saved yield and price pipelines.")
    add_text(doc, "Model evaluation requires more than a single accuracy percentage. R-squared describes the proportion of variation explained relative to a mean baseline; MAE gives the average absolute error in the target's unit; and RMSE penalizes larger errors more strongly. For an applied system, these metrics should be reported separately for production and price and interpreted against the data-generation process.")

    add_heading(doc, "2.6 Agricultural Price Forecasting", 2)
    add_text(doc, "Agricultural-price forecasting uses historical averages, autoregressive models, machine-learning regressors and hybrid approaches. A recent review of crop-price prediction shows continued use of both statistical and machine-learning models and identifies data quality, non-stationarity and shocks as major limitations [13]. A model fitted to routine variation may fail during policy changes, extreme weather or sudden logistics disruption.")
    add_text(doc, "Price data also differs from farm production data. Wholesale bulletins may provide ranges, market-specific quotations and category labels rather than a clean farmgate series. A production-price model must define which price it predicts, how crop names are normalized and what happens when a live bulletin conflicts with a model estimate. AgriLanka computes an ML estimate but allows a matched live HARTI value to override the displayed market price. The API identifies the source so the user can distinguish observation from prediction.")
    add_text(doc, "The HARTI historical model follows a separate guarded process. After sufficient archived bulletins exist, a candidate model is evaluated using a chronological holdout. It is promoted only if its MAE is no more than two percent worse than the active model. This safeguard recognizes that retraining can degrade performance and that time ordering matters for price data.")

    add_heading(doc, "2.7 From Prediction to Demand-Aware Recommendation", 2)
    add_text(doc, "A recommendation system must combine quantities with different units and meanings. Yield, price and demand favour opportunity; oversupply, competition and risk reduce it. Multi-criteria decision analysis provides a general structure for combining normalized factors, but the weights and transformations must be explicit. If an opaque language model determines the ranking, results become difficult to reproduce and can change without underlying data changes.")
    add_text(doc, "AgriLanka uses deterministic scoring. Yield, price, demand and demand gap each contribute a normalized score. Competition uses the number of existing farmers and the remaining demand gap. Weather suitability is crop- and season-specific. Revenue is calculated from predicted yield, land area and market price. A risk penalty responds to oversupply, unsuitable weather and invalid price conditions. The default weights sum to one and are stored in backend configuration: yield 15%, price 15%, demand 20%, supply gap 20%, competition 10%, weather 10%, revenue 5% and risk 5%.")
    add_equation(doc, "Final score = 0.15Y + 0.15P + 0.20D + 0.20G + 0.10C + 0.10W + 0.05R - 0.05K")
    add_text(doc, "An optional large language model can convert the structured result into a concise farmer-facing explanation. The numerical score and factor values remain the source of truth, and automated safety tests reject reasoning artifacts or malformed output. This separation supports explainability and resilience when an LLM key or service is unavailable.")

    add_heading(doc, "2.8 Market Information, Weather and Data Provenance", 2)
    add_text(doc, "Weather services reduce the burden of asking users to estimate rainfall, temperature and humidity. Open-Meteo exposes geocoding and forecast APIs that can be called without embedding private meteorological infrastructure [14]. In AgriLanka, the mobile client can use GPS or profile location to retrieve current conditions and populate prediction inputs. The forecast remains external data and may differ from conditions on a specific plot.")
    add_text(doc, "Market information uses HARTI bulletins retrieved and parsed by the Spring service. PDF parsing is inherently brittle because table layout, Sinhala/English content and metadata can change. The implementation therefore filters bulletin text, normalizes crop names and uses fallback retrieval logic. Data-source metadata accompanies the recommendation pipeline, and each value is marked REAL, ESTIMATED, DEMO or UNAVAILABLE.")
    add_text(doc, "Provenance is central to responsible decision support. A farmer should not see a catalog default and assume that it is a live market observation. Likewise, an observed wholesale price should not be interpreted as a guaranteed farmgate price. Status labels, timestamps, source URLs and warnings make these distinctions inspectable.")

    add_heading(doc, "2.9 Mobile Accessibility, Language and Offline Operation", 2)
    add_text(doc, "Mobile delivery fits the context of distributed users who need information while away from a desktop. Expo and React Native support one component model across Android, iOS and web, while native location and notification modules provide field-oriented capabilities [15]. Cross-platform delivery does not automatically guarantee usability: screens need clear hierarchy, large touch targets, explicit loading states and understandable units.")
    add_text(doc, "Language accessibility is part of functional completeness. The current application provides English and Sinhala text for the main screens and forms, including Trade Hub, Farmer Toolkit, Profile and Yield Prediction. Centralized translation dictionaries and an automated form-translation check reduce the risk of mixed-language interfaces. Sinhala localization improves comprehension, although formal usability evaluation with representative users remains necessary.")
    add_text(doc, "Offline behavior is useful where mobile connectivity is intermittent. Local persistence can keep selected records and pending actions, but synchronization introduces conflict and staleness risks. The prototype supports offline-oriented flows in selected areas; it does not yet provide a complete multi-device conflict-resolution protocol.")

    add_heading(doc, "2.10 Farmer-Buyer Platforms and Market Coordination", 2)
    add_text(doc, "A forecast influences supply only if it can be converted into a plan and, eventually, a market relationship. Digital marketplaces reduce search cost by making products, farmers and requirements visible. However, a listing alone does not improve production planning. AgriLanka connects these stages: farmer profiles and crop plans support planning; Trade Hub listings expose available produce; buyer requirements express demand; messages and deal states support interaction.")
    add_text(doc, "The platform records workflow rather than transferring money. It should therefore be understood as a coordination and information system, not an electronic payment or legally binding commodity exchange. This boundary reduces risk during prototype evaluation and leaves payment, invoicing and dispute resolution for a later, governed deployment.")

    add_heading(doc, "2.11 Comparative Analysis of Existing Approaches", 2)
    add_text(doc, "Table 2.1 compares representative agricultural systems and the AgriLanka artifact. The comparison is functional rather than a claim that the systems are direct competitors. Mature simulation products offer deeper agronomic modelling; global monitoring systems offer broader coverage; disease-identification applications focus on image-based diagnosis. AgriLanka's distinctive aim is integration at the farmer planning point.")
    add_table(doc,
        ["System", "Primary purpose", "Yield/production", "Market/price", "Supply-demand signal", "Farmer-buyer flow", "Local bilingual app"],
        [
            ["DSSAT", "Crop simulation", "Strong", "No", "No", "No", "No"],
            ["FAO AquaCrop", "Water-driven crop simulation", "Strong", "No", "No", "No", "No"],
            ["FAO GIEWS/FPMA", "Food and price monitoring", "Aggregate", "Strong", "Aggregate", "No", "No"],
            ["Plantix", "Image-based crop diagnosis", "Indirect", "No", "No", "No", "Partial"],
            ["HARTI bulletins", "Sri Lankan wholesale prices", "No", "Observed", "No", "No", "Sinhala/English source"],
            ["Generic farm apps", "Records and advisory", "Varies", "Varies", "Rare", "Varies", "Varies"],
            ["AgriLanka", "Integrated planning and trade", "XGBoost estimate", "Model plus live HARTI", "Planned supply and demand gap", "Yes", "English/Sinhala"],
        ], font_size=8.5, caption="Table 2.1: Functional comparison of representative agricultural information systems")

    add_heading(doc, "2.12 Critical Synthesis and Research Gap", 2)
    add_text(doc, "The literature confirms that machine learning can model non-linear relationships in yield and price data, but it also shows that data coverage and external validity are recurring problems. Agricultural DSS research provides robust simulation and monitoring approaches, yet these tools often operate at institutional or specialist scales. Mobile extension research highlights accessibility, but advice can remain detached from current market saturation and buyer demand.")
    add_text(doc, "The resulting gap is an integrated Sri Lankan artifact that joins personal farm context, weather-aware production prediction, price and market provenance, planned-supply measurement, demand-aware deterministic ranking, growing-plan feedback, bilingual delivery and farmer-buyer interaction. AgriLanka is designed as a response to that gap. Its contribution is the architecture and tested interaction of these components rather than a claim that any one model is universally superior.")

    add_heading(doc, "2.13 Conceptual Framework", 2)
    add_text(doc, "The conceptual framework treats the farmer's decision as the central unit. Farm profile, plot, crop, season and weather feed the production estimate. Production, crop identity, season, region and relative supply feed the price estimate. Live prices, demand estimates and confirmed plans form the market context. Deterministic scoring produces recommendations, which can be saved as crop plans and exposed to buyer workflows. New plans then update the planned-supply signal, forming a feedback loop.")
    add_figure(doc, FIG / "diagram-export-24-03-2026-15_50_41.png", "Figure 2.1: Conceptual component architecture supplied during the design phase", max_height=7.9, page_break=True)
    add_text(doc, "Figure 2.1 records the project's early component concept. The implemented version separates the Flask prediction API from the FastAPI agent service, uses Firestore as the primary operational store, and treats Neo4j and generative-language services as optional integrations. This evolution is consistent with design science, where an artifact is refined as requirements and technical evidence develop.")

    add_heading(doc, "2.14 Chapter Summary", 2)
    add_text(doc, "This chapter established the theoretical and technical basis for AgriLanka. The cobweb perspective motivates a planned-supply signal; machine-learning literature supports the evaluation of tree ensembles on mixed agricultural data; price research highlights non-stationarity and the need for chronological validation; digital-extension research emphasizes accessible delivery; and market-platform analysis shows the need to connect forecasts with plans and buyers. The review identifies an integration gap that the proposed artifact addresses through a traceable, bilingual and demand-aware workflow.")

    # CHAPTER 3
    add_chapter(doc, 3, "Research Methodology")
    add_heading(doc, "3.1 Introduction", 2)
    add_text(doc, "This chapter explains how the AgriLanka artifact was designed, implemented and evaluated. It uses Design Science Research Methodology (DSRM) as the research frame and iterative software development as the engineering process. The chapter distinguishes planned concepts from the current implementation and bases quantitative claims on reproducible repository artifacts.")

    add_heading(doc, "3.2 Research Philosophy and Design", 2)
    add_text(doc, "Design science is appropriate when research seeks to create and evaluate an artifact that addresses a practical problem. Hevner et al. describe design-science research through the interaction of environment, knowledge base and artifact evaluation [16]. Peffers et al. organize DSRM into problem identification, objectives, design and development, demonstration, evaluation and communication [17]. AgriLanka follows this logic: the market-planning problem defines the objective; the software platform is the artifact; working user flows demonstrate it; and models, tests and build checks evaluate parts of it.")
    add_text(doc, "The study is pragmatic and artifact-centred. Quantitative methods evaluate model error and software behavior. Qualitative reasoning is used to assess requirements, architecture, interface evidence and limitations. No farmer survey or interview results are reported because a completed human-subject study was not available. This prevents prototype evidence from being overstated as adoption evidence.")
    add_heading(doc, "3.2.1 Iterative Artifact Lifecycle", 3)
    add_bullets(doc, [
        "Problem identification: fragmented crop, weather and market information; reactive planting; weak visibility of planned supply; limited farmer-buyer coordination.",
        "Objectives: integrated prediction, demand-aware recommendation, provenance, bilingual mobile access, plan capture and trade support.",
        "Design and development: requirements, domain diagrams, polyglot service architecture, synthetic-data pipeline, ML training, mobile interfaces and administrative monitoring.",
        "Demonstration: role-based user journeys from sign-up and profile completion to weather, prices, prediction, recommendation, planning and trade.",
        "Evaluation: holdout metrics, deterministic unit tests, API tests, Spring service/controller tests, frontend type checking, translation checks and admin production build.",
        "Communication: progress reports, architecture records, research diary, screenshots, final viva guide and this thesis.",
    ])

    add_heading(doc, "3.3 Requirements and Evidence Sources", 2)
    add_text(doc, "Requirements were derived from the project proposal, progress-report objectives, literature, Sri Lankan agricultural data availability and iterative implementation findings. Primary project evidence comprises source code, versioned documentation, model artifacts, automated tests, system diagrams and screenshots. External evidence comprises official statistics, HARTI price material, Open-Meteo data and peer-reviewed literature.")
    add_table(doc, ["Stakeholder", "Principal needs", "Implemented response"], [
        ["Farmer", "Simple local advice; weather; prices; expected output; buyers", "Profile-aware forecasts, recommendations, plans, Trade Hub, English/Sinhala UI"],
        ["Buyer", "Price visibility; requirements; supplier discovery; deal tracking", "Buyer dashboard, market prices, requirements, directory, listings and trade workflow"],
        ["Administrator", "Operational visibility; data and model monitoring", "Admin dashboard, health status, HARTI archive, model status and records"],
        ["Researcher/maintainer", "Reproducibility; traceability; safe fallbacks", "Saved pipelines, data-source statuses, deterministic scores, tests and documentation"],
    ], font_size=9, caption="Table 3.1: Stakeholder requirements and artifact responses")

    add_heading(doc, "3.4 System Analysis and Design", 2)
    add_heading(doc, "3.4.1 Use-Case Model", 3)
    add_text(doc, "The use-case model identifies farmer, buyer and administrator roles. Farmers and buyers authenticate, complete profiles, view dashboards, inspect prices and receive notifications. Farmers additionally request predictions and manage plans; buyers manage requirements and find farmers; administrators manage operational data and service status. The supplied diagram reflects the core forecasting scope, while the implemented Trade Hub extends the interaction model.")
    add_figure(doc, FIG / "use case diagram.png", "Figure 3.1: Conceptual use-case diagram", max_height=8.0)

    add_heading(doc, "3.4.2 Implemented Service Architecture", 3)
    add_text(doc, "The implemented architecture separates concerns across five runtime components. The Expo client handles role-specific interaction and local state. Spring Boot owns validated application records, scheduled HARTI ingestion and transactional business services. Flask serves deterministic production and price inference from saved model artifacts. FastAPI runs recommendation, simulation and conversational workflows, with optional LLM and Neo4j connections. The admin dashboard consumes operational APIs and presents health, price, prediction and model information.")
    add_table(doc, ["Component", "Default port", "Responsibility", "Primary integration"], [
        ["Expo mobile/web", "Expo assigned", "Farmer and buyer interaction", "Firebase Auth, Spring, Flask, FastAPI"],
        ["Spring Boot", "8080", "Profiles, plans, trade, Firestore, HARTI scheduling", "Firestore and public bulletins"],
        ["Flask prediction API", "5000", "Yield, production, price and revenue inference", "Saved XGBoost artifacts"],
        ["FastAPI AI service", "5001", "Recommendations, what-if simulation, explanations", "Spring data, Flask tools, optional LLM/Neo4j"],
        ["Admin dashboard", "3000", "Operational and model monitoring", "Spring and FastAPI health/data"],
    ], font_size=9, caption="Table 3.2: Implemented runtime architecture")

    add_heading(doc, "3.4.3 Activity and Sequence Models", 3)
    add_text(doc, "The activity diagram traces the flow from authentication through profile completion, forecast data collection, prediction, supply-demand analysis, notification and logout. It was created during an earlier design stage and labels Random Forest and ARIMA as candidate services. In the current implementation, the main two-stage inference uses XGBoost; the activity logic remains useful as a behavioral model.")
    add_figure(doc, FIG / "activity diagram.png", "Figure 3.2: Forecasting activity diagram from the design phase", max_width=5.65, max_height=8.45, page_break=True)
    add_text(doc, "The sequence model describes request order and service responsibility. Its relational query notation is conceptual: current identity uses Firebase Authentication and operational records use Firestore through Spring services. The implemented client also calls Flask and FastAPI directly through typed API modules where appropriate.")
    add_figure(doc, FIG / "sequsence diagram.png", "Figure 3.3: Conceptual sequence for login, forecast, weather and notification", max_width=4.05, max_height=7.80, page_break=False)

    add_heading(doc, "3.4.4 Domain Class and Data Models", 3)
    add_text(doc, "The class diagram identifies principal domain concepts: User, Farmer, Buyer, LandPlot, Crop, HarvestPrediction, MarketPrice, Notification, ForecastService and MLModel. These concepts informed service boundaries and Firestore collections. Methods shown on conceptual classes are responsibilities rather than one-to-one mappings to final Java or Python classes.")
    add_figure(doc, FIG / "Class Diagram.png", "Figure 3.4: Conceptual domain class diagram", max_height=7.2, page_break=True)
    add_text(doc, "The ER diagram is interpreted as a logical information model. Firestore does not enforce relational foreign keys, so identifiers such as farmer_id, plot_id and crop identifiers are stored as document fields and validated by services. The implemented system includes additional crop-plan, listing, deal and model-status documents beyond the early diagram.")
    add_figure(doc, FIG / "ER diagram.png", "Figure 3.5: Logical entity-relationship model", max_height=7.2, page_break=True)

    add_heading(doc, "3.5 Data Sources and Collection", 2)
    add_text(doc, "The study uses three data categories. First, the training dataset is a reproducible synthetic dataset designed around Sri Lankan vegetable production. It is anchored to Department of Agriculture statistics and preserves physical relationships between land, yield and production and an inverse supply-price relationship. Second, operational records such as profiles, plans, listings, messages and predictions are stored in Firestore. Third, external services provide market and weather context.")
    add_table(doc, ["Source", "Use", "Current status", "Main limitation"], [
        ["Synthetic vegetable dataset", "Yield and price model training", "Integrated; 20,000 rows", "Requires field validation"],
        ["HARTI daily bulletins", "Live wholesale prices; price archive", "Integrated", "PDF layout and availability"],
        ["Open-Meteo", "Location-based weather", "Integrated", "Forecast/grid differs from plot conditions"],
        ["Firestore crop plans", "Planned supply and farmer count", "Integrated", "Only participating users"],
        ["Local historical dataset", "Demand baseline", "Integrated", "Production is a demand proxy"],
        ["FAOSTAT", "Optional production cross-check", "Optional", "National aggregation"],
        ["Dambulla/Pettah dataset", "Alternative price source", "Optional", "Coverage/configuration dependent"],
    ], font_size=8.8, caption="Table 3.3: Data sources, uses and limitations")
    add_text(doc, "The application uses a fallback policy rather than inventing values. Demand uses the local historical median where available, optionally FAOSTAT when the crop is missing, and finally a catalog estimate. Prices are computed by the model, overridden by a matched HARTI live value, or supplemented by the configured Dambulla/Pettah source. The response carries the status REAL, ESTIMATED, DEMO or UNAVAILABLE.")

    add_heading(doc, "3.6 Synthetic Dataset and Sampling", 2)
    add_text(doc, f"The integrated dataset contains {METRICS['dataset']['rows']:,} records and {METRICS['dataset']['columns']} columns, with {METRICS['dataset']['crops']} crops, {METRICS['dataset']['districts']} districts and observations dated from {METRICS['dataset']['years'][0]} to {METRICS['dataset']['years'][1]}. Each row contains year, season, crop, region, district, irrigation, land area, fertilizer, rainfall, farmer experience, yield, production, price and total revenue. The generator uses distributions and noise to create heterogeneous farms while preserving domain constraints.")
    add_text(doc, "The saved training procedure uses an 80/20 random holdout with random_state=42. This produces 16,000 training observations and 4,000 test observations for each stage. The design supports repeatability but does not fully test temporal generalization because observations from several years can appear in both partitions. For live HARTI price retraining, the implementation instead uses chronological validation to reduce time leakage.")
    add_text(doc, "Synthetic data is appropriate for prototype pipeline development when real farm-level microdata are unavailable, but it can reproduce assumptions embedded by its designer [18]. The model metrics are therefore evidence that the pipeline learned the generated relationships; they are not evidence of equivalent accuracy for farms outside the dataset.")

    add_heading(doc, "3.7 Data Preparation and Feature Engineering", 2)
    add_text(doc, "The modelling pipeline separates numerical and categorical features. Numerical variables are standardized using StandardScaler. Crop, season, region, district and irrigation are transformed with one-hot encoding configured to ignore previously unseen categories. The preprocessing and estimator are stored together in a scikit-learn Pipeline, reducing mismatch between training and inference.")
    add_text(doc, "The production model uses land_area_ha, fertilizer_kg, rainfall_mm, farmer_experience_yrs, crop, season, region, district and irrigation. The price model uses predicted production_kg, relative_supply, year, crop, season and region. Crop-specific median production values are saved as a separate artifact and reused during inference.")
    add_equation(doc, "Predicted production (kg) = f(area, fertilizer, rainfall, experience, crop, season, region, district, irrigation)")
    add_equation(doc, "Predicted price (Rs/kg) = g(production, relative supply, year, crop, season, region)")
    add_equation(doc, "Expected gross revenue (Rs) = predicted production (kg) x predicted price (Rs/kg)")

    add_heading(doc, "3.8 Model Development and Evaluation", 2)
    add_text(doc, "Project experimentation compared linear regression, ridge regression, random forest, gradient boosting and XGBoost. The current training script fits an XGBRegressor with 400 estimators, maximum depth 6, learning rate 0.05 and random_state 42 for each stage. Model selection was based on R-squared, MAE and RMSE together with the need to model non-linear interactions in mixed tabular data.")
    add_text(doc, "The metrics in Table 3.4 were reproduced from the current saved model artifacts against the same 4,000-record holdout defined by the training code. The results show that the models fit the synthetic relationships well. Price error is reported in rupees per kilogram; production error is reported in kilograms and should be interpreted relative to varying land area and crop scale.")
    add_table(doc, ["Model stage", "Holdout rows", "R-squared", "MAE", "RMSE"], [
        ["Production/yield", f"{METRICS['yield']['test_rows']:,}", f"{METRICS['yield']['r2']:.4f}", f"{METRICS['yield']['mae_kg']:,.1f} kg", f"{METRICS['yield']['rmse_kg']:,.1f} kg"],
        ["Price", f"{METRICS['price']['test_rows']:,}", f"{METRICS['price']['r2']:.4f}", f"Rs. {METRICS['price']['mae_rs_per_kg']:.2f}/kg", f"Rs. {METRICS['price']['rmse_rs_per_kg']:.2f}/kg"],
    ], font_size=10, caption="Table 3.4: Reproduced performance of current saved XGBoost artifacts on the synthetic holdout")
    add_text(doc, "The two-stage design improves interpretability because users can see production, price, relative supply and revenue separately. Its main risk is error propagation: production error becomes an input to price. Crop normalization reduces scale differences but does not eliminate this dependency. Field validation should therefore assess both stage-specific error and the final revenue error.")

    add_heading(doc, "3.9 Demand, Supply and Recommendation Method", 2)
    add_text(doc, "Planned supply is calculated from confirmed crop plans for a crop, season and year. Expected production is aggregated in tonnes and paired with the farmer count and planned area. Expected demand is estimated through the documented fallback chain. The recommendation service then calculates the gap, competition score, revenue and risk for each candidate crop and returns a descending ranking.")
    add_text(doc, "Competition begins at a neutral score of 50, decreases as the number of participating growers increases and improves when demand exceeds supply. High competition is assigned when at least 30 farmers already grow the crop or when the remaining demand gap is below 10 percent of demand. Medium competition applies at 10 farmers or a gap below 30 percent. These thresholds are design parameters and should be recalibrated with empirical adoption data.")
    add_text(doc, "What-if simulation adds the user's proposed production to planned supply and reports how the demand gap would change. This gives the farmer an interpretable counterfactual without altering stored plans. The optional LLM receives only structured results to produce wording; calculations remain in deterministic code.")

    add_heading(doc, "3.10 Software Implementation", 2)
    add_text(doc, "The frontend uses Expo SDK 54, React Native 0.81.5 and TypeScript 5.9.2. Role-aware components provide farmer and buyer dashboards, forms, navigation and data presentation. Firebase Authentication manages client identity. Typed modules isolate Spring, prediction, recommendation, weather and trade API calls from visual components.")
    add_text(doc, "Spring Boot 3.4.4 on Java 17 provides REST controllers and services for profiles, crops, plots, weather records, market prices, demand records, predictions, messages, notifications and trades. Firebase Admin 9.4.3 connects to Firestore. Jsoup and Apache PDFBox discover and parse HARTI bulletins. Collection allowlisting limits generic persistence operations.")
    add_text(doc, "The Python prediction service uses Flask, pandas, scikit-learn, joblib and XGBoost. The FastAPI service uses Pydantic, LangGraph/LangChain-compatible components and optional OpenAI/Groq and Neo4j connections. Deterministic behavior remains available when those optional services are not configured. The admin interface is a React application built with Vinext/Vite tooling.")

    add_heading(doc, "3.11 Interface Design and Localization", 2)
    add_text(doc, "The interface uses large cards, role-specific color systems, clear numeric summaries and short action labels. Profile information is reused to reduce repeated entry. Weather and market data are visually separated from predictions. Loading, empty and error states make asynchronous behavior visible. The supplied screenshots demonstrate the implemented English interface; the same functional forms are covered by centralized Sinhala translation dictionaries.")
    add_figure(doc, PLATES / "farmer_interfaces.jpg", "Figure 3.6: Farmer dashboard, prediction input and prediction result", max_height=4.5)
    add_text(doc, "Figure 3.6 shows the path from farmer context to an output containing estimated yield, revenue, price and relative supply. The result is presented as a decision aid, with a short insight rather than an unexplained model score.")
    add_figure(doc, PLATES / "market_interfaces.jpg", "Figure 3.7: Market-price detail and location-based weather interfaces", max_height=4.5)
    add_text(doc, "Figure 3.7 shows source-oriented information. The market screen retains bulletin context, market and price range, while the weather screen displays location, update time and current conditions.")
    add_figure(doc, PLATES / "buyer_interfaces.jpg", "Figure 3.8: Buyer dashboard, actions and people directory", max_height=4.5)
    add_text(doc, "Figure 3.8 demonstrates the buyer role and cross-role discovery. The directory displays role, region, contact details and agricultural requirements so that market information can lead to interaction.")

    add_heading(doc, "3.12 Testing and Evaluation Strategy", 2)
    add_text(doc, "Evaluation uses layered evidence. Model evaluation reproduces the holdout metrics. Python tests cover scoring, demand gaps, competition, revenue, what-if simulation, recommendation ranking, source fallbacks, HARTI retraining guards, API health and LLM-output safety. Spring tests cover farmer, buyer and generic Firestore services and controllers. Frontend checks include TypeScript compilation and automated detection of visible English form strings that lack Sinhala mappings. The admin production build verifies compilation and packaging.")
    add_table(doc, ["Layer", "Method", "Evidence target"], [
        ["Data/model", "Dataset audit and 80/20 holdout", "Shape, features, R-squared, MAE, RMSE"],
        ["Recommendation", "Pytest unit tests with mocked external tools", "Score bounds, ordering, demand gap, revenue, provenance"],
        ["API", "FastAPI TestClient and Spring MVC/service tests", "Health, validation, CRUD and response contracts"],
        ["Mobile", "TypeScript, lint and translation scan", "Type safety, static quality, Sinhala coverage"],
        ["Admin", "Production build", "Compilation and deployable bundle"],
        ["Visual flow", "Screenshots and manual walkthrough", "Implemented states and role-specific navigation"],
    ], font_size=9, caption="Table 3.5: Evaluation layers and evidence")
    add_text(doc, "A passed automated check demonstrates only the behavior encoded in that check. It does not establish agronomic validity, farmer acceptance or production security. Those claims require field data, supervised usability sessions and deployment testing under realistic network and device conditions.")

    add_heading(doc, "3.13 Ethical, Privacy and Security Considerations", 2)
    add_text(doc, "The study minimizes unsupported human-subject claims and identifies the synthetic origin of model-training data. Operational users voluntarily provide profile, contact and farm information for service delivery. Production deployment should collect only necessary fields, state the purpose clearly, define retention, allow correction and deletion, and obtain institutional ethics approval before structured participant research.")
    add_text(doc, "Credentials and service-account files must remain outside version control. Firebase rules, verified bearer tokens, least-privilege service accounts, HTTPS, restricted CORS, audit logs and secure secret rotation are required before internet exposure. The current client authentication gate is insufficient by itself for protecting generic server endpoints.")
    add_text(doc, "Recommendation outputs can influence income and food production. The application must therefore show source, status, date and uncertainty; avoid presenting gross revenue as guaranteed profit; and provide conservative fallback behavior. An LLM must not invent prices, demand, yield or risk. The implemented architecture enforces this by calculating values deterministically and using language generation only for explanation.")

    add_heading(doc, "3.14 Reliability, Validity and Research Limitations", 2)
    add_heading(doc, "3.14.1 Internal Validity", 3)
    add_text(doc, "A fixed random seed and saved preprocessing pipelines support reproducibility. However, the saved artifacts may have been serialized under a different XGBoost version, and the random split shares the generator's assumptions across training and test data. Future experiments should save models in XGBoost's stable model format and add temporal and district-held-out evaluation.")
    add_heading(doc, "3.14.2 Construct Validity", 3)
    add_text(doc, "Production is a measurable target, but estimated demand, relative supply, competition and suitability are proxies for broader economic and agronomic constructs. Their labels and weights make the operational definitions visible, yet they require calibration with observed plans, arrivals, transactions and prices.")
    add_heading(doc, "3.14.3 External Validity", 3)
    add_text(doc, "The dataset covers selected vegetable crops and districts and does not represent every Sri Lankan agro-ecological zone, farm practice or market. Platform supply becomes representative only with sufficient participation. Field trials should compare forecasts with actual harvest and sale records across seasons and should recruit farmers and buyers with varied experience, language and connectivity.")
    add_heading(doc, "3.14.4 Reliability and Operational Risk", 3)
    add_text(doc, "External services may fail, public bulletin formats may change and mobile devices may lose connectivity. The artifact uses health endpoints, fallbacks, timestamps and status labels, but long-term reliability requires monitoring, backup sources, retry policies, model registries and incident procedures. Payment, legal contracting and automated policy action remain outside the current scope.")

    add_heading(doc, "3.15 Chapter Summary", 2)
    add_text(doc, "AgriLanka was developed as a design-science artifact through iterative requirements, modelling, implementation and evaluation. The methodology combines a 20,000-record synthetic dataset, two-stage XGBoost inference, crop-normalized relative supply, planned-supply and demand-gap analysis, deterministic multi-factor recommendation, live HARTI and weather integration, Firestore persistence, role-based mobile interfaces and automated checks. Reproduced metrics demonstrate strong fit to the synthetic holdout, while the stated limitations preserve the distinction between prototype validation and real-world agricultural effectiveness.")

    doc.add_page_break()
    refs_heading = doc.add_paragraph(style="Heading 1")
    refs_heading.add_run("REFERENCES")
    references = [
        "[1] Department of Census and Statistics, Sri Lanka, National Accounts of Sri Lanka 2023, Colombo, 2024. [Online]. Available: https://www.statistics.gov.lk/Resource/en/NationalAccounts/2010/reports/AnnualReports/Annual2023.pdf",
        "[2] M. Ezekiel, 'The Cobweb Theorem,' Quarterly Journal of Economics, vol. 52, no. 2, pp. 255-280, 1938, doi: 10.2307/1881734.",
        "[3] T. van Klompenburg, A. Kassahun and C. Catal, 'Crop yield prediction using machine learning: A systematic literature review,' Computers and Electronics in Agriculture, vol. 177, art. 105709, 2020, doi: 10.1016/j.compag.2020.105709.",
        "[4] L. G. Guindani, G. A. Oliveirai, M. H. D. M. Ribeiro, G. V. Gonzalez and J. de Lima, 'Exploring current trends in agricultural commodities forecasting methods through text mining: Developments in statistical and artificial intelligence methods,' Heliyon, vol. 10, no. 23, art. e40568, 2024, doi: 10.1016/j.heliyon.2024.e40568.",
        "[5] Hector Kobbekaduwa Agrarian Research and Training Institute, An Analysis of Farmer Decision Making and Its Effects on Price Volatility in Mid Country Vegetable Sector, Research Report No. 194, Colombo. [Online]. Available: https://www.harti.gov.lk/assets/pdf/publications/1/report_194.pdf",
        "[6] Food and Agriculture Organization of the United Nations, Guide on Digital Agricultural Extension and Advisory Services: Use of Smartphone Applications by Smallholder Farmers, Rome. [Online]. Available: https://www.fao.org/science-technology-and-innovation/resources/publications/guide-on-digital-agricultural-extension-and-advisory-services-use-of-smartphone-applications-by-smallholder-farmers/en",
        "[7] DSSAT Foundation, 'Decision Support System for Agrotechnology Transfer.' [Online]. Available: https://dssat.net/",
        "[8] Food and Agriculture Organization of the United Nations, 'AquaCrop.' [Online]. Available: https://www.fao.org/aquacrop/en/",
        "[9] Food and Agriculture Organization of the United Nations, 'Global Information and Early Warning System.' [Online]. Available: https://www.fao.org/giews/en/",
        "[10] L. Breiman, 'Random Forests,' Machine Learning, vol. 45, pp. 5-32, 2001, doi: 10.1023/A:1010933404324.",
        "[11] J. H. Friedman, 'Greedy function approximation: A gradient boosting machine,' Annals of Statistics, vol. 29, no. 5, pp. 1189-1232, 2001, doi: 10.1214/aos/1013203451.",
        "[12] T. Chen and C. Guestrin, 'XGBoost: A scalable tree boosting system,' in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.",
        "[13] A. Theofilou, S. A. Nastis, A. Michailidis, T. Bournaris and K. Mattas, 'Predicting prices of staple crops using machine learning: A systematic review of studies on wheat, corn, and rice,' Sustainability, vol. 17, no. 12, art. 5456, 2025, doi: 10.3390/su17125456.",
        "[14] Open-Meteo, 'Weather Forecast API and Geocoding API Documentation.' [Online]. Available: https://open-meteo.com/en/docs",
        "[15] Expo, 'Expo Documentation.' [Online]. Available: https://docs.expo.dev/",
        "[16] A. R. Hevner, S. T. March, J. Park and S. Ram, 'Design Science in Information Systems Research,' MIS Quarterly, vol. 28, no. 1, pp. 75-105, 2004, doi: 10.2307/25148625.",
        "[17] K. Peffers, T. Tuunanen, M. A. Rothenberger and S. Chatterjee, 'A Design Science Research Methodology for Information Systems Research,' Journal of Management Information Systems, vol. 24, no. 3, pp. 45-77, 2007, doi: 10.2753/MIS0742-1222240302.",
        "[18] J. Jordon, L. Szpruch, F. Houssiau et al., 'Synthetic Data - what, why and how?' Royal Society Open Science, vol. 9, art. 211471, 2022, doi: 10.1098/rsos.211471.",
        "[19] Google, 'Cloud Firestore Documentation.' [Online]. Available: https://firebase.google.com/docs/firestore",
        "[20] Spring, 'Spring Boot Reference Documentation.' [Online]. Available: https://docs.spring.io/spring-boot/",
        "[21] Hector Kobbekaduwa Agrarian Research and Training Institute, 'Daily Food Commodities Bulletin.' [Online]. Available: https://www.harti.gov.lk/",
        "[22] Department of Agriculture, Sri Lanka, Agricultural Statistics, Vol. XV, Peradeniya, 2018.",
    ]
    for ref in references:
        doc.add_paragraph(ref, style="Reference")

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
