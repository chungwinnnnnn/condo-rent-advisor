# Idea C (customer pain / product-led growth lens): FairSewa

**Pitch:** "Is this rent fair, or too good to be true?" Renters check any listing free and get a shareable result. Landlords and agents pay for a data-backed "Fair Price" badge so units fill faster.

**Users / payers / decision:** renters use it free right before paying a deposit (about 3.5 months' rent in KL, Malay Mail Jul 2026). Rental scams: 184 police cases in 2023 → 922 in 2025 (The Star, Jan 2026); a price far below the building is a classic scam sign. Landlords and agents pay. Their one decision: what asking rent to post (empty at RM X or furnished at RM Y). Free → paid: renters share "fair / high / suspiciously low" links on WhatsApp; every link ends with "Landlord? Price your unit and get the badge."

**Why us:** scam fear gives renters a new reason to check price. Fair range for unseen buildings (sealed Cheras+Kajang RM 218 vs rule RM 293). Honest furniture value inside the same building (RM 250-340, not RM 800).

**Money (assumed):** badge + pricing report RM 49/listing; agent plan RM 99/month. Low: 1,500 badges + 50 agents ≈ RM 133k/yr. High: 10,000 badges + 400 agents ≈ RM 965k/yr; later scam-flag data licence to a portal RM 50-150k. Why landlords pay: one empty month on a RM 1,800 unit costs RM 1,800 (Speedhome claims 60-90 days to re-let; unverified, vendor source).

**Demo:** one HTML page: building/area, size, rooms, furnishing, asking rent → fair range (10th-90th, CPI-uplifted) + verdict; share link carries inputs in the URL (no server). Reuses cleaning, LightGBM, rule, within-building premium, CPI. New: per-building ranges, a "suspiciously low" cut-off (e.g. below 5th percentile) and its share of 2023 listings.

**Biggest risk:** no scam labels, so "too low" means unusual, not fraud; only 59% within ±RM 200. Pitch: call it a "price check", never a "scam detector"; show the range; lead the money case with the landlord decision. Pilot success test: do people share the link.

**Renter verdict:** renters are where the attention is, not the money. They move every 1-2 years and won't pay. Renters are the cheap acquisition channel; landlords and agents pay for the decision, which keeps us inside the brief.

Confidence 6/10: scam hook and empty-month cost are real and cited; virality unproven, data is 2023, "too low" can't be tested on real scams.
