# Custom design estimator launch checklist

This draft uses provisional CAD rates in custom_quote.py (owner must approve). The customer confirms measurements; a photo alone cannot establish dimensions. All results are nonbinding, before tax and subject to owner review. No checkout or existing order flow is changed. Materials are allowances, not validated cutting lists or structural designs.

Optional image analysis is disabled by default. To enable only after the owner accepts separate OpenAI API charges, securely configure OPENAI_API_KEY and CUSTOM_QUOTE_AI_ENABLED=1 on the existing Render service. Optional CUSTOM_QUOTE_MODEL defaults to gpt-4.1-mini. CUSTOM_QUOTE_DAILY_LIMIT defaults to 10 calls per day; database-backed global allowance prevents unlimited paid calls. Use provider project budget/limits as well. Verify API model availability and test a representative image after configuration. Images are re-encoded on the server with metadata stripped; no image is stored in the website database and requests set store=false. Provider processing may have its own retention policy. Do not put secrets in GitHub.

Without a configured AI API, photos are previewed locally and the customer selects the design type manually. Unknown or complex designs require manual review. The email action opens the customer's email app with the estimate; they attach the picture separately. No email is sent automatically.

Tests: LOCAL_TEST=1 python -m unittest -v test_app test_custom_quote. Review pricing, mobile navigation, photo consent, and checkout regression before merging.
