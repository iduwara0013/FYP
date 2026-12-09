from pathlib import Path
from copy import deepcopy
from collections import Counter
from zipfile import ZipFile
import json, hashlib
from docx import Document
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

root=Path(r'D:\Final year\FYP')
work=root/'.thesis_work/appendices'
src=root/'docs/Smart_Crop1_Updated.docx'
out=root/'docs/Smart_Crop1_With_Test_and_ML_Appendices.docx'
doc=Document(src);diag=json.loads((work/'diagnostics.json').read_text())
diag['hashes']={k.replace('\\','/'):v for k,v in diag['hashes'].items()}
old_images=len(doc.inline_shapes);old_refs=[p.text for p in doc.paragraphs if p.style.name=='Reference'];old_code=[p.text for p in doc.paragraphs if p.style.name=='Code']

def para(text,style='Normal',break_before=False):
 p=doc.add_paragraph(text,style=style)
 p.paragraph_format.page_break_before=break_before
 return p
def table(caption,headers,rows,widths):
 cp=para(caption,'Caption');cp.paragraph_format.keep_with_next=True
 t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
 for g,w in zip(t._tbl.tblGrid.gridCol_lst,widths):g.set(qn('w:w'),str(round(w*1440)))
 for rowdata,row in [(headers,t.rows[0])]+[(r,t.add_row()) for r in rows]:
  for c,w,s in zip(row.cells,widths,rowdata):c.width=Inches(w);c.text=s
 for i,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if i==0:pr.append(OxmlElement('w:tblHeader'))
  for c in row.cells:
   tc=c._tc.get_or_add_tcPr();s=OxmlElement('w:shd');s.set(qn('w:fill'),'E7E6E6' if i==0 else ('F5F7F8' if i%2==0 else 'FFFFFF'));tc.append(s)
   v=OxmlElement('w:vAlign');v.set(qn('w:val'),'center');tc.append(v)
   mar=OxmlElement('w:tcMar')
   for side in ['top','left','bottom','right']:
    m=OxmlElement('w:'+side);m.set(qn('w:w'),'70');m.set(qn('w:type'),'dxa');mar.append(m)
   tc.append(mar)
   for p in c.paragraphs:
    p.alignment=0;p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(0);p.paragraph_format.line_spacing=1.05
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(9.5);r.font.bold=i==0;r.font.color.rgb=RGBColor(0,0,0)
  if i==0:
   for p in row.cells[0].paragraphs:p.paragraph_format.keep_with_next=True
  for c in row.cells:
   for p in c.paragraphs:p.paragraph_format.keep_with_next=i==0
 borders=OxmlElement('w:tblBorders')
 for side in ['top','left','bottom','right','insideH','insideV']:
  b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
 t._tbl.tblPr.append(borders)
 return t

# Add contextual pointers without changing the earlier verification record.
anchor=next(p for p in doc.paragraphs if p.style.name=='Heading 3' and p.text=='6.1.1 Requirements Traceability')
anchor.insert_paragraph_before('Appendix E provides functional test-case specifications and a supplementary component verification run dated 29 October 2026. Table 6.1 retains the earlier verification record; the appendix distinguishes the new run from historical Spring reports and unexecuted integration scenarios.',style='Normal')
anchor=next(p for p in doc.paragraphs if p.style.name=='Heading 2' and p.text=='6.3 Performance Evaluation')
anchor.insert_paragraph_before('Appendix F presents additional machine learning evaluation figures for the production and price models discussed in Section 6.2.4. The diagnostics reproduce the recorded seeded synthetic holdout and support the limitations discussed in Section 6.3.1; they do not establish observed-farm or end-to-end forecast accuracy.',style='Normal')

para('APPENDIX E  FUNCTIONAL TEST-CASE SPECIFICATION','Heading 1',True)
para('E.1 Scope and evidence','Heading 2')
para('This appendix specifies functional checks for AgriLanka and records the evidence available for each. The additional run on 29 October 2026 used the existing scoring, cultivation and translation checks without live Firebase, HARTI, weather or LLM credentials. Component harnesses replace host and service dependencies; they do not establish live HTTP integration, database persistence or native push delivery.')
para('Pass means the named suite completed successfully in the additional run. Historical pass refers to a stored Spring report dated 26 October 2026, not a fresh execution. Not run identifies a specified scenario without a completed result in this appendix. Several scenarios share a test suite; the number of scenarios is not the number of independent automated tests.')
table('Table E.1  Supplementary verification record', ['Evidence','Command or source','Result and date'],[
 ['SCORE','apps/Backend/python_backend: .venv\\Scripts\\python.exe -m pytest tests/test_scoring.py -q','6 passed in 0.07 seconds; 29 October 2026.'],
 ['CAL','Repository root: node scripts/check-cultivation.cjs','Exit 0; calendar, rollover, history, fertilizer timing, weather fallback and Sinhala assertions passed; 29 October 2026.'],
 ['UI','Repository root: node scripts/check-cultivation-ui.cjs','Exit 0; duplicate prevention, quantity records, postponement, harvest closure and six bilingual tabs passed; 29 October 2026.'],
 ['LANG','Repository root: node scripts/check-form-translations.cjs','Exit 0; 68 Sinhala component scenarios, 31 canonical options, interpolation, errors and language switching passed; 29 October 2026.'],
 ['JAVA-SCHEDULE','Stored TEST-com.smartcrop.backend.service.CultivationScheduleTest.xml','4 tests, 0 failures, 0 errors; report dated 26 October 2026. Not rerun for this appendix.'],
 ['JAVA-CANCEL','Stored TEST-com.smartcrop.backend.controller.CultivationCancellationTest.xml','4 tests, 0 failures, 0 errors; report dated 26 October 2026. Mocked Firestore transactions; not rerun.'],
 ],[1.0,3.5,2.55])
para('SCORE uses the project Python environment. CAL, UI and LANG use the existing JavaScript harnesses. The two Java reports are under apps/Backend/Spring_Backend/target/surefire-reports. Model inference and figure generation are separate from these functional checks. No full Python-suite, fresh Maven-suite, penetration or physical-device notification pass is claimed here.')

headers=['Case / FR','Preconditions and steps','Expected result','Recorded result and evidence','Status']
widths=[.65,1.65,1.7,2.35,.7]
para('E.2 Scoring and numerical checks','Heading 2',True)
para('These pure-function cases support FR03 and the numerical calculations used by FR02. They validate implementation rules rather than demand measurement, forecast accuracy or agricultural outcomes.')
table('Table E.2  Scoring and numerical test cases',headers,[
 ['E01 / FR03','Call demand_gap with demand 50 and supply 30, then supply 60.','Return +20 and -10 respectively.','SCORE: test_demand_gap_positive_and_negative passed.','Pass'],
 ['E02 / FR03','Evaluate competition for 2, 15 and 40 participating farmers using the test demand/supply inputs.','Return Low, Medium and High for the corresponding examples.','SCORE: test_competition_levels passed.','Pass'],
 ['E03 / FR03','Evaluate competition scores for farmer counts from 0 through 59.','Every score remains within 0–100.','SCORE: test_competition_score_within_bounds passed.','Pass'],
 ['E04 / FR02','Calculate revenue for 12 t/ha, 2 ha and Rs 180/kg without costs.','Return 24,000 kg and Rs 4,320,000 labelled Expected Gross Revenue.','SCORE: test_revenue_without_cost_is_gross_revenue passed.','Pass'],
 ['E05 / FR02','Calculate revenue using the test input with Rs 80/kg production cost.','Use the Expected Profit label when cost is supplied.','SCORE: test_revenue_with_cost_is_profit passed. This assertion checks the label.','Pass'],
 ['E06 / FR03','Evaluate the supplied factor vector and a perfect positive vector with zero risk.','Score stays within bounds; perfect positives and zero risk return 95.','SCORE: test_crop_score_normalized_to_100 passed. The score is not a success probability.','Pass'],
 ],widths)

para('E.3 Cultivation and language checks','Heading 2',True)
para('CAL tests the cultivation library. UI exercises the actual cultivation screen logic using controlled React Native, persistence and prediction dependencies. Passing UI does not establish that a live Firestore write succeeded.')
table('Table E.3  Cultivation and language test cases',headers,[
 ['E07 / FR05','Check an invalid date, leap day, year rollover and a UTC instant crossing Sri Lankan midnight.','Reject 2026-02-30; accept 2028-02-29; roll 2026-12-31 to 2027-01-01; preserve the local field date.','CAL: all date assertions passed.','Pass'],
 ['E08 / FR04','Create a Tomato calendar for 2026-10-20 with duration 98 days; inspect activities.','Harvest is 2027-01-26; activity IDs are unique; fertilizer offsets are -2, 21 and 42; harvest is last.','CAL: calendar and fertilizer assertions passed. This is schedule logic, not agronomic validation.','Pass'],
 ['E09 / FR05','Complete the first activity, then move planting from 20 to 22 October.','Completed due date remains; pending dates move two days; harvest becomes 2027-01-28.','CAL: reschedulePlanting assertions passed.','Pass'],
 ['E10 / FR06','Use irrigation forecasts with 12 mm rain, 4 mm rain, 35 C heat, stale data and no data.','Return heavy-rain, rain, heat and unavailable guidance; a Sinhala fallback is present.','CAL: weatherAdvice assertions passed. Forecast responses are controlled test inputs.','Pass'],
 ['E11 / FR04','Press Create crop plan, rerender and save again. Confirmation and persistence are mocked.','Confirm once, retain CP-TEST and generate the activity calendar without duplicate confirmation.','UI: confirmCalls remains 1 and the saved plan contains more than 30 activities.','Pass'],
 ['E12 / FR05','Complete the selected fertilizer activity with quantity 12 kg and a note; test postponement.','Store completed status, quantity and note. Postponement retains the ID and changes its due date.','UI: completion and Postpone one day assertions passed.','Pass'],
 ['E13 / FR05','Record 1,500 kg harvest at Rs 120/kg using the controlled Records tab.','Store harvest quantity and disable reminders in the saved cultivation object.','UI: quantity and remindersEnabled assertions passed. Live supply removal is not exercised.','Pass'],
 ['E14 / FR09','Render all six cultivation tabs in both languages; run the form-translation harness.','Tabs render; tested labels/errors translate while canonical options remain unchanged.','UI and LANG passed; 68 component scenarios and 31 option checks are recorded.','Pass'],
 ],widths)

para('E.4 Historical reminder and cancellation checks','Heading 2',True)
para('The following cases are supported by stored unit-test reports dated 26 October 2026. They were inspected on 29 October but not rerun. Firestore is mocked in cancellation tests; comparing a supplied farmerId with the stored ID is a consistency check and does not establish verified-token authorization.')
table('Table E.4  Historical Spring test cases',headers,[
 ['E15 / FR07','Evaluate pending, completed and skipped activities at advance, due and overdue times in Asia/Colombo.','Pending tasks produce upcoming/due/overdue phases at the expected times; completed/skipped tasks do not notify.','JAVA-SCHEDULE: dueTimeAndAdvanceNotice and completedAndSkippedNeverNotify are in the 4-test passing report.','Historical pass'],
 ['E16 / FR06','Validate duplicate activity IDs, invalid dates and controlled weather conditions.','Reject invalid schedules; provide heavy-rain, irrigation and unavailable-weather messages, including Sinhala.','JAVA-SCHEDULE: rejectsDuplicateIdsAndBadDates and weatherAdviceIncludesUnavailableAndSinhala are recorded as passed.','Historical pass'],
 ['E17 / FR05','Cancel active plan-1 for farmer-1 in a mocked transaction; cancel it again.','Set cancelled status and time, disable reminders, preserve activity history; repeated cancellation makes no update.','JAVA-CANCEL: cancelsWithoutDeletingHistory and repeatedCancellationIsSafe are recorded as passed.','Historical pass'],
 ['E18 / FR05','Attempt cancellation for another farmer, a missing plan and a completed plan.','Return 403, 404 and 409 respectively; do not update rejected records.','JAVA-CANCEL: rejectsOtherFarmerAndMissingPlan and completedPlansCannotBeCancelled are recorded as passed.','Historical pass'],
 ],widths)

para('E.5 Integration scenarios without completed results','Heading 2',True)
para('These specifications identify remaining evidence needs. They are not failed tests and must not be presented as completed passes. Execute them against an isolated deployment with test accounts and retain dated logs before updating their status.')
table('Table E.5  Unexecuted integration test specifications',headers,[
 ['E19 / FR01','Use test farmer, buyer and administrator accounts; send missing/invalid tokens and request another user\'s plan.','Reject unauthorized requests and load only the permitted role/owner records.','No authenticated end-to-end deployment execution recorded in this appendix.','Not run'],
 ['E20 / FR02–03','Submit valid and invalid farm inputs through the live client; repeat with a stopped model/data service.','Return correctly labelled units and provenance; validate inputs and expose unavailable/fallback states.','Saved-model diagnostics are in Appendix F; they do not execute this live integration scenario.','Not run'],
 ['E21 / FR07','On a physical device, grant notification permission; receive a due reminder with the app closed and open its link.','Reach the correct plan/activity; completion, rescheduling and cancellation suppress obsolete reminders.','Native permission, delivery, receipt and deep-link completion were not tested here.','Not run'],
 ['E22 / FR08','With separate test farmer/buyer accounts, publish a listing, review a requirement and progress a trade interaction.','Persist correct counterpart and workflow state; prevent unauthorized changes. Payment settlement remains outside scope.','No completed two-account trade integration result recorded in this appendix.','Not run'],
 ],widths)

para('APPENDIX F  ADDITIONAL MACHINE LEARNING EVALUATION FIGURES','Heading 1',True)
para('F.1 Diagnostic scope and reproduction','Heading 2')
para('This appendix provides the additional diagnostic plots referred to in Section 6.2.4 and discussed in Section 6.3.1. It includes exploratory data analysis panels, a Pearson correlation heatmap, grouped feature importance charts, actual-versus-predicted plots, residual plots and per-crop errors for AgriLanka\'s two baseline XGBoost models: production and price. It does not describe four separate ML components.')
para('The figures were generated on 29 October 2026 from the existing 20,000-row, 14-column synthetic CSV and saved model artifacts, without retraining. The dataset covers 18 crops, seven districts and 2016–2024 scenarios, with no missing cells detected. EDA and correlations use the complete dataset; prediction and error plots recreate the 80/20 split with random_state 42, giving 4,000 test rows per stage.')
para('Price evaluation receives known dataset production and relative supply based on medians computed before splitting, matching the recorded baseline evaluation. It therefore excludes first-stage error propagation and retains the reference-statistic limitation. These figures assess synthetic fit, not future-year accuracy, observed farm outcomes, the optional HARTI blend, demand accuracy or end-to-end revenue.')
table('Table F.1  Reproduced separate-stage holdout metrics',['Stage','Test rows','R-squared','MAE','RMSE'],[
 ['Production','4,000',f"{diag['models']['production']['r2']:.4f}",f"{diag['models']['production']['mae']:,.1f} kg",f"{diag['models']['production']['rmse']:,.1f} kg"],
 ['Price','4,000',f"{diag['models']['price']['r2']:.4f}",f"Rs {diag['models']['price']['mae']:.2f}/kg",f"Rs {diag['models']['price']['rmse']:.2f}/kg"],
 ],[1.3,1.0,1.2,1.75,1.85])
para('Reproduction used Python '+diag['versions']['python']+', scikit-learn '+diag['versions']['scikit_learn']+' and XGBoost '+diag['versions']['xgboost']+'. Inference used one worker thread; no stored model was changed. The loader emitted a serialized-model compatibility warning, but the reproduced aggregate metrics match the thesis values to the reported precision.')
para('Dataset SHA-256: '+diag['hashes']['sri_lanka_vegetable_dataset.csv'])
para('Production model SHA-256: '+diag['hashes']['src/models/yield_prediction_model.joblib'])
para('Price model SHA-256: '+diag['hashes']['src/models/price_prediction_model.joblib'])

figures=[
 ('Synthetic dataset distributions','The four panels show land area, rainfall, total production and price distributions across all 20,000 synthetic records. Production and area have long right tails, so aggregate kilogram errors should also be examined by crop and scale.'),
 ('Crop and district coverage','Counts describe the composition of the synthetic dataset, not real participation or regional supply. Their uneven coverage helps explain why aggregate metrics need crop-level interpretation.'),
 ('Pearson correlation heatmap','The heatmap includes numeric inputs and derived outcomes, including yield, production and total revenue. Strong correlations can reflect the synthetic construction or arithmetic relationships. Outcomes shown here are not additional production-model inputs; correlation is not causation.'),
 ('Grouped XGBoost feature importance','Built-in normalized model importances are summed across one-hot columns for each original input. Crop accounts for about 44.9% of production importance and 93.2% of price importance. These model-specific values are not causal effects, agronomic prescriptions or independent evidence of field performance.'),
 ('Actual versus predicted values','Each panel uses 4,000 held-out synthetic records and a diagonal agreement line. The price panel uses known dataset production, not production predictions. The plotted results reproduce the separate-stage metrics in Table F.1.'),
 ('Residual diagnostics','Residuals are actual minus predicted. Positive values indicate underprediction. The panels show residuals against predictions and their distributions for each target. Production residual spread increases at larger scales; apparent patterns should be checked using observed farm records before generalization.'),
 ('Mean absolute error by crop','Per-crop MAE uses the same seeded test rows, with sample counts beside the bars. Production errors are total kilograms, so crop differences also reflect farm area and production scale. These values do not rank agronomic suitability or establish statistically significant model differences.'),
]
fig_section=doc.add_section(WD_SECTION.NEW_PAGE)
fig_section.orientation=WD_ORIENT.LANDSCAPE
fig_section.page_width=Inches(16.54);fig_section.page_height=Inches(11.69)
fig_section.left_margin=Inches(.65);fig_section.right_margin=Inches(.65)
fig_section.top_margin=Inches(.65);fig_section.bottom_margin=Inches(.65)
for i,(title,explanation) in enumerate(figures,1):
 para(f'F.{i+1} {title}','Heading 2',i>1)
 para(explanation)
 p=para('');p.alignment=1;p.paragraph_format.keep_with_next=True
 p.add_run().add_picture(str(work/f'figure_F{i}.png'),width=Inches(13.0))
 cp=para(f'Figure F.{i}  {title}','Caption');cp.alignment=1

# Extend the existing static lists; the Word TOC is refreshed during rendering.
figure_anchor=next(p for p in doc.paragraphs if p.style.name=='Heading 1' and p.text=='LIST OF TABLES')
for i,(title,_) in enumerate(figures,1):figure_anchor.insert_paragraph_before(f'Figure F.{i}  {title}',style='Normal')
table_anchor=next(p for p in doc.paragraphs if p.style.name=='Heading 1' and p.text=='LIST OF CODE LISTINGS')
for title in ['Table E.1  Supplementary verification record','Table E.2  Scoring and numerical test cases','Table E.3  Cultivation and language test cases','Table E.4  Historical Spring test cases','Table E.5  Unexecuted integration test specifications','Table F.1  Reproduced separate-stage holdout metrics']:
 table_anchor.insert_paragraph_before(title,style='Normal')
assert len(doc.inline_shapes)==old_images+7
assert [p.text for p in doc.paragraphs if p.style.name=='Reference']==old_refs
assert [p.text for p in doc.paragraphs if p.style.name=='Code']==old_code
doc.save(out)
audit={'output':str(out),'input':str(src),'input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'images_before':old_images,'images_after':len(doc.inline_shapes),'references_unchanged':True,'code_unchanged':True,'test_cases':22,'figures':7,'date':'29 October 2026'}
(work/'appendices_audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
