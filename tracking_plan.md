# Tracking Plan – Corporate Housing Booking Platform

**Naming convention:** `object_action`, snake_case, past tense. Properties are snake_case with a fixed type.
Every event also carries user-level properties: `user_id`, `account_type`, `channel`, `device`.

| Event | Fires when | Properties (type) |
|---|---|---|
| user_signed_up | Account created | – |
| property_search_performed | User submits a search | city (str), nights (int), guests (int) |
| property_viewed | Property detail page opened | property_id (str), city (str), price_per_night (int, INR) |
| quote_requested | User requests a quote | property_id (str), nights (int), quote_value (int, INR) |
| booking_started | User enters checkout | property_id (str), quote_value (int, INR) |
| booking_confirmed | Booking paid / invoiced | property_id (str), booking_value (int, INR), payment_method (invoice / card / purchase_order) |
| app_visited | Return session starts | – |

**User properties:** account_type (enterprise / relocation_company / insurance_carrier / government), channel (organic / paid_search / referral / email), device (desktop / mobile).

**Rules:** one event per user action; no duplicate names for the same action; currency always INR; IDs are strings; new events must be added here before release.
