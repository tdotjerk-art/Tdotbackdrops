# Custom design estimator – free manual workflow

Owner selected the free manual estimator. No AI provider, API key, billing integration, image storage, or remote image upload is included. Reference images are previewed on the customer's device, and the customer selects a design type, dimensions, details and quantity. The estimate endpoint only receives those numeric/category fields. Unknown or complex designs require owner review. Email opens the customer's email app with the estimate; the customer may attach the image themselves.

CAD rates in custom_quote.py are provisional planning allowances; update them when business pricing changes. Estimates are nonbinding, before tax, and require a final owner quote before a customer pays. No current product prices, existing checkout, or payment flows are changed. Material estimates are not cutting lists, load ratings or engineered construction designs.

Tests: LOCAL_TEST=1 python -m unittest -v test_app test_custom_quote. Verify the mobile page and the free estimator after deploy.
