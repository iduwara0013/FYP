# AgriLanka UI refresh

The farmer, buyer and admin interfaces share a forest green palette, warm backgrounds, muted gold accents, larger readable labels, rounded cards and restrained shadows. The mobile dashboard uses two action columns; wider layouts use three and show profile and weather side by side. Authentication, profile, trade, toolkit, recommendation, cultivation, prediction, weather, market and settings screens use the shared visual treatment.

Shared native/web styles are in `apps/frontend/theme/premium.ts`; color tokens are in `apps/frontend/theme/theme.ts`. Admin overrides are in `apps/admin-dashboard/app/premium.css`. Native shadows remain native; web shadows use `boxShadow`.

## Verification

- Frontend TypeScript check passed.
- Sinhala checks passed: 68 component scenarios, 31 canonical options, language switching, interpolation and localized errors.
- Cultivation calendar and component interaction checks passed in English and Sinhala.
- Admin production build and frontend Expo web export passed.
- Twelve frontend screens were reviewed at a 390-pixel viewport with isolated sample data. No page errors or horizontal overflow were found in the final review. Desktop dashboard and light/dark previews were also inspected.
- Browser screenshots are in `docs/ui-preview`. They illustrate the UI with sample data; they are not evidence of prediction accuracy or native device testing.

Existing admin backend connection failures remain an operational issue outside the visual refresh.

## Refresh development

From `apps/frontend`, run `npx expo start -c` if cached styles remain. From `apps/admin-dashboard`, run `npm run dev` for the admin interface.
