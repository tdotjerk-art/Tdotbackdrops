# Automatic checkout — staging, not enabled

This is a draft for standard-white, stocked pickup sales. Rentals, deliveries and made-to-order purchases still use the existing request flow. The three independent gates are `INSTANT_PICKUP_ENABLED=1`, an explicit `INSTANT_PICKUP_TAX_BPS`, and `INSTANT_PICKUP_TERMS_CONFIRMED=1`; verified live Stripe configuration is also required. Do not turn these on before:

- Obtain GST/HST registration status and applicable tax treatment.
- Populate actual sellable stock separately from rental stock; confirm pickup location/window and cancellation/refund policy.
- Fix Stripe live webhook signing secret, check events, do test-mode round-trip and verify both PostgreSQL concurrency and provider failure recovery (including uncertain session-creation outcomes).
- Add and verify durable itemized order confirmation and owner notification after Stripe confirms payment; include applicable commercial terms.
- Confirm refund workflow and reconciliation before collecting real payments.
- Extend and test rental date allocation, agreed deposits, fulfillment and return timing and damage deposits; confirm final delivery fees and terms before extending instant payment to deliveries.

The current local unit suite passed; no real Stripe payment/session has been created. Do not merge or deploy this draft as an active payment flow.


## Owner-confirmed made-to-order settings
- Ontario HST: 13% (saved in Render for the next deployment; instant payments still disabled).
- Some products are made to order; product-level fulfillment classification and quantities still needed.
- 1–2 made-to-order items: 5–7 business days.
- Add 2–3 business days per further pair or partial pair; e.g. 3–4 items: 7–10, 5–6: 9–13, 7–8: 11–16. No fixed quantity limit requested; the existing cart/backend capped quantities need a dedicated large-order workflow before removing limits.
- Show this estimate before payment, measured in business days, and account for existing production backlog and pickup readiness. Do not represent an estimate as a guarantee.
- Made-to-order payment flow is not enabled by this calculator alone.
