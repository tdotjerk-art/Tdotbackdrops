# Automatic checkout — staging, not enabled

This is a draft for standard-white, stocked pickup sales. Rentals, deliveries and made-to-order purchases still use the existing request flow. The three independent gates are `INSTANT_PICKUP_ENABLED=1`, an explicit `INSTANT_PICKUP_TAX_BPS`, and `INSTANT_PICKUP_TERMS_CONFIRMED=1`; verified live Stripe configuration is also required. Do not turn these on before:

- Obtain GST/HST registration status and applicable tax treatment.
- Populate actual sellable stock separately from rental stock; confirm pickup location/window and cancellation/refund policy.
- Fix Stripe live webhook signing secret, check events, do test-mode round-trip and verify both PostgreSQL concurrency and provider failure recovery (including uncertain session-creation outcomes).
- Add and verify durable itemized order confirmation and owner notification after Stripe confirms payment; include applicable commercial terms.
- Confirm refund workflow and reconciliation before collecting real payments.
- Extend and test rental date allocation, agreed deposits, fulfillment and return timing and damage deposits; confirm final delivery fees and terms before extending instant payment to deliveries.

The current local unit suite passed; no real Stripe payment/session has been created. Do not merge or deploy this draft as an active payment flow.
