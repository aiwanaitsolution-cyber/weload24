# WeLoad24 Product UX/UI Plan

**Status:** Complete planning deliverable  
**Date:** 3 November 2026  
**Scope:** Product UX/UI specification only; no application code or existing application files changed.

## Executive summary

WeLoad24 should be designed as one logistics platform with three contexts: Personal Customer, Business Workspace, and Rider Mode. Business is activated inside User Mode. Rider Mode is visible before approval but task access is blocked until KYC approval. Operations and hub staff use a secure responsive web dashboard.

### Final counts

| Area | Unique full screens/pages | MVP | Reusable templates | State designs | Sheets/modals/drawers |
|---|---:|---:|---:|---:|---:|
| Shared mobile/auth | 11 | 9 | 4 | 31 | 12 |
| Personal Customer | 19 | 15 | 8 | 51 | 19 |
| Business Workspace | 14 | 0 | 7 | 38 | 15 |
| Rider mobile | 22 | 12 | 9 | 55 | 19 |
| **Mobile total** | **66** | **36** | **18** | **176** | **66** |
| Admin + Hub Staff web | 26 | 15 | 9 | 74 | 21 |
| **Product total** | **92** | **51** | **27** | **250** | **87** |

States are not counted as screens. Shared screens are counted once and referenced by every mode. A bottom sheet, drawer, or confirmation is counted separately only when it has an independent task or destination.

### Final visual direction

- **English:** Manrope, weights 400/500/600/700/800.
- **Hindi:** Noto Sans Devanagari, weights 400/500/600/700.
- **Theme:** bright operational white with deep navy structure, WeLoad orange for primary action, cool blue surfaces, restrained semantic colors.
- **Primary tokens:** `#FFFFFF`, `#F6F9FC`, `#E9F1F8`, `#123B68`, `#0B2545`, `#F36B21`.
- Orange buttons use navy text, not white, for accessible contrast.

### Design first

1. Shared app shell, authentication, account/workspace switcher.
2. Customer address/serviceability and quote flow.
3. Rider request and active task flow.
4. Admin dispatch/live-order exception view.
5. Payment/refund and support recovery states.

These areas establish the shared component language and validate the launch-critical operational loop before later business and intercity complexity is designed.

### Remaining business decisions

1. Initial launch cities, serviceable pincodes, operating hours, and cut-off rules.
2. Payment gateway capture/refund behavior and refund SLA wording.
3. KYC document policy, reviewer SLA, and suspension policy.
4. Initial vehicle classes, weight/dimension limits, and fare/payout rules.
5. Whether COD is MVP or release 1 for each city/service.
6. Actual hub ownership, linehaul partners, supported intercity lanes, and scan events.
7. Legal wording for cancellations, declared value, liability, claims, and rider relationship.

## Linked deliverables

- [Mobile frontend implementation plan](MOBILE_FRONTEND_IMPLEMENTATION_PLAN.md)
- [Research and product decisions](docs/weload24-research.md)
- [Complete screen inventory](docs/weload24-screen-inventory.md)
- [Screen-by-screen briefs](docs/weload24-screen-briefs.md)
- [Full screen specification addendum](docs/weload24-full-screen-specification.md)
- [Journeys and navigation](docs/weload24-journeys.md)
- [Visual system, key screens, and Figma handoff](docs/weload24-design-system.md)
- [Roadmap and acceptance checklist](docs/weload24-roadmap.md)

## Product principles

1. **Serviceability before promise.** Never show a vehicle, speed, price, or COD option that is not eligible for the route, parcel, time, and policy.
2. **Every operational state is explainable.** Show the latest event, actor, timestamp, next action, and recovery path.
3. **Money is separated by owner.** Customer payment/refund, business prepaid balance, rider earnings, and merchant COD remittance never share an ambiguous wallet.
4. **Riders act one-handed.** Large controls, short instructions, minimal typing, and no interaction that requires operating while driving.
5. **Tracking is honest.** Live GPS is distinct from scan-based hub or carrier updates; stale location is visibly stale.
6. **Hindi is a first-class layout.** Text expansion, Devanagari line height, and mixed-language addresses are designed from the beginning.
7. **Recovery is part of the happy path.** No rider, failed payment, rejected KYC, NDR, return, and network loss are designed as complete flows.

## Reconciled additions

- **AUTH-11 Public Help and Contact** adds a valid pre-login support route for OTP, access, language, and account failures.
- **USR-19 Customer Profile and Settings** gives the Profile tab real identity, saved-place, notification, language, security, and deletion destinations.
- Final booking review/confirmation precedes payment capture. Payment states are explicit components: `PAY-PENDING`, `PAY-SUCCESS`, `PAY-FAILED`, and `PAY-DUPLICATE-RECOVERY`.
- Local return-to-sender is launch scope through the customer order lifecycle and does not depend on intercity hubs.
