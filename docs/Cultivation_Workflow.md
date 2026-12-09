# Smart cultivation plans

Select a crop in Crop Recommendation or its chat, then create the plan with a field planting date, harvest-duration estimate, plot, soil and variety. Saving first confirms the crop choice through FastAPI, then saves its calendar through Spring. The selected recommendation's season, area, location and irrigation setting are retained. Existing saved crop choices can also be given a calendar without confirming the choice again.

Home displays active plan cards with stage, progress, next activity and days to harvest. Growing Plans opens active, completed or setup-needed plans. The plan has Overview, Today, Timeline, Fertilizer, Irrigation and Records sections in English and Sinhala.

Activities support completion, skipping, postponement and notes/problem reports. Fertilizer records accept actual kilograms applied. Recording actual planting adjusts unfinished activities while preserving completed records. Harvest records store actual date, quantity and selling price, close the plan and stop reminders. Completed plans are excluded from future planned supply.

## Agronomy and weather

Ground preparation and fertilizer timings for tomato, cabbage and carrot use the Department of Agriculture HORDI pages. Other crops use explicitly estimated nutrient-review checkpoints and require an officer-approved programme. Fertilizer formulation and amounts are not inferred from generic NPK rules. Harvest duration and displayed growth phases are estimates that must be adapted to variety and local field conditions.

- [Tomato](https://doa.gov.lk/hordi-crop-tomato/): basal before transplanting, top dressing at 3 and 6 weeks.
- [Cabbage](https://doa.gov.lk/hordi-crop-cabbage/): basal, then 3 and 6 weeks.
- [Carrot](https://doa.gov.lk/hordi-crop-carrot/): basal, then 3, 6, 8 and 9 weeks.

Moisture checks are daily during establishment, then every three days through the estimated harvest. They are checks, rather than automatic watering doses. Open-Meteo daily rain and temperature cover the next seven days. A 10 mm daily-rain threshold triggers a heavy-rain alert; 3 mm triggers a watering review; 34°C triggers cooler-time advice. These are configurable implementation heuristics, not crop-specific irrigation prescriptions. Missing or stale weather asks for a field check rather than assuming dry weather.

## Reminders

The Spring worker runs 60 seconds after startup and every 15 minutes afterwards, using Asia/Colombo dates and times. It creates durable, deduplicated notification-center records one day before, on the due date/time and once daily when overdue. It postpones a due fertilizer activity one day if heavy rain is forecast and notifies the farmer. Completed, skipped, harvested and disabled plans are excluded. Transactions re-read the calendar before changing it. Failed Expo requests remain queued for retry; queued pushes are suppressed after the activity is completed or its date changes.

Notification taps open the saved plan and expand the specific activity. This works through the notification center and native notification responses.

Remote push requires a running Spring service, Firestore configuration, a physical-device development/release build, notification permission and a valid EAS project ID (`EXPO_PUBLIC_EAS_PROJECT_ID` or `expo.extra.eas.projectId`). Firebase project IDs are not EAS project IDs. See [Expo notification setup](https://docs.expo.dev/push-notifications/push-notifications-setup/).

Without an Expo push token, the device schedules a rolling set of up to 40 local advance/due reminders, respecting the device's pending-notification capacity. The queue is replenished on sign-in and plan changes. These work while the app is closed, but cannot check fresh weather themselves. They tell the farmer to inspect the current plan/weather. Long periods without reopening the app require remote push for continuous reminders through harvest. Web uses the in-app notification center.

## Checks

`npm run check:cultivation` checks date boundaries, fertilizer timings, preservation of completed records, weather fallback, six bilingual sections and create/complete/postpone/harvest interactions. `npm run check:translations` checks the existing form-localization suite. TypeScript is checked with `npx tsc --noEmit -p apps/frontend/tsconfig.json`. Spring tests cover due-time boundaries, advance/overdue phases, completed/skipped exclusions and calendar validation. Python tests verify harvested/cancelled plans are excluded from supply.

Device push delivery and live Firestore operations still need a configured-device smoke test; automated checks use isolated fixtures and do not write real farmer records.
