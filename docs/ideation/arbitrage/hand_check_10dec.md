# Hand check of the top YES buildings (10 Dec)

**Question:** can investors trust the screen's YES list? For the 10 buildings that ranked highest in the deal screen after fixes F1–F6, we checked three things:
- Is there real Airbnb activity in the building?
- Is there a nightly rate we can see?
- Is there a short-stay ban?

**Method:** public web search only (no scraping), on 10 Dec 2026. "Not found" means no public listing turned up in a search. It does not prove there is none.

## What we found

| # | Building (area) | Type in our data | Airbnb / short-stay activity found | Nightly rate seen | Rule or ban | Keep? |
|---|---|---|---|---|---|---|
| 1 | Enggang Apartment (Puchong) | Apartment | None found | n/a | Not checked (Puchong) | Check on site |
| 2 | Rista Villa Apartment (Puchong) | Apartment | One short-stay unit on Expedia, Hotels.com and Trip.com ("Taman Putra Perdana Apartment", Blok 22) | Not shown | Not checked | Check on site |
| 3 | Suriamas (Bandar Sunway) | Condominium | None found; rooms let long-term at RM 450–500 | n/a | Not checked (Subang Jaya council) | Check on site |
| 4 | Warisan City View (Cheras, KL) | Condominium | Yes: one Airbnb private room, 4.63 stars from 16 reviews | Not shown | Not checked (KL) | Yes |
| 5 | The Holmes (Cheras) | Condominium | None found | n/a | Not checked | Check on site |
| 6 | Desaria Villa (Puchong) | Apartment | None found; part of the building is leased to Limkokwing University for students | n/a | Not checked | Doubtful: the student leases set the rent, not tourist demand |
| 7 | The Wharf Residence (Puchong) | Condominium | Yes: established Airbnb operators; one 7-guest lake-view suite has 147 reviews | About RM 170–252 (property-platform guide, not verified on Airbnb) | Not checked | Yes |
| 8 | Mentari Court (Petaling Jaya) | Apartment | Not searched | n/a | **Petaling Jaya council rule: not allowed** | **No** |
| 9 | Perdana Exclusive (Damansara Perdana) | Condominium | Yes: "Couchbee at Perdana Exclusive" on Hotels.com and Trip.com | Not shown | **Petaling Jaya council rule: not allowed for an ordinary residential condo** | **No** (others operate; enforcement risk is ours) |
| 10 | Lestari Apartment (Damansara Damai) | Apartment | Listed as "Apartment (Low cost)"; sells for RM 115–180k; long-term rent about RM 750 | n/a | **Petaling Jaya council rule: low-cost units never allowed** | **No** |
| – | Apartment Harmoni (Damansara Damai) | Apartment | Low-cost five-storey walk-up; long-term rent about RM 675; no Airbnb found | n/a | **Petaling Jaya council rule: low-cost units never allowed** | **No** |

## The finding that changes the screen: Petaling Jaya's council rule

The Petaling Jaya City Council (MBPJ) guideline on short stays (*Garis panduan bagi menjalankan aktiviti penginapan komersil di bangunan kediaman (rumah penginapan)*) was approved by the full council on 27 Nov 2019. The source is the [council PDF](https://www.mbpj.gov.my/sites/default/files/garis_panduan_rumah_penginapan_mbpj_2024.pdf), pp. 5–6 and 11.

**Allowed only in:**
1. residential units gazetted as limited-commercial or business zones in the Petaling Jaya Local Plan;
2. commercial residential units (serviced apartments, SOHO);
3. boutique offices (SOVO, SOFO).

**Never allowed:** low-cost, PPR, PR1MA, Rumah SelangorKu, affordable and other public housing units (*"adalah tidak dibenarkan"*).

**Other conditions:**
- Only a company registered with SSM can apply; individuals cannot.
- The operator needs planning permission for change of use, a fire department certificate and a yearly business licence.
- In strata buildings, the building management (JMB/MC) must agree.

**What we did:** fix **F7** in `notebooks/14_arbitrage_screen.py` and in the tool.
- In Petaling Jaya council areas, only listings of type Service Residence or Studio can be YES or close call. All other types are NO.
- In the tool, a Petaling Jaya area chosen without a building is capped at close call, because the unit type is not known.
- Our data has no zoning, so a condo in a limited-commercial zone (e.g. the Jalan Gasing frontage) would be wrongly marked NO. That error is on the safe side.

**Effect:** 176 of the 215 YES units (after F1–F6) were in Petaling Jaya, and 175 of those were apartments, condos or flats. With F7, YES fell from 215 to 40.

## Second finding: rooms listed as whole units (F8)

Building-level figures exposed a second problem. In the top buildings, the median listing loses RM 600–1,300 a month, yet each has a single YES unit that "earns" RM 500–970. The YES listings were:
- **Warisan City View:** 5 rooms, 910 sq ft, fully furnished, RM 500.
- **The Holmes:** 4 rooms, 1,000 sq ft, RM 550.
- **Suriamas:** 5 rooms, RM 850. Rooms there let at RM 450–500, which the web search confirmed.

These are single rooms posted as whole units.

**Fix F8:** an asking rent below half of the building's usual RM/sq ft × size is capped at close call, with the flag "check it is the whole unit". The rule caught 41 listings. YES fell from 40 to 37, in 25 buildings.

**What remains:** the YES list is now led by Puchong, Rawang, Batu Caves and Subang Jaya buildings. Several Rawang and Batu Caves names (e.g. "Rumah Pangsa Seri Ros", "Prima Selayang") are low-cost flats. Their council (MP Selayang) was not checked, so check it before any viewing.

## What this means for the pitch

1. **The hand check paid for itself.** A screen built only on prices picked mostly cheap Petaling Jaya flats, which Petaling Jaya does not license for short stays. This is the strongest example of why the tool says "check the building allows short stays" and why we hand-check before any viewing.
2. **Real Airbnb activity was confirmed in 3 of 10 buildings** (Warisan City View, The Wharf Residence, Perdana Exclusive), and a short-stay listing on other sites in a 4th (Rista Villa). In 5 we found none. Public search cannot show occupancy, so these checks confirm that short stays exist there, not that they pay.
3. **Other councils were not checked:**
   - **Subang Jaya (MBSJ):** Puchong, Bandar Sunway, Subang Jaya.
   - **Selayang (MPS):** Rawang, Batu Caves.
   - **KL (DBKL):** Cheras.
   - **Selangor:** has studied a 180-night yearly cap since late 2025. As of Jan 2026 it was not final ([The Star, 9 Jan 2026](https://www.thestar.com.my/metro/metro-news/2026/01/09/cap-on-short-term-rental-stays-still-under-review-in-sgor)).
   - **National:** the guidelines were "being finalised" in Oct 2026 ([The Star, 26 Oct 2026](https://www.thestar.com.my/news/nation/2026/10/26/guidelines-to-regulate-short-term-rental-accommodation-being-finalised)).
   - **Before the pilot signs any lease:** check the council rule for that area and get the building management's written consent.

## Sources (accessed 10 Dec 2026)
- **MBPJ guideline:** https://www.mbpj.gov.my/sites/default/files/garis_panduan_rumah_penginapan_mbpj_2024.pdf
- **Lestari:**
  - https://www.mudah.my/low-cost-murah-apartment-lestari-damansara-damai-115244196.htm
  - https://www.myrumahbaru.com/project/damansara-damai/lestari-apartment
- **Harmoni:**
  - https://www.iproperty.com.my/property-for-rent/at-apartment-harmoni-1139
  - https://www.starproperty.my/selangor/petaling-jaya/damansara-damai/harmoni-apartment/property-insights/1045
- **Rista Villa:**
  - https://tr.hotels.com/ho981528352/taman-putra-perdana-apartment-puchong-malezya
  - https://ph.trip.com/hotels/puchong-hotel-detail-25550642/whole-rista-villa-apartment
- **Warisan City View:** https://es.airbnb.com/rooms/766402762062622263
- **The Wharf Residence:** https://speedhome.com/blog/the-wharf-residence-room-rental-investment-guide/
- **Perdana Exclusive:**
  - https://sg.hotels.com/ho1245500928
  - https://ph.trip.com/hotels/petaling-jaya-hotel-detail-48686379/couchbee-at-perdana-exclusive-condominium
- **Desaria Villa:** https://www.starproperty.my/selangor/puchong/desaria-villa/property-insights/7136
- **Suriamas:** https://www.iproperty.com.my/property/sunway/suriamas/rent-501588804/

## Council check for the remaining YES list (11 Dec)

Public web search only. Nothing here changes the screen. It is a list of what must be confirmed before we sign.

| Council | Our YES areas | What we found | Status |
|---|---|---|---|
| Subang Jaya (MPSJ/MBSJ) | Puchong, Subang Jaya, Bandar Sunway, Putra Heights | Short stays are licensed under the council's hotel by-laws. A secondary source says the form is RM 5 and processing RM 50, with a refundable deposit of up to RM 10,000, and that unlicensed operators can be fined up to RM 2,000 ([AirROI summary](https://www.airroi.com/airbnb-data/malaysia/selangor/regulations)). No low-cost exclusion found. | Unverified; confirm with the council's licensing desk |
| Selayang (MPS) | Rawang, Batu Caves | No published guideline found. Selangor told its assembly in April 2026 that no state-wide short-stay law is enforced; planning rules, council by-laws and strata by-laws apply (same source) | Unknown. Several YES buildings here are low-cost flats ("Rumah Pangsa"): high risk |
| Kuala Lumpur (DBKL) | Cheras (KL) | Summaries claim the KL Local Plan 2040 lists homestay/Airbnb as tourist accommodation not permitted in residential zones, and that a DBKL SOP for strata buildings exists (Apr 2026). We could not open a primary source. An opinion column argues the opposite: commercial-titled serviced residences cannot legally be stopped ([The Star, 24 May 2026](https://www.thestar.com.my/news/focus/2026/05/24/kl039s-short-term-rental-crisis-looped-and-closed)) | Unverified; only 1 YES unit in KL |
| Any council | All | The building's management can ban short stays by by-law. National STRA guidelines were still being finalised in Oct 2026 ([The Star](https://www.thestar.com.my/news/nation/2026/10/26/guidelines-to-regulate-short-term-rental-accommodation-being-finalised)) | Get written building consent before signing |

**Read:** serviced residences on commercial title are the safest unit type in every council we checked. This supports aiming the pilot at serviced residences.
