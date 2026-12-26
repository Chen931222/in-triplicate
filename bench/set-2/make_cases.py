# -*- coding: utf-8 -*-
import json, random, sys
from decimal import Decimal, ROUND_HALF_UP

CASES = []

def num(x):
    d = Decimal(str(x)).quantize(Decimal('0.01'), ROUND_HALF_UP)
    return int(d) if d == d.to_integral_value() else float(d)

def S(*args, **kw):
    s = _build(*args, **kw)
    s["_spec"] = (args, kw)
    return s

def _build(head, date, rows, notes=(), tax=None, no=True, file=None, sub=None, taxv=None, total=None):
    """rows: one line per item, 'name|qty|unit|unitPrice[|amount]'. A 5th field is a
    printed amount that overrides qty*unitPrice (lump sums or deliberate slips)."""
    lines, override = [], False
    for i, row in enumerate([r for r in rows.strip().split('\n') if r.strip()]):
        p = row.split('|')
        name, qty, unit, price = p[0], p[1], p[2], p[3]
        qty = num(qty) if qty != '' else None
        price = num(price) if price != '' else None
        if len(p) > 4 and p[4] != '':
            amount = num(p[4])
            if qty is not None and price is not None and amount != num(Decimal(str(qty)) * Decimal(str(price))):
                override = True
        elif qty is not None and price is not None:
            amount = num(Decimal(str(qty)) * Decimal(str(price)))
        else:
            amount = None
        n = (i + 1) if no is True else (None if no is None else no[i])
        lines.append({"no": n, "name": name, "qty": qty, "unit": unit or None, "unitPrice": price, "amount": amount})
    s = {"id": None, "letterhead": head, "date": date, "lines": lines}
    summed = num(sum(Decimal(str(l["amount"])) for l in lines if l["amount"] is not None))
    st = summed if sub is None else num(sub)
    if tax is None:                      # total only, no tax shown
        s["total"] = st if total is None else num(total)
    elif tax[0] == 'x':                  # tax added on top
        t = Decimal(str(st)) * Decimal(tax[1]) / 100
        if tax[2:] == ('int',):
            t = t.quantize(Decimal('1'), ROUND_HALF_UP)
        t = num(t) if taxv is None else num(taxv)
        s["subtotal"], s["tax"] = st, t
        s["total"] = num(Decimal(str(st)) + Decimal(str(t))) if total is None else num(total)
    elif tax[0] == 'inc':                # prices include tax, tax portion shown
        g = st if total is None else num(total)
        s["tax"] = num(Decimal(str(g)) * Decimal(tax[1]) / Decimal(100 + tax[1]))
        s["total"] = g
    elif tax[0] == 'sub':                # subtotal and total printed, equal
        s["subtotal"] = st
        s["total"] = st if total is None else num(total)
    s["notes"] = list(notes)
    if file:
        s["file"] = file
    s["_slip"] = override or sub is not None or taxv is not None or total is not None
    return s

def case(key, lang, shared, why, request, sheets, hard=False, tricky=False, debatable=False, slip=False):
    """shared: groups of sheet indexes (0-based, in the order written) made from one draft."""
    CASES.append(dict(key=key, lang=lang, shared=shared, why=why, request=request.strip(),
                      sheets=sheets, hard=hard, tricky=tricky, debatable=debatable, slip=slip))

# ================= English, shared draft =================
case('es01','en',[(0,1)],
 "Tidewell's owner typed both his own flooring quote and a 'competing' one from the same sheet, changing only the header and adding roughly eight percent.",
 """Hi, looking to replace flooring downstairs.
Lounge and hall, about 34 sqm, oak look laminate or similar.
Old carpet to go.
Kitchen stays as it is.""",
 [S("Tidewell Flooring Co.","3 March 2026","""
Uplift and dispose of existing carpet and gripper|34|m2|4.50
Supply 3mm foam underlay with vapour barier|36|m2|3.20
Supply 8mm oak effect laminate AC4|37|m2|17.80
Fit laminate, floating|34|m2|11.00
Scotia beading to perimeter|28|lm|3.75
Door bars, silver|3|each|12.00
""",["Price valid for 30 days from date of quote.","Furniture to be moved by customer prior to our arrival.","50% deposit on acceptance, balance on completion."],tax=('x',20)),
  S("Marlow & Finch Interiors","5 March 2026","""
Uplift and dispose of existing carpet and gripper|34|m2|4.90
Supply 3mm foam underlay with vapour barier|36|m2|3.45
Supply 8mm oak effect laminate AC4|37|m2|19.20
Fit laminate, floating|34|m2|11.90
Scotia beading to perimeter|28|lm|4.05
Door bars, silver|3|each|13.00
""",["Price valid for 30 days from date of quote.","Furniture to be moved by customer prior to our arrival.","50% deposit on acceptance, balance on completion."],tax=('x',20)),
  S("Brightboard Floors","9 March 2026","""
Remove carpets from lounge/hall and take to tip||||160
Laminate (Rustic Oak, 8mm) inc. underlay|36|sqm|24
Labour to lay|34|sqm|13
New skirting beads||||95
Threshold strips|3||10
""",["Deposit £300 to secure date.","Guarantee on workmanship 12 months."],no=None)])

case('es02','en',[(0,2)],
 "One person prepared the Harbourline and Keystone plumbing quotes, reordering the lines and rewording most items but keeping the same odd quantities and part code.",
 """Bathroom refit plumbing only.
Replace cylinder (leaking), move basin approx 600mm left, new shower valve.
Quote by Friday please.""",
 [S("Harbourline Plumbing Pty Ltd","14/04/2026","""
Drain down system and isolate|1|job|120
Remove leaking HWS cylinder and cart away|1|ea|185
Supply 250L electric storage HWS (Rheem 491250)|1|ea|1390
Install and connect new HWS|1|ea|420
Relocate basin waste and supply 600mm|1|job|345
Thermostatic shower mixer, supply & fit|1|ea|512
15mm copper pipe and fittings|7|m|18.5
""",["All work to AS/NZS 3500.","Quote valid 14 days.","Wall patching and tiling not included."],tax=('x',10)),
  S("Coastline Tap & Drain","16 April 2026","""
Call out, site visit and shut off water||||0
Hot water system 250 litre - supply + install incl removal of old unit||||2280
Basin move (waste + supplies)||||390
New shower mixer (Caroma) fitted||||465
Sundry pipework||||110
""",["GST incl. 6 yr tank warranty (manufacturer), 12 months labour.","Payment on the day."],tax=('inc',10),no=None),
  S("Keystone Water Services","17 Apr 2026","""
Pipe & fittings (15 mm Cu)|7|metres|19
Shower mixer - thermostatic type, supplied and installed|1||525
Basin relocation approx 600 mm incl. waste|1||360
New storage hot water unit 250L (491250)|1||1420
Fit-off of hot water unit|1||430
Disposal of old cylinder|1||170
Isolation / drain down|1||135
""",["Excludes making good of walls and tiles.","This estimate is open for 14 days.","Work complies with AS/NZS 3500."],tax=('x',10))], hard=True)

case('es03','en',[(0,1),(0,2),(1,2)],
 "A lazy office manager copied one camera quote into three company templates and forgot to change the site reference and a leftover note.",
 """We need CCTV for the warehouse on Unit 7.
4 cameras outside, 2 inside, recording kept 30 days.""",
 [S("Sentinel Grove Security","11 Feb 2026","""
4MP turret IP camera, IR 30m|6|unit|145
8 channel PoE NVR|1|unit|260
4TB surveillance HDD|1|unit|118
Cat6 external grade cable|220|m|0.95
Installation and commissioning (2 engineers)|1|day|640
Remote viewing app setup|1|job|0
""",["Ref: UNIT7-WH/SG","12 month parts and labour warranty.","Customer to provide a 230V socket near recorder."],tax=('x',20),file={"author":"K. Ibbotson","creator":"Microsoft® Word for Microsoft 365","created":"2026-02-11T09:12:00"}),
  S("Northgate Alarm Systems","11 Feb 2026","""
4MP turret IP camera, IR 30m|6|unit|158
8 channel PoE NVR|1|unit|285
4TB surveillance HDD|1|unit|129
Cat6 external grade cable|220|m|1.05
Installation and commissioning (2 engineers)|1|day|690
Remote viewing app setup|1|job|0
""",["Ref: UNIT7-WH/SG","12 month parts and labour warranty.","Customer to provide a 230V socket near recorder."],tax=('x',20),file={"author":"K. Ibbotson","creator":"Microsoft® Word for Microsoft 365","created":"2026-02-11T09:26:00"}),
  S("Pellow Electrical & CCTV","12 Feb 2026","""
4MP turret IP camera, IR 30m|6|unit|162
8 channel PoE NVR|1|unit|279
4TB surveillance HDD|1|unit|135
Cat6 external grade cable|220|m|1.10
Installation and commissioning (2 engineers)|1|day|720
Remote viewing app setup|1|job|25
""",["Ref: UNIT7-WH/SG","12 month parts and labour warranty.","Customer to provide a 230V socket near recorder."],tax=('x',20),file={"author":"K. Ibbotson","creator":"Microsoft® Word for Microsoft 365","created":"2026-02-11T09:41:00"})])

case('es04','en',[(1,2)],
 "A uniform supplier invented a second bidder by retyping his own quote with new garment wording and rounded prices, leaving the size breakdown arithmetic and one unusual note phrase behind.",
 "",
 [S("Ashcombe Workwear","02/06/2026","""
Polo shirt navy, embroidered logo|45|pc|14.20
Softshell jacket with logo|18|pc|38.50
Cargo trousers|36|pr|22.75
Hi-vis vest, printed back|20|pc|6.90
Logo digitising (one off)|1||35.00
""",["Delivery 3-4 weeks after proof approval.","Prices ex VAT."],tax=('x',20)),
  S("Redfern Uniform Studio","8 June 2026","""
Navy polos with embroidery|43|ea|15.00
Navy polos 3XL-5XL surcharge size|2|ea|17.50
Soft shell coats, branded|18|ea|40.00
Work trousers (cargo style)|36|ea|24.00
Yellow vests printed|20|ea|7.50
Artwork set up|1|ea|30.00
""",["Kindly note embroidered goods cannot be returned once stitched out.","Lead time approx. three weeks from sign off."],tax=('x',20)),
  S("Lintfield Corporate Clothing","9 June 2026","""
Embroidered polo - navy|43|each|15.50
Embroidered polo - navy (3XL to 5XL)|2|each|18.00
Branded softshell|18|each|41.00
Cargo work trouser|36|pair|24.50
Printed hi vis waistcoat|20|each|8.00
Logo set up charge|1|each|40.00
""",["Kindly note embroidered items can not be returned once stitched out.","Approx 3 weeks lead time from sign-off."],tax=('x',20))], hard=True)

case('es05','en',[(0,1)],
 "The same person wrote both coach hire quotes, turning one into a lump-sum style but keeping the mileage, timings and a peculiar waiting-time rate.",
 """School trip to the wetland centre, Thursday 21 May.
52 pupils and 6 staff. Leave school 8.45, back by 3.15.""",
 [S("Bellweather Coaches","27/04/2026","""
57/63 seater coach with seatbelts, return|1|coach|485.00
Driver waiting time|3.5|hr|17.25
Coach park fee at venue|1||12.00
Mileage (round trip 74 miles) included|||
""",["Please ensure pupils do not eat or drink on board.","Cancellation within 7 days charged at 50%."],tax=None),
  S("Quarrydale Travel","29 April 2026","""
Hire of 63 seat belted coach to wetland centre and return (74 miles), incl. 3.5 hrs driver waiting @ £17.25||||578
Parking at venue||||12
""",["Cancellations made inside 7 days are charged at half the hire.","No food or drink on board please."],no=None),
  S("Swift Heron Minibus & Coach","1 May 2026","""
63 seat coach, depart 08:45 return 15:15|1||610
""",["Includes driver, fuel and parking.","Balance due 14 days before travel."])])

case('es06','en',[(0,2)],
 "A caterer padded out a comparison by rebuilding her own menu quote under another name with per-head prices merged and the courses renamed.",
 """Retirement do for 60, Sat 12 Sept, village hall.
Hot buffet, a veggie option, dessert.
We'll do our own drinks.
Need plates etc.""",
 [S("The Copper Ladle Catering","4 August 2026","""
Chicken, leek & tarragon casserole|45|portion|8.40
Butternut and chickpea tagine (v)|15|portion|7.90
Buttered new potatoes and seasonal greens|60|head|2.60
Lemon posset with shortbread|60|head|3.75
Crockery & cutlery hire|60|set|1.35
Two serving staff, 5 hrs each|10|hr|14.50
""",["A non-refundable deposit of £150 secures your date.","Final numbers 10 days before please.","Allergen sheet on request."]),
  S("Orchard Table Events","6 August 2026","""
Beef lasagne / veg lasagne with salads and garlic bread|60|pp|13.50
Fruit crumble & custard|60|pp|3.50
Disposable bamboo plates and cutlery|60|pp|0.80
Staff|2||75
""",["Deposit 25%.","We hold a 5 star hygiene rating."],no=None),
  S("Saffron & Sons Kitchen","10 Aug 2026","""
Buffet main: creamy chicken with leek (45) / squash tagine (15), with potatoes and greens|60|guests|11.20
Dessert - lemon pot and biscuit|60|guests|4.00
Tableware hire|60|guests|1.50
Waiting staff (2 x 5 hours)|10|hours|15.00
""",["£150 deposit to book, non refundable.","Please confirm final numbers ten days ahead."])])

case('es07','en',[(0,1)],
 "One estate handyman produced both window cleaning quotes on the same afternoon, changing names and prices but leaving habits of his own wording and spelling.",
 """Quarterly window clean, 3 storey office, front and rear.
Please include frames and sills.""",
 [S("Clearpane Exterior Care","19 Jan 2026","""
Ground floor windows, reach and wash|22|pane|3.20
First floor windows|26|pane|3.60
Second floor windows|26|pane|4.10
Entrance glazing and doors|1||35
""",["Frames and sills wiped as part of service.","Invoiced after each visit, 14 days.","Pure water system, no ladders requried."]),
  S("Gleam Brothers","19 Jan 2026","""
Ground floor windows|22|window|3.50
1st floor windows|26|window|3.95
2nd floor windows|26|window|4.50
Main entrance glass|1||40
""",["Includes frames + sills.","Payment within 14 days of each clean.","No ladders requried - water fed pole."]),
  S("A1 Ridge Window Services","22 January 2026","""
Full external clean front & rear, per visit||||295
""",["Price per quarter. Internal cleaning extra."],no=None)])

case('es08','en',[(0,1)],
 "An IT reseller generated the second laptop quote from the first, swapping in a different brand at the top but leaving the accessory lines, their order and the discount logic unchanged.",
 """5 laptops for new starters, 16GB RAM min, 512GB, 14 inch.
Docks and bags too.
Windows 11 Pro.""",
 [S("Pinhollow IT Supplies","05 Oct 2026","""
Lenovo ThinkPad E14 G6, Ultra 5, 16GB/512GB, W11P|5|unit|829.00
USB-C dock, dual display|5|unit|112.40
14" neoprene laptop bag|5|unit|17.80
Imaging and user setup|5|unit|45.00
Courier, insured|1||18.00
Loyalty discount|1||-90.00
""",["Stock subject to availability at time of order.","Return to base warranty 1 yr, upgradable to 3."],tax=('x',20)),
  S("Vantor Systems Ltd","06 Oct 2026","""
HP ProBook 440 G11, Ultra 5, 16GB/512GB, W11P|5|unit|862.00
USB-C dock, dual display|5|unit|118.40
14" neoprene laptop bag|5|unit|18.80
Imaging and user setup|5|unit|48.00
Courier, insured|1||19.00
Goodwill discount|1||-90.00
""",["Subject to stock at time of ordering.","1 year return-to-base warranty (3 yr available)."],tax=('x',20)),
  S("Maplecross Computing","8/10/2026","""
Dell Latitude 3450 16/512 Win Pro|5|ea|905
Dell docking station WD19S|5|ea|139
Carry case|5|ea|0
""",["Cases FOC. 3 yr ProSupport included. Prices ex VAT."],tax=('x',20),no=None)])

case('es09','en',[(0,1)],
 "A lift contractor's staff member wrote a shadow quote, carefully changing structure, wording, terms and prices, with only the unusual visit split and a non-standard exclusion carried across.",
 """Annual maintenance for our two passenger lifts at the medical centre.
Current contract ends 31 July.""",
 [S("Ascendia Lift Services Pte Ltd","18 May 2026","""
Preventive maintenance, Lift A (passenger, 4 stops)|12|visit|165
Preventive maintenance, Lift B (passenger, 4 stops)|12|visit|165
24/7 callout cover, response within 60 min|12|month|80
Annual load test and PE certification support|2|lift|450
""",["Parts above S$200 quoted separately.","Excludes damage caused by water ingress from the lift pit drain.","Payment quarterly in advance. Validity 60 days."],tax=('x',9)),
  S("Meridian Vertical Pte. Ltd.","22 May 2026","""
Comprehensive servicing package for 2 nos. lifts (monthly), 1 Aug 2026 - 31 Jul 2027|12|mth|455
Emergency attendance, 24 hours (incl.)|||
Yearly testing & PE endorsement assistance|1|lot|980
""",["Components costing more than $200 will be quoted for your approval.","Water damage originating from pit drainage is not covered.","Billing: quarterly, payable ahead. Offer holds 2 months."],tax=('x',9),no=None),
  S("Tanglewood Elevator Engineering","27/05/2026","""
Monthly maintenance, 2 lifts|24|lift-visit|190
Breakdown calls (office hours)|||
After-hours callout, per occasion||call|220
""",["Spare parts chargeable.","Load test by third party, billed at cost.","30 days credit."],tax=('x',9))], hard=True)

case('es10','en',[(0,2)],
 "A playground contractor wrote a cover quote for a friend's firm from his own, rounding every price and merging the surfacing lines but copying his defect numbering.",
 """Repairs following inspection report:
item 3 - swing chains worn
item 7 - wet pour lifting by slide
item 8 - gate not self closing
item 11 - rotten sleeper edging""",
 [S("Oakrise Play Services","7 July 2026","""
RPT 3: Replace swing chain sets, galv. short link|4|set|68.50
RPT 7: Cut out and relay wet pour at slide base|3.2|m2|142.00
RPT 7: Primer and binder kit|1|kit|58.00
RPT 9: Adjust/replace gate closer|1|ea|134.00
RPT 11: Renew timber sleeper edging|9|lm|36.40
Site barriers and making safe|1|lot|90.00
""",["Item 9 on our survey (item 8 on report) - gate closer.","All parts to BS EN 1176.","Works best carried out in half term."],tax=('x',20)),
  S("Fernwick Grounds Ltd","10 July 2026","""
Chains to swings x4||||320
Wet pour patch repair by the slide|3|m2|185
Gate closer replacement||||150
Sleepers|9|m|42
""",["Temp fencing included. 12 month guarantee."],tax=('x',20),no=None),
  S("Little Acorn Installations","11 July 2026","""
RPT 3 - new swing chains (galvanised)|4|set|75
RPT 7 - wet pour repair incl. binder, slide area|3.2|m2|175
RPT 9 - gate closer, supply and adjust|1|no|145
RPT 11 - replace sleeper edge|9|m|40
Fencing off / make safe|1|item|100
""",["Components compliant with EN1176.","Recommended during school holiday."],tax=('x',20))], debatable=False)

case('es11','en',[(0,1)],
 "The engraver made a second trophy quote by duplicating his spreadsheet and applying a flat markup, leaving fractional prices that divide back exactly.",
 "Trophies for the end of season awards: 14 player medals, 3 winners cups, 1 shield. Engraved.",
 [S("Kestrel Engraving","12/08/2026","""
50mm medal with ribbon, engraved reverse|14|ea|4.20
Silver effect cup 210mm|3|ea|22.00
Perpetual shield 12 side plaques|1|ea|48.00
Engraving per cup/shield plaque|4|ea|6.50
""",["Proof sent by email before engraving.","Ready in 7 working days."]),
  S("Laurel Lane Awards","13/08/2026","""
50mm medal with ribbon, engraved reverse|14|ea|4.62
Silver effect cup 210mm|3|ea|24.20
Perpetual shield 12 side plaques|1|ea|52.80
Engraving per cup/shield plaque|4|ea|7.15
""",["Proof sent by email before engraving.","Ready in approx 10 days."]),
  S("Trophy Barn","15 Aug 2026","""
Medals engraved|14|x|5.00
Cups (med)|3|x|27.00
Shield|1|x|55.00
""",["Engraving included in price."],no=None)])

case('es12','en',[(0,1)],
 "A translator's agency contact rewrote one quote as a second agency's, converting per-word pricing into page pricing but keeping the same underlying word count and the same remark about a missing page.",
 """Please quote to translate our supplier contract and two annexes from German into English.
Certified copy needed for the bank.""",
 [S("Lexbridge Translations","3 Sept 2026","""
Contract, DE>EN legal translation|6840|word|0.14
Annex 1|1215|word|0.14
Annex 2 (technical schedule)|980|word|0.16
Certification statement|1|doc|45.00
""",["Annex 2 page 4 appears to be missing from the scan, please resend.","Delivery 6 working days."],tax=('x',20)),
  S("Wordferry Language Services","4 September 2026","""
Legal translation German to English, main agreement (approx. 27 pages)|27|page|38.00
Annexes 1 and 2 (approx. 9 pages)|9|page|38.00
Certified hard copy|1||55.00
""",["We note p.4 of the second annex is missing in the file received.","Turnaround one week."],tax=('x',20)),
  S("Albrecht & Rowe Linguists","7/9/2026","""
Translation, all documents, 9,112 words|9112|word|0.15
Sworn certification|1||60.00
""",["Rush fee not applicable."],tax=('x',20))], hard=True)

case('es13','en',[(0,1),(0,2),(1,2)],
 "A pest control salesman made all three quotes, carefully varying layout, terms, product wording and totals, but each contains the same site-visit detail that the buyer never mentioned.",
 """Rats in the bin store behind our cafe. Need it sorted and proofed.""",
 [S("Burrowgate Pest Solutions","21 Sept 2026","""
Initial treatment and 6 tamper resistant bait stations|1|job|165
Follow up visits|3|visit|45
Proof gap under rear store door with brush strip, 920mm|1|ea|58
Mesh to broken air brick beside downpipe|2|ea|24
""",["Please keep bin lids closed between visits.","Payment 7 days."],tax=('x',20)),
  S("Hollins Environmental","23/09/2026","""
Rodent control programme (4 visits incl. baiting)||||325
Door bristle seal to back store (0.92 m)||||65
Stainless mesh, 2 no. damaged air vents by drainpipe||||55
""",["A written report and site plan follow the first visit.","Settlement on receipt."],tax=('x',20),no=None),
  S("Vermex Local","25 September 2026","""
Survey|1||0
Baiting, per visit|4|visit|80
Exclusion works - 920 strip to door, mesh x2 air bricks next to the downpipe|1||140
""",["6 week guarantee. Cash or card."])], hard=True, debatable=True)

case('es14','en',[(1,2)],
 "The exhibition builder ghost-wrote a rival's stand quote, reorganising it into headings and changing terms, yet kept a wrong stand dimension that differs from the buyer's request.",
 """Stand for the food show, NEC, space is 4m x 3m, open two sides.
Counter, 2 stools, shelving, lit header with our logo.""",
 [S("Ninebar Exhibitions","8 Oct 2026","""
Design and 3D visual|1||350
Modular shell walls with printed graphics|7|panel|145
Lockable counter|1||180
Stools|2||35
Illuminated fascia|1||290
Build, breakdown and transport||||780
""",["Electrics to be ordered direct from venue.","50% with order."],tax=('x',20)),
  S("Stagecraft Display Co","12 Oct 2026","""
Raised floor and carpet, 4 x 2.5 m|10|m2|22
Back and side walls, fabric graphics|1||1180
Reception counter with lock|1||210
Bar stool hire|2||40
Shelf units|3||55
Lightbox header|1||340
Install, derig, haulage|1||820
""",["Mains supply booked separately with organiser."],tax=('x',20),no=None),
  S("Parallax Stands","13 Oct 2026","""
Flooring - carpet on platform (4 x 2.5m)|10|sqm|24
Graphic walling, tension fabric|1|lot|1240
Counter, lockable|1|no|225
Stool|2|no|38
Shelving|3|no|60
Backlit header sign|1|no|365
Labour and delivery, both ways|1|lot|860
""",["Power connection is arranged by exhibitor with venue.","Payment in full 14 days before show."],tax=('x',20))], hard=True)

case('es15','en',[(0,1)],
 "An arborist produced the neighbour-firm quote from his own file without clearing the document author, though he changed the prices and most wording.",
 """Two trees at the back: the big sycamore overhanging the garage (reduce) and the dead conifer (remove).""",
 [S("Greenlimb Tree Care","15 Sep 2026","""
Sycamore - crown reduction approx 25%, BS3998|1||520
Dead conifer - section fell to ground level|1||280
Chip and remove arisings|1||90
""",["Conservation area check included."],tax=('x',20),file={"author":"Darren P","creator":"LibreOffice 7.6","created":"2026-09-15T18:02:00"}),
  S("Holt & Yew Arboriculture","17 Sep 2026","""
Reduce sycamore over garage by about a quarter||||575
Take down dead fir, stump left low||||320
Green waste disposal||||110
""",["Subject to any TPO being checked first.","Fully insured to £5m."],tax=('x',20),no=None,file={"author":"Darren P","creator":"LibreOffice 7.6","created":"2026-09-15T18:19:00"}),
  S("Canopy North","19/09/2026","""
Sycamore reduction (2 climbers, half day)|1|job|640
Conifer removal|1|job|240
Stump grinding - optional|1|job|95
""",["Arisings included.","Weather permitting."],file={"author":"Office","creator":"Xero","created":"2026-09-19T08:44:00"})])

# ================= English, independent =================
case('ei01','en',[],
 "Three honest painters priced from the buyer's numbered list, copying its wording, room order and its own numbering jump and misspelling.",
 """Quote please:
1. Hallway walls and cieling
2. Stairwell walls
4. All woodwork on landing
5. Front door both sides
We supply nothing, you bring paint.""",
 [S("Brushmoor Decorators","2 Feb 2026","""
Hallway walls and cieling|1||320
Stairwell walls|1||280
All woodwork on landing|1||190
Front door both sides|1||95
""",["All paint included (Dulux Trade).","Quote valid 30 days."],no=[1,2,4,5]),
  S("P. Adeyemi Painting","4/2/26","""
Hallway walls and cieling|1||350
Stairwell walls|1||300
All woodwork on landing|1||160
Front door both sides|1||120
""",["Includes paint and filler.","50% deposit for materials."],no=[1,2,4,5]),
  S("Tallis & Sons","6 February 2026","""
Hallway - walls & ceiling, 2 coats|1||385
Stairwell walls, 2 coats, incl. tower hire|1||390
Landing woodwork, sand, prime, satin|1||220
Front door, both sides|1||110
""",["Quote valid 30 days."],tax=('x',20))], tricky=True)

case('ei02','en',[],
 "Two plumbers used the same widely sold invoicing app, so their layout and boilerplate match while pricing and judgement differ.",
 """Outside tap please, on the back wall by the kitchen.""",
 [S("Dripfree Dan","11/05/2026","""
Supply and fit outside tap|1|Item|95.00
Double check valve|1|Item|14.00
Call out|1|Item|40.00
""",["Thank you for your business.","This quote is valid for 30 days from the date of issue."],tax=('x',20),file={"creator":"Tradify","created":"2026-05-11T19:40:00"}),
  S("Westerby Heating & Plumbing","12/05/2026","""
Labour|1.5|Hour|55.00
Outside tap kit inc. isolation valve|1|Item|28.50
Sundries|1|Item|8.00
""",["Thank you for your business.","This quote is valid for 30 days from the date of issue."],tax=('x',20),file={"creator":"Tradify","created":"2026-05-12T07:15:00"})], tricky=True)

case('ei03','en',[],
 "Three van hire firms quoted the same dates at market rates with standard excess and fuel wording.",
 """Need a Luton van with tail lift, Fri 19 - Sun 21 June, about 200 miles. Over 25s, two drivers.""",
 [S("Hopwood Van Hire","1 June 2026","""
Luton tail lift, 19-21 June|3|day|89
Additional driver|1||15
Mileage over 100/day free allowance|0|mile|0.20
""",["Return with full tank.","Excess £750, reducible.","Deposit £200 refundable."],tax=('x',20)),
  S("RedKite Rentals","2 June 2026","""
Luton box van w/ tail lift (weekend rate)|1||245
Second driver|1||20
""",["Full to full fuel policy.","£1000 excess unless waiver taken.","200 miles included."],tax=None,no=None),
  S("Mallory Commercial Hire","03/06/2026","""
3.5t Luton + tail lift|3|days|85
Extra driver fee|1||15
CDW excess reduction|3|days|12
""",["Please return with a full tank.","£200 refundable deposit.","Licence check required for all drivers."],tax=('x',20))])

case('ei04','en',[],
 "Two web freelancers both followed the buyer's bullet list exactly, including the buyer's misspelt product name, and charged round market prices.",
 """New website for our dog grooming shop:
- 5 pages
- online bookng widget
- photo gallary
- hosting for a year""",
 [S("Pixelmoss Studio","3 Apr 2026","""
5 page website design|1||900
Online bookng widget|1||150
Photo gallary|1||80
Hosting (1 year)|1||120
""",["50% up front, 50% on launch.","Two rounds of revisions included."],tax=None),
  S("Hana Osei Web","5 Apr 2026","""
5 pages|1||750
Online bookng widget|1||200
Photo gallary|1||100
Hosting for a year|1||96
Domain name|1||12
""",["50% deposit, balance on go-live.","Includes 2 rounds of changes."],tax=None)], tricky=True)

case('ei05','en',[],
 "Three roofers measured the same roof on site and got the same area, with one of them adding up wrongly on his own.",
 """Flat roof over garage leaking. Please quote for replacement.""",
 [S("Slateford Roofing","9 Mar 2026","""
Strip existing felt|17.5|m2|12
New OSB3 decking|17.5|m2|18
EPDM rubber membrane, fully adhered|17.5|m2|48
Edge trims|12|m|14
Skip|1||220
""",["20 year membrane warranty.","No VAT - not registered."]),
  S("Apex & Dormer Ltd","11 March 2026","""
Remove old covering and dispose|1|item|380
Deck in 18mm OSB|17.5|sq m|22
GRP fibreglass system|17.5|sq m|72
Lead flashing to house wall|4|lm|45
""",["25 year guarantee.","Stage payment on delivery of materials."],tax=('x',20)),
  S("Tom Kearney Roofing","13/03/2026","""
Take off old roof and skip it|1||400
Timber and boards|1||320
3 layer torch on felt|17.5|m2|42
Trims|12|m|12
""",["10 yr guarantee","Weather permitting"],sub=1599,no=None)], tricky=True, slip=True)

case('ei06','en',[],
 "Three independent caterers priced a corporate lunch with visibly different menus and pricing models.",
 """Working lunch for 25 on 3 November, sandwiches and fruit, one gluten free, two vegan.""",
 [S("Picnic Theory","20 Oct 2026","""
Classic sandwich platter|22|head|7.50
Vegan wraps|2|head|8.00
Gluten free box|1||9.50
Fruit platter (large)|2||22.00
""",["Delivery free within 5 miles."],tax=('x',20)),
  S("Gable Street Deli","21/10/26","""
Lunch bags: sandwich, fruit pot, cookie|25|bag|9.95
Delivery|1||12.00
""",["GF and vegan labelled separately.","Order by 12 noon the day before."],no=None),
  S("Fork & Fennel","22 October 2026","""
Finger sandwiches & mini rolls|25|pp|6.80
Seasonal fruit skewers|25|pp|2.40
Orange juice, 1L|6|bottle|2.95
Napkins and plates|25|set|0.30
""",["Invoice on account, 30 days."],tax=('x',20))])

case('ei07','en',[],
 "Two cleaning contractors filled in the same facilities-association style schedule that the buyer handed out, so structure and item names match exactly.",
 """Please price using our schedule headings:
A General office areas (nightly)
B Washrooms (nightly)
C Kitchenette (nightly)
D Carpets deep clean (annual)
E Internal glass (monthly)""",
 [S("Brightway Facilities","6 Jul 2026","""
A General office areas (nightly)|12|month|640
B Washrooms (nightly)|12|month|280
C Kitchenette (nightly)|12|month|110
D Carpets deep clean (annual)|1|visit|520
E Internal glass (monthly)|12|month|45
""",["TUPE may apply.","Consumables not included.","Prices fixed for 12 months."],tax=('x',20),no=None),
  S("Kingfisher Contract Cleaning","8 Jul 2026","""
A General office areas (nightly)|12|month|695
B Washrooms (nightly)|12|month|250
C Kitchenette (nightly)|12|month|95
D Carpets deep clean (annual)|1|visit|480
E Internal glass (monthly)|12|month|60
""",["Consumables charged at cost.","Prices fixed for 12 months.","One month notice either side."],tax=('x',20),no=None)], tricky=True)

case('ei08','en',[],
 "Three honest firms in Singapore quoted aircon servicing with the common local wording and the same common misspelling.",
 """4 aircon units (system 4), chemical wash and check gas. Condo, 8th floor.""",
 [S("CoolBreeze Aircon Services","12 Jun 2026","""
Chemical wash fan coil|4|unit|60
Condenser servicing|1|unit|30
Gas top up R410A (if required)|1||60
""",["Transportation waived.","30 days workmanship warranty.","Payment upon completion via PayNow."]),
  S("Ah Seng Cooling Pte Ltd","13/6/2026","""
Chemical overhaul FCU|4|set|90
Check and top up gas|1|lot|80
Transport|1|trip|20
""",["90 days warranty on leakage.","Payment upon completion."],tax=('x',9)),
  S("Frostline Engineering","14 June 2026","""
Chemical cleaning for system 4|1|set|220
Gas topup|1||50
""",["30 days warranty.","Do not switch on 1 hour after servicing is recomended."],no=None)], tricky=False)

case('ei09','en',[],
 "Three joiners priced a bespoke wardrobe very differently.",
 """Fitted wardrobe in alcove, approx 2.1m wide, painted, hanging plus shelves.""",
 [S("Fennimore Joinery","8 Aug 2026","""
Design and site measure|1||0
MDF carcass and shaker doors, made to measure|1||1150
Spray painting|1||260
Fitting|1|day|280
""",["6 weeks lead time.","40% deposit."]),
  S("The Alcove Company","10/08/2026","""
Fitted wardrobe 2.1m x 2.4m, birch ply interior, 3 doors|1||2350
""",["Painted finish included, colour of your choice.","Lead time 8-10 weeks."],tax=('x',20),no=None),
  S("R. Whitlock Carpentry","14 Aug 2026","""
Materials|1||540
Labour|3|days|240
Paint|1||60
""",["Could start in two weeks."])])

case('ei10','en',[],
 "Two fire protection firms priced the same statutory extinguisher service, where quantities come from the buyer and unit rates are near identical across the market.",
 """Annual service: 8 extinguishers (5 water, 3 CO2), 1 fire blanket.""",
 [S("Ember Guard Fire Safety","4 May 2026","""
Extinguisher service - water|5|ea|6.50
Extinguisher service - CO2|3|ea|6.50
Fire blanket inspection|1|ea|3.00
Call out charge|1||35.00
""",["Serviced to BS 5306-3.","Replacements quoted separately."],tax=('x',20)),
  S("Sovereign Fire Co","5 May 2026","""
Extinguisher service - water|5|ea|6.00
Extinguisher service - CO2|3|ea|7.00
Fire blanket inspection|1|ea|2.50
Call out|1||39.00
""",["Carried out to BS5306 part 3.","Any condemned units replaced only with your approval."],tax=('x',20))], tricky=True, debatable=False)

case('ei11','en',[],
 "Three marquee firms quoted with their own packages and policies.",
 """Marquee for a garden wedding, 90 guests seated, 17 July, lawn slightly sloped.""",
 [S("Meadowtop Marquees","2 Feb 2026","""
9m x 18m frame marquee|1||1450
Coir matting|162|m2|4.00
Banquet chairs|90|ea|2.20
Round tables 5ft|9|ea|9.00
Lighting package|1||260
""",["Non-refundable booking fee 20%.","Site visit required."],tax=('x',20)),
  S("Canvas & Co Events","5 Feb 2026","""
Clearspan 9 x 21 with levelled floor|1||3400
Furniture for 90|1||520
Generator|1||280
""",["Balance 28 days before the date."],no=None),
  S("Pennant Tent Hire","7/2/26","""
Traditional pole tent 40 x 60 ft|1||1650
Chairs (white folding)|90|ea|1.75
Trestles|15|ea|6.50
Delivery|1||95
""",["Pole tents suit sloped lawns."],tax=None)])

case('ei12','en',[],
 "Two print shops quoted identical buyer-given quantities and both rounded to common price points, with one unusual coincidence of equal totals.",
 """500 A5 flyers double sided, 2 pull up banners 850 wide, 100 business cards.""",
 [S("Inkwell Road Print","14 Sep 2026","""
A5 flyers, 2 sided, 170gsm silk|500|pcs|0.11
Roller banner 850x2000|2|pcs|55
Business cards 400gsm|100|pcs|0.25
""",["Artwork to be supplied as print ready PDF.","3 working days."],tax=('x',20)),
  S("Quickfox Printing","15 Sep 2026","""
500 x A5 flyer (both sides)|1||60
Pull up banner 850mm|2||52
100 business cards|1||21
Design check|1||5
""",["Files by PDF. Turnaround 48hrs."],tax=('x',20),no=None)], tricky=True, debatable=False)

case('ei13','en',[],
 "Three independent landscapers who each visited measured the fence run at the same length and used ordinary trade wording.",
 """Back fence blew down in the storm. Replace whole run.""",
 [S("Hedgerow Landscapes","18 Jan 2026","""
Remove damaged fence and dispose|1||150
6x6 featheredge panels|7|panel|48
Concrete posts 8ft|8|ea|24
Gravel boards|7|ea|16
Postmix|16|bag|6.50
Labour, 2 men|1|day|380
""",["Run measured approx 12.8m."],tax=('x',20)),
  S("Fencewright","19 January 2026","""
Supply & erect closeboard fencing, 12.8m, concrete posts and gravel boards|12.8|m|92
Clear old fence|1||120
""",["Price includes all materials. 2 year guarantee."],no=None),
  S("J Morcombe Gardens","21/1/26","""
New panels|7||55
Wooden posts|8||18
Labour|1||300
Tip run|1||90
""",["Cash on completion."])], tricky=True)

case('ei14','en',[],
 "Two IT support firms quoted a monthly managed service with their own tiers.",
 "",
 [S("Bluefern Managed IT","1 Oct 2026","""
Managed support per user|14|user/month|32
Microsoft 365 Business Standard|14|user/month|10.30
Offsite backup|1|month|65
""",["12 month minimum term.","Response within 4 working hours."],tax=('x',20)),
  S("Northlight Networks","6 October 2026","""
Silver support plan (up to 15 users)|1|month|420
Server health checks|1|month|80
Onboarding (one-off)|1||350
""",["Rolling monthly after 3 months."],tax=('x',20),no=None)])

case('ei15','en',[],
 "Two dance uniform suppliers both used a marketplace quote template and the buyer's item list, including the buyer's own typo, but priced independently.",
 """For the school show:
30 x black leotards (age 7-11)
30 x sequin waistbands
12 x waistcoats, red
Need by 1 Dec.""",
 [S("Twirl & Stitch","12 Oct 2026","""
Black leotards (age 7-11)|30|each|9.50
Sequin waistbands|30|each|4.00
Waistcoats, red|12|each|11.00
Postage|1||9.95
""",["Please check sizes carefully, no returns on altered items.","Prices valid for 14 days."]),
  S("Spotlight Costume Supplies","13 Oct 2026","""
Black leotards (age 7-11)|30|each|8.75
Sequin waistbands|30|each|4.50
Waistcoats, red|12|each|12.50
Carriage|1||0
""",["Prices valid for 14 days.","Allow 3 weeks for delivery."])], tricky=True)

# ================= Chinese, shared draft =================
case('zs01','zh',[(0,1),(0,2),(1,2)],
 "一位水電師傅用同一個檔案做三家估價單，只換抬頭和單價，錯字與備註原封不動。",
 """三樓公寓浴室漏水，想重做防水跟換管線，麻煩估價。""",
 [S("宏昇水電工程行","115年3月4日","""
拆除原有地壁磚及清運|1|式|18000
冷熱水管更新(不銹鋼壓接管)|1|式|16500
彈性水泥防水層施作三道|14|㎡|850
蓄水測試48小時|1|次|1500
貼磁磚工資含黏著劑|14|㎡|2200
""",["磁磚由業主自行挑選購買。","保固一年，人為損壞不再此限。","訂金三成，完工付清。"]),
  S("冠宇衛浴修繕","115年3月5日","""
拆除原有地壁磚及清運|1|式|19500
冷熱水管更新(不銹鋼壓接管)|1|式|17800
彈性水泥防水層施作三道|14|㎡|920
蓄水測試48小時|1|次|1800
貼磁磚工資含黏著劑|14|㎡|2350
""",["磁磚由業主自行挑選購買。","保固一年，人為損壞不再此限。","訂金三成，完工付清。"]),
  S("立群工程有限公司","115/03/06","""
拆除原有地壁磚及清運|1|式|20000
冷熱水管更新(不銹鋼壓接管)|1|式|18500
彈性水泥防水層施作三道|14|㎡|950
蓄水測試48小時|1|次|2000
貼磁磚工資含黏著劑|14|㎡|2400
""",["磁磚由業主自行挑選購買。","保固一年，人為損壞不再此限。","訂金三成，完工付清。"],tax=('x',5,'int'))])

case('zs02','zh',[(0,1)],
 "制服廠商代寫另一家的陪標單，改了品名說法和條款格式，但沿用同樣的尺寸分拆與特殊加價。",
 """幼兒園新學年制服：
夏季上衣、短褲各120套，尺寸之後給
冬季外套60件
要繡園徽""",
 [S("童樂服飾有限公司","2026/5/11","""
夏季短袖上衣(含繡園徽)|120|件|230
夏季短褲|120|件|180
冬季鋪棉外套(含繡園徽)|60|件|690
特大尺寸加價(預估)|8|件|40
繡花開版費|1|式|1200
""",["打樣確認後30個工作天交貨。","尺寸表請於6/15前回傳。","報價含稅。"]),
  S("安芯制服社","2026年5月13日","""
園服上衣－夏款／胸口電繡|120|件|245
園服短褲－夏款|120|件|190
鋪棉防風外套／電繡|60|件|720
加大碼補差額(暫估8件)|8|件|45
電繡製版|1|次|1500
""",["確認樣衣起約30個工作日出貨","請於六月十五日前提供尺寸統計","以上價格均含營業稅"],no=None),
  S("三福團體服","115.5.14","""
夏季套裝(上衣+短褲)|120|套|430
冬季外套|60|件|650
刺繡費|180|件|25
""",["含稅價，訂金50%。"])], hard=True)

case('zs03','zh',[(0,2)],
 "監視器業者幫同一客戶做了第二家公司的報價，調整順序與價格，但漏改了文件作者與同一段贅字。",
 """店面要裝監視器，室內4支、門口2支，可以手機看。""",
 [S("鷹眼安控科技","2026/07/02","""
500萬畫素紅外線半球攝影機|4|支|1850
500萬畫素戶外槍型攝影機|2|支|2200
8路數位錄影主機|1|台|4800
監控專用硬碟4TB|1|顆|3200
線材及配管|1|式|3500
安裝設定及手機連線教學|1|式|3000
""",["主機保固二年，鏡頭保固一年。","施工約一個工作天天。"],tax=('x',5,'int'),file={"author":"阿銘","creator":"Microsoft Excel","created":"2026-07-02T21:10:00"}),
  S("大橋電訊行","2026/07/04","""
網路攝影機 室內x4 室外x2|6|支|1950
NVR主機(含4TB)|1|組|8600
配線施工|1|式|6000
""",["全機保固一年，到府維修另計。"],file={"author":"user","creator":"Microsoft Excel","created":"2026-07-04T10:32:00"}),
  S("永固防盜系統","2026/07/03","""
8路數位錄影主機|1|台|5200
監控專用硬碟4TB|1|顆|3450
500萬畫素戶外槍型攝影機|2|支|2350
500萬畫素紅外線半球攝影機|4|支|1980
安裝設定及手機連線教學|1|式|3200
線材及配管|1|式|3800
""",["鏡頭保固一年，主機保固二年。","施工約一個工作天天。"],tax=('x',5,'int'),file={"author":"阿銘","creator":"Microsoft Excel","created":"2026-07-02T21:34:00"})])

case('zs04','zh',[(0,1)],
 "外燴業者細心地把自己的菜單改寫成另一家，換菜名、改桌價與條款，只留下同樣的人力配置與一個罕見的收費名目。",
 """公司尾牙外燴，12桌，1/23晚上，地點是我們工廠一樓。""",
 [S("福滿園外燴","2025年12月3日","""
桌菜(12道)|12|桌|6800
備用桌菜|1|桌|6800
桌椅餐具租借|13|桌|350
服務人員|5|人|1500
場地水電接管費|1|式|1200
""",["訂金一萬元，餘款當日現場結清。","颱風停班停課可延期。"]),
  S("鼎香宴會料理","2025/12/05","""
豪華喜宴套餐|12|席|7280
預備席|1|席|7280
圓桌椅含碗盤|13|組|380
外場服務員|5|名|1600
臨時接水接電工資|1|式|1500
""",["定金壹萬，尾款宴畢付清","如遇天災另行協調日期"],no=None),
  S("阿土師總舖師","12/8","""
辦桌(含桌椅碗筷)|12|桌|7500
服務費|1|式|5000
""",["預備桌用到才算。"],no=None)], hard=True)

case('zs05','zh',[(1,2)],
 "清潔公司業務自己打了同行的估價單，單價都加固定成數並四捨五入，漏改一個自家專用的服務代碼。",
 """辦公室年度大掃除，約80坪，含地毯清洗、冷氣濾網、外玻璃(三樓)。""",
 [S("潔森環保清潔","2026年1月8日","""
全室清潔打掃|80|坪|180
地毯抽洗|45|坪|250
分離式冷氣清洗|7|台|1200
窗戶清潔|1|式|4500
""",["以現場丈量為準。"],tax=('x',5,'int')),
  S("亮晶晶清潔社","2026/1/10","""
A-01 辦公區全面清潔|80|坪|160
C-03 地毯清洗(熱水抽洗)|45|坪|220
AC-7 冷氣濾網及內機清洗|7|台|350
G-03F 三樓外窗玻璃清潔|1|式|3800
廢棄物清運|1|車|2500
""",["施工日請開放水電。","完工驗收後7日內匯款。"],tax=('x',5,'int')),
  S("新潔淨企業社","2026/1/11","""
A-01 辦公區全面清潔|80|坪|175
C-03 地毯清洗(熱水抽洗)|45|坪|240
AC-7 冷氣濾網及內機清洗|7|台|380
G-03F 三樓外窗玻璃清潔|1|式|4200
廢棄物清運|1|車|2800
""",["驗收完成後一週內付款。","施工當日需提供水電。"],tax=('x',5,'int'))])

case('zs06','zh',[(0,1),(0,2),(1,2)],
 "總務自己編了三家文具設備行的單子，刻意改版面、價格與條款，但三張仍是同一份四項清單，順序與用詞習慣一致。",
 "",
 [S("金鑫事務機器行","115年4月20日","""
雷射複合機 MF-4570dn|2|台|18900
原廠碳粉匣|4|支|2350
移動式機台櫃|2|座|1200
到府安裝|1|式|800
""",["交期：下單後5日","保固：一年到府"]),
  S("宏碩辦公設備","115年4月21日","""
雷射複合機 MF-4570dn|2|台|19500
原廠碳粉匣|4|支|2480
移動式機台櫃|2|座|1350
到府安裝|1|式|1000
""",["下單後約一週交貨","一年到府保固"],tax=('inc',5)),
  S("文昌資訊企業社","115年4月22日","""
雷射複合機 MF-4570dn|2|台|19800
原廠碳粉匣|4|支|2500
移動式機台櫃|2|座|1500
到府安裝|1|式|500
""",["含稅含運","保固壹年"])], debatable=True)

case('zs07','zh',[(0,1)],
 "油漆工替朋友打了一張陪標單，改成一式計價，但坪數拆法和手寫習慣的備註照舊。",
 """全室重新油漆，三房兩廳，家具不搬走。""",
 [S("彩虹油漆工程","2026/8/6","""
客餐廳牆面批土打磨|28|坪|350
客餐廳天花板|11|坪|550
三間房間牆面|36|坪|500
家具覆蓋保護|1|式|2000
""",["乳膠漆使用虹牌，顏色可挑二色，第三色起每色加500。","工期約4天。"]),
  S("阿國塗裝","2026/8/7","""
客廳餐廳(牆28坪+頂11坪)|1|式|17500
房間x3 牆面36坪|1|式|19500
防護|1|式|2500
""",["漆料：虹牌乳膠漆。兩色內免費，多一色加500元。","約四天完工。"],no=None),
  S("晨光室內裝修","2026/8/9","""
全室油漆(含批土兩道)|75|坪|600
家具包覆|1|式|3000
""",["得利竹炭漆，保固一年。"],tax=('x',5,'int'))], hard=True)

case('zs08','zh',[(0,2)],
 "遊覽車行的同一位小姐做了兩張不同車行的單，改了格式，卻保留同樣的誤植里程與超時費率。",
 """員工旅遊遊覽車一台，4/18-4/19兩天一夜，台中出發到台南。""",
 [S("順達通運有限公司","2026.3.2","""
43人座遊覽車(兩日)|1|車|26000
司機住宿費|1|晚|1200
司機小費|2|日|500
超時費(預估)|1|時|650
""",["行程里程約380公哩。","超過10小時每小時加收650元。","含油資、過路費，停車費實支。"]),
  S("長虹遊覽","2026/3/3","""
大型巴士二日包車|1|台|29500
駕駛過夜|1|式|1500
""",["油料、ETC、停車全含。","一天以11小時為限。"],no=None),
  S("合歡交通事業","3月5日","""
豪華遊覽車43座 4/18~4/19|2|天|13800
駕駛住宿|1|晚|1300
駕駛服務費|2|天|500
逾時費用暫列|1|小時|650
""",["全程約380公哩(台中－台南往返)","每日用車10小時，逾時每小時650元","停車費另依收據請款"],no=None)])

case('zs09','zh',[(0,1)],
 "翻譯社業務精心改寫第二家的報價，把字數計價改為頁計、重寫條款，只有相同的字數與少見的圖面問題提醒一致。",
 """產品型錄中翻英跟日，下週五前。""",
 [S("譯橋翻譯社","2026/10/12","""
中翻英(型錄內文)|8260|字|1.8
中翻日(型錄內文)|8260|字|2.0
圖片內文字重製|14|處|150
急件加成|1|式|3000
""",["圖檔中之手寫標註不易辨識，需請貴司另行提供文字。","稿件確認後7日交稿。"],tax=('x',5,'int')),
  S("萬語國際有限公司","2026年10月13日","""
英文翻譯（依原稿8,260字核算）|1|案|15700
日文翻譯（同上）|1|案|17350
圖說排版處理共14則|1|案|2400
時效加急|1|案|3500
""",["附圖手寫字跡模糊部分，煩請提供打字稿。","交期約一週。"],tax=('x',5,'int'),no=None),
  S("晴空語文","2026/10/13","""
中譯英|8900|字|1.6
中譯日|8900|字|1.9
""",["含一次修改。"])], hard=True)

case('zs10','zh',[(0,1)],
 "園藝業者一次做兩張樹木修剪估價，幾乎照抄，只改公司名、單價和日期。",
 """社區中庭樹木修剪：榕樹3棵、黑板樹2棵，枯枝清掉。""",
 [S("綠野景觀工程","115.6.3","""
榕樹修剪(含矮化)|3|株|4500
黑板樹修剪|2|株|6000
高空作業車|1|天|8500
枝葉清運|2|車|3000
""",["作業時間請住戶勿停車於樹下。","如遇雨順延。","未稅。"],tax=('x',5,'int'),no=None),
  S("森活園藝社","115.6.3","""
榕樹修剪(含矮化)|3|株|5000
黑板樹修剪|2|株|6600
高空作業車|1|天|9300
枝葉清運|2|車|3300
""",["作業時間請住戶勿停車於樹下。","如遇雨順延。","未稅。"],tax=('x',5,'int'),no=None)])

case('zs11','zh',[(0,2)],
 "獎盃行老闆用自家檔案改出另一家的報價，換了抬頭與排序，保留了只有他會用的內部尺寸寫法。",
 """運動會獎盃：團體獎座6座、個人獎牌90面，要刻字。""",
 [S("榮耀獎盃文具行","2026/9/1","""
水晶獎座 H26|6|座|750
合金獎牌 ψ65 含緞帶|90|面|65
雷射刻字(獎座)|6|座|100
外箱包裝|1|式|300
""",["校稿確認後10天交貨。"]),
  S("巨匠工藝社","2026/9/2","""
琉璃獎座(大)|6|座|950
獎牌|90|個|70
""",["刻字免費。","需付訂金三成。"]),
  S("金冠禮品企業","2026/9/3","""
合金獎牌 ψ65 含緞帶|90|面|72
水晶獎座 H26|6|座|820
雷射刻字(獎座)|6|座|120
紙箱裝運|1|式|350
""",["文稿核對無誤後約十天出貨。"])])

case('zs12','zh',[(1,2)],
 "電梯保養商替另一家寫了偏高的報價，項目重新分類，但同樣寫錯了大樓的停靠層數。",
 """社區兩部電梯年度保養合約招標，地上12層地下2層。""",
 [S("群峰昇降機股份有限公司","115年11月3日","""
電梯定期保養(每月二次)|24|台月|2600
年度安全檢查代辦|2|台|3500
鋼索潤滑及調整|2|台|1800
""",["零件更換另行報價。","24小時叫修服務。"],tax=('x',5,'int')),
  S("大昌機電工程","115年11月5日","""
例行保養費(2部x12個月)|24|台次|2300
安檢申請規費及陪檢|2|部|4000
車廂照明風扇清潔|2|部|600
""",["本估價以每部13停計算。","耗材免費，主要零件另計。","故障接獲通知1小時內到場。"],tax=('x',5,'int')),
  S("永安電梯企業有限公司","115/11/06","""
每月保養服務|12|月|5200
竣工檢查陪同(含規費)|2|部|4500
機房及車廂清潔|1|式|1500
""",["依13停規格估算","一小時內到場排除故障","大型零組件費用另議"],tax=('x',5,'int'),no=None)], hard=True)

case('zs13','zh',[(0,1)],
 "電腦行業務做了陪標單，規格文字整段複製，只把品牌和價格換掉，連多打的符號都一樣。",
 """教室汰換電腦25台，含螢幕，i5、16G、512G SSD。""",
 [S("聯捷資訊有限公司","2026/6/15","""
主機 i5-14400/16G/512G SSD/W11專業版|25|台|19800
24型 IPS 螢幕(含HDMI線)、、|25|台|3200
舊機資料清除及回收|25|台|150
""",["原廠三年保固。","含安裝派送，不含網路佈線。","本報價有效期限30天。"],tax=('x',5,'int')),
  S("鴻海灣電腦社","2026/6/17","""
主機 i5-14400/16G/512G SSD/W11專業版|25|台|20600
24型 IPS 螢幕(含HDMI線)、、|25|台|3450
舊機資料清除及回收|25|台|200
""",["原廠三年保固。","含安裝派送，不含網路佈線。","本報價有效期限15天。"],tax=('x',5,'int'))])

case('zs14','zh',[(0,1),(0,2),(1,2)],
 "展場設計公司很小心地做了三張版面、品名、稅別都不同的單，只剩相同的自創配件組合與相同的數量配置。",
 """台北旅展攤位兩格(6米x3米)，要展示櫃台、背板、燈，10/30進場。""",
 [S("品築展覽設計","2026年9月7日","""
系統隔間及大圖背板(6M×2.5M)|1|式|28000
接待櫃台附層板|2|座|3500
投射燈|8|盞|450
地毯(寶藍)|18|㎡|180
磁吸式型錄架+試吃托盤組|3|組|600
進撤場人工|1|式|9000
""",["電力申請由參展單位向主辦辦理。"],tax=('x',5,'int')),
  S("域動整合行銷","2026/09/09","""
背牆輸出含骨架 寬600×高250cm|1|面|31500
服務台(可上鎖)|2|台|4200
LED投光燈具|8|組|500
型錄磁架／試吃盤套組|3|套|700
地坪鋪設|1|式|4000
施工及拆除|1|式|11000
""",["用電需求請逕洽大會。","簽約付五成。"],tax=('inc',5),no=None),
  S("磐石會展工程","115.9.10","""
木作＋系統混搭背板 6x2.5米|15|㎡|2300
櫃檯|2|個|4000
照明(投射)|1|式|4800
型錄架含試吃托盤(磁吸)|3|式|650
寶藍地毯及鋪設|18|平方米|260
工資運費|1|趟|10500
""",["水電另向大會申請","報價7日內有效"],tax=('x',5,'int'))], hard=True, debatable=True)

case('zs15','zh',[(0,1)],
 "防水包商把自己的估價單改公司名與日期再印一張，調高單價、順手改掉錯字，項目與條款照抄。",
 """頂樓防水重做，大約35坪。""",
 [S("固泰防水抓漏","2026/4/2","""
舊有防水層刨除打磨|35|坪|600
裂縫V型切割填補|1|式|6000
PU防水材底塗、中塗、面塗|35|坪|2200
排水孔加強處裡|4|處|800
""",["保固五年，含免費到府檢修乙次。","雨天及潮濕不施工，工期順沿。"]),
  S("興亞營造修繕","2026/4/6","""
舊有防水層刨除打磨|35|坪|650
裂縫V型切割填補|1|式|7000
PU防水材底塗、中塗、面塗|35|坪|2400
排水孔加強處理|4|處|900
""",["保固五年。","雨天及潮濕不施工，工期順沿。"]),
  S("陳記防漏工程","4/7","""
頂樓PU防水施作(含整地)|35|坪|2700
女兒牆修補|1|式|8000
""",["保固三年"],no=None)])

# ================= Chinese, independent =================
case('zi01','zh',[],
 "三家油漆行各自照客戶的編號清單報價，沿用客戶跳號與錯字。",
 """麻煩報價
1.客廳牆面油漆
2.主臥壁癌處裡
4.陽台鐵窗除鏽上漆
5.大門烤漆""",
 [S("阿忠油漆行","115/2/3","""
客廳牆面油漆|1|式|8500
主臥壁癌處裡|1|式|6000
陽台鐵窗除鏽上漆|1|式|3500
大門烤漆|1|式|2500
""",["估價有效期限30天","含工帶料"],no=[1,2,4,5]),
  S("大新塗裝工程","115年2月5日","""
客廳牆面油漆|18|坪|450
主臥壁癌處裡|3|㎡|1800
陽台鐵窗除鏽上漆|2|樘|2000
大門烤漆|1|扇|3000
""",["壁癌若為外牆滲水所致，需先抓漏。","估價有效期限30天"],tax=('x',5,'int'),no=[1,2,4,5]),
  S("黃師傅","2/6","""
客廳牆面油漆|||8000
主臥壁癌處裡|||7000
陽台鐵窗除鏽上漆|||3000
大門烤漆|||2800
""",["材料用虹牌"],no=[1,2,4,5])], tricky=True)

case('zi02','zh',[],
 "兩家冷氣行使用同一套常見估價軟體的預設格式，價格與內容各自判斷。",
 """客廳裝一台分離式冷氣，大約8坪，西曬。""",
 [S("涼一夏冷氣行","2026/05/04","""
變頻冷暖分離式 6.3kW|1|台|42000
標準安裝(銅管5米內)|1|式|4500
超出銅管|3|米|550
室外機安裝架|1|組|800
""",["以上報價含稅","本估價單有效期限為15天","謝謝惠顧"],file={"creator":"簡易估價單 3.2","created":"2026-05-04T20:11:00"}),
  S("佳立電器","2026/05/06","""
一級變頻冷專 7.2kW|1|台|45500
基本安裝工資|1|式|3500
冷媒銅管加長|4|米|500
排水管整理|1|式|600
舊孔填補|1|式|300
""",["以上報價含稅","本估價單有效期限為15天","謝謝惠顧"],file={"creator":"簡易估價單 3.2","created":"2026-05-06T11:02:00"})], tricky=True)

case('zi03','zh',[],
 "三家消防廠商依客戶給的數量報年度檢修，單價落在同一行情，條款是業界常見寫法。",
 """大樓消防年度檢修申報，滅火器40支要換藥，緊急照明燈22盞。""",
 [S("安泰消防工程","115年7月1日","""
消防安全設備檢修申報|1|式|12000
滅火器換藥(10型)|40|支|250
緊急照明燈電池更換|22|盞|180
""",["以上價格未含5%營業稅。","缺失改善費用另計。"],tax=('x',5,'int')),
  S("永信消防器材行","115.7.3","""
消防安全設備檢修申報|1|式|10000
滅火器換藥(10型)|40|支|230
緊急照明燈電池更換|22|盞|200
""",["未稅。","缺失改善費用另計。"],tax=('x',5,'int')),
  S("全方位防災科技","115/07/04","""
檢修簽證及申報(含消防設備師)|1|案|15000
乾粉滅火器藥劑更換充填|40|具|250
照明燈蓄電池|22|顆|150
""",["檢修完成後14日內掛件。"],tax=('x',5,'int'),no=None)], tricky=True)

case('zi04','zh',[],
 "三家搬家公司依各自的計價習慣估價。",
 """下個月15號搬家，台北中和到新北淡水，兩房一廳，有一台鋼琴。""",
 [S("吉祥搬家","2026/9/20","""
3.5噸貨車|2|車|4500
鋼琴搬運|1|台|3000
樓層費(舊屋4樓無電梯)|1|式|1200
""",["紙箱提供20個，不足另購。"]),
  S("好運來搬運行","2026/9/21","""
全程包車估價|1|式|16800
""",["含鋼琴，含打包材料。","訂金2000元。"],no=None),
  S("台灣便利搬家","2026/9/22","""
搬運人力|3|人|2800
貨車|1|趟|3500
大型樂器加收|1|件|3500
包材|1|式|900
""",["當日超過8小時另計。"],tax=('x',5,'int'))])

case('zi05','zh',[],
 "兩位鐵工到現場量到同樣的尺寸，各自用不同方式計價。",
 """一樓後院想加採光罩。""",
 [S("鋐昌鐵工廠","115/3/12","""
不銹鋼採光罩(420×180cm)|8|坪才|0
""".replace("|8|坪才|0","|7.56|㎡|3800"),["尺寸以現場丈量420×180為準。","PC板5mm。","不含水槽。"]),
  S("建成金屬工程","115/3/14","""
鍍鋅烤漆骨架|1|式|14000
強化膠合玻璃 4.2米×1.8米|1|式|18500
集水槽含落水管|4.2|米|700
工資|1|式|6000
""",["三週後進場。"],tax=('x',5,'int'))], tricky=True)

case('zi06','zh',[],
 "三家印刷店照同樣數量報價，價格湊整且都用常見的「已確認稿件不退換」說法，其中兩家總價恰好相同。",
 """名片5盒、DM A4雙面2000張、易拉展2組。""",
 [S("快印坊","2026/10/1","""
名片(雙面霧膜)|5|盒|200
A4 DM 雙面 150磅|2000|張|1.6
易拉展 80×200|2|組|900
""",["稿件經確認後印刷，恕不退換。","工作天3天。"]),
  S("彩藝印刷社","2026/10/1","""
名片|5|盒|180
DM A4 雙面|2000|張|1.55
易拉展含輸出|2|組|1100
""",["確認稿件後恕不退換。","滿3000免運。"],no=None),
  S("大成數位輸出","10/2","""
名片300磅 上霧P|5|盒|250
A4傳單雙面四色|1|式|3000
展架+畫面|2|套|1000
設計完稿費|1|式|800
""",["下單付訂五成"],tax=('x',5,'int'))], tricky=True)

case('zi07','zh',[],
 "兩家廠商依管委會發的招標項目表填價，名稱、順序、單位完全相同是因為照表填寫。",
 """請依下列項目報價(管委會公告)：
一、水塔清洗 2座
二、蓄水池清洗 1座
三、水質檢驗 1次
四、抽水馬達保養 4台""",
 [S("清源水塔清洗企業社","115年5月8日","""
水塔清洗|2|座|1800
蓄水池清洗|1|座|3500
水質檢驗|1|次|2000
抽水馬達保養|4|台|600
""",["清洗當日停水約4小時，請先公告住戶。","附施工前後照片。"],tax=('x',5,'int')),
  S("潔淨衛生有限公司","115年5月11日","""
水塔清洗|2|座|2000
蓄水池清洗|1|座|3000
水質檢驗|1|次|2500
抽水馬達保養|4|台|500
""",["附施工前後照片及消毒紀錄。","施工需停水半日，請提前公告。","付款：驗收後匯款。"],tax=('x',5,'int'))], tricky=True)

case('zi08','zh',[],
 "三家網頁公司各自提案，架構與價差都很大。",
 """民宿要做官網，要能線上訂房，中英文。""",
 [S("點子數位設計","2026/1/15","""
形象網站(RWD)|1|式|35000
訂房系統串接|1|式|18000
英文版頁面|1|式|8000
主機網域(年)|1|年|3600
""",["首期款50%。"],tax=('x',5,'int')),
  S("山嵐網路工作室","2026/1/17","""
套版網站+訂房外掛|1|案|28000
翻譯(民宿方提供中文)|3200|字|1.5
""",["訂房外掛年費另付給原廠。"],no=None),
  S("雲端旅宿科技","2026/1/20","""
訂房系統月租|12|月|1500
建置費|1|次|6000
""",["合約一年，含雙語介面。"],tax=('x',5,'int'))])

case('zi09','zh',[],
 "兩位裝潢師傅都用口語化的常見寫法，也都打了很多人會打錯的「估價單有效期現」。",
 """廚房天花板漏水後塌了一塊，要重做，約3坪。""",
 [S("明德裝潢","115.8.18","""
舊天花板拆除清運|1|式|3000
矽酸鈣板天花板(含角材)|3|坪|3800
批土油漆|3|坪|900
維修孔|1|個|500
""",["估價單有效期現30天","漏水源請先處理好"]),
  S("小林室內工程","8/20","""
拆除|||2500
暗架矽酸鈣板|3|坪|4200
油漆|3|坪|800
崁燈孔|2|孔|150
""",["估價單有效期現一個月","不含燈具"],no=None)], tricky=True)

case('zi10','zh',[],
 "三家團膳業者提案方式各異。",
 "公司40人，週一到週五訂午餐，想先試一個月，預算每人100上下。",
 [S("好食堂便當","2026/3/10","""
排骨/雞腿/魚排便當(每日輪替)|880|個|95
素食便當|22|個|90
""",["前一日下午3點前可改數量。","月結30天。"]),
  S("樂廚團膳","2026/3/11","""
桶餐(四菜一湯)|880|人次|105
餐具清洗|22|日|300
""",["需提供配膳空間。"],tax=('x',5,'int'),no=None),
  S("阿春自助餐","3/12","""
外送餐盒|880|份|100
""",["滿30份免運費"],no=None)])

case('zi11','zh',[],
 "兩家防治公司用同樣的藥劑通稱與常見保固語，坪數是客戶給的。",
 """餐廳後場有蟑螂跟老鼠，內場35坪，需要定期處理。""",
 [S("除蟲大師環境科技","2026/6/2","""
首次全面施藥(35坪)|1|次|3500
每月定期防治|6|次|1500
黏鼠板及毒餌盒佈放|1|式|800
""",["施藥後2小時再開窗通風。","使用環保署許可藥劑。"],tax=('x',5,'int')),
  S("綠色病媒防治公司","2026/6/4","""
病媒防治合約(半年，每月一次)|6|月|1800
初次清消|1|次|2500
捕鼠籠|4|個|150
""",["使用環境部許可之環境用藥。","合約期間蟲害復發免費加強。","食材餐具請先覆蓋。"],tax=('x',5,'int'))], tricky=True, debatable=False)

case('zi12','zh',[],
 "兩家園遊會帳篷出租行價格相近，客戶數量相同，其中一家小計算錯。",
 """校慶園遊會要租帳篷20頂、長桌40張、椅子80張，11/14一天。""",
 [S("同樂活動器材出租","2026/10/20","""
帳篷3×3米|20|頂|600
長桌|40|張|100
塑膠椅|80|張|15
運費(來回)|1|趟|2000
""",["前一天下午進場搭設。","損壞照價賠償。","訂金三成。"]),
  S("宏興帳篷行","2026/10/21","""
歐式帳3x3|20|頂|650
會議桌|40|張|90
椅子|80|張|15
車資|2|趟|1200
""",["11/13搭設、11/14晚上拆收。","物品遺失損壞照價賠償。"],sub=19800,total=19800)], tricky=True, slip=True)

case('zi13','zh',[],
 "三家舞蹈服裝商照同一份需求單報價，抄用客戶的品名與錯字，但價格結構不同。",
 """幼兒舞蹈成果展服裝
蓬蓬裙(粉色) 24件
髮飾 24個
背心(亮片) 24件
12/5前要收到""",
 [S("舞衣坊","2026/11/2","""
蓬蓬裙(粉色)|24|件|220
髮飾|24|個|45
背心(亮片)|24|件|180
""",["急單不加價。","客製品恕不退換。"]),
  S("彩蝶舞蹈用品","2026/11/3","""
蓬蓬裙(粉色)|24|件|250
髮飾|24|個|35
背心(亮片)|24|件|195
宅配運費|1|式|150
""",["客製品恕不退換。","下單後約15天。"]),
  S("小星星表演服","11/4","""
蓬蓬裙(粉色)出租|24|件|120
髮飾(贈送)|24|個|0
背心(亮片)出租|24|件|100
清潔費|24|件|20
""",["押金每套200元，歸還後退。"],no=None)], tricky=True)

case('zi14','zh',[],
 "兩位木作師傅做法完全不同。",
 "",
 [S("檜木手作工坊","115/1/8","""
實木餐桌(台灣相思木 180×90)|1|張|32000
長凳|2|條|4800
護木油保養組|1|組|600
""",["木料紋路每件不同，訂製品不退。","工期約45天。"]),
  S("森林家具訂製","115/1/10","""
橡膠木餐桌 180x90|1|張|14500
餐椅|4|張|2200
配送到府|1|式|1000
""",["三週交貨。","保固一年。"],tax=('inc',5),no=None)])

case('zi15','zh',[],
 "兩家清洗公司到場量出相同的玻璃面積，一家用同行常見的高空作業條款，另一家單價湊整。",
 """透天厝外牆磁磚跟玻璃想清洗，四層樓。""",
 [S("高峰外牆清潔","2026/4/15","""
外牆磁磚高壓清洗|186|㎡|80
玻璃清洗|42|㎡|60
繩索高空作業費|1|式|6000
""",["現場丈量面積：磁磚約186㎡、玻璃42㎡。","雨天順延。"],tax=('x',5,'int')),
  S("亮麗大樓清洗行","2026/4/18","""
磁磚外牆清洗(含藥劑)|186|平方米|100
窗戶玻璃|42|平方米|50
高空車租用|1|日|9000
""",["施工前請住戶關緊門窗。","雨天順延。","若磁磚本身剝落恕不負責。"],tax=('x',5,'int'),no=None)], tricky=True)


# ---------------- longer quotes and fourth quotes ----------------
def ext(key, rows_by_sheet, request=None, at=None):
    """append hand-written lines to named sheets (at = position to insert them)."""
    c = next(c for c in CASES if c['key'] == key)
    for i, extra in rows_by_sheet.items():
        args, kw = c['sheets'][i]['_spec']
        rows = [r for r in args[2].strip().split('\n') if r.strip()]
        new = [r for r in extra.strip().split('\n') if r.strip()]
        k = len(rows) if at is None else at
        args = (args[0], args[1], '\n'.join(rows[:k] + new + rows[k:])) + args[3:]
        c['sheets'][i] = S(*args, **kw)
    if request is not None:
        c['request'] = request.strip()

def fourth(key, sheet):
    next(c for c in CASES if c['key'] == key)['sheets'].append(sheet)

ext('es01', {0: """
Trim bottoms of internal doors|4|each|14.00
Refit existing skirting where loose|6|lm|5.50
Latex levelling compound to lounge slab|12|m2|7.40
Waste skip share|1|job|45.00
""", 1: """
Trim bottoms of internal doors|4|each|15.20
Refit existing skirting where loose|6|lm|5.95
Latex levelling compound to lounge slab|12|m2|8.00
Waste skip share|1|job|49.00
""", 2: """
Ease doors|4||15
Self leveller if needed|12|sqm|9
"""})

ext('es03', {0: """
Weatherproof junction boxes|4|unit|11.50
Trunking and conduit, internal|35|m|2.80
Drill and seal external wall penetrations|4|unit|18
22 inch monitor for office|1|unit|96
UPS for recorder, 650VA|1|unit|74
Warning signage, A4|3|unit|6
Test certificate and handover pack|1|job|55
Access tower hire|1|day|85
""", 1: """
Weatherproof junction boxes|4|unit|12.50
Trunking and conduit, internal|35|m|3.05
Drill and seal external wall penetrations|4|unit|20
22 inch monitor for office|1|unit|105
UPS for recorder, 650VA|1|unit|81
Warning signage, A4|3|unit|7
Test certificate and handover pack|1|job|60
Access tower hire|1|day|93
""", 2: """
Weatherproof junction boxes|4|unit|13
Trunking and conduit, internal|35|m|3.20
Drill and seal external wall penetrations|4|unit|22
22 inch monitor for office|1|unit|109
UPS for recorder, 650VA|1|unit|85
Warning signage, A4|3|unit|7.50
Test certificate and handover pack|1|job|65
Access tower hire|1|day|95
"""})

ext('es08', {0: """
Wireless keyboard and mouse set|5|unit|28.60
24" monitor, IPS, HDMI|5|unit|104.00
HDMI cable 2m|5|unit|4.30
Microsoft 365 licence setup (per user)|5|unit|12.00
""", 1: """
Wireless keyboard and mouse set|5|unit|30.10
24" monitor, IPS, HDMI|5|unit|109.00
HDMI cable 2m|5|unit|4.60
Microsoft 365 licence setup (per user)|5|unit|13.00
""", 2: """
KM5221W kb/mouse|5|ea|36
P2425H monitor|5|ea|139
"""}, at=3)

ext('ei10', {0: """
Extinguisher service - foam|4|ea|6.50
Extinguisher service - dry powder|2|ea|6.50
Emergency light function test|11|ea|4.00
Fire alarm call point test|6|ea|3.50
Fire door visual check|9|ea|5.00
Certificate and log book update|1||0
""", 1: """
Extinguisher service - foam|4|ea|6.00
Extinguisher service - dry powder|2|ea|7.00
Emergency light function test|11|ea|4.50
Fire alarm call point test|6|ea|3.00
Fire door visual check|9|ea|4.00
Certificate|1||10.00
"""}, request="""
Annual service please:
8 extinguishers (5 water, 3 CO2) plus 4 foam and 2 powder
1 fire blanket
11 emergency lights
6 call points
9 fire doors to check""")

ext('ei15', {0: """
Tap shoe covers|14|pair|3.50
Black footless tights|30|each|3.25
Gold bow ties|12|each|2.80
Hair scrunchies, black|30|each|0.90
Garment bags|6|each|5.00
""", 1: """
Tap shoe covers|14|pair|2.95
Black footless tights|30|each|3.95
Gold bow ties|12|each|2.20
Hair scrunchies, black|30|each|1.00
Garment bags|6|each|4.25
"""}, request="""
For the school show:
30 x black leotards (age 7-11)
30 x sequin waistbands
12 x waistcoats, red
14 pr tap shoe covers
30 x black footless tights
12 x gold bow ties
30 x hair scrunchies, black
6 x garment bags
Need by 1 Dec.""")

ext('zs01', {i: r for i, r in enumerate(["""
馬桶拆裝(沿用舊品)|1|組|1800
洗臉盆及龍頭安裝|1|組|2000
淋浴龍頭安裝|1|組|1200
地排及排水管更新|2|處|2200
門檻石更換|1|支|2800
防霉矽利康收邊|1|式|1500
工地保護及梯間清潔|1|式|2000
""", """
馬桶拆裝(沿用舊品)|1|組|2000
洗臉盆及龍頭安裝|1|組|2200
淋浴龍頭安裝|1|組|1300
地排及排水管更新|2|處|2400
門檻石更換|1|支|3000
防霉矽利康收邊|1|式|1600
工地保護及梯間清潔|1|式|2200
""", """
馬桶拆裝(沿用舊品)|1|組|2100
洗臉盆及龍頭安裝|1|組|2300
淋浴龍頭安裝|1|組|1400
地排及排水管更新|2|處|2500
門檻石更換|1|支|3200
防霉矽利康收邊|1|式|1800
工地保護及梯間清潔|1|式|2500
"""])})

ext('zs13', {0: """
鍵盤滑鼠組(有線USB)|25|組|350
電腦教室網路線(Cat6 2米)|25|條|80
16埠 Gigabit 交換器|2|台|1800
延長線 6孔3米|9|條|260
廣播教學軟體授權|1|套|12000
系統映像檔派送設定|25|台|200
保固內到校維修|1|式|0
""", 1: """
鍵盤滑鼠組(有線USB)|25|組|380
電腦教室網路線(Cat6 2米)|25|條|90
16埠 Gigabit 交換器|2|台|2000
延長線 6孔3米|9|條|290
廣播教學軟體授權|1|套|13500
系統映像檔派送設定|25|台|250
保固內到校維修|1|式|0
"""})

ext('zi03', {0: """
出口標示燈更換|6|盞|650
火警受信總機功能測試|1|式|1500
偵煙探測器更換|5|個|450
消防栓水帶更換|3|條|900
""", 1: """
出口標示燈更換|6|盞|600
火警受信總機功能測試|1|式|0
偵煙探測器更換|5|個|500
消防栓水帶更換|3|條|850
""", 2: """
避難方向指示燈汰換|6|具|750
偵煙式感知器|5|只|400
室內消防栓瞄子水帶|3|組|1100
"""}, request="""
大樓消防年度檢修申報
滅火器40支要換藥
緊急照明燈22盞
出口燈壞6個
偵煙器5個要換
水帶3條""")

ext('zi07', {0: """
加壓馬達壓力開關更換|2|個|850
水塔浮球開關更換|2|組|700
人孔蓋防水膠條更換|3|處|300
溢水管防蟲網|3|處|150
""", 1: """
加壓馬達壓力開關更換|2|個|900
水塔浮球開關更換|2|組|650
人孔蓋防水膠條更換|3|處|350
溢水管防蟲網|3|處|200
"""}, request="""
請依下列項目報價(管委會公告)：
一、水塔清洗 2座
二、蓄水池清洗 1座
三、水質檢驗 1次
四、抽水馬達保養 4台
五、加壓馬達壓力開關更換 2個
六、水塔浮球開關更換 2組
七、人孔蓋防水膠條更換 3處
八、溢水管防蟲網 3處""")

fourth('es05', S("Kettlewell Executive Travel","5/5/2026","""
Coach hire 57 seats, day trip|1||540
Fuel surcharge|1||28
""",["All drivers DBS checked.","30% deposit to confirm."],tax=None))

fourth('ei03', S("Sandpiper Self Drive","4 June 2026","""
Luton with tail lift, 3 day hire|1||279
Young/additional driver|1||18
Excess waiver|1||36
""",["Fuel policy: return as collected.","Photo ID and licence needed."],tax=('x',20),no=None))

fourth('ei08', S("Kopi Hill Aircon","15/06/26","""
Chemical wash|4|unit|80
Gas check|1||0
""",["Free gas check with chemical wash.","90 days warranty."],no=None))

fourth('ei09', S("Lowfield Fitted Interiors","17/08/2026","""
Sliding door wardrobe, modular carcass, cut to width|1||890
Installation|1||220
""",["Doors available in 6 finishes, painting not required.","Fitted within 3 weeks."],tax=('x',20)))

fourth('zs08', S("海線小客車租賃行","3/6","""
遊覽車兩天(台南)|1|式|32000
""",["含司機食宿及小費","油資過路費內含"],no=None))

fourth('zs03', S("威視數位保全","2026/07/06","""
紅外線攝影機(200萬)|6|支|1200
錄影主機8CH|1|台|3500
硬碟2TB|1|顆|2100
施工費(含線材)|6|點|1500
""",["手機遠端免費設定。","保固一年。"]))

fourth('zi04', S("大力士搬遷服務","9/23","""
兩房搬運(到府估)|1|式|12000
鋼琴吊運|1|台|3500
""",["改期請三天前通知。"],no=None))

fourth('zi08', S("阿哲接案工作室","1/22","""
官網設計切版|6|頁|3000
訂房功能|1|式|10000
""",["交稿後修改兩次"],no=None))

# ================= assemble, validate, write =================
def assemble():
    rng = random.Random(20261226)
    order = CASES[:]
    rng.shuffle(order)
    out, index = [], {}
    for n, c in enumerate(order, 1):
        cid = 'two-%02d' % n
        perm = list(range(len(c['sheets'])))
        rng.shuffle(perm)                      # new position -> original index
        newpos = {o: i for i, o in enumerate(perm)}
        sheets = []
        for i, o in enumerate(perm):
            s = dict(c['sheets'][o]); s.pop('_slip'); s.pop('_spec'); s['id'] = 'ABCD'[i]
            sheets.append(s)
        shared = sorted(sorted(['ABCD'[newpos[a]], 'ABCD'[newpos[b]]]) for a, b in c['shared'])
        out.append({"id": cid, "lang": c['lang'], "truth": {"shared": shared},
                    "why": c['why'], "request": c['request'], "sheets": sheets})
        index[c['key']] = cid
    return out, index

def validate(data):
    errs = []
    assert len(data) == 60, len(data)
    assert len({c['id'] for c in data}) == 60
    for c in data:
        w = c['id']
        if set(c) != {"id", "lang", "truth", "why", "request", "sheets"}: errs.append(w + ' keys')
        if c['lang'] not in ('en', 'zh'): errs.append(w + ' lang')
        ids = [s['id'] for s in c['sheets']]
        if not 2 <= len(ids) <= 4: errs.append(w + ' sheet count')
        for a, b in c['truth']['shared']:
            if a == b or a not in ids or b not in ids: errs.append(w + ' truth')
        n = len(c['request'].splitlines())
        if n > 12: errs.append(w + ' request length')
        for s in c['sheets']:
            if not (s['letterhead'] and s['date']): errs.append(w + ' head')
            if not 1 <= len(s['lines']) <= 14: errs.append(w + ' lines')
            for l in s['lines']:
                if set(l) != {"no", "name", "qty", "unit", "unitPrice", "amount"}: errs.append(w + ' line keys')
            if not isinstance(s['notes'], list): errs.append(w + ' notes')
    return errs

data, index = assemble()
problems = validate(data)
# arithmetic: only cases flagged slip may contain a mismatch
for c in CASES:
    found = any(s['_slip'] for s in c['sheets'])
    if found and not c['slip']: problems.append(c['key'] + ' unflagged arithmetic mismatch')
    if c['slip'] and not found: problems.append(c['key'] + ' slip flagged but none found')
heads = {}
for c in CASES:
    for s in c['sheets']:
        heads.setdefault(s['letterhead'], []).append(c['key'])
problems += ['dup letterhead %s %s' % kv for kv in heads.items() if len(kv[1]) > 1]
if problems:
    print('\n'.join(problems)); sys.exit(1)

with open('cases.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

back = json.load(open('cases.json', encoding='utf-8'))
for lang in ('en', 'zh'):
    print(lang, 'shared', sum(1 for c in back if c['lang'] == lang and c['truth']['shared']),
          'independent', sum(1 for c in back if c['lang'] == lang and not c['truth']['shared']))
print('total', len(back))
print('hard shared', sum(c['hard'] for c in CASES), 'tricky independent', sum(c['tricky'] for c in CASES))
print('cases with file', sum(1 for c in back if any('file' in s for s in c['sheets'])),
      'of which shared', sum(1 for c in back if c['truth']['shared'] and any('file' in s for s in c['sheets'])))
print('sheet counts', {k: sum(1 for c in back if len(c['sheets']) == k) for k in (2, 3, 4)})
ls = [len(s['lines']) for c in back for s in c['sheets']]
print('line range', min(ls), max(ls), 'empty request', sum(1 for c in back if not c['request']))
print('debatable', sorted(index[c['key']] for c in CASES if c['debatable']))
