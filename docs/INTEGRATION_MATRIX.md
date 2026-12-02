# Integration matrix — VELMONT STUDIO 2.0

No live account has been authorized or connected. Use `INTEGRATIONS.md` for the existing detailed activation guides and official help links. The sample demo deliberately does not transmit analytics, email, payment, tracking, or customer account data to external services.

| Integration | Theme implementation | Required merchant action / account | Verification and disable path |
|---|---|---|---|
| Shopify Payments / Apple Pay / Google Pay | Native product payment button and cart checkout handoff | Settings → Payments; eligible country, business verification, settlement account and supported wallet/device | Complete a test order using Shopify test mode; disable the payment method in Payments |
| PayPal / supported third-party gateways / Stripe where listed | Shopify checkout, no direct card form | Enable the provider actually available in merchant country; credentials entered in provider/Shopify Admin only | Run provider-supported test transaction; deactivate provider in Payments |
| Markets, language, currency | Native localization form; Shopify money filter; locale-aware JS routes | Settings → Markets; enable regions, catalogues, supported currencies, translations and domains. English is the only supplied theme copy | Switch markets and verify checkout currency, shipping, taxes and product availability; deactivate market/language |
| Taxes and duties | Checkout delegated to Shopify | Settings → Taxes and duties; registrations, country of origin and HS codes | Confirm domestic and international test addresses; change tax/duty settings as approved by merchant |
| GA4 | No custom tracking script; use native customer events | Google & YouTube channel, correct GA4 property | Verify consented page/product/cart/checkout events in DebugView; disconnect property or app |
| Google Ads / Merchant Center / Shopping | Product metadata and canonical URL, native checkout | Google & YouTube app, Merchant Center domain verification and feed, Ads account and conversion action | Check product feed approval, currency and purchase event count; disconnect channel or conversion |
| Meta Pixel / CAPI / Facebook / Instagram catalogue | Native platform checkout and product data, no browser-stored secret | Facebook & Instagram by Meta; select business, pixel/dataset, catalogue, consent/data-sharing level | Events Manager test events; verify deduplicated purchase; disable data sharing or disconnect channel |
| TikTok Pixel | No custom tracking script | Official TikTok sales-channel app where available; connect ad account and pixel | Test Events; remove channel or app pixel |
| UTM attribution | Native URLs and Shopify channel reporting; no extra client collector | Use campaign-tagged destination URLs and native reporting | Test a tagged visit and order attribution; disable marketing tag distribution if unwanted |
| Klaviyo / Mailchimp / Shopify Email | Native Shopify customer newsletter form | Install chosen app, connect audience/list, sender domain and consent. Avoid duplicate senders | Test subscription and unsubscribe with controlled address; disable app embeds/flows or uninstall |
| Abandoned checkout / cart | Shopify-native cart; no custom recovery server | Marketing → Automations or approved provider, configure consent and suppression | Test abandoned checkout with controlled account; disable workflow |
| Judge.me or other reviews | Product section supports `@app` blocks; no fabricated reviews | Install reviews app and add its product-page block | Confirm zero-review state and permitted real review; remove app block / uninstall |
| WhatsApp / customer chat | Configurable WhatsApp URL in theme settings; native contact form | Enter verified support URL; install optional chat app and assign operator | Test mobile and web support link/contact delivery; clear URL / remove app embed |
| DHL / FedEx / UPS / regional fulfilment | Cart, weights and native checkout | Settings → Shipping and delivery; eligible shipping profiles, supported carrier service or fulfilment app, account credentials | Compare test rates and tracking for sample parcel; disable rates or disconnect app |
| Order tracking | Account and order-status link instructions | Customer accounts enabled, real fulfillment and carrier tracking | Check controlled order confirmation and real carrier status; deactivate account entry only if merchant elects |
| Customer privacy / consent | No theme analytics; wishlist/recently-viewed browser storage; platform customer privacy controls remain authoritative | Settings → Customer privacy, configure regional banner and disclosures; if using a consent app, connect to Shopify Customer Privacy API | Test decline/accept/revisit and pixel suppression; remove third-party app, retain required notices |

## Commerce event ownership
Use Shopify Customer Events and official channel/app pixels. Avoid firing duplicate purchase events from theme JavaScript. Map the platform's standard events to each provider: `product_viewed`, `collection_viewed`, `search_submitted`, `product_added_to_cart`, `product_removed_from_cart`, `checkout_started`, `checkout_completed`. App support for individual events varies. The theme itself does not claim to publish or measure these events; test the installed provider in a development store. Never add credit-card data, names, emails or tokens to custom analytics payloads.

## Status legend
- **Implemented/local**: Node demo cart, catalogue, sample inventory, search, newsletter/contact demo response, visual storefront and local layout verification.
- **Native code prepared**: Shopify Liquid templates, forms, app blocks, localization, platform checkout, filters; not runtime-tested in a connected Shopify store.
- **Merchant configuration required**: all external integrations listed above. Availability, plan requirements, country eligibility and administrative UI can change. Confirm with the provider and Shopify before launching.
