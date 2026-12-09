from pathlib import Path
from copy import deepcopy
import hashlib, json
from zipfile import ZipFile
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(r'D:\Final year\FYP')
SRC=Path(r'C:\Users\ASUS\Desktop\Smart_Crop_Forecasting_Thesis_Updated.docx')
OUT=ROOT/'docs/Smart_Crop_Forecasting_Thesis_Existing_Systems.docx'
original_hash=hashlib.sha256(SRC.read_bytes()).hexdigest()
d=Document(SRC)
heading=next(p for p in d.paragraphs if p.style.name=='Heading 2' and p.text=='2.4 Comparative Analysis')
heading.text='2.4 Existing Technologies and Systems'
anchor=next(p for p in d.paragraphs if p.style.name=='Caption' and p.text.startswith('Table 2.1'))
added=[]
def para(text,style='Normal'):
    p=anchor.insert_paragraph_before(text,style)
    added.append(text)
    return p
def h(text): return para(text,'Heading 3')
def table(caption,headers,rows,widths):
    p=para(caption,'Caption');p.paragraph_format.keep_with_next=True
    t=d.add_table(rows=1,cols=len(headers));anchor._p.addprevious(t._tbl)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    for c,w in zip(t.columns,widths):c.width=Inches(w)
    for c,text in zip(t.rows[0].cells,headers):c.text=text
    for row in rows:
        cells=t.add_row().cells
        for c,text in zip(cells,row):c.text=text
    pr=t._tbl.tblPr
    borders=OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
    pr.append(borders)
    margins=OxmlElement('w:tblCellMar')
    for side in ['top','left','bottom','right']:
        e=OxmlElement('w:'+side);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');margins.append(e)
    pr.append(margins)
    for ri,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        if ri==0:trpr.append(OxmlElement('w:tblHeader'))
        for c,w in zip(row.cells,widths):
            c.width=Inches(w);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ri==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E6E6');c._tc.get_or_add_tcPr().append(sh)
            for p in c.paragraphs:
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(1)
                p.paragraph_format.line_spacing=1.05;p.paragraph_format.keep_with_next=(ri==0)
                for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10);r.font.bold=(ri==0);r.font.color.rgb=RGBColor(0,0,0)
    return t

para('Existing agricultural systems support different parts of the planning process. Some simulate crop growth, some monitor production and prices, and others deliver advice to farmers. This section reviews the systems identified in the comparison material and considers how their documented functions relate to AgriLanka. The comparison concerns system scope and design; it is not a benchmark of their prediction accuracy.')
para('The review separates a published research prototype from a production service, and a collection of tools from a single application. A feature is treated as documented only where the cited source supports it. An unreported feature is not assumed to be absent. Introduction dates, specific algorithms and deployment claims are omitted where a reliable source could not establish them.')
h('2.4.1 Sri Lankan Crop Planning Research')
para('Agro-Genius is a Sri Lankan research system described in 2019. It uses location and agricultural history to recommend profitable vegetable crops, estimates future prices with ARIMA, and presents cultivation information through an Android application. The study discusses LSTM and Random Forest models and includes linear programming for crop combinations [25]. It is a relevant local example because it connects crop selection with expected prices. The publication does not establish that its recommendations use measured buyer demand or that the system has demonstrated a reduction in market imbalance.')
para('APDSS is also named in the supplied comparison as a Sri Lankan system associated with De Silva and colleagues in 2014. A matching primary publication or official technical description could not be established during this review. It is therefore retained as an unverified entry in the tables, rather than assigning algorithms, capabilities or deployment details to it. Its author, year and full system name require a traceable source before it can support a research claim.')
h('2.4.2 Crop Growth and Farming Systems Models')
para('DSSAT simulates crop development and yield from weather, soil, cultivar and management information. Its daily crop and soil calculations support questions about planting, irrigation and nutrient management [7]. AquaCrop, developed by FAO, focuses on crop yield response to water and supports analysis where water availability limits production [8]. APSIM combines models of crops, soil and management within a farming systems framework [30]. These tools provide ways to examine the consequences of management choices. Applying their results locally still requires suitable inputs and evaluation against observed conditions.')
para('The distinction for this project is the decision being supported. A crop simulation can estimate the effect of a management practice, while a market-oriented recommendation must also consider prices, planned production and buyers. The reviewed descriptions of these models do not establish a ready-made Sri Lankan workflow that connects those functions to a farmer dashboard and activity reminders. This is a scope comparison, not evidence that the models cannot be extended or integrated with other services [7], [8], [30].')
h('2.4.3 Food Security Monitoring and Geospatial Platforms')
para('FAO GIEWS monitors food production, consumption, trade and emerging shortages. It also provides access to food-price information and country cereal balance sheets [9]. These functions make it relevant to both supply and demand at an aggregate level. It would therefore be misleading to describe GIEWS as having no demand-side information. However, national balance monitoring is a different task from tracking the planting commitments and purchase requirements of individual platform users.')
para('CropWatch combines satellite observations and ground information to assess crop conditions, production and agricultural trends at several spatial scales [29]. CCAFS is a programme with a collection of climate and agricultural tools, rather than one forecasting product. Its Regional Agricultural Forecasting Toolbox, CRAFT, supports seasonal production forecasting using climate information and crop modelling [28]. These approaches help explain production risk, but their outputs must be translated into advice that fits a particular farmer and market.')
para('Google Earth Engine provides cloud-based analysis of georeferenced imagery and vector data through APIs and a browser-based coding environment [31]. It can provide the analytical foundation for an agricultural application. Its availability does not, by itself, establish that a crop-yield model, commodity-price forecast or farmer advisory service has been implemented. Those functions depend on the application built on the platform.')
h('2.4.4 Advisory and Agricultural Data Services')
para('eSagu, developed through research at IIIT Hyderabad, provides farm-specific agricultural advice and has been field-tested across several crops [26]. Plantix provides image-based crop-health diagnosis, treatment advice, a fertilizer calculator, cultivation guidance and disease alerts [32]. Both show why advice must be useful during cultivation as well as before planting. Their reviewed descriptions do not establish the same market-balance workflow as AgriLanka; this does not imply that they lack all market-related services.')
para('IBM Watson Decision Platform for Agriculture combines weather, soil, imagery, equipment and farm-operation records to support agricultural decisions. Its published description includes dashboards, alerts and guidance for different stakeholder roles [27]. It is reviewed here as a documented commercial approach; the cited material is not proof of current product availability, pricing or Sri Lankan deployment. The aWhere API documentation describes weather observations, forecasts and agronomic calculations for integration into other software [33]. These data services can support a decision system, but their presence alone does not establish a commodity-price forecast or demand-balancing application.')
h('2.4.5 Comparison of System Scope and Capabilities')
para('Table 2.1 retains the broad comparison of representative approaches. Tables 2.2 to 2.4 extend it to the systems identified in the supplied comparison. Provider and access descriptions identify the documented approach, rather than guaranteeing present service availability. The limitations are assessed in relation to this thesis, not presented as general defects in the systems.')

# Insert the detailed comparisons after the existing summary table, before the research gap.
anchor=next(p for p in d.paragraphs if p.style.name=='Heading 2' and p.text=='2.5 Research Gap')
table('Table 2.2  Existing systems and their documented scope',
['System','Provider or context','Main purpose and access'],[
('Agro-Genius [25]','SLIIT; Sri Lankan research prototype','Android crop and price recommendation with crop-combination optimization.'),
('APDSS','Unverified entry in supplied comparison','Primary source needed; developer, date and implementation not established.'),
('FAO GIEWS [9]','FAO; global food-security monitoring','Web reports and data on production, consumption, trade and prices.'),
('eSagu [26]','IIIT Hyderabad; Indian advisory research','Farm-specific agricultural advice through an IT-supported service.'),
('IBM Watson Agriculture [27]','IBM; documented commercial platform','Electronic field records, analytics, dashboards and stakeholder guidance.'),
('CCAFS tools and CRAFT [28]','CGIAR CCAFS; climate and agriculture research','Tool collection; CRAFT addresses seasonal crop-production forecasting.'),
('CropWatch [29]','Chinese Academy of Sciences research context','Web-based crop monitoring and bulletins using satellite and ground data.'),
('DSSAT [7]','DSSAT research community','Desktop crop simulation and management analysis using crop, soil and weather data.'),
('AquaCrop [8]','FAO','Crop-water productivity model; GUI and programmatic or batch implementations.'),
('APSIM [30]','APSIM Initiative; farming systems research','Modular simulation software; Next Generation supports multiple operating systems.'),
('Google Earth Engine [31]','Google','Cloud geospatial analysis with APIs and a browser-based Code Editor.'),
('Plantix [32]','Plantix','Android crop-health diagnosis, cultivation advice and disease alerts.'),
('aWhere [33]','aWhere; documented API platform','Weather and agronomic data access, including an R integration library.')
],[1.25,1.55,3.42])
para('The system categories matter when interpreting the comparison. For example, CCAFS tools cannot be assigned one algorithm, and Google Earth Engine cannot be assigned one crop-prediction model. APDSS remains outside the evidence-based comparison until its source is identified.')
table('Table 2.3  Methods and information used by existing systems',
['System','Documented methods or inputs','Relevance and boundary'],[
('Agro-Genius [25]','LSTM, Random Forest, ARIMA and linear programming; crop, location and price history.','Connects crop choice and expected price; buyer-demand measurement not established.'),
('APDSS','Not verified.','No method or input claims made.'),
('FAO GIEWS [9]','Production, consumption, trade, food prices and earth-observation information.','Aggregate food-security and market monitoring; not a participant planting calendar.'),
('eSagu [26]','Farm-specific information and agricultural advisory knowledge.','Personalized advice; specific forecasting algorithms not established here.'),
('IBM Watson Agriculture [27]','AI and analytics over weather, soil, imagery, IoT and farm records.','Field and stakeholder insights; no specific model family assumed.'),
('CCAFS and CRAFT [28]','Seasonal climate forecasts, crop simulation and spatial analysis.','Production forecasting and climate risk; capabilities vary across tools.'),
('CropWatch [29]','Satellite and ground indicators of weather, crop conditions and production.','Regional monitoring; not evidence of farm-level buyer matching.'),
('DSSAT [7]','Process-based crop simulation; daily weather, soil, cultivar and management.','Evaluates management scenarios; needs suitable local inputs and validation.'),
('AquaCrop [8]','Crop-water response modelling with environment and management inputs.','Useful for water-limited production analysis; not a commodity-price model.'),
('APSIM [30]','Connected farming-system models.','Supports simulation; results depend on selected models and configuration.'),
('Google Earth Engine [31]','Geospatial algorithms, imagery, vectors and user-defined analysis.','Infrastructure for custom models; no universal forecasting output.'),
('Plantix [32]','Crop images, diagnosis and crop-specific advisory functions.','Crop-health and cultivation support; demand balancing not established.'),
('aWhere [33]','Weather observations, forecasts and agronomic calculations.','Data for downstream applications; price forecasting not established.')
],[1.25,2.55,2.42])
para('Table 2.4 uses D for a documented function, S for a related function at a different scale or through a custom implementation, and NR where the reviewed source does not establish the function. U indicates an unverified system. These labels describe the reviewed evidence, not a numerical score. Market context includes price information and does not necessarily mean a future-price forecast. Demand or balance information includes aggregate consumption and trade, so it should not be interpreted as direct measurement of buyer orders.')
table('Table 2.4  Comparison of forecasting and coordination functions',
['System','Crop or production estimate','Price or market context','Demand or balance information','Farmer advice or actions'],[
('Agro-Genius [25]','D','D','NR','D'),
('APDSS','U','U','U','U'),
('FAO GIEWS [9]','D','D','D','S'),
('eSagu [26]','NR','NR','NR','D'),
('IBM Watson Agriculture [27]','D','S','NR','D'),
('CCAFS and CRAFT [28]','D','NR','NR','S'),
('CropWatch [29]','D','NR','NR','S'),
('DSSAT [7]','D','S','NR','D'),
('AquaCrop [8]','D','NR','NR','D'),
('APSIM [30]','D','NR','NR','D'),
('Google Earth Engine [31]','S','NR','NR','S'),
('Plantix [32]','NR','NR','NR','D'),
('aWhere [33]','NR','NR','NR','S'),
('AgriLanka prototype','D','D','S','D')
],[1.50,1.18,1.18,1.18,1.18])
para('For simulation tools, farmer actions refer to evaluating management choices, not necessarily a farmer-operated mobile interface. DSSAT includes economic-risk analysis, which is related to market decisions but is not the same as a stand-alone commodity-price forecast [7]. Similarly, the IBM material discusses trading and supply-chain use, without establishing a specific short-term price-forecasting model [27].')
h('2.4.6 Implications for AgriLanka')
para('The reviewed systems provide useful foundations in crop simulation, market monitoring, geospatial analysis and agricultural advice. The contribution pursued by AgriLanka is to connect those decisions in a Sri Lankan workflow: a farmer reviews recommendations, selects a crop, confirms a cultivation plan, follows scheduled activities and can reach buyers. Confirmed plans then contribute to the platform\'s planned-supply signal. The same plan can be reached from the home screen, while reminders support irrigation, fertilizer and other time-dependent activities.')
para('This integration does not establish that AgriLanka is more accurate than the reviewed systems or that no other integrated platform exists. Its demand estimate is a proxy, and its planned supply covers participating users rather than the entire market. Mobile access, bilingual presentation and notifications are implementation characteristics; their effect on farmer adoption and market outcomes still requires field evaluation. The comparison therefore supports the design requirements and the scope of the research gap, without claiming proven market impact.')

# Add table entries to the existing static list of tables.
list_anchor=next(p for p in d.paragraphs if p.style.name=='Heading 1' and p.text=='LIST OF CODE LISTINGS')
for text in ['Table 2.2  Existing systems and their documented scope','Table 2.3  Methods and information used by existing systems','Table 2.4  Comparison of forecasting and coordination functions']:
    # Keep the chapter 2 entries together rather than appending them after other chapters.
    first=next(p for p in d.paragraphs if p.style.name=='Normal' and p.text.startswith('Table 3.1'))
    first.insert_paragraph_before(text,'Normal')

references=[
"[25] T. Selvanayagam, S. Sinnaththambi, P. Palendrarajah, M. P. Manogarathash, A. Gamage and D. Kasthurirathna, 'Agro-Genius: Crop Prediction Using Machine Learning,' International Journal of Innovative Science and Research Technology, vol. 4, no. 10, 2019. [Online]. Available: https://rda.sliit.lk/bitstreams/1d6e1ec3-0c88-4896-a646-d79950d934a8/download (accessed 26 October 2026).",
"[26] IIIT Hyderabad, 'Prof. P Krishna Reddy,' institutional account of eSagu farm-specific agro-advisory research. [Online]. Available: https://blogs.iiit.ac.in/monthly_news/prof-p-krishna-reddy-3/ (accessed 26 October 2026).",
"[27] IBM, Watson Decision Platform for Agriculture, 2019. [Online]. Available: https://www.ibm.com/downloads/documents/us-en/107a02e949c8f555 (accessed 26 October 2026).",
"[28] CGIAR Research Program on Climate Change, Agriculture and Food Security, 'Climate Services and Safety Nets Tools,' and Theme 2 Technical Report 2012. [Online]. Available: https://ccafs.cgiar.org/research/climate-services-and-safety-nets/tools and https://ccafs.cgiar.org/sites/default/files/assets/docs/TL_2_Technical_report_2012.pdf (accessed 26 October 2026).",
"[29] CropWatch, 'CropWatch Cloud: Methodology.' [Online]. Available: https://cloud.cropwatch.com.cn/web/method (accessed 26 October 2026).",
"[30] APSIM Initiative, 'The next generation of APSIM,' APSIM Documentation. [Online]. Available: https://docs.apsim.info/docs/ (accessed 26 October 2026).",
"[31] Google, 'Get Started with Earth Engine,' Google Earth Engine Documentation. [Online]. Available: https://developers.google.com/earth-engine/guides/getstarted (accessed 26 October 2026).",
"[32] Plantix, 'How to Download Plantix App to your Android Phone.' [Online]. Available: https://plantix.net/en/download/ (accessed 26 October 2026).",
"[33] aWhere, 'aWhere API R Package: Complete Documentation.' [Online]. Available: https://github.com/aWhereAPI/aWhere-R-Library/blob/master/documentation/complete-documentation.md (accessed 26 October 2026)."
]
ref24=next(p for p in d.paragraphs if p.text.startswith('[24]'))
refanchor=ref24._p.getnext()
for text in references:
    p=d.add_paragraph(text,'Reference');refanchor.addprevious(p._p)

# Preserve the source's page and style setup; request field refresh on opening.
settings=d.settings.element
upd=settings.find(qn('w:updateFields'))
if upd is None:upd=OxmlElement('w:updateFields');settings.append(upd)
upd.set(qn('w:val'),'true')
d.save(OUT)
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==original_hash
with ZipFile(SRC) as a,ZipFile(OUT) as b:
    images=lambda z:sorted(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/'))
    assert images(a)==images(b),'Existing images changed'
audit={'source':str(SRC),'source_sha256':original_hash,'output':str(OUT),'added_tables':3,'new_references':9,'added_paragraphs':len(added)}
(ROOT/'.thesis_work/complete/existing_systems_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
