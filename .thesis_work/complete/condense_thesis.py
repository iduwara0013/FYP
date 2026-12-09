from docx import Document
from docx.oxml import OxmlElement
from copy import deepcopy
from pathlib import Path
import re, json, hashlib

ROOT=Path(r'D:\Final year\FYP')
src=ROOT/'docs/Smart_Crop_Forecasting_Thesis_With_Screenshots.docx'
out=ROOT/'docs/Smart_Crop_Forecasting_Thesis_Condensed.docx'
doc=Document(src)
original=list(doc.paragraphs)
# Paragraph IDs refer to the unmodified screenshot-inclusive master.
replacements={}
def add(block):
    for line in block.strip().splitlines():
        idx, text=line.split('|',1)
        replacements[int(idx)]=text.strip()

add('''
23|Farmers choose crops before knowing harvest conditions. Weather forecasts and current prices help, but do not compare intended cultivation with planned supply and possible demand. This research develops AgriLanka, a mobile information-technology framework connecting crop forecasting and market coordination for Sri Lankan farmers, buyers and administrators.
24|AgriLanka combines an Expo/React Native client, Spring Boot operational API, Flask prediction services, FastAPI recommendations and Cloud Firestore. Two XGBoost pipelines estimate production and baseline price. Deterministic scoring combines yield, price, demand, planned supply, competition, weather, revenue and risk. Selected recommendations become cultivation plans with preparation, fertilizer review, weather-aware irrigation and harvest reminders. Discovery and trade workflows connect farmers with buyers.
25|Evaluation combines repository inspection, automated component and calendar checks, translation checks, backend unit tests and recorded model results. Synthetic holdout R-squared is 0.9102 for production and 0.9691 for price. These describe synthetic fit, not observed-farm or end-to-end revenue accuracy. Demand remains a production-derived proxy; planned supply covers participating users.
26|The artifact connects recommendations with cultivation activities. Improved farmer income or reduced national price volatility has not been established. Further work requires observed-farm validation, comparable demand and supply periods and locations, farmer usability studies and stronger access controls.
30|I thank my supervisor, Dr. (Maj) RMM Pradeep (Retd), the University and programme staff, public agricultural institutions and the software-library maintainers whose work supported this prototype.
31|Public information from the Department of Agriculture, Department of Census and Statistics, HARTI and FAO informed the agricultural context. This acknowledgement does not imply institutional endorsement.
188|Agriculture supports Sri Lanka's food security, rural livelihoods, regional employment and agricultural prices. It contributed 8.3 percent of GDP in 2023, when agricultural output increased by 2.6 percent [1]. National figures do not tell individual farmers what to plant, how much land to use, which season to choose or what market conditions to expect.
189|Weather, production and prices change between planting and harvest. Farmers draw on experience, current prices, neighbours and extension advice, but shared reactions can create oversupply. A high price encourages planting; excess harvest then lowers prices, discouraging the next crop and potentially causing shortages. This delayed response follows the agricultural cobweb mechanism [2].
190|Digital agriculture can bring weather, soil and crop information into planning. Yield alone is insufficient: farmers also need expected prices, gross income, supply-demand estimates and potential buyers. Clear sources distinguish observations from modelled values.
191|AgriLanka connects farmers, buyers and administrators. The bilingual English/Sinhala client provides profiles, land information, location-based weather, HARTI prices, two-stage production and price prediction, recommendations, growing plans and Trade Hub. Buyers manage requirements, discover farmers and review markets; administrators monitor services and operational logs.
192|Confirmed plans contribute to participating-user supply estimates. Recommendations compare this supply with a demand baseline and show gaps, competition, risk and expected gross income. These are uncertain planning signals; AgriLanka does not control or optimally balance the national market.
194|Sri Lankan smallholders lack one accessible tool combining farm context, production and price estimates, live markets, weather, planned supply, estimated demand and buyers. Government bulletins, weather services, spreadsheets and specialist tools provide separate information that farmers must interpret before cultivation decisions.
195|Separate yield and price estimates can obscure financial risk. Price models may miss crop-specific production associated with oversupply. Forecasts also need visible cultivation intentions and buyer links to support coordination.
196|Integration requires authentication, role profiles, operational records, public data, machine-learning inference, deterministic scoring, bilingual interfaces, intermittent-network handling and administrative oversight. Stable contracts and clear failure states are essential.
197|This research integrates these functions into a mobile decision-support artifact and distinguishes real, estimated, demonstration and unavailable values.
199|Yield and price research offers machine-learning, statistical, ensemble and deep-learning approaches [3], [4]. Extension and market services provide advice and prices. The gap concerns their integration at the point of a farmer's decision.
200|Few reviewed systems connect farm context and two-stage production-price estimates with cultivation intentions, demand, live prices, weather, competition and risk, then provide bilingual delivery, buyer interaction and explicit provenance.
201|AgriLanka links prediction, recommendation, planning and trade. Production feeds price estimation through relative supply; confirmed plans provide a supply signal. Explicit weights control rankings, while an optional language model explains them without changing scores.
209|The aim is to design, implement and evaluate AgriLanka as an accessible bilingual framework combining Sri Lankan crop forecasting, weather, supply-demand analysis, market information and farmer-buyer interaction.
219|Scope includes registration, profiles, dashboards, GPS-assisted weather, HARTI prices, prediction, recommendations, growing plans, notifications, people discovery, Trade Hub and administration. Services use Expo/React Native, Spring Boot, Firestore, Flask and FastAPI, with optional LLM and Neo4j integrations.
220|Modelling uses 20,000 domain-anchored synthetic records covering 18 crops, seven districts and 2016–2024, with an 80/20 holdout. HARTI supplies live prices and a separate guarded historical-price process. Units and terminology follow Sri Lankan rupees, regions and Yala/Maha seasons.
221|Excluded are national policy simulation, binding commodity contracts, payments, clinically validated disease diagnosis, long-horizon climate downscaling and a representative field trial. Revenue excludes profit calculations unless costs are supplied.
224|Farmers can review production, price, relative supply and gross revenue before planning. Buyers can find profiles, requirements, listings and communication options. Bringing these together does not remove production or market risk.
226|The academic contribution combines design science with a working artifact: crop-normalized relative supply connects two prediction stages, while deterministic scoring remains separate from optional language generation. Field data can support further testing.
228|Aggregated plans could reveal crop, season and regional concentration to extension officers. Institutional use and community coordination still require representative adoption, governance, security and validation.
238|Chapters 2–3 review literature and explain methods. Chapters 4–5 describe design and implementation. Chapter 6 evaluates the evidence; Chapter 7 concludes and prioritizes future work. Appendices contain use cases, screenshots, code and reproduction details.
241|This chapter connects agricultural markets, yield and price modelling, supply-demand coordination, public data, mobile access and buyer platforms to the requirements of an integrated crop-planning artifact.
244|Sri Lankan agriculture covers plantation crops, paddy, field crops, vegetables, fruit, livestock, fisheries and related services [1]. Vegetable perishability, short marketing windows, regional concentration and price changes create agronomic and market uncertainty.
245|The Department of Agriculture, HARTI, Department of Census and Statistics and Central Bank provide agronomic, production, market and economic information at different frequencies and scales. Integration requires source dates, normalized names and units, and explicit missing-data handling.
246|HARTI links farmer decisions and vegetable-price volatility in Sri Lanka [5], supporting information that can influence planting rather than merely report past prices.
248|The cobweb theorem describes delayed supply responses to earlier prices [2]. High prices encourage planting, excess harvest lowers prices, and reduced planting may create shortages. Expectations and supply-demand slopes determine whether cycles converge, diverge or persist.
249|Weather shocks, quality, transport, imports, storage, market power, holidays and policy also affect prices. AgriLanka adds supply signals through crop-normalized farm production and expected demand minus participating-user planned supply.
252|Positive gaps suggest unmet demand; negative gaps suggest oversupply. These estimates do not forecast market equilibrium causally.
254|Digital extension uses mobile applications, messaging and decision aids. FAO emphasizes user needs, local content, institutional capacity and sustainable data processes [6]. Excessive inputs, hidden uncertainty or difficult interfaces can undermine usefulness.
255|DSSAT and AquaCrop simulate crops, while FAO GIEWS monitors food and markets [7]-[9]. Their users, scales and input requirements differ from smallholder planning applications.
256|AgriLanka moves from farm context and external information to prediction, scoring, explanation, saved plans and buyer contact, linking information with action.
259|Van Klompenburg, Kassahun and Catal identify temperature, rainfall and soil as common yield predictors and report varied algorithms and evaluation methods [3]. Yield depends on crop, location, management and measurement scale.
260|Linear models provide interpretable baselines but may miss interactions. Random forests reduce variance through decorrelated trees [10]; gradient boosting corrects residuals [11]. XGBoost adds regularization and computational improvements [12]. Encoded tree ensembles suit mixed tabular features.
261|Deep learning suits large image, sensor or sequence datasets. Project records compare linear regression, ridge regression, random forest, gradient boosting and XGBoost on this moderate synthetic tabular dataset, selecting XGBoost for saved production and price pipelines.
262|R-squared measures explained variation relative to a mean baseline. MAE reports average absolute error in target units; RMSE emphasizes larger errors. Interpretation must reflect data generation and separate production from price.
264|Agricultural-price methods include historical averages, autoregression, machine-learning regressors and hybrids. Reviews identify data quality, non-stationarity and shocks as persistent limitations [13]; policy, extreme weather and logistics changes can invalidate routine patterns.
265|Wholesale bulletins contain market-specific ranges and category labels rather than clean farmgate series. AgriLanka normalizes crop names and labels price sources; a matched live HARTI value can override the displayed ML market estimate.
266|The separate HARTI historical process uses a chronological holdout after sufficient archives accumulate. Candidate promotion permits MAE no more than two percent worse than the active model's recorded value, guarding against degradation after retraining.
268|Multi-criteria recommendation combines normalized opportunity and risk factors. Transparent weights make results reproducible; opaque language-model rankings may change despite unchanged data.
269|AgriLanka scores yield, price, demand, supply gap, competition, weather and revenue, subtracting risk. Competition reflects farmer numbers and remaining demand; revenue uses yield, area and price. Oversupply, unsuitable weather and invalid prices increase risk. Default weights are yield 15%, price 15%, demand 20%, gap 20%, competition 10%, weather 10%, revenue 5% and risk 5%.
271|Optional LLM explanations use structured results without altering scores. Tests reject reasoning artifacts and malformed output. Numerical ranking remains available without an LLM key or service.
273|Open-Meteo provides geocoding and forecasts [14]. GPS or profile location supplies current conditions and prediction inputs, although forecasts may differ from an individual plot's weather.
274|Spring parses HARTI bulletins using text filtering, normalized crop names and fallback retrieval. Layout, language and metadata changes can break parsing. Recommendations retain source metadata and REAL, ESTIMATED, DEMO or UNAVAILABLE status.
275|Source URLs, timestamps and warnings distinguish catalog defaults from observations and wholesale prices from guaranteed farmgate prices.
277|Expo and React Native share components across Android, iOS and web and provide native location and notifications [15]. Usability still requires clear layouts, large targets, loading states and readable units.
278|Central dictionaries support English and Sinhala across main forms, Trade Hub, Farmer Toolkit, Profile and Yield Prediction. Automated checks reduce mixed-language screens; representative-user evaluation remains necessary.
279|Local persistence supports selected records and pending actions during connectivity loss. Synchronization still risks conflict and stale data; complete multi-device conflict resolution is not implemented.
281|AgriLanka connects forecasts and crop plans to profiles, Trade Hub listings, buyer requirements, messages and deal states. Listings alone cannot coordinate production unless farmers can act on forecasts.
282|The prototype records coordination rather than transferring money. Payments, invoicing, binding contracts and dispute resolution require later governance and remain outside evaluation.
294|Agro-Genius, a 2019 Sri Lankan system, recommends profitable vegetables from location and history, forecasts prices with ARIMA and provides Android cultivation information. It discusses LSTM, Random Forest and linear programming for crop combinations [25]. The publication does not establish measured buyer-demand integration or reduced market imbalance.
295|The supplied comparison names APDSS, De Silva et al., 2014. No matching primary publication or official description was established. Its identity, algorithms, capabilities and deployment remain unverified pending a traceable source.
297|DSSAT models crop development and yield using weather, soil, cultivar and management [7]. FAO's AquaCrop examines yield response to water [8]; APSIM integrates crop, soil and management models [30]. Local applications require suitable inputs and observed-condition validation.
298|Simulation evaluates management choices; market recommendations also need prices, planned production and buyers. Reviewed descriptions do not establish a ready-made Sri Lankan mobile planning and reminder workflow, although these models could be extended or integrated [7], [8], [30].
300|FAO GIEWS monitors production, consumption, trade, shortages, prices and cereal balances [9]. It includes aggregate demand-side information, but national monitoring differs from individual planting commitments and purchase requirements.
301|CropWatch combines satellite and ground information to assess crop conditions and production [29]. CCAFS comprises several tools; CRAFT uses climate and crop models for seasonal production forecasting [28]. Their outputs need translation into farmer- and market-specific advice.
302|Google Earth Engine supports cloud analysis of imagery and vector data through APIs and browser coding [31]. Crop-yield, price or advisory functions depend on custom applications; the platform alone does not establish them.
304|IIIT Hyderabad's eSagu supplies farm-specific advice tested across crops [26]. Plantix offers image-based crop-health diagnosis, treatment guidance, fertilizer calculation, cultivation advice and disease alerts [32]. Reviewed descriptions do not establish AgriLanka's market-balance workflow, nor prove absence of all market services.
305|IBM Watson Decision Platform combines weather, soil, imagery, equipment and operational data with stakeholder dashboards and alerts [27]. The cited description does not establish current availability, pricing or Sri Lankan deployment. aWhere documents weather and agronomic APIs [33]; these do not alone establish price forecasting or demand balancing.
307|Tables 2.1–2.4 compare documented approaches and thesis-relevant scope. Provider and access descriptions do not guarantee current availability; limitations are relative to this research.
311|CCAFS is a tool collection and Earth Engine an analytical platform, so neither has one assignable forecasting algorithm. APDSS requires source verification.
313|Table 2.4 uses D for documented, S for related functions at another scale or through custom implementation, NR for not established and U for unverified. These are evidence labels, not scores. Market information need not forecast prices; aggregate consumption and trade need not measure buyer orders.
315|Simulation actions represent management analysis rather than necessarily farmer-operated interfaces. DSSAT economic-risk analysis is not a standalone price forecast [7]; IBM trading and supply-chain descriptions do not establish a specific short-term price model [27].
317|AgriLanka connects recommendations, crop selection, confirmed plans, scheduled activities and buyers in a Sri Lankan workflow. Confirmed plans update supply signals; Home access and reminders support continuing cultivation.
318|This integration establishes neither superior accuracy nor uniqueness. Demand remains a proxy and supply covers participants. Bilingual mobile access and notifications require field evaluation for adoption and market effects.
320|Yield and price modelling face data-coverage and external-validity limits. Simulation and monitoring often serve specialists; accessible extension advice may remain separate from market saturation and buyer demand.
321|AgriLanka addresses this integration gap through traceable bilingual forecasting, deterministic ranking, planned supply, cultivation feedback and buyer interaction. Its contribution does not establish universal model superiority.
323|Farm, crop, season and weather inform production; production and relative supply inform price. Market prices, demand proxies and confirmed plans support ranking. Saving recommendations as plans updates supply and connects later buyer workflows.
325|The literature supports supply signals, evaluated tree ensembles, chronological price validation and accessible connections between forecasts, plans and buyers. These requirements guide AgriLanka's design.
329|Evaluation distinguishes software behaviour, model fit and agricultural impact. Component tests establish defined behaviour; income claims require observed cultivation and trading cycles.
330|Design science suits an artifact addressing a practical coordination problem [16]. The research follows problem identification, objectives, design, demonstration, evaluation and communication [17].
331|Iterative development refined prediction, recommendations, profiles, markets, cultivation and trade. Requirements came from the brief, workflows, diagrams and literature, without claiming controlled experiments or external stakeholder workshops.
333|Architecture and interaction tests assess integration. Source excerpts and deterministic tests assess reproducibility. Planned-supply aggregation demonstrates a coordination mechanism; empirical studies must establish its market effects.
334|The hypothesis is that visible cultivation intentions improve planting-time information. No representative comparison, longitudinal adoption or income study statistically tests it here.
338|Farmers need profiles, weather, prices, recommendations, predictions and saved plans accessible from Home and Growing Plans. Bilingual dated tasks cover preparation through harvest. Buyers need requirements, discovery and trade; administrators need records and service health.
339|Non-functional requirements include readable bilingual layouts, units, bounded requests, failure messages and provenance. Empty data must differ from unavailable sources. Secure transport, authorization and Firestore rules require deployment evidence.
341|Inputs include profiles, hectares, crop, season, region, district, irrigation, optional fertilizer, rainfall, stored plans, bulletins and weather. Validation and inference produce production and price estimates; aggregation and demand proxies support ranking and dated activities.
342|Outputs include kilograms, price per kilogram, gross revenue, relative supply, ranked factors, calendars, notifications, buyer requirements and trade records. Farmers retain responsibility for adapting advice to local conditions.
344|The synthetic dataset contains 20,000 rows, 14 columns, 18 crops, seven districts and 2016–2024 scenarios, not observed farm panels. It is described as informed by Sri Lankan statistics. Reproducibility requires a generator, assumptions and versioned sources; synthetic development data cannot establish field accuracy [18].
345|Production uses numerical area, fertilizer, rainfall and experience, plus categorical crop, season, region, district and irrigation. A ColumnTransformer scales and one-hot encodes inputs for XGBRegressor. Ignoring unknown categories prevents exceptions, not unreliable extrapolation.
346|Price uses numerical production, relative supply and year, plus crop, season and region. Relative supply divides farm production by the crop median; it does not measure aggregated platform or national supply.
349|Both models use an 80/20 split, random_state 42, 400 estimators, depth 6 and learning rate 0.05 [12]. Serialized preprocessing accompanies estimation; feature lists and crop medians are separate artifacts.
350|The random split tests synthetic interpolation. Stage-two holdout uses known production rather than first-stage estimates, excluding propagated error. Medians are computed before splitting. Stricter training requires fold-specific statistics and out-of-fold production predictions for stage two.
351|The optional HARTI Random Forest uses normalized archives, calendar features, minimum coverage and chronological validation. Promotion compares candidate MAE with a stored previous MAE, potentially from another window; it is an operational guard rather than a controlled comparison.
355|The deterministic score normalizes factors and subtracts risk. Coefficient magnitudes total one, but positive weights total 0.95, giving a theoretical maximum of 95 at zero risk. Clamping to 0–100 does not make it a probability or confidence percentage.
356|Demand falls back from crop-season median production to an external production reference and catalog values. These are proxies even with API status REAL. Production does not measure purchase intent; geography, time and units must match planned supply.
357|Active plans supply expected tonnes, hectares and unique farmer counts. What-if simulation adds a proposed plan without saving it. Neither calculation covers the whole market.
359|Planting date and duration generate preparation-through-harvest tasks. Farmers complete or postpone activities, record fertilizer use and close plans with harvest records. Rescheduling preserves completed history and moves pending tasks.
360|Advice uses the activity date and short-range forecasts; data older than twelve hours is stale. Rain and temperature thresholds are software rules, not calibrated water balance. Fertilizer checkpoints refer to Department of Agriculture guidance but require soil, variety and local advice [23].
361|A Spring worker creates durable reminders. Native push requires permission, a valid Expo token and OS support; supported devices can fall back to local scheduling. Browser execution cannot establish native delivery reliability.
363|Tools include Expo/React Native and TypeScript, Java 17/Spring Boot, Flask, FastAPI, Firebase Authentication, Firestore, scikit-learn, XGBoost and joblib. The optional HARTI component uses Random Forest. TypeScript, pytest and targeted Spring tests support evaluation; Chapter 5 records versions.
365|Evaluation combines deterministic tests, bilingual component harnesses and TypeScript compilation. Baseline metrics use the seeded 80/20 synthetic holdout; HARTI uses chronological validation. Chapter 6 reports completed and interrupted checks. Field accuracy, usability and market effects require separate studies.
367|Names, contacts, locations and farm records require limited collection and clear directory disclosure. Server credentials must remain outside clients and listings; no keys, private tokens or environment secrets are included here.
368|Advice must distinguish estimates from guarantees and revenue from profit. Human-subject studies require university approval and consent. No quotations, survey percentages, consent records or participant findings are invented.
''')

add('''
371|Seven supplied diagrams document conceptual design. Explanations distinguish earlier choices from current implementation; diagrams alone do not establish deployed technology.
372|Identity and profiles lead to recommendation or prediction, then a saved plan. Farmers may revise choices before confirmation and reopen saved activities through Home, Growing Plans or notifications, continuing through harvest.
373|Buyers use requirements, profiles, prices, contacts and deal states. Administrators review records and availability. Role-specific screens aid navigation but require server authorization for protection.
377|Spring handles operations, Flask prediction and FastAPI recommendations. Firebase Authentication provides identity; Firestore stores documents. Neo4j and LLM providers are optional and report availability.
378|The drawing emphasizes Python and agents; current services also include Spring. Google Maps is conceptual here: inspected location and weather paths use GPS and Open-Meteo geocoding. LLM explanations leave numerical calculations deterministic.
381|The drawing connects clients, databases, forecasts, agents and updates; the text above identifies current responsibilities.
387|Farmers and buyers share authentication, dashboards, market information and notifications. Role profiles collect relevant details; administrators manage records and model information.
388|Appendix A covers cultivation and Trade Hub extensions beyond the original use-case model, including plan configuration, weather advice, tasks and harvest.
396|The class model connects User specializations, LandPlot, Crop, WeatherData, HarvestPrediction, MarketPrice, Notification, ForecastService and MLModel. Farmers may own multiple plots; Firestore documents implement these concepts without requiring matching classes.
397|The drawing lists Random Forest and ARIMA. Current baselines use XGBoost; the separate HARTI component uses Random Forest. ARIMA remains conceptual, and confidenceScore does not establish calibrated probabilities.
400|The model shows conceptual entities and service responsibilities rather than exact runtime classes.
405|Role dashboards, action cards, forms, units and loading/error states share theme and translation providers. Canonical stored options remain separate from Sinhala labels, protecting API contracts during language changes.
406|Appendix B contains all 30 supplied farmer, buyer and administration screenshots. Visible states demonstrate interfaces; automated checks provide stronger evidence of dates, translations and interactions.
408|The relational ER variants cover users, profiles, plots, crops, predictions, prices, demand and notifications. The dark variant adds REGION and climate relationships; the light variant includes ML_MODEL.
409|Firestore uses document identifiers [19]. Application validation maintains conceptual relationships because foreign keys are not enforced automatically. Deletion, duplication, transactions and access require explicit rules.
410|Plans embed calendar configuration and activities with stable IDs, kind, date, time, status, bilingual text and optional completion or quantity fields. Plan dates, duration, location, reminders and actual harvest support linked notifications.
415|The relational keys map to document storage; the illustrated SQL schema is not deployed.
420|This conceptual variant makes region and climate relationships explicit.
426|The activity model traces login, profile completion, retrieval, preprocessing, prediction, persistence and notifications. Independent retrieval and processing branches join before output.
427|The drawing's retuning below 80 percent confidence is conceptual. Current inference loads stored artifacts without demonstrated per-request retraining or calibrated confidence thresholds; training remains separate.
428|The sequence model shows logical client, backend, authentication, forecast, notification and database exchanges. SQL represents operations implemented through Firestore; Chapter 5 and Appendix C show current code.
431|Confidence-based retraining in the original activity model remains conceptual.
436|Some original sequence labels differ from current algorithms and storage operations.
441|The crop-plan screen retains the recommendation and farm context. Farmers confirm planting date, duration, plot, soil and variety; revisiting a saved plan does not create duplicates.
442|Preparation includes ground and seed/soil checks. Available crop programmes set fertilizer reviews; other checkpoints are labelled estimates requiring local advice. Irrigation includes weather and field-moisture checks, with weekly inspections.
443|Completion records notes and actual fertilizer quantities. Postponement or planting changes move pending tasks while preserving history. Harvest records date, quantity and price, completes the plan and removes active supply. Progress measures tasks, not crop growth or model accuracy.
445|Separate operational, prediction and recommendation services support testing and maintenance but add dependencies. Firestore fits embedded plans and activities; application validation maintains conceptual relationships.
446|Explicit factors make ranking repeatable. Optional language generation explains results; persisted plans link recommendations to tasks and harvest. Canonical stored values support both English and Sinhala without changing contracts.
447|These choices meet prototype requirements, without establishing architectural superiority. Diagrams must be read alongside current storage, algorithms and optional integrations.
450|This chapter traces implemented services, contracts and execution paths. Source excerpts are from the repository; Appendix C provides longer listings and locations.
453|Table 5.1 records technologies and versions. Services need separate dependencies, configuration, model artifacts and external access. Appendix D supplies commands; no single hardware/OS benchmark configuration is established.
455|Implementation connected identity, farm inputs, inference and ranking to saved cultivation plans, field tasks, weather, reminders and harvest. Buyer and administrator functions share operational records. Iterative refinement is not a controlled experiment.
458|Role-aware navigation uses reusable screens and typed API modules. SafeAreaProvider supports native/web insets; theme and internationalization providers coordinate appearance and language.
459|Firebase authenticates clients; Spring retrieves role-specific profiles. Production authorization must use verified bearer identity. Comparing a client-supplied farmer identifier with a plan checks consistency, not proven ownership.
461|Saved feature ordering structures crop, season, region, district, area, irrigation and numerical inputs. Production returns kilograms; crop medians derive relative supply for price. Their product gives gross revenue.
462|An available HARTI artifact contributes 80 percent of the blended price; baseline farm context contributes 20 percent. Missing or rejected input retains baseline price. Source labels distinguish this daily signal from a validated harvest-price forecast.
463|Omitted fertilizer defaults to 150 kilograms per hectare times area for inference only. This is not an application recommendation; cultivation requires locally approved formulation and quantity.
479|The blend estimates gross revenue, without guaranteeing sales or profit.
482|Season-eligible crops receive production, market, weather, supply and demand factors. Integration failures trigger labelled fallbacks. REAL can indicate a responding source or model rather than an observed outcome.
483|Centrally configured coefficients combine positive factors and subtract risk. Optional LLM text explains the deterministic result; tests check scores without a language-model key.
504|The current maximum is 95, a decision index rather than success probability.
507|Firestore saves plans before optional Neo4j synchronization. Graph failure leaves the authoritative plan intact; synchronization status supports review or retry.
508|Aggregation filters active plans by crop, season and year, optionally location, then totals hectares, predicted tonnes and unique farmers. Successful empty queries return zero; failed reads remain unavailable.
509|Season-year totals do not distinguish harvest week, grade, destination or sale commitment, limiting detailed procurement and regional-balance interpretation.
511|Calendar strings preserve field dates. Client Sri Lankan conversion and server Asia/Colombo validation prevent timezone-related planting or due-date shifts.
512|Stable activities are pending, completed or skipped. Planting changes shift pending dates while retaining completion, fertilizer and notes. Harvest closes the workflow; recorded completion does not verify field correctness.
519|Demand and supply must match geography, period and units; correct subtraction alone does not establish economic validity.
522|Seven-day forecasts use field/profile location and activity date. Missing or stale forecasts prompt inspection. Rainfall thresholds suggest checks or postponement; heat suggests cooler hours. Advice does not calculate irrigation volume from soil storage or evapotranspiration.
523|The worker transactionally creates deterministic notification events. Before push it rechecks active status, reminders and pending activity date, reducing obsolete delivery. Push tickets do not prove receipt or action [24].
524|Native local reminders provide a no-token fallback; browsers skip scheduling. Physical devices must verify permission, registration, closed-app delivery and OS behaviour.
526|Buyers use prices, requirements, discovery, listings and deal states. Coordination excludes payment settlement; expected revenue is neither an invoice nor verified payment or farmgate sale.
527|Reusable administration panels show records and health. Failed requests expose availability issues. Frontend compilation and packaging do not verify live databases, providers or deployed authorization.
529|Shared dictionaries and canonical options cover forms, errors and language switching. Plans retain English and Sinhala activity text for reopening.
530|Shared colours, surfaces, cards, shadows and semantic light/dark tokens coordinate mobile and desktop layouts. Appendix B shows interfaces; representative users must assess readability and usability.
532|Both baseline XGBoost pipelines use 400 estimators, depth 6, learning rate 0.05 and random_state 42, with serialized preprocessing and feature metadata. Appendix C shows training; Chapter 6 reports saved-artifact results separately from HARTI.
533|Spring archives dated HARTI bulletins using date-based identities to avoid duplicates. Parsing must tolerate crop-name, range and layout changes. Quotations, normalized observations and forecasts remain distinct evidence.
534|The optional Random Forest uses crop/calendar features and requires sufficient rows and three bulletin dates. Metadata records coverage, time and MAE. Promotion permits two percent degradation against stored MAE; stronger evaluation compares both models and persistence on one untouched future block.
536|Local services, addresses, credentials and optional providers create integration dependencies. Failure states separate unavailable services from empty data. HARTI normalization and timezone-safe rescheduling require particular care.
537|Other challenges include synthetic assumptions, propagated error, pre-split statistics, mismatched demand scales, stable bilingual options, native reminders and identity/ownership enforcement. Chapter 6 distinguishes verified behaviour from unresolved paths.
''')

add('''
540|Verification on 20 October 2026 covered bilingual components, calendars, interactions, TypeScript and Python. Controlled tools test response handling without establishing external-service availability.
541|Pure functions test dates, scores, supply and weather. Component harnesses exercise cultivation logic with controlled dependencies; API doubles support repeatability. TypeScript checks incompatible client contracts.
542|Reminder-date and controller tests do not establish native receipt or authenticated deployment. No production load, penetration or representative usability study is claimed.
547|Tests check planting-plus-duration harvest dates, month/year boundaries, pending-task rescheduling, preserved completed history and duplicate-free confirmation and reopening.
548|Tests retain user-entered fertilizer quantities and postponed activity IDs, and verify harvest lifecycle and active views. They do not assess nutrient sufficiency or harvest quality.
552|Scoring checks gaps, competition, bounds and the theoretical ceiling of 95. Revenue checks tonnes-per-hectare conversion to kilograms and gross versus cost-adjusted labels.
553|A tonne-to-kilogram error changes revenue a thousandfold. Reproducible gaps can still misuse geographic scales. Contract tests therefore need domain validation.
555|Checks preserve canonical values while switching language and exercise six cultivation tabs bilingually. TypeScript compilation follows changes. An earlier 390-pixel browser review found no page errors or overflow across twelve sample-response screens; this remains development evidence, not field usability.
556|Credentials, startup, LAN addresses, firewalls and native permissions can defeat otherwise valid clients. Clear timeout/empty states help diagnosis; screenshots do not prove live integration.
558|Table 6.3 reports saved artifacts on a recorded 4,000-row synthetic holdout, using an 80/20 split and random_state 42. Appendix D describes reproduction; reruns should preserve dataset and artifact hashes.
559|Production errors are total kilograms and need crop/per-hectare interpretation; price errors are rupees per kilogram. R-squared is explained variation, not a percentage of correct forecasts.
564|Shared synthetic patterns may inflate performance for unfamiliar districts, varieties, weather or shocks. Price holdout uses known production and excludes first-stage propagated error.
565|Pre-split medians allow holdout production to influence reference statistics. Future experiments should fit fold-specific medians, train stage two on out-of-fold predictions and report chronological, district and crop-specific results.
566|Baseline metrics exclude the differently sourced HARTI blend. Revenue needs end-to-end comparison with realized production and comparable sale prices, accounting for costs, unsold produce, quality and transport.
568|Translation correctness does not establish understanding of forecasts, staleness or revenue versus profit. Representative users must attempt realistic tasks.
569|With consent, farmers and buyers of varied experience could find and explain recommendations, save plans, postpone fertilizer after warnings and locate buyer requirements. Report completion, errors, time and comments separately from model metrics; no such findings are claimed.
571|Stopped services, LAN access, dependencies and missing providers remain operational risks. Health and source-specific errors aid diagnosis; measured uptime and latency require documented workloads.
572|Deployment review must verify bearer tokens, roles, ownership, inputs, Firestore rules, rate limits and secrets. A matching supplied farmerId is insufficient authorization. Regulated payments and commodity settlement remain outside scope.
573|Transactions and pre-push checks reduce duplicate or obsolete reminders. Device/network conditions affect delivery; receipt, acknowledgement and field action are separate outcomes.
575|Section 2.4 compares scope rather than accuracy. AgriLanka links prediction, cultivation intentions, deterministic ranking, tasks and buyers; simulation and monitoring systems have different users, inputs and evaluation targets.
576|Records mention linear regression, ridge, Random Forest, gradient boosting and XGBoost, but provide comparable holdout results only for selected artifacts. No reproducible benchmark establishes XGBoost superiority. Synthetic R-squared compares fit with a constant-mean baseline.
577|Future benchmarks should use identical held-out records, crop-specific and persistence baselines, future-year/district splits, training-only preprocessing and medians, and first-stage predictions for price evaluation. HARTI candidates need the same untouched future block.
580|Median farm production and country production do not directly measure local weekly purchases. A credible deficit requires demand and supply with comparable populations, scales and timing.
581|Planned supply sums participating users' active expected production, excluding non-participants. Accurate crop, area and duration entries and later progress/harvest updates are needed as plans change or fail.
582|Recording intentions exposes uncertainty but establishes neither national shortages, guaranteed sales nor correction of cobweb cycles.
586|API availability differs from scientific validity: REAL may label synthetic-model estimates. Future metadata should separate source availability, measurement type and validation status.
587|Residual risks concern demand proxies, geographic mismatch, harvest timing, identity assurance and optional push. Calendar passes do not resolve them; each needs separate acceptance evidence.
589|Synthetic assumptions, pre-split statistics and stage mismatch limit internal validity. Production-as-demand, current-price-as-future-signal and task progress limit construct validity. Missing observed seasons and representative users limit external validity. Reliability requires revisions, hashes, versions and logs.
590|Diagrams span development stages; SQL, ARIMA and confidence loops remain conceptual where current runtime differs.
591|Results establish defined software behaviour, synthetic fit and a cultivation-intention mechanism. Field accuracy, agronomic effectiveness and market outcomes remain unproven.
594|AgriLanka integrates farm context, forecasts, markets, ranking and cultivation activities. Participants can share planting intentions and connect through buyer workflows.
596|Production and price pipelines feed transparent rankings and persistent plans. Activities cover preparation, planting, fertilizer, weather, completion and harvest, accessible through Home, Growing Plans and notification links.
597|Tested forms and tabs support English and Sinhala; buyer/admin interfaces broaden the workflow. These functions do not establish improved crop choices, prices or regional supply balance.
599|The contribution is an implemented coordination design rather than a new forecasting algorithm. Deterministic ranking, optional explanations and persistent plans can connect future experiments to practices, harvest and sales.
600|Demand, supply and prices must share geography, period and population before combined signals can credibly guide decisions.
602|Synthetic baselines lack observed-farm validation. Price holdout omits propagated error and uses pre-split statistics. Baseline metrics exclude the separate daily HARTI horizon.
603|Demand is a proxy and supply covers participants. Weather rules are not water-demand or fertilizer prescriptions. Native delivery, deployment security, usability, economic benefit, market stability and agronomic effectiveness require further evidence.
607|Future modelling should use observed records, fold-specific preprocessing, crop/persistence baselines, prediction intervals and per-crop errors. Actual future-period validation must precede harvest-price claims.
608|Harvest windows, aligned geography, grades and buyer commitments could improve balance estimates. Expert-validated water models need soil, evapotranspiration and irrigation inputs; nutrient programmes require approved local guidance and measurements.
609|Priorities include synchronization, auditing, authorization, notification acknowledgements and accessibility beyond translation coverage. Each addition needs a specific user or scientific purpose.
611|AgriLanka connects forecasting, cultivation and market coordination in a bilingual artifact. Current evidence supports software behaviour and synthetic fit. Establishing improved supply-demand balance requires comparable demand, representative participation and observed cultivation and trading cycles.
686|These 30 screenshots were supplied on 26 October 2026. Original images show farmer, buyer, recommendation, cultivation and administration states; displayed values do not independently establish forecast accuracy, notification delivery or market impact.
1045|Run the listed commands after installing dependencies. Scoring tests need no external credentials; integration tests may use doubles. Exclude credentials and environment secrets from reproduction bundles.
1048|The complete Python and targeted Maven runs were interrupted and are not current passes. A 13 October 2026 CultivationScheduleTest report records four tests without failures/errors, not a fresh run. Six Python scoring tests passed. Historical model metrics remain separate from 20 October verification.
1050|Evaluation loads saved pipelines/features and recreates the seeded 80/20 synthetic split. Price uses known production and dataset relative supply, assessing separate stages. Record dataset/artifact hashes, package versions and outputs; retraining does not reproduce saved-artifact results.
1052|After ethics approval and consent, collect planting, management, harvest and comparable sale records. Reserve future periods and districts; compare baselines and per-crop/per-hectare errors, evaluating revenue end to end. Include changed and incomplete plans.
''')

replacements[450] += ' Listings omit blank lines and wrap for print; execute the repository files.'
replacements[810] = 'These selected excerpts were inspected on 20 October 2026. Listings identify files and lines, omit blank lines and wrap for print; execute the repository files. Secrets are excluded, and author notes retain source hashes.'
for idx,p in enumerate(original):
    if p.style.name=='Normal' and p.text.startswith('Source:'):
        replacements[idx]=p.text.split(' Blank lines are omitted')[0]

audit=[]
for idx,text in replacements.items():
    p=original[idx]
    assert p.style.name=='Normal', (idx,p.style.name)
    before=p.text
    # Keep paragraph properties, bookmarks and section breaks; replace text runs only.
    rpr=deepcopy(p.runs[0]._r.rPr) if p.runs and p.runs[0]._r.rPr is not None else None
    for child in list(p._p):
        if child.tag.rsplit('}',1)[-1] in ('r','hyperlink'):
            p._p.remove(child)
    run=p.add_run(text)
    if rpr is not None: run._r.insert(0,rpr)
    audit.append({'index':idx,'before':before,'after':text,'saved':len(before.split())-len(text.split())})
# Remove stale references to the enlarged-diagram appendix absent from the supplied master.
for idx in range(141,152):
    p=original[idx]
    assert p.text.startswith('Figure E.')
    p._p.getparent().remove(p._p)
# Keep each source-code block intact when it fits on a page.
ps=doc.paragraphs
for i,p in enumerate(ps):
    if p.style.name=='Code':
        p.paragraph_format.keep_with_next = i+1 < len(ps) and ps[i+1].style.name=='Code'
        p.paragraph_format.keep_together = True
    if p.style.name=='Normal' and p.text.startswith('Source:'):
        p.paragraph_format.keep_with_next=True
    if p.style.name=='Caption' and p.text.startswith('Listing '):
        p.paragraph_format.keep_with_next=True
    if p.text.startswith('A market-impact study should measure'):
        p.text='A market-impact study should measure participation coverage and actual buyer requirements in the same market area and harvest interval as registered supply. Outcomes need comparison across multiple cultivation cycles.'
        p.style='Normal'
doc.save(out)
assert [p.text for p in doc.paragraphs if p.style.name=='Reference']==[p.text for p in original if p.style.name=='Reference']
assert len(doc.inline_shapes)==37
assert len(doc.tables)==17
audit_path=ROOT/'.thesis_work/complete/condense_audit.json'
audit_path.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
print('Output:',out)
print('Rewritten paragraphs:',len(audit),'Words removed:',sum(a['saved'] for a in audit))
print('Paragraph words:',sum(len(p.text.split()) for p in doc.paragraphs))
print('Tables unchanged; reference entries and all 37 inline images retained.')
