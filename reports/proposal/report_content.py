"""Content of the proposal (draft v2) as paragraphs and tables, used to rebuild the Google Doc in place.
Kinds: title, names, heading, body, caption, table (placeholder), pagebreak-heading.
A body paragraph may start with a bold label: (label, rest)."""

TITLE = "Data, Models and Decisions | Final Project: Rent & Furnish Check (Project 3)"
NAMES = "Kaiden See, Sean Foong, Zakri Cockrell, Zane Lau"

P = []
H = lambda t: P.append(("heading", t))
B = lambda t, label=None: P.append(("body", (label, t)))
C = lambda t: P.append(("caption", t))
T = lambda key: P.append(("table", key))

H("Problem Statement and Proposal")
B("A landlord owns three condo units in Cheras and Kajang. Agents quote different rents for the same unit, and the landlord must decide two things at once: what rent to ask, and whether to furnish first. Both mistakes cost money. A rent RM 200 too low loses RM 4,800 over a two-year tenancy, one extra empty month loses RM 1,100 to RM 1,400, and a full furniture package costs RM 10,000 to RM 20,000.")
B("The same decision is made for every condo let in the Klang Valley. One portal alone carries about 13,600 live rental listings in Kuala Lumpur and Selangor at a time. Landlords get free advice from agents, but it is inconsistent, and the firms that sell furniture packages gain when landlords furnish.")
B(" for each unit, which listing (empty, partly furnished or fully furnished, and at what rent) earns the most over the next 24 months after furniture costs?", "Problem statement:")
B(" the belief that furnished units earn RM 800 more a month is mostly wrong. In the same building, full furnishing adds about RM 280 to RM 340 a month. It pays only if the package costs less than about RM 16,000 to RM 19,000 and lasts five years; if it lasts three years, the limit falls to RM 9,000 to RM 11,000.", "Our answer:")
B(" a Rent & Furnish Check sold to property managers and agents, who price units every week. For each unit it gives an asking rent with an honest range, the most the furniture may cost, and the chance that furnishing pays. This landlord is our first case.", "Our proposal:")

H("Data")
B("Our main source is 19,991 rental listings from mudah.my (Kaggle, March 2023, CC BY 4.0) in Kuala Lumpur and Selangor. Each listing gives the building, area, size, rooms, bathrooms, parking, property type, furnishing level and a free-text list of facilities, from which we took pool, gym, security, near public transport, air conditioning and washing machine.")
B("We removed listings with missing values and placeholder or mistyped values: rent outside RM 300 to RM 15,000, size outside 200 to 5,000 square feet, rent outside RM 0.5 to RM 10 per square foot, and more than eight rooms (about 6% of rows in all). We also removed 5,225 re-posts of the same unit (same building, rent, size, rooms, bathrooms and furnishing), because a unit that sits in both the data a model learns from and the data it is tested on makes the model look better than it is. Our main finding barely moves without this rule: the full-furnishing premium is 24.2% with it and 25.1% without. After cleaning, 13,626 listings in 2,809 buildings remain, 2,150 of them in Cheras and Kajang (408 buildings). Before trusting the cleaned data, we checked that it reproduces the brief's medians exactly: RM 1,800 for fully furnished and RM 1,000 for empty units.")
B("Our second source is the Department of Statistics Malaysia rent price index (CPI subclass 04110, \"actual rentals paid by tenants\"), which rose 6.2% from March 2023 to October 2026. It fits the question because it measures how rents moved between the listing date and today. It is national and tracks agreed rents, so we use it to set rent levels, with the low case cut further for the gap between asking and agreed rents. For the owner's map we used district outlines from geoBoundaries (CC BY 3.0) and area locations from OpenStreetMap.")
B("Coverage is uneven: Cheras and Kajang are well covered, but 64 of the 122 areas have fewer than 40 listings, so their estimates are less certain. The tool marks those areas.")

H("Analysis and Test")
B("We started with simple answers. In Cheras and Kajang the median listing asks RM 900 empty, RM 1,200 partly furnished and RM 1,600 fully furnished, or RM 1.38 per square foot. These mix very different buildings, so we built models step by step: size alone (simple linear regression, fitted by least squares); then rooms, bathrooms, parking, furnishing, area, property type and facilities (multiple linear regression on the log of rent, so each input changes rent by a percentage); then random forest and extra trees, which average many trees grown on resampled data; LightGBM and XGBoost, which add trees one at a time to correct the last one's errors; and a neural network.")
B("A single test split can be lucky, so we tested each method over 10 rounds (5 folds, repeated twice) in two designs: (A) the building has other listings, and (B) whole buildings are hidden from the model, as for a building with no listings. Table 1 gives the average error in ringgit per month for Cheras and Kajang.")
C("Table 1. Average error, RM per month, Cheras and Kajang (mean ± spread over 10 rounds)")
T("models")
B("Where a building already has listings, the owner's simple rule is the most accurate method in Cheras and Kajang. Where it does not, the multiple linear regression and both boosting models beat the rule in all 10 rounds, by about RM 83 a month (95% interval RM 77 to RM 90). A single split had suggested only RM 35.")
B("To choose a model we compared each method's error on the data it learned from with its error on buildings it had not seen (Table 2). A large gap means the method has learned noise. We then picked the simplest method within one standard error of the best, checked it once on 20% of buildings held back to the end, and refitted it on all listings.")
C("Table 2. Error on learned data vs hidden buildings, and on the held-back 20% (RM per month)")
T("overfit")
B("The multiple linear regression overfits least and ties with XGBoost on the held-back buildings, so we use it in the owner's tool; each of its numbers can also be explained. Its 80% range for a rent, set on hidden buildings, runs from 24% below to 34% above the estimate. We show this range because a single number hides how much rents vary.")
B("The raw gap between furnished and empty units (RM 1,800 against RM 1,000) compares different buildings. We therefore compared units inside the same building, with the same size and rooms, using the 1,829 Cheras and Kajang listings in buildings that have more than one furnishing level (Table 3).")
C("Table 3. Extra rent over an empty unit in the same building, Cheras and Kajang")
T("furnish")
B("About 70% of the RM 800 gap comes from which buildings are furnished, not from the furniture. Air conditioning adds about one percentage point to partial furnishing, and a washing machine adds nothing we can measure. A logistic regression shows what competing listings look like: it predicts whether a comparable unit is fully furnished better than area averages do (AUC 0.76 against 0.68).")
B("Location matters more than any unit feature: the same unit's expected rent ranges from 52% below to 77% above the reference area. We tested whether the tool could estimate areas with no data by hiding each well-covered area and estimating its rent level from neighbours within 8 km. The typical error was 9%, against 11% for one Klang Valley figure, so the tool estimates only areas inside the data and does not extrapolate beyond them.")

H("Decision")
B("For each option, income is the rent from the model, plus the furnishing premium, adjusted to 2026, times the months let; from it we subtract the share of the furniture used up over 24 months, spreading its cost over its life. We are unsure of the premium, the furniture's life, the agreed rent and how fast a furnished unit lets, so we draw 4,000 plausible combinations and report the chance that full furnishing pays. A probability is not a decision: we furnish only when that chance is higher than the loss if wrong divided by the sum of the loss if wrong and the gain if right. The furniture's cost and life move the answer more than any rent input.")
C("Table 4. The three units, base case, quote RM 15,000 (unit profiles are assumptions)")
T("units")
B("If the furniture lasts only three years and agreed rents are 7% below asking, the limits fall to RM 9,200 to RM 11,100 and leaving all three units empty is the better choice; furnishing at RM 20,000 would then lose RM 5,900 to RM 7,200 per unit over 24 months. Partial furnishing is never the best option for these units: it adds about 8% to rent for RM 4,500 to RM 8,000 of air conditioners, curtains and lights, and over 24 months it ranges from a gain of RM 76 to a loss of RM 353, against gains of RM 407 to RM 1,748 for full furnishing. It pays only where the air conditioners are already installed.")
B("The owner's tool, a web page that works without installation, puts this decision on one screen. The owner picks an area on a map of the Klang Valley, confirms it, and sets size, bedrooms and the furniture quote. The tool then shows the asking rent with its range, the most the furniture may cost, the chance that furnishing pays, and the expected gain of each option, and it updates as the quote moves.")

H("Money")
B(" the decision is worth up to RM 7,200 per unit over two years in the cautious case, and about RM 3,500 across the three units in the base case. For a property manager, pricing a unit in a building with few listings with our model avoids about RM 83 a month of error, about RM 2,000 over a tenancy. At RM 30 to RM 60 per check, the customer gets 33 to 66 times the price.", "For the landlord,")
B("The market estimate uses assumptions we will test in the pilot: about 13,600 live listings on one portal in Kuala Lumpur and Selangor, listings turning over four to six times a year, and 2% to 8% of them checked by our customers, giving 1,100 to 6,500 checks and RM 33,000 to RM 392,000 of revenue a year.")
C("Table 5. Plan and returns (assumptions)")
T("pnl")
B(" for a six-month pilot with five agencies (product RM 25,000, data and hosting RM 5,000, sales RM 20,000, contingency RM 10,000), and a second RM 60,000 only if the pilot reaches five paying agencies and 500 checks. In the low case investors risk RM 60,000, not RM 120,000. The pilot also collects agreed rents and days empty from partner agencies, data that no portal publishes and that would improve the model. Listing portals show the asking rents of similar units but, in our search, give no rent range and no furnishing answer; Speedhome sells furniture packages, so it gains when landlords furnish. Our check sells no furniture.", "We ask for RM 60,000 now")

H("Risk and Discussion")
B("Listings show asking rents, not agreed rents; our low case cuts them by 7%. How fast a unit lets is not in the data, and if furnished units let a month faster, furnishing wins more often. The data is from 2023, and the national rent index may not match Cheras and Kajang. Unit condition, floor, view and renovation are missing and explain most of the remaining error. Furnished units in a building may also be better renovated, so the 25% premium may overstate the furniture's own effect. The furniture costs come from vendor and forum prices, not quotes, and the market and cost figures in Table 5 are assumptions. Our held-back 20% of buildings had been used in earlier tests, so it was not fully sealed.")
B("The results change where the product adds value. In a building with many listings, an owner can price as well as our model by using that building's rent per square foot. The value is in buildings with few listings and in the furnishing answer, where the common belief is off by more than half. Our next steps are to test the model once on a fresh sample of 2026 listings, to have AI grade each listing's photos for condition, to pull estimates for thinly listed areas towards their neighbours, and to replace asking rents with agreed rents from the pilot agencies.")
B(" We logged 22 mistakes in the AI agent's work and fixed each before using the numbers. The size parser removed every row; the \"empty\" rent in the tool was in fact the furnished rent (RM 1,792 against an actual median of RM 1,204 for similar units); and a single test split understated the model's value by half. Appendix D lists the main ones.", "How we checked the numbers.")

H("Conclusion")
B("Furnishing a Cheras or Kajang condo adds about a quarter to its rent, not the RM 800 the market assumes, and whether that pays depends mainly on what the furniture costs and how long it lasts. For this landlord, all three units should be listed fully furnished at a RM 15,000 quote, Kajang only narrowly, and at RM 1,393 to RM 1,684 a month. A simple rule prices units in well-listed buildings; our model adds value for buildings with few listings and turns the furnishing choice into one number, the most the furniture may cost. We ask for RM 60,000 to test this with five agencies.")

P.append(("pagebreak-heading", "Appendix"))
B(" We used an AI coding agent (Claude Code) throughout the project. The team defined the owner's problem and the decision to support, chose the direction of the analysis (the second data source, the comparison of simple and complex models, the testing approach and the links to course methods), decided the assumptions for the money cases and the design of the owner's tool, and reviewed and approved each step. The agent wrote and ran the code, built the owner's tool and the slides, and drafted text that we revised. Key numbers were checked against the source data, and the team is responsible for every number in this report.", "A. Use of AI.")
B(" List all deliverables and requirements in the brief. Verify the plan against the brief in a separate session. Find a second data source. Download the data and present preliminary findings. Compare simple linear, multiple linear, logistic regression, random forest and neural networks. Test with repeated and grouped cross-validation, and add XGBoost. Tie the analysis to the lecture concepts. Build an owner tool with a map, and host it online. Full log: docs/prompts_log.md.", "B. Main prompts.")
B(" (each member writes their own line).", "C. Work of each member")
T("members")
B(" (selected; full log of 22 in docs/agent_mistakes_log.md).", "D. Agent mistakes caught")
T("mistakes")
# Appendix E (course concepts) was deleted from the Doc by the team on 2 Dec; not re-added.

TABLES = {
 "models": [["Method", "A: building has listings", "B: building hidden", "B: beats the rule"],
            ["Rule: building's RM per sq ft × size", "219 ± 12", "345 ± 58", "–"],
            ["Simple linear regression (size only)", "496 ± 14", "496 ± 83", "0 of 10"],
            ["Multiple linear regression", "262 ± 16", "263 ± 33", "10 of 10"],
            ["Random forest / extra trees", "277 / 304", "319 / 333", "7 of 10"],
            ["LightGBM / XGBoost", "234 / 233", "260 / 264", "10 of 10"],
            ["Neural network", "264 ± 16", "289 ± 35", "9 of 10"]],
 "overfit": [["Method", "Learned data", "Hidden buildings", "Gap", "Held-back 20%, Cheras and Kajang"],
             ["Rule: building's RM per sq ft × size", "177", "399", "+126%", "297"],
             ["Multiple linear regression", "277", "308", "+11%", "267"],
             ["Random forest", "205", "338", "+65%", "–"],
             ["LightGBM", "197", "297", "+51%", "262"],
             ["XGBoost", "164", "299", "+82%", "263"],
             ["Neural network", "214", "340", "+59%", "–"]],
 "furnish": [["Option", "Extra rent vs empty", "95% interval"],
             ["Partly furnished, no air conditioning", "+7%", "5% to 10%"],
             ["Partly furnished with air conditioning", "+8%", "5% to 11%"],
             ["Fully furnished", "+25%", "22% to 28%"]],
 "units": [["Unit", "Ask, empty", "Ask, fully furnished", "Furnish only if under", "Chance it pays", "Listing"],
           ["Cheras, 900 sq ft, 3 rooms", "RM 1,348", "RM 1,684", "RM 19,370", "98% (needs 12%)", "Fully furnished"],
           ["Cheras, 750 sq ft, 2 rooms", "RM 1,273", "RM 1,592", "RM 18,302", "93% (needs 18%)", "Fully furnished"],
           ["Kajang, 1,000 sq ft, 3 rooms", "RM 1,114", "RM 1,393", "RM 16,017", "70% (needs 38%)", "Fully furnished, small margin"]],
 "pnl": [["Case", "Revenue, year 1", "Running cost", "Profit", "Investors' RM 120,000 back"],
         ["Low", "RM 32,700", "RM 90,000", "RM −57,300", "Not repaid: we stop after the pilot"],
         ["High", "RM 392,400", "RM 180,000", "RM 212,400", "About 7 months"]],
 "members": [["Member", "Work"], ["Kaiden See", ""], ["Sean Foong", ""], ["Zakri Cockrell", ""], ["Zane Lau", ""]],
 "mistakes": [["Mistake", "How we found it", "Fix"],
              ["Size parser turned \"850 sq.ft.\" into a non-number, removing all 19,991 rows", "The cleaning log printed zero rows", "Remove spaces, then read the first number"],
              ["Tool's \"empty\" rent was the furnished rent (RM 1,792)", "Compared with the actual median of similar empty units (RM 1,204)", "Use each category's correct reference level"],
              ["One 80/20 split put the rule's error on new buildings at RM 297", "Asked whether other sampling had been tried; 10 rounds gave RM 345 ± 58", "Quote repeated cross-validation"],
              ["The 80% rent range covered only 77% of rents in unseen buildings", "Checked the range on hidden buildings", "Set the range on hidden buildings"],
              ["The tool gave two answers for the same Kajang unit", "Browser test of the tool", "One decision rule throughout"],
              ["Map images blocked when the tool was opened on a laptop", "Screenshot from a team member", "Map drawn from district outlines"]],
}
