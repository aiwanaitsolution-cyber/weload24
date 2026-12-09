# WeLoad24

Customer + Rider same-city delivery application. No ecommerce, bulk or merchant workspace.

## Run

- `npm ci`
- `npm run dev`: responsive browser design preview.
- `npm run native`: Expo development server for the React Native app.
- `npm run android` / `npm run ios`: native development builds (requires platform SDK).
- `npm run build`: deployable web preview in dist.

`App.tsx` is the React Native + NativeWind implementation. `src/main.jsx` is the browser review interface, with an expanded desktop layout. These are separate presentation implementations; the website is not an APK. Assets are the supplied original logos. NativeWind uses Tailwind 3; the web preview uses an aliased Tailwind 4 package.

## Demo scope

All application state is session-local. OTP 123456 for login; pickup/delivery/return demo OTP 1234. No real SMS, money collection, dispatch, document verification, map provider, live location, payout or customer support service is connected. Sample files only: never upload real identity documents or account information. Approve the rider using the explicit simulation control, go online, then open Tasks. Completion adds ₹72 demo earnings.

Launch sequence: animated brand → language → login with Customer/Rider selection → OTP → profile → selected mode home. Mode can only be chosen at login; sign out to select another mode. A fixed icon-and-label bottom navigation is displayed after sign-in on every screen size; no sidebar or in-session role switch is shown. English interface; Hindi localization remains pending. Native map integration, full native navigation/back-stack handling, persistent backend records, role authorization and operational services remain required for a production release. Native development source is provided; no device build or APK has been verified in this environment.

Customer: location/contact → parcel → vehicle/schedule → review/payment selection → simulated dispatch/tracking → receipt/rating. Rider: registration → sample documents → payout setup → review/approval simulation → online → task → arrival → OTP/proof pickup → OTP/proof delivery → earnings. Exceptions include support and return handover.

## Premium UI revision

The visual system now uses self-hosted Manrope, bold navy headings, orange primary actions, peach/sky/green semantic surfaces, generated 3D delivery illustrations, and a fixed icon navigation bar. Both React Native and browser presentation layers were updated. Business/ecommerce remains excluded. Login is the only place to select Customer or Rider mode.
