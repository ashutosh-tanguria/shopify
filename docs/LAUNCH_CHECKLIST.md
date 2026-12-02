# Merchant launch checklist

## Before importing
- [ ] Confirm brand/domain ownership and actual company information.
- [ ] Replace all sample product prices, inventory, measurements, fabrication and weights with verified values.
- [ ] Upload original approved product photography (front/back/model/details/color), correct alt text, and collection images. Disable sample fallback when ready.
- [ ] Import catalogue in correct store currency/location and validate SKU/variant associations.
- [ ] Create automatic collections, menus, information pages and assign special page templates.

## Store configuration
- [ ] Run Shopify Theme Check; resolve errors. Test unpublished theme editor and product app blocks.
- [ ] Confirm customer accounts and order status behavior; checkout in test mode.
- [ ] Configure shipping zones, packages, rates, returns, free-shipping threshold, taxes, duties and import policies.
- [ ] Enable only eligible payment gateways and wallets; test refunds as appropriate.
- [ ] Set correct Markets, languages, currency, translations, pricing, policy notices and customer privacy consent.
- [ ] Add official analytics/ad/channel apps; check consent, deduplication and purchase attribution.
- [ ] Configure verified email domain, contact destination, sender, support and email subscriptions; test delivery/unsubscribe.
- [ ] Configure reviews only for authorized reviews, and real carrier tracking for fulfilled test order.

## QA
- [ ] Run `npm test`, `npm run build`, full Playwright journey suite and Lighthouse on deployed pages.
- [ ] Test actual native Shopify pages, filters, predictive search, variant deep links, image gallery and unavailable variants.
- [ ] Test quantity changes, stock validation, cart drawer and page, discount codes and checkout handoff.
- [ ] Test mobile navigation, keyboard focus, reduced motion, visible labels and accessibility; validate in Chrome, Firefox and Safari.
- [ ] Check all links, 404, canonical metadata, structured data and product feed.
- [ ] Confirm no placeholder company info, unapproved claims, fabricated ratings or concept media remain on a real store.
- [ ] Complete approved launch signoff and publish only after test results meet merchant requirements.
