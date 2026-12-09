# WeLoad24 Mobile Frontend Implementation Plan

**Status:** Implementation-ready plan; no mobile code created in this phase.  
**Scope:** All 66 native mobile screens: 11 AUTH, 19 Customer, 14 Business, 22 Rider. Admin/Hub Staff web is excluded.  
**Target root:** `app code` — the only proposed mobile application root.  
**Existing product preserved:** `website/` remains the marketing site and is not modified by this plan.

## 1. Repository audit and decisions

The current repository contains a Next.js marketing website under `website/` with React/Next/Tailwind, Framer Motion, Lucide icons, and PNG brand/illustration assets. There is no Expo project, TypeScript configuration, NativeWind setup, native navigation, mobile state layer, mobile fonts, mock API layer, or native asset pipeline.

Usable existing assets:

- `website/public/assets/logo.png`
- `website/public/assets/logo-mark.png`
- `website/public/assets/logo-wordmark.png`
- `website/public/assets/hero-illustration.png`
- `website/public/assets/personal-hero.png`
- `website/public/assets/business-hero.png`
- `website/public/assets/rider-illustration.png`
- `website/public/assets/fleet-hero.png`

The mobile implementation should copy approved source assets into `app code/assets/brand/` during implementation; it must not import from the web app at runtime. The logo is reused exactly. Vehicle illustrations for mobile should be added as a deliberate asset set, not improvised from the current Lucide truck icons.

Conflicts resolved by this plan:

- Native mobile uses Expo Router file routes under `app code/app/`, not web HTML routes.
- Business remains a User Mode workspace, but every BIZ screen receives a native mobile route.
- BIZ-14 is a mobile tabbed operations/settings screen; exports and API credential operations are mobile-safe previews with “Continue on desktop” only where a larger screen is genuinely required.
- Payment review is USR-09 before USR-08 payment capture.
- `AUTH-11` is the pre-login support route; authenticated support is USR-18/RDR-22.
- `USR-19` is the actual Customer Profile/Settings destination.
- Local return-to-sender uses a local return state and does not require intercity hub screens.
- Rider offer rejection/timeout leaves the rider online.
- Demo GPS, OTP, payment, KYC, payout, notifications, and integrations are always visibly labelled as simulated.

## 2. Selected stack and compatibility

### Verified resolved baseline

The originally listed versions were unverified. Current official references support this concrete planning baseline:

| Package | Resolved version/pin | Verification |
|---|---|---|
| Expo | `57.0.22` | SDK 57 maps to RN 0.86 and React 19.2.3; patch selected from the current NativeWind tested target |
| React Native | `0.86.3` | Current NativeWind troubleshooting target for Expo 57 |
| React | `19.2.3` | Official Expo SDK 57 mapping |
| NativeWind | `4.2.7` | Stable v4; explicitly adds Expo SDK 57 support |
| Tailwind CSS | `3.4.17` | NativeWind v4 configuration line |
| React Native Reanimated | `4.5.1` | Current NativeWind Expo 57 tested target |
| React Native Worklets | `0.10.1` | Required by Reanimated 4 and included in the tested Expo 57 target |
| Expo Router/Expo modules | SDK-57-compatible versions from `npx expo install` | Do not hand-pin individual Expo modules before resolution |

This is a resolved planning baseline, not an installed lockfile. Before implementation, create SDK 57, run `npx expo install --check`, run `npx expo-doctor`, and commit the exact lockfile. Do not widen Reanimated/Worklets to 4.6/0.12 on SDK 57; current Expo discussion identifies clean-release compatibility risk. NativeWind v5 remains a future migration, not this build.

### Packages

| Package | Constraint/selection | Purpose | Plan note |
|---|---|---|---|
| `expo` | SDK 57 | Runtime/build | Install via `create-expo-app`; do not hand-pick RN versions |
| `expo-router` | SDK-matched | File-based native navigation/deep links | One route per screen ID; groups for contexts |
| `react` / `react-native` | Expo-pinned | UI runtime | RN 0.86 / React 19.2.3 baseline |
| `typescript` | Expo template-compatible | Types | Strict mode |
| `nativewind` | `4.2.7` | Tailwind-style native styling | Stable v4, not v5 RC |
| `tailwindcss` | `3.4.x` | NativeWind v4 config | Shared tokens only |
| `react-native-reanimated` | `4.5.1` | UI-thread motion | Keep on resolved SDK-57 line |
| `react-native-worklets` | `0.10.1` | Reanimated 4 dependency | Keep paired with Reanimated |
| `react-native-safe-area-context` | SDK-pinned | Insets | Root provider and route shells |
| `expo-font` | SDK-pinned | Manrope/Noto Sans Devanagari | Local bundled fonts |
| `expo-splash-screen` | SDK-pinned | Native launch splash | Static only; never GIF |
| `expo-image` | SDK-pinned | Logo GIF/static image playback | GIF support documented by Expo |
| `expo-image-picker` | SDK-pinned | KYC/proof photos | Permission-aware |
| `expo-camera` | SDK-pinned | OTP/label/proof/document capture | Development build for full native review |
| `expo-document-picker` | SDK-pinned | Business CSV/XLSX/document upload | Mock parsing locally |
| `expo-file-system` | SDK-pinned | Local drafts/upload staging | No sensitive plaintext persistence |
| `expo-secure-store` | SDK-pinned | Tokens/session secrets | Never use AsyncStorage for secrets |
| `@react-native-async-storage/async-storage` | current SDK-compatible | Non-sensitive draft/preferences | Encrypted values excluded |
| `@react-native-community/netinfo` | current SDK-compatible | Online/offline state | Offline banner and mutation queue |
| `expo-location` | SDK-pinned | Address/GPS permission and demo state | Live background GPS requires build/config |
| `react-native-maps` | SDK-compatible | Native map surface | Credentials optional in mock map fallback |
| `expo-notifications` | SDK-pinned | Local/remote notification entry points | Remote push requires development build/credentials |
| `@shopify/flash-list` | SDK-compatible | Large order/business lists | Use only where list size justifies it |
| `@expo/vector-icons` or `lucide-react-native` | one family only | Icons | Prefer one native icon family; no web Lucide imports |
| `zod` | current | Runtime validation for mock/API boundaries | Shared schemas |
| `zustand` | current | Small global UI/session/store state | Avoid server cache misuse |
| `@tanstack/react-query` | current | Query/mutation cache boundary | Optional but recommended for mock/API parity |
| `i18next` + React Native binding | current | English/Hindi copy | Keep translation keys typed |

Official compatibility references used for this decision: [Expo SDK reference](https://docs.expo.dev/versions/latest/), [Expo Router](https://docs.expo.dev/router/introduction/), [NativeWind installation](https://www.nativewind.dev/docs/getting-started/installation), [NativeWind tested target](https://www.nativewind.dev/v5/getting-started/troubleshooting), [Expo splash](https://docs.expo.dev/versions/latest/sdk/splash-screen/), [Expo Image](https://docs.expo.dev/versions/latest/sdk/image/), [Expo Location](https://docs.expo.dev/versions/latest/sdk/location/), [Expo Notifications](https://docs.expo.dev/versions/latest/sdk/notifications/), and [Reanimated compatibility](https://docs.swmansion.com/react-native-reanimated/docs/guides/building-on-windows/). Access checked 3 November 2026.

Before implementation, run `npx expo install --check` and record the resolved versions. Do not install packages in this planning phase.

## 3. Proposed folder tree

```text
app code/
├─ app.json
├─ eas.json
├─ package.json
├─ tsconfig.json
├─ babel.config.js
├─ metro.config.js
├─ tailwind.config.js
├─ nativewind-env.d.ts
├─ app.config.ts
├─ assets/
│  ├─ brand/
│  │  ├─ weload24-logo.png
│  │  ├─ weload24-mark.png
│  │  ├─ weload24-wordmark.png
│  │  ├─ intro-logo.gif
│  │  └─ intro-logo-static.png
│  ├─ fonts/
│  │  ├─ Manrope-Regular.ttf
│  │  ├─ Manrope-Medium.ttf
│  │  ├─ Manrope-SemiBold.ttf
│  │  ├─ Manrope-Bold.ttf
│  │  ├─ Manrope-ExtraBold.ttf
│  │  ├─ NotoSansDevanagari-Regular.ttf
│  │  ├─ NotoSansDevanagari-Medium.ttf
│  │  ├─ NotoSansDevanagari-SemiBold.ttf
│  │  └─ NotoSansDevanagari-Bold.ttf
│  ├─ vehicles/
│  ├─ illustrations/
│  └─ maps/
├─ app/
│  ├─ _layout.tsx
│  ├─ index.tsx
│  ├─ +not-found.tsx
│  ├─ (public-auth)/
│  │  ├─ _layout.tsx                    # PublicAuthGuard: no session required
│  │  ├─ auth-01-splash.tsx
│  │  ├─ auth-02-language.tsx
│  │  ├─ auth-03-mobile.tsx
│  │  ├─ auth-04-otp.tsx
│  │  ├─ auth-05-consent.tsx
│  │  ├─ auth-06-context.tsx
│  │  ├─ auth-07-profile.tsx
│  │  └─ auth-11-public-help.tsx
│  ├─ (protected-account)/
│  │  ├─ _layout.tsx                    # SessionGuard: authenticated only
│  │  ├─ auth-08-context-switcher.tsx   # canonical filename
│  │  ├─ auth-09-notifications.tsx
│  │  └─ auth-10-security.tsx
│  ├─ (user)/
│  │  ├─ _layout.tsx
│  │  ├─ (tabs)/
│  │  │  ├─ index.tsx                       # USR-01
│  │  │  ├─ orders.tsx                       # USR-15
│  │  │  ├─ payments.tsx                     # USR-17
│  │  │  ├─ support.tsx                      # USR-18
│  │  │  └─ profile.tsx                      # USR-19
│  │  ├─ usr-02-address-map.tsx
│  │  ├─ usr-03-address-details.tsx
│  │  ├─ usr-04-delivery-type.tsx
│  │  ├─ usr-05-parcel-details.tsx
│  │  ├─ usr-06-service-selection.tsx
│  │  ├─ usr-07-quote.tsx
│  │  ├─ usr-08-payment.tsx
│  │  ├─ usr-09-review.tsx
│  │  ├─ usr-10-searching.tsx
│  │  ├─ usr-11-tracking.tsx
│  │  ├─ usr-12-pickup-verification.tsx
│  │  ├─ usr-13-delivery-outcome.tsx
│  │  ├─ usr-14-rating.tsx
│  │  └─ usr-16-order-detail.tsx
│  ├─ (business)/
│  │  ├─ _layout.tsx
│  │  ├─ biz-01-activation.tsx
│  │  ├─ biz-02-profile-tax.tsx
│  │  ├─ biz-03-pickup-locations.tsx
│  │  ├─ biz-04-team-permissions.tsx
│  │  ├─ biz-05-billing-balance.tsx
│  │  ├─ biz-06-overview.tsx
│  │  ├─ biz-07-create-shipment.tsx
│  │  ├─ biz-08-bulk-upload.tsx
│  │  ├─ biz-09-bulk-validation.tsx
│  │  ├─ biz-10-bulk-confirm.tsx
│  │  ├─ biz-11-shipments.tsx
│  │  ├─ biz-12-labels-manifests.tsx
│  │  ├─ biz-13-exceptions-cod.tsx
│  │  └─ biz-14-finance-integrations.tsx
│  └─ (rider)/
│     ├─ _layout.tsx
│     ├─ (tabs)/
│     │  ├─ index.tsx                         # RDR-11
│     │  ├─ tasks.tsx                         # RDR-19
│     │  ├─ earnings.tsx                      # RDR-20
│     │  ├─ support.tsx                       # RDR-22
│     │  └─ profile.tsx                       # thin entry to RDR-22 profile subview
│     ├─ rdr-01-welcome.tsx
│     ├─ rdr-02-personal.tsx
│     ├─ rdr-03-selfie.tsx
│     ├─ rdr-04-identity.tsx
│     ├─ rdr-05-licence.tsx
│     ├─ rdr-06-vehicle.tsx
│     ├─ rdr-07-payout-contact.tsx
│     ├─ rdr-08-zone-declarations.tsx
│     ├─ rdr-09-kyc-review.tsx
│     ├─ rdr-10-kyc-status.tsx
│     ├─ rdr-12-request.tsx
│     ├─ rdr-13-pickup.tsx
│     ├─ rdr-14-pickup-proof.tsx
│     ├─ rdr-15-delivery.tsx
│     ├─ rdr-16-delivery-proof.tsx
│     ├─ rdr-17-failed-delivery.tsx
│     ├─ rdr-18-return-handover.tsx
│     ├─ rdr-21-payouts.tsx
│     └─ rdr-22-support-profile.tsx
├─ src/
│  ├─ components/
│  │  ├─ core/
│  │  ├─ forms/
│  │  ├─ maps/
│  │  ├─ logistics/
│  │  ├─ rider/
│  │  ├─ business/
│  │  └─ feedback/
│  ├─ theme/
│  ├─ i18n/
│  ├─ state/
│  ├─ services/
│  │  ├─ api/
│  │  ├─ mocks/
│  │  └─ adapters/
│  ├─ types/
│  ├─ constants/
│  ├─ utils/
│  └─ test-fixtures/
├─ docs/
│  ├─ mobile-readme.md
│  ├─ demo-scenarios.md
│  └─ route-register.md
└─ __tests__/
   ├─ navigation/
   ├─ state/
   ├─ screens/
   └─ journeys/
```

The route filename for `USR-02` should be corrected to `usr-02-address-map.tsx`; the unusual zero-width character shown above is not intended and must not be used in implementation.

## 4. Navigation and state architecture

### Navigation

Use Expo Router with route groups:

- `(public-auth)` stack for AUTH-01–07 and AUTH-11. `PublicAuthGuard` allows no session and strips authenticated-only deep links.
- `(protected-account)` stack for AUTH-08–10. `SessionGuard` requires a valid authenticated session before rendering and redirects expired sessions to AUTH-03 while preserving only safe local drafts.
- `(user)` stack with customer tabs and booking/detail routes.
- `(business)` stack reached from User Mode via `context=business`.
- `(rider)` stack with rider tabs and task/KYC routes.
- Root `index.tsx` is a session gate that waits for the splash/intro coordinator and then redirects to the appropriate group.

AUTH-08/09/10 are account screens, not public authentication screens. The route group name must not be used as a substitute for guards: both layouts call typed `requireSession()`/`requirePublic()` helpers and reject unauthorized deep links before screen data loads.

Use typed route helpers in `src/constants/routes.ts`; do not scatter string URLs in screens. Every route includes the stable screen ID in a route metadata map for coverage tests.

### State

- `sessionStore`: auth token metadata, selected language, current context, deep-link intent.
- `draftStore`: booking, business upload metadata, support drafts, and non-sensitive preferences; persist only non-sensitive values with AsyncStorage.
- `secureDraftStore`: KYC field values, bank/UPI values, recipient contact data, and mutation tokens held in SecureStore or in memory with a short TTL. Never mirror these fields into AsyncStorage, logs, analytics, screenshots, or demo fixtures.
- `proofFileStore`: KYC/proof images stored only as random-named files in the OS cache/document staging area with an encrypted upload handoff where available; the persisted record contains only a local URI, checksum, MIME type, and expiry.
- `deliveryStore`: order state, event timeline, payment state, match radius, GPS freshness.
- `riderStore`: approval, online state, offer, active task, GPS/network, task evidence.
- `businessStore`: workspace, locations, team, balance, batch upload, shipment filters.
- `uiStore`: sheets, toasts, banners, reduced-motion and demo-mode flags.
- React Query cache: mock/API query data and mutation state; all mutations carry an idempotency key.

Persisted state rules:

- Session restore runs concurrently with the in-app logo intro.
- Active rider task has priority over ordinary deep links.
- A deep link to an order/task is held until session/context is known.
- Drafts survive app restart but expire after a defined demo TTL; the UI says when a draft is stale.
- Sensitive KYC/bank/proof drafts use a shorter TTL and are deleted after successful submission, explicit cancel, logout, account deletion, or expiry. Logout cleanup clears SecureStore keys, temporary image files, queued sensitive mutations, and in-memory proof data. Demo reset deletes all fixture files and restores fictional data only.
- Failed uploads retain a retryable temporary file only until TTL; cleanup runs on app start, logout, submit success, and explicit “Discard draft”.
- Payment, booking, assignment, proof, and payout mutations are idempotent.
- Offline writes are queued only for safe draft/evidence operations; server-authoritative completion remains pending.

### Context switching

`ContextSwitcher` checks `activeOrderId` and `activeTaskId` before switching. The user may switch while a customer order is searching/tracking, but Rider Mode’s active task banner remains globally available. The rider cannot switch into a customer flow while a safety-critical task action is awaiting proof without an explicit confirmation.

## 5. Native component and NativeWind system

### Theme

Define colors, spacing, type, radii, shadows, and semantic states in `src/theme/tokens.ts` and mirror the values in `tailwind.config.js`. Use class names such as `bg-surface-base`, `text-brand-ink`, `bg-brand-orange`, `border-border-subtle`; do not repeat arbitrary hex values in screens.

### Core components

`Screen`, `AppBar`, `ContextChip`, `BottomTabs`, `PrimaryButton`, `SecondaryButton`, `TextButton`, `TextField`, `OtpField`, `SelectField`, `Checkbox`, `RadioCard`, `StatusBadge`, `InlineError`, `OfflineBanner`, `PermissionBanner`, `BottomSheet`, `ConfirmDialog`, `EmptyState`, `LoadingSkeleton`, `Toast`, `SectionHeader`, `Avatar`, `Divider`, `KeyboardAwareScroll`, `FocusRing`, and `SafeAreaView`.

### Logistics components

`AddressCard`, `MapSurface`, `MapPin`, `RouteLine`, `ServiceCard`, `FareBreakdown`, `OrderTimeline`, `OrderRow`, `ProofTile`, `OtpDisplay`, `RecipientVerification`, `ReturnStatus`, `RefundStatus`, `VehicleIllustration`, `RiderRequestCard`, `TaskActionBar`, `GpsStateBanner`, `OfferTimer`, `EarningsBreakdown`, `PayoutRow`, `DocumentUploader`, `KycStatusCard`, `BulkUploadDropzone`, `ValidationSummary`, `ValidationRow`, `ShipmentRow`, `LabelPreview`, `CodLedgerSummary`, `SupportComposer`.

### Platform behavior

- `KeyboardAvoidingView` plus safe-area inset for every form.
- Font scaling supports at least 1.3× without clipping; lists wrap rather than truncate essential status.
- iOS swipe-back and Android back both preserve drafts.
- Use native camera/document/location permission rationale before OS prompt.
- Native maps require provider keys in development/release; mock map fallback is a static route panel labelled “Demo map”.
- File picker/camera/GPS/push work best in a development build; Expo Go can review basic screens and local mocks but not every native capability.

## 6. Animated logo opening sequence

### Native splash

Configure `expo-splash-screen` with `assets/brand/weload24-logo.png`, background `#FFFFFF`, `contain`, and a conservative width. Native splash is static and must not attempt to play a GIF. Expo documents that Expo Go/development builds do not fully reproduce standalone splash behavior, so final splash verification requires an Android/iOS release or preview build.

### In-app intro

Create `assets/brand/intro-logo.gif` from the approved original logo asset using a reproducible design/export step. The GIF may animate opacity/scale or a subtle orange route sweep, but must not distort the wordmark or redraw it. Include `intro-logo-static.png` as fallback. Display with `expo-image`, which supports GIF on Android/iOS and is included in Expo Go.

`IntroCoordinator` starts after the native splash is ready and runs the GIF visibly for 700–900ms on a normal cold launch while session restoration runs in parallel. A fast session restore does not immediately skip the GIF. On a warm launch, the intro may use the same short duration only when the app is not in an active operational recovery. For an urgent active-rider-task notification/deep link, use the static logo for at most 250–400ms and route immediately after the task context is safe. If the GIF cannot load, use the static logo for the normal cold-launch duration. Reduced motion uses the static logo for 250ms or the native-splash-to-app transition, depending on the OS preference.

Routing priority after intro:

1. Active rider task deep link.
2. Active customer order deep link.
3. Restored authenticated context.
4. AUTH-02 language or AUTH-03 mobile entry.

Test GIF on Android/iOS release builds, low-memory devices, slow disk, reduced-motion settings, normal cold launch with fast session restore, warm launch, notification launch, and urgent active-task deep link launch.

### Rider RDR-22 route ownership

RDR-22 is one screen count with three defined subviews: `support`, `sos`, and `profile`. `app/(rider)/(tabs)/support.tsx` and `profile.tsx` are thin route entries that render the same `RiderSupportProfileScreen` with `initialView="support"` or `initialView="profile"`; they contain no duplicate UI implementation. `rdr-22-support-profile.tsx` is the stack/deep-link entry to the same component and accepts `view=support|sos|profile`. SOS is a subview/action, not a new screen. The matrix continues to count RDR-22 once.

### Rider vehicle-category dependency

RDR-06 is the exact category-first screen. It persists `vehicleCategory: 'bike' | 'three_wheeler' | 'mini_truck' | 'truck'` immediately after selection in the secure KYC draft. The screen derives `requiredDocuments` from that value and then reveals vehicle number/RC/insurance fields. RDR-02 exits to RDR-06 first; RDR-06 then routes to RDR-03 selfie, RDR-04 identity, conditional RDR-05 licence, and RDR-07 payout/contact. Changing `vehicleCategory` invalidates only vehicle-dependent documents and shows the re-verification warning.

### RDR-18 local-return versus hub-handover

RDR-18 has two subviews inside one implementation: `localReturn` and `hubHandover`. Local return requires shipment ID, return authorization, sender/return address, condition, optional photo, and completion timestamp; it does not show a hub, manifest, bag, or linehaul fields. Hub handover requires hub ID, scan, manifest/reference, condition, seal/bag, and actor/location. The selected subview is determined by task type and cannot be switched by the rider. Local returns route to RDR-19 and customer RETURN-LOCAL state; hub tasks route to custody events.

## 7. Mock services and API boundaries

### Service interfaces

Define typed interfaces first, then provide `mock/` implementations:

- `AuthService`: requestOtp, verifyOtp, restoreSession, switchContext, deleteAccount.
- `ProfileService`: get/updateProfile, savedAddresses, notificationPreferences.
- `ServiceabilityService`: checkRoute, eligibleVehicles, slots, pricingPreview.
- `OrderService`: createDraft, review, createPaymentIntent, confirmOrder, cancel, requestReturn, getTimeline.
- `PaymentService`: start, poll, refundStatus; all demo responses marked `isDemo: true`.
- `DispatchService`: search, expandRadius, assign, simulateAssignmentRace.
- `TrackingService`: subscribeEvents, getGpsState, simulateLive/stale/unavailable/scanOnly.
- `RiderService`: KYC, online state, offers, accept/reject, task transitions, proof.
- `BusinessService`: workspace, locations, team, balance, batch parse/validate/quote/confirm, shipments, documents.
- `SupportService`: publicHelp, tickets, reply, attachments.
- `NotificationService`: local notifications and deep-link payload parsing.

Every mock response includes `source: 'demo'`, deterministic IDs, timestamps, and a scenario key. Demo UI shows a small “Demo data” label in an accessible status region; it never says “payment successful” without also saying “simulated”.

### Deterministic scenarios

1. `customer-success`: local booking → review → simulated payment success → rider assigned → live tracking → pickup OTP → delivery OTP → rating.
2. `payment-failure`: review → payment failed → retry → success; duplicate tap produces duplicate-recovery state.
3. `no-rider`: search 1/2/3/5km → retry, vehicle change, schedule, cancellation/refund.
4. `local-return`: recipient unavailable → NDR → local return authorized → sender return status.
5. `business-bulk`: download template → upload → invalid rows → error file → valid quote → partial success.
6. `rider-kyc-correction`: submit → correction for insurance → targeted edit → resubmit → approval.
7. `rider-offer`: online → offer → reject/timeout → remains online → second offer → accept.
8. `rider-task-offline`: pickup proof queued offline → reconnect → server confirmation.
9. `intercity-scan`: origin pickup → origin hub scan → linehaul scan → destination hub → last-mile; no fake GPS marker.
10. `payout-failure`: earnings → failed payout → masked bank correction → re-verification.
11. `support`: contextual payment/order/KYC/rider issue → ticket → reply/escalation.

### Future replacement boundary

Screens import service interfaces, never mock implementation details. Replace `src/services/mocks/*` with API adapters without changing route components. Required future credentials: maps, payment gateway, push/FCM/APNs, OTP provider, object storage, camera/document policy, and backend WebSocket. Basic screen review must work without any credentials.

## 8. Complete 66-screen implementation matrix

The file path is relative to `app code/`. Implementation order is a batch number; all 66 screens remain in scope.

| ID | Exact name | Route/file | Shared components | Local state/mock dependencies | Entry → exits | Variants/overlays | Batch | Completion criteria |
|---|---|---|---|---|---|---|---:|---|
| AUTH-01 | Splash/session restore | `app/(public-auth)/auth-01-splash.tsx` | LogoIntro, LoadingState | session, intro, deep link | launch → AUTH-02/03/08 or active task | GIF/static/reduced motion/session error | 1 | restore and routing deterministic |
| AUTH-02 | Language selection | `app/(public-auth)/auth-02-language.tsx` | AppBar, RadioCard, Button | i18n preference | AUTH-01 → AUTH-03 | bundle/offline | 1 | English/Hindi persisted |
| AUTH-03 | Mobile number entry | `app/(public-auth)/auth-03-mobile.tsx` | TextField, Button, PublicHelpLink | auth mock | AUTH-02/logout → AUTH-04/AUTH-11 | invalid/rate limit/offline | 1 | validation and OTP request work |
| AUTH-04 | OTP verification | `app/(public-auth)/auth-04-otp.tsx` | OtpField, Timer, Button | auth mock | AUTH-03 → AUTH-05/08/11 | wrong/expired/resend | 1 | one session per valid OTP |
| AUTH-05 | Terms and consent | `app/(public-auth)/auth-05-consent.tsx` | ScrollView, Checkbox, Link | legal mock | AUTH-04 → AUTH-06 | loading/unavailable | 1 | required consent gates |
| AUTH-06 | Context selection | `app/(public-auth)/auth-06-context.tsx` | RadioCard, StatusBadge | context/serviceability | AUTH-05 → AUTH-07/RDR-01 | rider unavailable/existing | 1 | no business duplicate login |
| AUTH-07 | Profile setup | `app/(public-auth)/auth-07-profile.tsx` | TextField, FormActions | profile draft | AUTH-06 → USR-01 | skip/offline/error | 1 | profile and skip routes |
| AUTH-08 | Account/workspace switcher | `app/(protected-account)/auth-08-context-switcher.tsx` | BottomSheet, ContextRow | session/context | any authenticated context → user/business/rider | active-work guard/offline | 2 | switch preserves active work |
| AUTH-09 | Notifications/preferences | `app/(protected-account)/auth-09-notifications.tsx` | NotificationRow, Switch | notification mock | settings → deep-linked destination | empty/denied/offline | 2 | links and toggles work |
| AUTH-10 | Security/logout/delete | `app/(protected-account)/auth-10-security.tsx` | ConfirmDialog, TextField | auth/delete mock | profile → AUTH-03/AUTH-11 | reauth/active work | 2 | destructive safeguards work |
| AUTH-11 | Public help/contact | `app/(public-auth)/auth-11-public-help.tsx` | HelpSearch, SupportComposer | help/contact mock | auth errors → source/support | closed/offline/submit fail | 1 | pre-login support reachable |
| USR-01 | Customer Home | `app/(user)/(tabs)/index.tsx` | AppBar, ContextChip, BottomTabs, ActionTile | order summary | AUTH-07/08 → booking/tabs | empty/active/offline | 2 | all customer entry points route |
| USR-02 | Address picker/map refinement | `app/(user)/usr-02-address-map.tsx` | MapSurface, MapPin, BottomSheet | maps/location mock | USR-04 → USR-03 | denied/stale/no result/demo map | 3 | manual and map paths work |
| USR-03 | Address details/saved places | `app/(user)/usr-03-address-details.tsx` | AddressForm, TextField, SaveRow | geocode/saved address | USR-02/19 → USR-04/19 | invalid/duplicate/offline | 3 | pincode/contact validation |
| USR-04 | Delivery type/stops | `app/(user)/usr-04-delivery-type.tsx` | SegmentedControl, StopRow, DateSheet | route draft/slots | USR-01 → USR-02/05 | multi-drop/no slots | 3 | distinct parcel/drop models |
| USR-05 | Parcel details | `app/(user)/usr-05-parcel-details.tsx` | Form, Stepper, DeclarationRow | eligibility mock | USR-04 → USR-06 | restricted/overweight/offline | 3 | eligibility blocks correctly |
| USR-06 | Vehicle/service selection | `app/(user)/usr-06-service-selection.tsx` | ServiceCard, VehicleIllustration | serviceability/fleet | USR-05 → USR-07 | none/blackout/refresh | 3 | only eligible options shown |
| USR-07 | Quote breakdown | `app/(user)/usr-07-quote.tsx` | FareBreakdown, CouponSheet | pricing mock | USR-06 → USR-09 | expired/changed/coupon | 3 | totals sum and expire |
| USR-08 | Payment method/state | `app/(user)/usr-08-payment.tsx` | PaymentRow, StatusPanel | payment mock | USR-09 → USR-10 | pending/fail/duplicate | 4 | idempotent demo payment |
| USR-09 | Booking review/confirm | `app/(user)/usr-09-review.tsx` | SummarySection, StickyButton | order intent | USR-07 → USR-08 | edit/expiry/duplicate | 4 | review precedes capture |
| USR-10 | Searching for rider | `app/(user)/usr-10-searching.tsx` | OfferTimer, SearchStatus | dispatch mock | USR-08 → USR-11 | 20/60/120/recovery | 4 | radius policy and recovery |
| USR-11 | Order tracking | `app/(user)/usr-11-tracking.tsx` | MapSurface, Timeline, RiderCard | event/GPS mock | USR-10/15 → USR-12/13 | live/stale/scan-only | 4 | truthful tracking states |
| USR-12 | Pickup verification | `app/(user)/usr-12-pickup-verification.tsx` | OtpDisplay, ProofStatus | order/OTP mock | USR-11 → USR-11 | sender display/rider verify | 4 | sender never enters rider OTP |
| USR-13 | Delivery outcome/proof | `app/(user)/usr-13-delivery-outcome.tsx` | ProofTile, OutcomeCard | delivery mock | USR-11 → USR-14/16/18 | delivered/failed/return | 5 | recipient-without-app path |
| USR-14 | Rating/tip/feedback | `app/(user)/usr-14-rating.tsx` | Rating, TagChips, Button | rating/tip mock | USR-13 → USR-15/16 | skip/tip fail | 5 | feedback non-blocking |
| USR-15 | Orders list/filters | `app/(user)/(tabs)/orders.tsx` | OrderRow, FilterSheet | order history | tab → USR-11/16 | empty/offline/no match | 2 | all statuses discoverable |
| USR-16 | Order detail/invoice/cancel/return | `app/(user)/usr-16-order-detail.tsx` | Timeline, InvoiceRow, ActionSheet | order/refund/return | USR-15/11 → 11/17/18 | cancel/refund/local return | 5 | local return operational |
| USR-17 | Payments/refunds | `app/(user)/(tabs)/payments.tsx` | LedgerRow, RefundStatus | payment ledger | tab → USR-16/18 | pending/failed/partial | 2 | separate customer ledger |
| USR-18 | Support/ticket | `app/(user)/(tabs)/support.tsx` | HelpSearch, SupportComposer | ticket mock | any failure → ticket/order | empty/offline/SLA | 2 | contextual support works |
| USR-19 | Customer profile/settings | `app/(user)/(tabs)/profile.tsx` | SettingsRow, AppBar | profile/preferences | tab → AUTH-08/09/10, USR-03 | save/reauth/offline | 2 | actual profile destination |
| BIZ-01 | Workspace activation | `app/(business)/biz-01-activation.tsx` | Stepper, Form | workspace mock | USR-01/08 → BIZ-02/USR-01 | duplicate/offline | 6 | same identity activation |
| BIZ-02 | Business profile/tax | `app/(business)/biz-02-profile-tax.tsx` | Form, DocumentUploader | KYC/tax mock | BIZ-01 → BIZ-03 | verifying/rejected/upload | 6 | masked legal details |
| BIZ-03 | Pickup locations | `app/(business)/biz-03-pickup-locations.tsx` | AddressForm, LocationRow | location/serviceability | BIZ-02 → BIZ-07 | empty/blackout/duplicate | 6 | unusable location blocked |
| BIZ-04 | Team/permissions | `app/(business)/biz-04-team-permissions.tsx` | MemberRow, RoleSheet | RBAC/invite mock | BIZ-06 → same/BIZ-14 | expired/duplicate/denied | 6 | least privilege visible |
| BIZ-05 | Billing/prepaid balance | `app/(business)/biz-05-billing-balance.tsx` | LedgerSummary, PaymentRow | balance/payment mock | BIZ-06 → BIZ-14/USR-08 | low/pending/fail/credit | 6 | prepaid distinct |
| BIZ-06 | Business overview | `app/(business)/biz-06-overview.tsx` | MetricRow, ExceptionQueue | business summary | BIZ-01/08 → BIZ actions | empty/sync/offline | 6 | next action visible |
| BIZ-07 | Create business shipment | `app/(business)/biz-07-create-shipment.tsx` | BusinessForm, FareBreakdown | shipment/quote mock | BIZ-06 → BIZ-11 | duplicate/serviceability | 6 | idempotent order ID |
| BIZ-08 | Bulk upload/template | `app/(business)/biz-08-bulk-upload.tsx` | UploadDropzone, FileRow | picker/parser mock | BIZ-06 → BIZ-09 | parse/size/offline | 7 | upload not booking |
| BIZ-09 | Bulk validation | `app/(business)/biz-09-bulk-validation.tsx` | ValidationSummary, ValidationRow | validator/serviceability | BIZ-08 → BIZ-10/08 | all invalid/row errors | 7 | error file and fixes |
| BIZ-10 | Bulk quote/confirm | `app/(business)/biz-10-bulk-confirm.tsx` | BatchSummary, PaymentRow | batch quote/ledger | BIZ-09 → BIZ-11 | price/balance/partial | 7 | safe partial retry |
| BIZ-11 | Shipments/batch tracking | `app/(business)/biz-11-shipments.tsx` | ShipmentRow, FilterBar | shipment list | BIZ-06/10 → BIZ-12/13 | empty/stale/permission | 7 | status filters work |
| BIZ-12 | Labels/manifests | `app/(business)/biz-12-labels-manifests.tsx` | LabelPreview, DocumentAction | PDF mock | BIZ-11 → BIZ-11 | missing/PDF partial | 7 | IDs exact in output |
| BIZ-13 | Returns/NDR/COD | `app/(business)/biz-13-exceptions-cod.tsx` | ExceptionRow, CodLedger | NDR/COD mock | BIZ-06/11 → BIZ-14 | no exceptions/mismatch | 7 | next actions distinct |
| BIZ-14 | Invoices/reports/integrations | `app/(business)/biz-14-finance-integrations.tsx` | Tabs, ExportRow, SecretField | report/integration mock | BIZ-06/13 → support/settings | queued/fail/masked/denied | 8 | mobile-safe previews |
| RDR-01 | Rider welcome/eligibility | `app/(rider)/rdr-01-welcome.tsx` | Illustration, Checklist | coverage/application | AUTH-06 → RDR-02/10 | unsupported/suspended | 1 | approval disclaimer |
| RDR-02 | Rider personal details | `app/(rider)/rdr-02-personal.tsx` | Form, Stepper | KYC draft | RDR-01 → RDR-03 | duplicate/offline | 1 | legal validation |
| RDR-03 | Selfie/profile photo | `app/(rider)/rdr-03-selfie.tsx` | CameraFrame, Upload | camera/storage mock | RDR-02 → RDR-04 | denied/blurry/retry | 1 | preview before submit |
| RDR-04 | Identity upload | `app/(rider)/rdr-04-identity.tsx` | DocumentUploader | doc mock | RDR-03 → RDR-05 | expired/unreadable/partial | 1 | independent retry |
| RDR-05 | Licence upload | `app/(rider)/rdr-05-licence.tsx` | DocumentUploader, Info | policy/doc mock | RDR-06 category → RDR-07 or RDR-03/04 | required/not-required/expired | 1 | requirement derives from persisted category |
| RDR-06 | Vehicle category/details/documents | `app/(rider)/rdr-06-vehicle.tsx` | VehiclePicker, DocumentUploader | fleet/doc mock, `vehicleCategory` | RDR-02 → RDR-03/04/05/07 | category-first/duplicate/unsupported | 1 | category persists before licence rule |
| RDR-07 | Bank/UPI/emergency | `app/(rider)/rdr-07-payout-contact.tsx` | Form, MaskedField | payout mock | RDR-06 → RDR-08 | pending/mismatch/duplicate | 1 | verified destination |
| RDR-08 | City/zone/declarations | `app/(rider)/rdr-08-zone-declarations.tsx` | ZonePicker, Checkbox | coverage/consent | RDR-07 → RDR-09 | unsupported/no zone | 1 | declaration recorded |
| RDR-09 | KYC review/submit | `app/(rider)/rdr-09-kyc-review.tsx` | ReviewList, StatusBadge | KYC submit mock | RDR-08 → RDR-10 | missing/timeout/duplicate | 1 | one case reference |
| RDR-10 | KYC status/corrections | `app/(rider)/rdr-10-kyc-status.tsx` | KycStatusCard, Timeline | reviewer mock | RDR-09 → RDR-11/steps/22 | correction/reject/suspend | 1 | targeted repair paths |
| RDR-11 | Rider Home | `app/(rider)/(tabs)/index.tsx` | AvailabilityControl, GpsBanner | rider/GPS/earnings | RDR-10/08 → RDR-12/15/20 | not approved/GPS/no offer | 2 | online guard |
| RDR-12 | Delivery request | `app/(rider)/rdr-12-request.tsx` | RiderRequestCard, Timer | dispatch offer | RDR-11 → RDR-13/11 | expire/race/offline | 4 | reject keeps online |
| RDR-13 | Active pickup | `app/(rider)/rdr-13-pickup.tsx` | TaskActionBar, MapSurface | task/GPS mock | RDR-12 → RDR-14/17 | stale/unavailable/customer | 4 | safe one-handed action |
| RDR-14 | Pickup verification/evidence | `app/(rider)/rdr-14-pickup-proof.tsx` | OtpField, Scan, ProofTile | OTP/camera/storage | RDR-13 → RDR-15/17 | mismatch/damage/offline | 4 | proof policy enforced |
| RDR-15 | Active delivery | `app/(rider)/rdr-15-delivery.tsx` | TaskActionBar, CodPanel | task/GPS mock | RDR-14/18 → RDR-16/17 | stale/unavailable/unreachable | 5 | COD visible |
| RDR-16 | Delivery verification/proof | `app/(rider)/rdr-16-delivery-proof.tsx` | OtpField, ProofTile, Cod | proof/COD mock | RDR-15 → RDR-19/17/18 | wrong OTP/photo/COD fail | 5 | no false completion |
| RDR-17 | Failed delivery/NDR | `app/(rider)/rdr-17-failed-delivery.tsx` | ReasonList, Evidence | NDR/return mock | RDR-13/15/16 → RDR-15/18/22 | offline/upload/duplicate | 5 | reason/next action audit |
| RDR-18 | Return/hub handover | `app/(rider)/rdr-18-return-handover.tsx` | Scan, HandoverCard | custody/manifest mock | RDR-17/15 → RDR-19/22 | mismatch/damage/closed | 8 | custody fields complete |
| RDR-19 | Rider task history | `app/(rider)/(tabs)/tasks.tsx` | TaskRow, FilterSheet | task history | RDR-11 → RDR-20/detail | empty/offline/no match | 2 | failed/returned visible |
| RDR-20 | Earnings detail | `app/(rider)/(tabs)/earnings.tsx` | EarningsBreakdown, PayoutRow | earnings mock | RDR-11/19 → RDR-21 | pending/no earnings/correction | 2 | formula decomposition |
| RDR-21 | Payouts/bank correction | `app/(rider)/rdr-21-payouts.tsx` | PayoutTimeline, MaskedField | payout mock | RDR-20 → RDR-07/22 | failed/held/correction | 2 | re-verification |
| RDR-22 | Support/SOS/profile | `app/(rider)/rdr-22-support-profile.tsx` | Support, SosButton, SettingsRow | support/KYC/profile | rider tabs → RDR-10/21/AUTH-10/USR-18 | SOS/offline/suspended | 2 | safety path distinct |

## 9. Implementation batches

### Batch 1 — Foundation, opening/auth, and rider onboarding: AUTH-01–07, AUTH-11, RDR-01–10

Dependencies: Expo root, verified SDK-57 lockfile, fonts/tokens/router, public/protected guards, session/draft stores, SecureStore/temp-file cleanup, mock auth/KYC, splash/GIF assets. Verify cold/warm launch, normal GIF playback, English/Hindi, OTP/help, vehicle category persistence, KYC correction, camera fallback, and no task access before approval.

### Batch 2 — Authenticated shells, settings, home, and lists: AUTH-08–10, USR-01, USR-15, USR-17–19, RDR-11, RDR-19–22

Dependencies: SessionGuard, context switcher, notification/deep links, profile/settings, order/task/earnings mocks, GPS/network state, RDR-22 shared subview component. Verify protected routes, tab persistence, active-work guard, offline banners, font scaling, SOS/profile subviews, and customer/rider separation.

### Batch 3 — Customer address, parcel, service, and review: USR-02–09

Dependencies: map fallback, location permission, forms, serviceability, pricing, review/payment mocks. Verify manual address, quote math/expiry, review-before-payment, payment failure/pending/duplicate recovery, keyboard/safe area, and no generic wallet.

### Batch 4 — Customer matching/tracking/pickup plus rider offer/pickup: USR-10–12, RDR-12–14

Dependencies: dispatch scenarios, event timeline, GPS freshness, sender OTP display, rider OTP entry, pickup evidence. Verify 1/2/3/5km recovery, no fake GPS, sender/rider OTP separation, assignment race, rider reject/timeout remains online, and offline pickup proof.

### Batch 5 — Customer delivery/recovery plus rider delivery/NDR: USR-13–14, USR-16, RDR-15–17

Dependencies: delivery proof, recipient-without-app verification, refund/return states, local RETURN-LOCAL, NDR taxonomy, support. Verify failed delivery, rating/tip, cancel/refund, local return without hub, COD separation, and no false completion.

### Batch 6 — Business activation and single-shipment mobile: BIZ-01–07

Dependencies: workspace/RBAC/location/balance mocks and native forms. Verify Business is reached only inside User Mode, prepaid balance is distinct, mobile forms cover all fields, and single business shipment uses idempotent order IDs.

### Batch 7 — Business bulk, finance, and integrations mobile: BIZ-08–14

Dependencies: document picker, parser/validator mocks, batch idempotency, export previews, COD/integration states. All functionality remains native mobile: mock CSV/XLSX selection, validation tables, mock CSV/PDF export, masked credentials, webhook status, and “demo data” labels. Verify all-invalid/all-valid/partial-success, safe retry, and no dependency on an unplanned desktop portal.

### Batch 8 — Return/hub handover and final operational hardening: RDR-18

Dependencies: custody/manifest mock and scan flow. Verify local-return subview has no hub/manifest requirement, hub-handover subview requires scan/manifest fields, and linehaul remains scan-only.

## 10. Verification plan

### Static and route verification

- `tsc --noEmit` in `app code`.
- ESLint and Prettier with NativeWind class sorting.
- `npx expo doctor` and `npx expo install --check`.
- Route-register test asserts 11 AUTH + 19 USR + 14 BIZ + 22 RDR route IDs.
- Destination test scans navigation helpers and rejects admin route imports or undefined destinations.

### Functional tests

- Unit tests for quote totals, pincode/field schemas, order state transitions, payment idempotency, radius expansion, KYC correction targeting, COD separation, and draft persistence.
- Component tests for OTP, form validation, maps fallback, proof uploader, bulk validation, rider availability, and status banners.
- Journey tests for all 11 deterministic scenarios in the mock scenario list.
- Snapshot/accessibility checks for empty/loading/error/offline states.

### Native verification

Expo Go: basic screens, navigation, local mock flows, NativeWind, fonts, static logo, basic image. Development build: GIF/image playback validation, camera, document picker, location permission/config, notifications, maps provider, secure storage, and Reanimated native behavior. Release preview: native splash, deep-link launch, push notification launch, background/resume, Android/iOS safe-area behavior. Do not claim device results until actually run.

### Accessibility/localization

- Screen-reader labels for every action, OTP, status, map alternative, and proof.
- 1.3× font scaling and Hindi expansion on the smallest supported phone.
- No status communicated by color alone.
- Keyboard avoidance for every form and composer.
- Reduced-motion test for intro, sheets, search pulse, map movement, and list updates.

### Safety/operational checks

- No admin imports/routes in `app code`.
- Demo labels visible for simulated payment/GPS/OTP/KYC/payout/integration.
- Rider cannot accept before KYC approval or GPS readiness.
- Reject/timeout keeps rider online.
- Duplicate payment/booking/assignment/proof actions are safe.
- Customer, business prepaid, rider earnings, and COD remittance types cannot be rendered through one generic wallet component.

## 11. Coverage and count reconciliation

```text
AUTH-01 through AUTH-11 = 11
USR-01 through USR-19   = 19
BIZ-01 through BIZ-14   = 14
RDR-01 through RDR-22   = 22
--------------------------------
Mobile total            = 66
```

Modal/state variants remain outside the 66-screen count: payment states, matching radius states, GPS freshness, KYC correction/rejection/suspension, upload partial failure, validation row errors, COD mismatch, NDR next action, local return, hub scan mismatch, payout failure, permission denied, loading, empty, and offline. No new independent full screen is added by this implementation plan.
