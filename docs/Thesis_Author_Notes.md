# Thesis completion notes

The Word and PDF thesis files contain eight chapters, your identity and supervisor details, all seven supplied diagrams, enlarged diagram details, ten source-code listings and twelve spaces for screenshots in Appendix B. The reference thesis controls the chapter sequence and formal presentation; its subject matter and personal details have not been copied.

## Before submission

1. Replace each `INSERT SCREENSHOT` box in Appendix B with your chosen screenshot. The accompanying text states what the image should show. Avoid exposing real personal contact details or credentials.
2. Review the author declaration and acknowledgement and adjust them to the University's approved wording and your own experience. Signatures are intentionally blank.
3. Confirm that the title, institution, supervisor's styling and year match your submission requirements.
4. Check every factual description against your final source revision. The supplied diagrams represent an earlier conceptual design; the thesis explains differences such as ARIMA versus the current XGBoost baseline, optional Neo4j and the added Spring service.
5. In Word, update the Table of Contents after inserting images. Figure and code lists are editable caption lists without fixed page numbers. If captions are added or removed, revise those lists as well.
6. Review the literature and references with your supervisor. A matched style does not establish compliance with every University rule.

## Evidence boundaries

- The baseline dataset is synthetic. The recorded production and price R-squared values are historical holdout results, not newly measured field performance. Price-stage evaluation uses dataset production rather than first-stage predictions and does not establish end-to-end revenue accuracy.
- Demand is a production-derived proxy. Planned supply describes participating users. A direct subtraction requires aligned units, area, population and period; the thesis does not claim demonstrated national market balancing.
- No survey, human-subject usability result, income improvement, field agronomic success or physical-device notification delivery result has been invented.
- Current verification on 20 October 2026: Sinhala checks passed 68 component scenarios and 31 canonical option checks; cultivation calendar and interaction checks passed; frontend TypeScript passed; the Python scoring subset passed six tests.
- The full Python suite and targeted Maven calendar run were interrupted without a completed result. They are explicitly not claimed as current passes. An older Spring report dated 13 October 2026 records four passing calendar tests.
- No secrets or service-account files are included in code excerpts. Source-file and recorded-metric SHA-256 values are retained in `.thesis_work/complete/source_hashes.json` for comparison if the code changes later.

## Source excerpts

Listings include the baseline training pipelines, optional HARTI price blend, deterministic crop score, competition calculation, demand gap, active-plan supply aggregation, pending-task rescheduling, Sri Lankan reminder phases and the chronological HARTI model gate. The thesis gives each file path and inspected line range. Some printed lines wrap for page width; use the repository source when running code.

The editable Word file is the master. The supplied PDF reflects the current screenshot placeholders and must be exported again after your edits.
