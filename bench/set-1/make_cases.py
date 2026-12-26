# -*- coding: utf-8 -*-
"""Hand-written blind cases. Running this computes amounts, validates, and writes cases.json."""
import json, os, random
from decimal import Decimal, ROUND_HALF_UP

CASES = []


def D(x):
    return Decimal(str(x))


def num(x):
    x = D(x)
    return int(x) if x == x.to_integral_value() else float(x)


def S(letterhead, date, lines, notes=(), rate=None, show=None, no=True, file=None,
      sub=None, taxv=None, tot=None):
    """lines: 'name|qty|unit|price' ; empty qty -> lump sum (price is the amount);
    a 5th field '=123' prints a wrong amount on purpose.
    show: full / total / incl / none / sub
    sub, taxv, tot: printed figures that differ from the computed ones (intended slips)."""
    rows, intended = [], []
    nums = list(range(1, len(lines) + 1)) if no is True else (no if no else [None] * len(lines))
    assert len(nums) == len(lines), letterhead
    running = D(0)
    for n, spec in zip(nums, lines):
        p = spec.split("|")
        name, qty, unit, price = p[:4]
        if qty == "" and price == "":
            q, up, amt = None, None, None
        elif qty == "":
            q, up, amt = None, None, D(price)
        else:
            q, up = D(qty), D(price)
            amt = (q * up).quantize(D("0.01"), ROUND_HALF_UP)
        if len(p) > 4:
            amt = D(p[4].lstrip("="))
            intended.append(name)
        if amt is not None:
            running += amt
        rows.append({"no": n, "name": name, "qty": None if q is None else num(q),
                     "unit": unit or None, "unitPrice": None if up is None else num(up),
                     "amount": None if amt is None else num(amt)})
    sh = {"letterhead": letterhead, "date": date, "lines": rows, "notes": list(notes)}
    if show is None:
        show = "full" if rate is not None else "total"
    step = D("1") if letterhead[0] > "\u2e7f" else D("0.01")
    if show == "full":
        s = D(sub) if sub is not None else running
        t = D(taxv) if taxv is not None else (s * D(rate)).quantize(step, ROUND_HALF_UP)
        g = D(tot) if tot is not None else s + t
        sh.update(subtotal=num(s), tax=num(t), total=num(g))
    elif show == "incl":
        g = D(tot) if tot is not None else running
        t = (g * D(rate) / (1 + D(rate))).quantize(step, ROUND_HALF_UP)
        sh.update(tax=num(t), total=num(g))
    elif show == "total":
        sh.update(total=num(D(tot) if tot is not None else running))
    elif show == "sub":
        sh.update(subtotal=num(D(sub) if sub is not None else running))
    if file:
        sh["file"] = file
    sh["_intended"] = bool(intended) or any(v is not None for v in (sub, taxv, tot))
    return sh


def case(lang, shared, why, request, sheets, tag=""):
    out = []
    for letter, sh in zip("ABCD", sheets):
        d = {"id": letter}
        d.update(sh)
        out.append(d)
    CASES.append({"lang": lang, "truth": {"shared": [list(x) for x in shared.split()]},
                  "why": why, "request": request, "sheets": out, "_tag": tag})


ALL3 = "AB AC BC"

# =====================================================================
# ENGLISH - shared
# =====================================================================

case("en", "AC", "A and C were typed from one file: C is a marked-up copy that keeps the same misspellings and note wording.",
"""Hi, we need the back office repainted and the carpet replaced.
Office is about 46 m2. Two doors and frames too.
Weekend work preferred.""",
[S("Brindlecote Interiors Ltd", "04/03/2026", [
    "Strip out exisiting carpet and dispose|46|m2|6.50",
    "Prepare and paint walls, 2 coats|112|m2|9.20",
    "Gloss to doors and frames|2|no|85",
    "Supply & fit carpet tiles (charcoal)|48|m2|31.00",
    "Weekend attendance|1|item|240"],
   ["Price held for 30 days.", "Client to clear desks prior to our attendance.", "50% deposit, balance on completion."], rate="0.2"),
 S("Ockendale Flooring & Decor", "6 March 2026", [
    "Uplift old flooring|46|m2|8.00",
    "Emulsion to walls (two coat system)|105|m2|10.50",
    "Doors/frames, satinwood|2|ea|70",
    "Carpet tile supply and lay|50|m2|29.50",
    "Waste removal|1||180"],
   ["Quotation valid 14 days", "Payment within 7 days of invoice"], rate="0.2"),
 S("Harrowgate Lane Contracts", "05/03/2026", [
    "Strip out exisiting carpet and dispose|46|m2|7.15",
    "Prepare and paint walls, 2 coats|112|m2|10.12",
    "Gloss to doors and frames|2|no|93.50",
    "Supply & fit carpet tiles (charcoal)|48|m2|34.10",
    "Weekend attendance|1|item|264"],
   ["Price held for 30 days.", "Client to clear desks prior to our attendance.", "40% deposit, balance on completion."], rate="0.2")])

case("en", "BC", "B was copied to make C: items were renamed and prices changed, but the unrequested stairwell detail and the same wrong quantity were carried across.",
"""Quote for gutter repair and roof leak above the storeroom.
Roughly 18 m of gutter.
Please include access equipment.""",
[S("Kestrel Ridge Roofing", "12 May 2026", [
    "Tower scaffold hire and erect|1|week|420",
    "Remove and replace uPVC guttering|18|m|38",
    "Locate and seal leak at storeroom flashing|1|item|260",
    "Clear debris from valley|||90"],
   ["12 month workmanship guarantee", "No VAT - not registered"]),
 S("Pallingham Property Services", "14/05/2026", [
    "Access tower|1|item|380",
    "New guttering incl. brackets|21|m|34",
    "Lead flashing repair above storeroom|3.4|m|62",
    "Replace 2no. cracked tiles by rear stairwell hopper|1|item|95",
    "Skip bag and disposal|1|item|110"],
   ["Guarantee: 12 months on labour", "Payment on completion by bank transfer"]),
 S("Ambleforth & Sons Building Maintenance", "15 May 2026", [
    "Disposal of waste (bag)|1|sum|125",
    "Flashing works, lead, over store|3.4|m|70",
    "Gutter replacement with new brackets|21|m|39",
    "Mobile tower for access|1|sum|420",
    "Swap out two broken tiles next to the rear stairwell hopper|1|sum|110"],
   ["All labour guaranteed for one year.", "Terms: due on completion."], no=False)], "hard")

case("en", ALL3, "One person made all three from a spreadsheet by applying a flat uplift to each line and hardly editing anything else.",
"""Catering for our staff day, Friday 19 June.
85 people. Lunch and afternoon tea.
3 vegan, 2 gluten free.""",
[S("Gilded Spoon Catering Co.", "1 June 2026", [
    "Buffet lunch per head|85|pp|16.00",
    "Afternoon tea selection|85|pp|6.40",
    "Dietary meals (vegan/GF)|5|pp|3.00",
    "Staff (2 x 5 hrs)|10|hr|18.00",
    "Delivery & set up|1||65"],
   ["Numbers to be confirmed 5 working days before.", "Crockery hire included."], rate="0.2"),
 S("The Marrowfield Kitchen", "2 June 2026", [
    "Buffet lunch per head|85|pp|17.28",
    "Afternoon tea selection|85|pp|6.91",
    "Dietary meals (vegan/GF)|5|pp|3.24",
    "Staff (2 x 5 hrs)|10|hr|19.44",
    "Delivery & set up|1||70.20"],
   ["Numbers to be confirmed 5 working days before.", "Crockery hire included."], rate="0.2"),
 S("Thistle & Crumb Events", "2 June 2026", [
    "Buffet lunch per head|85|pp|18.40",
    "Afternoon tea selection|85|pp|7.36",
    "Dietary meals (vegan/GF)|5|pp|3.45",
    "Staff (2 x 5 hrs)|10|hr|20.70",
    "Delivery & set up|1||74.75"],
   ["Numbers to be confirmed 5 working days before.", "Crockery hire is included."], rate="0.2")])

case("en", "AB", "A and B are one person's work: the company names differ but B still prints A's job reference and the files share an author.",
"",
[S("Copperfield Signworks", "08/11/2026", [
    "Fascia tray sign, 4200 x 600mm|1|ea|1150",
    "Projecting blade sign|1|ea|340",
    "Window frosting vinyl|6|m2|58",
    "Installation|1|ea|295"],
   ["Ref CS-2291", "Planning permission by others", "Lead time 3 weeks from artwork sign off"], rate="0.2",
   file={"author": "dmorley", "creator": "Microsoft Word", "created": "2026-11-08T21:14:00"}),
 S("Northlight Graphics", "09/11/2026", [
    "Shopfront fascia panel 4.2m wide|1|ea|1295",
    "Hanging/blade sign double sided|1|ea|385",
    "Frosted film to windows|6|m2|66",
    "Fitting on site|1|ea|320"],
   ["Ref CS-2291", "Customer responsible for any consents.", "Approx. 3-4 weeks"], rate="0.2",
   file={"author": "dmorley", "creator": "Microsoft Word", "created": "2026-11-08T21:31:00"}),
 S("Vale & Quarry Sign Co", "11/11/2026", [
    "Design and artwork|1||120",
    "ACM fascia with cut vinyl lettering|1||980",
    "Blade sign inc. bracket|1||410",
    "Etch effect vinyl|5.6|m2|52",
    "Fit (2 men)|1||350"],
   ["50% with order", "Excludes any electrical work"], rate="0.2")])

case("en", "BD", "B and D came from one template: D was reordered and repriced, but the odd spec string and the gap in numbering followed it.",
"""Need quotes for laptops and docks for new starters.
12 x laptops (16GB / 512GB), 12 docks, 12 headsets.
Set up and asset tagging if you do it.""",
[S("Quillon IT Supplies", "3 Aug 2026", [
    "Laptop 14in 16GB 512GB SSD|12|ea|1089",
    "USB-C docking station 100W|12|ea|149",
    "Wired headset|12|ea|39",
    "Imaging and asset tag|12|ea|35"],
   ["Stock subject to availability", "Prices ex GST"], rate="0.1"),
 S("Bellbird Office Technology", "4/8/2026", [
    "Notebook 14\" i5/16G/512G (bus. grade, 3yr NBD)|12|unit|1145",
    "Dock, USB-C, dual 4K|12|unit|165",
    "Headset stereo w/ boom mic|12|unit|45",
    "Provisioning & tagging (remote)|12|unit|40",
    "Freight metro|1|lot|30"],
   ["E.&O.E.", "Quote valid for 7 days due to FX movment"], rate="0.1", no=[1, 2, 3, 5, 6]),
 S("Waratah Ledger Systems", "5 August 2026", [
    "Business laptop 14 inch, 16/512, 3 year warranty|12||1199",
    "Universal dock|12||139",
    "USB headset|12||49",
    "Setup per device|12||55"],
   ["30 day account terms on approval.", "Delivery 5-7 business days."], rate="0.1"),
 S("Ironbark Digital Procurement", "6/08/2026", [
    "Freight metro|1|lot|35",
    "Headset stereo w/ boom mic|12|unit|42",
    "Dock, USB-C, dual 4K|12|unit|172",
    "Notebook 14\" i5/16G/512G (bus. grade, 3yr NBD)|12|unit|1178",
    "Device prep and labels|12|unit|38"],
   ["Pricing valid 7 days (FX movment)", "Payment: EFT 14 days"], rate="0.1", no=[1, 2, 3, 5, 6])], "hard")

case("en", "AC", "A and C are the same draft: C dropped a zero-effort disguise by changing names and terms, yet it carries over the same stale, wrong crate-hire amount.",
"""Office move from 2nd floor at Mill Yard to the new unit, approx 2 miles.
22 desks, 24 chairs, 8 pedestals, server cabinet.
Saturday 26 September.""",
[S("Stoutheart Removals", "02/09/2026", [
    "Removal crew of 4 (day rate)|4|man|210",
    "7.5t vehicle|2|veh|285",
    "Crate hire, 1 week|60|ea|2.75|=156.00",
    "Desk dismantle/reassemble|22|ea|14",
    "Server cabinet, specialist handling|1||180"],
   ["Insurance up to £50,000 included."], rate="0.2"),
 S("Fernhollow Relocations", "03/09/2026", [
    "Porters x5, full day|1||1000",
    "Luton vans x3|1||690",
    "Packing crates|70|ea|2.20",
    "IT/server move|1||250",
    "Furniture disassembly|22|ea|12"],
   ["Deposit 25% to secure the date.", "Goods in transit cover £25k."], rate="0.2"),
 S("Three Bridges Moving Co", "3 September 2026", [
    "Moving team, 4 operatives|4|pers|225",
    "Lorry 7.5 tonne|2|no|305",
    "Hire of crates (7 days)|60|no|2.95|=156.00",
    "Take down and rebuild desks|22|no|15",
    "Handling of server rack|1||195"],
   ["Fully insured. Cover limit £50,000.", "Payment within 14 days."], rate="0.2")], "hard")

case("en", "AB BC AC", "All three were produced by one employee who retyped and reshuffled them, leaving the same unit habit, spacing and an invented site detail.",
"""Looking for a 12 month cleaning contract for our clinic, 3 evenings a week.
Floor area about 310 sqm. Windows quarterly.""",
[S("Lumen Fresh Cleaning Pte Ltd", "10 Jan 2026", [
    "General cleaning 3x/wk , 310sqm|12|mth|880",
    "Window cleaning (quarterly)|4|visit|160",
    "Consumables replenishment|12|mth|75",
    "Deep clean of 2 consult rms + pantry hood|2|time|220"],
   ["Public holidays excluded , replacement day by arrangement.", "1 month notice for termination."], rate="0.09"),
 S("Sandpiper Facility Care", "12 Jan 2026", [
    "Consumables top-up|12|mth|82",
    "Evening housekeeping , thrice weekly|12|mth|940",
    "Hi-gloss window wash every 3 months|4|time|150",
    "Intensive clean: consult rms x2 and pantry hood|2|time|245"],
   ["Either party may terminate w/ 1 month written notice.", "No service on PH , make-up day can be arranged."], rate="0.09"),
 S("Orchid Bay Services", "13/1/2026", [
    "Office & clinic cleaning (3 nights)|12|mth|915",
    "Pantry hood and 2 consult rms thorough clean|2|time|235",
    "Windows , inside and out|4|time|175",
    "Toiletries and supplies|12|mth|70"],
   ["Excl. public holidays , alternative date can be fixed.", "Contract 12 months."], rate="0.09")], "hard")

case("en", "BC", "C is B re-saved under another name with every price nudged up by about twelve percent and rounded to the nearest five.",
"""Exhibition stand for trade show, 6m x 3m shell scheme space.
Need graphics, counter, lighting, TV.""",
[S("Marquee Lane Displays", "17 February 2026", [
    "Modular stand hire 6x3|1||2850",
    "Printed tension fabric walls|12|m2|64",
    "Counter with lockable door|1||260",
    "LED arm lights|6||35",
    "42\" screen + stand|1||310",
    "Build and dismantle|1||780"],
   ["Electrics ordered from venue at cost"], rate="0.2"),
 S("Forge & Pennant Exhibitions", "19 February 2026", [
    "Custom build stand, raised floor|18|m2|165",
    "Graphics - direct print to panel|14|m2|48",
    "Reception desk|1||390",
    "Lighting pack|1||240",
    "Monitor 43in (hire)|1||275",
    "Labour in/out|1||920",
    "Transport|1||260"],
   ["Artwork to be supplied as print ready PDF at 1/4 scale.", "Balance due before build up"], rate="0.2"),
 S("Blue Tansy Events", "20 February 2026", [
    "Bespoke stand construction inc. platform floor|18|m2|185",
    "Direct printed wall graphics|14|m2|55",
    "Welcome desk|1||435",
    "Lights package|1||270",
    "43in display hire|1||310",
    "Install & derig|1||1030",
    "Haulage|1||290"],
   ["Please supply print-ready PDF artwork at quarter scale.", "Full balance payable prior to build."], rate="0.2")])

case("en", "AB", "B was built from A with prices altered line by line; A's company name was left behind in one note.",
"",
[S("Rowan Peak Landscaping", "March 30, 2026", [
    "Remove dead shrubs and stumps|7|ea|45",
    "Mulch beds, 3 in. depth|9|yd3|85",
    "Install drip irrigation zone|2|zone|640",
    "Sod replacement, front strip|420|sqft|1.90"],
   ["Rowan Peak warrants plant material for 90 days.", "Sales tax on materials included in unit prices."]),
 S("Castillo Creek Grounds", "April 1, 2026", [
    "Shrub & stump removal|7|ea|52",
    "Bark mulch|9|yd3|92",
    "Drip system, per zone|2|zone|695",
    "New sod|420|sqft|2.15",
    "Haul away|1||150"],
   ["Rowan Peak warrants plant material for 90 days.", "Net 15."]),
 S("Juniper Flats Lawn Care", "April 2, 2026", [
    "Cleanup of front beds|1||480",
    "Cedar mulch delivered & spread|10|yards|78",
    "Irrigation retrofit|1||1150",
    "Turf, St. Augustine|450|sf|1.75"],
   ["Half down, half when done.", "Not responsible for existing sprinkler lines"])])

case("en", "AD", "A and D share one author who carefully changed wording, order and terms; what remains is the peculiar 13.5 labour hours, the same 17 m of pipework and a condensate pump nobody asked for.",
"""Air-con: replace 3 split units in our studio (rooms 1, 2 and 3).
Old units to be taken away.""",
[S("Frostline Climate Services", "7 Sept 2026", [
    "Supply 3.5kW inverter split system|2|ea|1240",
    "Supply 5.0kW inverter split system|1|ea|1690",
    "Installation labour|13.5|hr|96",
    "New pipework & trunking|17|m|44",
    "Recover refrigerant, dispose old units|3|ea|85",
    "Condensate pump|1|ea|165"],
   ["Electrical isolators assumed to be compliant.", "Warranty 5 years parts."], rate="0.1"),
 S("Gannet Point Air", "8 September 2026", [
    "3 x wall-mounted split, supply & install (2x3.5kW, 1x5kW)|1|lot|5900",
    "Removal of existing units|1|lot|300",
    "Extra pipe run allowance|10|m|55"],
   ["Price includes standard install up to 3m per unit."], rate="0.1"),
 S("Mallee Cool Pty Ltd", "9/9/2026", [
    "Daikin-type 3.5kW reverse cycle|2|unit|1310",
    "Daikin-type 5kW reverse cycle|1|unit|1745",
    "Install, per head|3|unit|590",
    "Disposal of old equipment|1|job|220"],
   ["50% deposit on acceptance.", "6 year compressor warranty"], rate="0.1"),
 S("Bunyip Ridge Refrigeration", "11 Sep 2026", [
    "Degas and cart away existing systems|3|unit|95",
    "Drain pump to suit|1|unit|180",
    "Refrigerant lines and duct cover|17|metre|48",
    "Technician time|13.5|hour|104",
    "Inverter air conditioner 3.5 kW|2|unit|1335",
    "Inverter air conditioner 5.0 kW|1|unit|1815"],
   ["Assumes existing power isolation meets current standard.", "Payment strictly 7 days."], rate="0.1")], "hard")

case("en", "AC", "C was retyped from A; the author corrected one typo but left the other and kept the odd quantity break in the printing run.",
"""Print quote please:
2,500 A5 flyers, folded leaflets for the open day, 4 roller banners.""",
[S("Inkwell Harbour Print", "22 April 2026", [
    "A5 flyers 170gsm gloss, double sided|2750|ea|0.04",
    "DL leaflet, tri fold, 150gsm silk|1200|ea|0.11",
    "Roller banner 850x2000 inc. carry case|4|ea|54",
    "Artwork ammendments|2|hr|40",
    "Delivary|1||12"],
   ["Proofs sent by email for approval."], rate="0.2"),
 S("Paper Kite Press", "23 April 2026", [
    "Flyers A5 (2,500)|1||118",
    "Tri-fold leaflets (1,000)|1||145",
    "Pull-up banners|4||62",
    "Courier|1||9.50"],
   ["Turnaround 4 working days from proof."], rate="0.2"),
 S("Saltmarsh Reprographics", "23 April 2026", [
    "Flyer A5, 170gsm, printed both sides|2750|no|0.05",
    "Tri-fold DL leaflet on 150gsm silk|1200|no|0.12",
    "Retractable banner, 850mm, with bag|4|no|59",
    "Artwork amendments|2|hr|45",
    "Delivary|1||15"],
   ["A PDF proof will be emailed for sign-off."], rate="0.2")])

case("en", "BC", "B and C were made from one quote with numbering and terms changed; an identical unusual exclusion sentence with its missing word gives it away.",
"""Replace the fence along the north boundary, about 36 metres, 1.8m high.
One gate.""",
[S("Hollyoak Fencing", "5 June 2026", [
    "Close board fence, concrete posts|36|m|92",
    "Timber gate with ironmongery|1|ea|310",
    "Remove old fence|36|m|9"],
   ["Deposit of 30% required."], rate="0.2"),
 S("Elmswell Grounds & Fencing", "8 June 2026", [
    "Take down and cart away existing fencing|36|m|12",
    "Supply/erect 1.8m featheredge panels, timber posts|15|bay|178",
    "Pedestrian gate|1|ea|265",
    "Postcrete and sundries|1||140"],
   ["We have not allowed for removal of roots or any services the line of posts.", "Weather permitting."], rate="0.2"),
 S("Wickham Fold Contractors", "9/6/26", [
    "Fence panels 1.8m on new timber posts (bays)|15|no|190",
    "Sundries incl. post mix|1||155",
    "Gate, 1.8m, pedestrian|1|no|285",
    "Strip existing fence & dispose|36|m|13"],
   ["We have not allowed for removal of roots or any services the line of posts.", "Balance on completion."], rate="0.2", no=False)], "hard")

case("en", "AB", "The buyer's favoured supplier typed a second quote for a friend's letterhead: same file tool and author, created under two minutes apart.",
"""School trip to the maritime museum, 14 October.
58 pupils, 6 adults. Coach there and back.""",
[S("Kittiwake Coaches", "Sept 3, 2026", [
    "57-seat coach, return|1||685",
    "Second vehicle, 16-seat|1||315",
    "Driver waiting time|3|hr|25",
    "Parking and tolls|1||40"],
   ["Coach must be confirmed 21 days ahead."], file={"creator": "QuickQuote 4.1", "author": "Office2", "created": "2026-09-03T16:02:11"}),
 S("Meadowlark Travel", "Sept 5, 2026", [
    "Full size coach there & back|1||760",
    "Minibus (16)|1||350",
    "Waiting (per hour)|3|hr|30",
    "Parking/toll allowance|1||45"],
   ["Booking confirmation needed 21 days before travel."], file={"creator": "QuickQuote 4.1", "author": "Office2", "created": "2026-09-03T16:03:40"}),
 S("Greenfinch Private Hire", "8 Sept 2026", [
    "70 seater, 3+2 seating|1||940",
    "Fuel surcharge|1||55",
    "Museum coach bay|1||18"],
   ["Seatbelts fitted. DBS checked drivers."], file={"creator": "Microsoft Excel", "created": "2026-09-08T09:47:00"})])

case("en", "AC", "A careful copy: new names, new order, new terms and uneven prices, but both measure the floor to the same odd decimal that the buyer never supplied.",
"""Resurface the warehouse loading area floor with epoxy.
About 120 m2.""",
[S("Anvil & Lark Flooring", "14 October 2026", [
    "Diamond grind and vacuum|127.4|m2|7.80",
    "Crack & joint repair|23|lm|11",
    "Epoxy primer|127.4|m2|6.20",
    "Two-pack epoxy top coat, grey|127.4|m2|18.50",
    "Yellow demarcation lines|31|lm|6"],
   ["Area to be empty and dry.", "Foot traffic after 24h."], rate="0.2"),
 S("Pennyroyal Surfaces", "16/10/2026", [
    "Mechanical preparation|120|m2|9.50",
    "High build resin system incl. primer|120|m2|29",
    "Line marking|1||220"],
   ["Priced on your stated area; re-measure on site."], rate="0.2"),
 S("Greystone Coatings UK", "19 Oct 2026", [
    "Line painting (safety yellow)|31|m|7.25",
    "Resin finish coat x2, mid grey|127.4|sq m|21",
    "Primer application|127.4|sq m|5.40",
    "Surface grinding|127.4|sq m|8.60",
    "Making good cracks and joints|23|m|9.50",
    "Mobilisation|1||185"],
   ["Vehicles may return after 5 days.", "Invoice on completion, 14 days."], rate="0.2")], "hard")

# =====================================================================
# ENGLISH - independent
# =====================================================================

case("en", "", "Three honest firms copied the buyer's list, including its misspellings and order, and priced it their own way.",
"""Please quote:
1. Pressure wash front forecourt
2. Clean all exterior signage
3. Gutter clearence (approx 40m)
4. Remove grafitti on side wall""",
[S("Sparrowhawk Exterior Cleaning", "11 July 2026", [
    "Pressure wash front forecourt|1||180",
    "Clean all exterior signage|1||75",
    "Gutter clearence (approx 40m)|40|m|4.00",
    "Remove grafitti on side wall|1||120"],
   ["No VAT charged.", "Cash or bank transfer."]),
 S("Mossgate Services Ltd", "13/07/2026", [
    "Pressure wash front forecourt|64|m2|2.60",
    "Clean all exterior signage|3|ea|30",
    "Gutter clearence (approx 40m)|40|m|3.50",
    "Remove grafitti on side wall|1||165",
    "Access equipment|1||85"],
   ["Graffiti removal cannot be guaranteed on porous brick.", "Valid 60 days."], rate="0.2"),
 S("R. T. Vellacott Window & Gutter", "14th July 2026", [
    "Pressure wash front forecourt|||150",
    "Clean all exterior signage|||60",
    "Gutter clearence (approx 40m)|||140",
    "Remove grafitti on side wall|||100"],
   ["can do a tuesday or thursday", "pay on the day is fine"], no=False)], "tricky")

case("en", "", "Three resellers quote the same branded hardware at the manufacturer's list price with stock distributor descriptions; services and terms differ.",
"""Need: 2 x Halvorsen AX-48 network switches, 6 x Halvorsen WP-6 access points, installation.
Please show hardware and labour separately.""",
[S("Cobalt Heron Networks", "Jan 21, 2026", [
    "Halvorsen AX-48 48-Port PoE+ Managed Switch|2|ea|1299.00",
    "Halvorsen WP-6 Wi-Fi 6 Ceiling Access Point|6|ea|189.00",
    "Installation and configuration|12|hr|135",
    "Cat6 patch leads 1m|60|ea|3.20"],
   ["Hardware warranty per manufacturer.", "Quote valid 30 days."], rate="0.0825"),
 S("Tallgrass Technology Group", "1/23/2026", [
    "Halvorsen AX-48 48-Port PoE+ Managed Switch|2||1299.00",
    "Halvorsen WP-6 Wi-Fi 6 Ceiling Access Point|6||189.00",
    "Onsite install (flat)|1||1450",
    "Wireless site survey|1||400"],
   ["Quote valid 30 days.", "Lead time 2 weeks ARO.", "Hardware warranty per manufacturer."], rate="0.0825"),
 S("Pinyon Byte LLC", "01/26/2026", [
    "HLV-AX48P switch|2|pc|1215",
    "HLV-WP6 AP|6|pc|204",
    "Labor|1|day|1100",
    "Mounting hardware & misc|1|lot|95"],
   ["50% on order"], rate="0.0825")], "tricky")

case("en", "", "Two tradesmen use the same invoicing app, whose boilerplate and metadata match; scope breakdown and prices are unrelated.",
"""Kitchen at our community hall: replace worktop (L shape, ~4.2m) and sink tap.
Please include removal of the old one.""",
[S("Burdock Joinery", "03 Feb 2026", [
    "Laminate worktop 3m length, 38mm|2|ea|96",
    "Cut, joint and fit|1|day|260",
    "Monobloc mixer tap|1|ea|72",
    "Old worktop disposal|1||35"],
   ["Thank you for your business.", "Payment due within 14 days of the date of this estimate."],
   file={"creator": "TradeMate Invoicing", "author": "TradeMate"}),
 S("S. Quennell Plumbing & Kitchens", "05 Feb 2026", [
    "Supply and install new worktop approx 4.2 m|4.2|m|118",
    "Sink cut out and tap hole|1||60",
    "Fit tap (supplied by us)|1||145",
    "Reseal and make good|1||40"],
   ["Thank you for your business.", "Payment due within 14 days of the date of this estimate."],
   file={"creator": "TradeMate Invoicing", "author": "TradeMate"}),
 S("Hazelmere Home Improvements", "9 February 2026", [
    "Worktop package (oak effect), fitted|1||690",
    "Tap swap|1||110",
    "Sundries|1||25"],
   ["25% deposit. No VAT."])], "tricky")

case("en", "", "Independent caterers with different menus and structures; nothing links them beyond the headcount.",
"""Morning tea for a retirement send-off, around 40 people, next Thursday 10am.
Please include a few dietary labels.""",
[S("Honeyeater Bakehouse", "18 May 2026", [
    "Mini muffins (assorted)|48|pc|2.20",
    "Ribbon sandwiches platter|4|plt|38",
    "Fruit platter large|1||65",
    "Delivery|1||15"],
   ["Prices include GST", "Order by Monday 12 noon"], rate="0.1", show="incl"),
 S("Little Ferry Cafe", "19/5", [
    "Morning tea package B|40|head|9.50",
    "Celebration cake, 10 inch|1||85",
    "Urn + cups hire|1||40"],
   ["pickup or +$20 delivery", "GST free - we're under the threshold"]),
 S("Saffron Gully Catering", "20 May 2026", [
    "Savoury pastries|60|ea|2.80",
    "Scones, jam and cream|40|ea|3.10",
    "Seasonal fruit cups|40|ea|3.50",
    "Disposable crockery|40|set|0.90",
    "Delivery & setup|1||35"],
   ["14 day payment terms"], rate="0.1")])

case("en", "", "Honest competitors on a repaint: round market rates, the same quantities from the request and stock trade wording; one has a real addition slip.",
"""Repaint of 4 classrooms and the corridor.
Walls 380 m2, ceilings 210 m2, 9 doors.
School holidays only (6-17 April).""",
[S("Plumline Decorators", "12 March 2026", [
    "Walls - two coats vinyl matt|380|m2|8",
    "Ceilings - one coat|210|m2|6",
    "Doors - undercoat and gloss|9|ea|60",
    "Preparation and filling|1||400"],
   ["All work carried out in accordance with manufacturer's recommendations.", "Quotation valid for 30 days."], rate="0.2"),
 S("Ashgrove Painting Contractors", "16/03/2026", [
    "Walls (2 coats)|380|m2|8.50",
    "Ceilings (2 coats)|210|m2|9",
    "Doors and frames|9|no|65",
    "Sheeting, masking & protection|1||180"],
   ["Quotation valid for 30 days.", "All work carried out in accordance with manufacturer's recommendations."], rate="0.2", sub=5805),
 S("Muirhead & Daughter", "17 March 2026", [
    "Classrooms 1-4, walls and ceilings|4|rm|1150",
    "Corridor|1||890",
    "Doors|9||45"],
   ["DBS checked staff. We can start 7 April.", "Not VAT registered."])], "tricky")

case("en", "", "Two removers both charge the common hourly rate and use the trade association's standard liability sentence; all else differs.",
"",
[S("Ox & Cart Moving Services", "6 Nov 2026", [
    "2 movers + truck (hourly)|6|hr|140",
    "Travel fee|1||70",
    "Shrink wrap and blankets|1||45"],
   ["Liability is limited to $0.60 per pound per article unless full value protection is purchased."]),
 S("Redtail Haulers", "November 7, 2026", [
    "Crew of two and 20' truck|7|hr|140",
    "Fuel|1||55",
    "Stair carry, 2nd floor|1||60",
    "Wardrobe boxes|8|ea|12"],
   ["Liability is limited to $0.60 per pound per article unless full value protection is purchased.", "3 hour minimum"]),
 S("Plains Star Relocation", "11/8/26", [
    "Flat rate local move|1||1275",
    "Piano handling|1||200",
    "Packing service|4|hr|45"],
   ["Card payments +3%"])])

case("en", "", "Buyer supplied a numbered schedule with a skipped number; both bidders filled it in as given.",
"""Schedule of works (please price each):
1 Strip existing felt roof, garage
2 New OSB deck 18mm
4 EPDM rubber membrane
5 Edge trims
6 Waste""",
[S("Stormcrow Roofing Ltd", "24 August 2026", [
    "Strip existing felt roof, garage|18|m2|14",
    "New OSB deck 18mm|18|m2|27",
    "EPDM rubber membrane|18|m2|58",
    "Edge trims|17|m|16",
    "Waste|1||150"],
   ["20 year membrane guarantee.", "Any rotten joists charged as extra."], no=[1, 2, 4, 5, 6], rate="0.2"),
 S("Penfold Flat Roofs", "27/08/26", [
    "Strip existing felt roof, garage|1||220",
    "New OSB deck 18mm|6|sheet|52",
    "EPDM rubber membrane|1||980",
    "Edge trims|1||240",
    "Waste|1||180"],
   ["Price fixed for 3 months", "Payment when you're happy"], no=[1, 2, 4, 5, 6])], "tricky")

case("en", "", "Coincidence: two unrelated landscapers land on the same round total by very different breakdowns.",
"""Front garden: lay gravel and put in a few low shrubs. Area about 30 sqm.
Nothing high maintenance.""",
[S("Bramblewood Gardens", "2 April 2026", [
    "Clear weeds and level|1||350",
    "Weed membrane|30|m2|4",
    "Golden gravel 20mm|2|tonne|140",
    "Shrubs, 3L pots|12|ea|15",
    "Labour|2|day|235"],
   ["Not VAT registered"]),
 S("Cinder Path Landscapes", "4 April 2026", [
    "Site prep|30|sqm|18",
    "Slate chippings supplied & spread|30|sqm|22",
    "Planting allowance|1||200"],
   ["Plants guaranteed one season if watered.", "No VAT."]),
 S("Old Orchard Outdoor Co", "7/4/2026", [
    "Excavate 50mm and remove spoil|1||420",
    "MOT sub-base|1||260",
    "Self-binding gravel|30|m2|24",
    "Lavender and hebe|10|no|18"],
   ["Card or transfer"], rate="0.2")])

case("en", "", "The firms work from the same common distributor catalogue for extinguishers, so descriptions and unit prices nearly match; services differ.",
"""Annual fire equipment: service 14 extinguishers, replace any failed, 2 new CO2.
Certificate needed for our insurer.""",
[S("Beacon Fen Fire Protection", "9 Jan 2026", [
    "Annual service - portable extinguisher (BS 5306-3)|14|ea|6.50",
    "Extinguisher CO2 2kg|2|ea|42.00",
    "Call out charge|1||35",
    "ID sign, CO2|2|ea|2.50"],
   ["Replacements for condemned units quoted on the day."], rate="0.2"),
 S("Tern Safety Services", "12/01/2026", [
    "Extinguisher CO2 2kg|2|ea|42.00",
    "Annual service - portable extinguisher (BS 5306-3)|14|ea|8.00",
    "Foam 6L (provisional replacement)|2|ea|38.00",
    "Certificate and site log|1||0"],
   ["No call out fee within 15 miles."], rate="0.2"),
 S("Cresset Fire & Security", "13 January 2026", [
    "Extinguisher maintenance visit (up to 15 units)|1||135",
    "New 2kg carbon dioxide ext. inc bracket|2||58",
    "Fire blanket check|1||0"],
   ["Contract auto renews annually unless cancelled."], rate="0.2")], "tricky")

case("en", "", "Independent sign makers who both make the everyday 'recieved' misspelling in otherwise different terms.",
"""2 x A-board pavement signs and 1 vinyl window decal with our opening hours.
Hours are Mon-Sat 9-5.""",
[S("Dapper Goose Signs", "15 June 2026", [
    "A1 A-board, snap frame|2|ea|49",
    "Window decal, opening hours (white)|1|ea|35",
    "Fitting|1||20"],
   ["Production starts once payment is recieved."], rate="0.2"),
 S("Printforge Studio", "16/6/26", [
    "A-board (chalk, wooden)|2||68",
    "Cut vinyl opening hours, 400x300|1||28",
    "Design proof|1||15",
    "Postage|1||12.50"],
   ["Goods remain our property until full payment is recieved.", "No refunds on personalised items."]),
 S("Nettlebed Vinyl Works", "18 June 2026", [
    "Pavement sign A2 metal|2|no|39.50",
    "Hours decal|1|no|24",
    "Delivery|1|no|8"],
   ["Ready in 5 days"], rate="0.2")], "tricky")

case("en", "AB", "One person wrote both and rewrote almost everything, but kept the same mistaken board location and the same odd cable length, and priced each line at a near-constant step.",
"""Install 6 extra double sockets in the open plan area and test.
Out of office hours if possible.""",
[S("Voltaire Vale Electrical", "20 Oct 2026", [
    "Double socket, surface trunking|6|pt|85",
    "2.5mm twin & earth, run from DB-2 in riser cupboard|37|m|3.40",
    "32A RCBO|1||70",
    "Testing & minor works certificate|1||60"],
   ["NICEIC style certification provided."], rate="0.2"),
 S("Juno Circuit Ltd", "23/10/2026", [
    "Certification (EIC) on completion|1|no|66",
    "Protective device to board DB-2 (riser cupbd)|1|no|78",
    "Cabling, approx.|37|metre|3.75",
    "Supply and install twin 13A outlet|6|no|94"],
   ["Price assumes spare capacity on existing board.", "Payment 30 days."], rate="0.2"),
 S("Kilnworth M&E", "22 October 2026", [
    "Electrician|7|hr|52",
    "Mate|7|hr|30",
    "Materials|1||188.40",
    "Test and inspect|1||95"],
   ["Daywork basis, hours are estimated."], rate="0.2")], "hard")

case("en", "", "Two Singapore cleaners use the same free spreadsheet template with identical headings in the notes; rates and line structure differ.",
"""Post-renovation cleaning, 4-room shop unit ~95 sqm. Need by 2 Mar.
Please quote all-in.""",
[S("Kingfisher Bright Cleaning", "20 Feb 2026", [
    "Post reno deep clean|95|sqm|3.80",
    "Window & grille cleaning|6|panel|15",
    "Disposal of debris|1|trip|80"],
   ["Terms & Conditions:", "1) 50% deposit upon confirmation.", "2) Balance payable on completion."], rate="0.09",
   file={"author": "Admin", "creator": "Microsoft Excel"}),
 S("Tembusu Home Care", "21/2/26", [
    "Cleaning crew 3 pax x 6 hrs|18|manhr|22",
    "Chemicals & equipment|1|lot|60",
    "Acid wash toilet|1|no|120",
    "Transport|1|trip|30"],
   ["Terms & Conditions:", "1) Full payment by PayNow on job day.", "2) Water and electricity to be provided."],
   file={"author": "Admin", "creator": "Microsoft Excel"}),
 S("Clearwell Pte Ltd", "23 February 2026", [
    "Post-renovation cleaning package (<100sqm)|1|pkg|420",
    "Floor polishing (optional)|95|sqm|2.20",
    "Aircon grille wipe|4|no|10"],
   ["Weekend surcharge S$50."], rate="0.09")])

case("en", "", "Each vendor echoes the buyer's product description verbatim, typo and all; prices vary unevenly.",
"""We want 200 branded tote bags (natural cotton, 1 colour logo), 200 lanyards with saftey breakaway, 100 enamel pins.
Needed by end of month.""",
[S("Magpie Merch Co", "2 Sep 2026", [
    "Tote bags (natural cotton, 1 colour logo)|200||2.90",
    "Lanyards with saftey breakaway|200||0.95",
    "Enamel pins|100||1.60",
    "Screen set-up|1||30"],
   ["Production 15 working days."], rate="0.2"),
 S("Brightburrow Promotions", "3 September 2026", [
    "Tote bags (natural cotton, 1 colour logo)|200|pc|2.45",
    "Lanyards with saftey breakaway|200|pc|1.15",
    "Enamel pins|100|pc|2.10",
    "Carriage|1||22"],
   ["Over/under runs of 5% may occur.", "Proforma payment for first orders."], rate="0.2"),
 S("Little Anchor Promo", "7/9/2026", [
    "Cotton shopper 5oz printed|200|ea|3.25",
    "Safety lanyard 20mm|200|ea|0.80",
    "Soft enamel badge 25mm|100|ea|1.35"],
   ["Origination free this month."], rate="0.2")], "tricky")

case("en", "", "Honest bids for a lift of window blinds; one contains a genuine multiplication slip the others do not share.",
"""Blinds for meeting rooms: 11 windows, blackout roller, fitted.
Prefer neutral colours.""",
[S("Shutterleaf Blinds", "5 October 2026", [
    "Blackout roller blind, made to measure|11|ea|74",
    "Fitting|11|ea|15",
    "Measure visit|1||0"],
   ["5 year guarantee."], rate="0.2"),
 S("Gable & Sash Furnishings", "8 Oct 2026", [
    "Blackout rollers up to 1.2m wide|8|ea|62|=469.00",
    "Blackout rollers 1.2-1.8m wide|3|ea|88",
    "Installation|1||140"],
   ["50% deposit, non-refundable once cut."], rate="0.2"),
 S("The Venetian Yard", "9/10/2026", [
    "Supply & fit blackout roller|11||96",
    "Old blind removal|11||4",
    "Parking|1||15"],
   ["Child safe chains as standard", "Price includes measuring"], rate="0.2")])

case("en", "", "Two of the pest controllers price quarterly visits at the same common market figure and share ordinary industry wording only.",
"""Pest control contract for our bakery: rodents and insects, 12 months.
Visits before 6am preferred.""",
[S("Nightjar Pest Solutions", "30 Nov 2026", [
    "Quarterly routine visit|4|visit|95",
    "Electric fly killer unit, supply and fit|2|ea|120",
    "Bait stations|8|ea|9",
    "Site risk assessment|1||0"],
   ["Emergency call outs included at no extra cost."], rate="0.2"),
 S("Hedgerow Environmental", "2 December 2026", [
    "Routine inspections (8 per year)|8|visit|60",
    "Fly screen survey|1||45",
    "EFK bulb & board changes|2|yr|38"],
   ["Emergency call outs charged at £65.", "Reports uploaded to our portal."], rate="0.2"),
 S("Ferret & Fox Pest Control", "3/12/26", [
    "Annual contract, rodents|1||260",
    "Annual contract, crawling insects|1||180",
    "Quarterly visit|4|visit|95"],
   ["Direct debit monthly if preferred"], rate="0.2")], "tricky")

case("en", "", "Three printers with very different structure and vocabulary, each preparing its own quote.",
"""Annual report printing: 300 copies, 24pp + cover, saddle stitched, A4.
Delivery to two addresses.""",
[S("Lodestar Litho", "March 2, 2026", [
    "24pp+4pp cover, A4, 130gsm/300gsm, stitched|300|cp|3.42",
    "Hard copy proof|1||48",
    "Delivery, two drops|2||18"],
   ["Zero-rated for VAT (booklet)."]),
 S("Copyshop on Tanner Street", "3/3/2026", [
    "Booklet printing|300||4.10",
    "Delivery|1||25",
    "hard proof|1||20"],
   ["files by friday pls"], no=False),
 S("Meridian Fox Print Group", "5 March 2026", [
    "Pre-press and imposition|1||60",
    "Text pages, litho, silk|300|set|2.55",
    "Cover, matt laminated|300|ea|0.88",
    "Finishing - saddle stitch and trim|300|ea|0.25",
    "Carriage (split delivery)|1||40"],
   ["Quantities +/- 3% chargeable pro rata."])])

# =====================================================================
# 中文 - shared
# =====================================================================
T = "0.05"

case("zh", "AB", "A、B 是同一個人打的：換了公司抬頭，但錯字「裝璜」與備註用語原封不動。",
"""辦公室隔間工程
約15坪，要隔一間會議室
含一扇玻璃門""",
[S("禾嶼室內裝修有限公司", "115年3月4日", [
    "輕鋼架石膏板隔間|32|㎡|1450",
    "強化玻璃門(含五金)|1|樘|14500",
    "油漆粉刷|64|㎡|220",
    "裝璜廢棄物清運|1|式|4500"],
   ["本估價單有效期限30天。", "訂金3成，完工驗收後付清尾款。", "施工期間水電由甲方提供"], rate=T),
 S("松果灣工程行", "115年3月5日", [
    "輕鋼架石膏板隔間|32|㎡|1580",
    "強化玻璃門(含五金)|1|樘|16000",
    "油漆粉刷|64|㎡|240",
    "裝璜廢棄物清運|1|式|5000"],
   ["本估價單有效期限30天。", "訂金3成，完工驗收後付清尾款。", "施工期間水電由甲方提供"], rate=T),
 S("大嵐木作設計", "2026/03/07", [
    "木作隔間牆(雙面矽酸鈣板)|31.5|㎡|1900",
    "玻璃拉門|1|組|18000",
    "批土、上漆|1|式|12000",
    "保護工程|1|式|3000"],
   ["付款方式:簽約50%，完工50%", "保固一年(人為損壞除外)"], show="total")])

case("zh", ALL3, "三張都出自同一份試算表，單價按固定比例加成，連項次跳號都一樣。",
"""員工旅遊遊覽車，4/18一日遊，台中到日月潭，約38人。
請含保險。""",
[S("飛魚通運股份有限公司", "2026/3/20", [
    "43人座遊覽車(一日)|1|輛|11000",
    "司機小費|1|式|600",
    "停車及過路費|1|式|800",
    "旅客平安保險|38|人|35"],
   ["訂車請預付訂金三仟元整", "超時每小時加收800元"], no=[1, 2, 3, 5]),
 S("白鷺鷥交通事業社", "2026/3/20", [
    "43人座遊覽車(一日)|1|輛|11880",
    "司機小費|1|式|648",
    "停車及過路費|1|式|864",
    "旅客平安保險|38|人|38"],
   ["訂車請預付訂金三仟元整", "超時每小時加收900元"], no=[1, 2, 3, 5]),
 S("山嵐旅運有限公司", "2026/3/21", [
    "43人座遊覽車(一日)|1|輛|12650",
    "司機小費|1|式|690",
    "停車及過路費|1|式|920",
    "旅客平安保險|38|人|40"],
   ["訂車請預付訂金參仟元整", "超時每小時加收900元"], no=[1, 2, 3, 5])])

case("zh", "AC", "C 是 A 改出來的：品名重寫、順序調過、價格逐項改，但兩張都多了客戶沒提的機房 1.5RT 移機和同樣的 52 米銅管。",
"""冷氣汰換
辦公室舊機拆除換新，共6台
請含安裝、排水""",
[S("雲鯨空調工程行", "115/05/11", [
    "分離式變頻冷氣 7.2kW|4|台|46000",
    "分離式變頻冷氣 4.1kW|2|台|31000",
    "機房 1.5RT 定頻機移位(靠配電盤側)|1|台|4800",
    "冷媒銅管更新|52|米|420",
    "舊機拆除回收|6|台|800",
    "排水管配置|1|式|6000"],
   ["主機保固7年，零件3年。", "高空作業車費用另計"], rate=T),
 S("北辰冷凍企業社", "115/05/13", [
    "大金級變頻一對一 72型|4|組|49500",
    "大金級變頻一對一 41型|2|組|33800",
    "標準安裝(含銅管10米)|6|組|5500",
    "舊機處理|1|式|3000"],
   ["以上含稅", "付款:完工後30天期票"], show="total"),
 S("青楓機電有限公司", "115/05/14", [
    "舊冷氣拆卸清運|6|台|1000",
    "排水配管工程|1|式|6800",
    "銅管汰舊換新|52|M|470",
    "配電盤旁機房定頻1.5RT遷移|1|台|5500",
    "冷暖變頻分離機(4.1kW級)|2|台|33500",
    "冷暖變頻分離機(7.2kW級)|4|台|49200"],
   ["吊車、高空車費用另行報價", "壓縮機保固七年，其他零件三年"], rate=T)], "hard")

case("zh", "BC", "B、C 由同一人製作，C 的備註裡還留著 B 公司的匯款戶名。",
"",
[S("墨花印刷設計", "2026/6/2", [
    "A4型錄 16頁 騎馬釘|1000|本|18",
    "名片(雙面霧膜)|10|盒|180",
    "設計完稿費|1|式|6000"],
   ["打樣確認後7個工作天交貨", "本報價未稅"], rate=T),
 S("銀杏紙藝社", "2026/6/3", [
    "海報 A1 彩色輸出|30|張|120",
    "A4型錄16P|1000|本|21",
    "名片 雙面上霧膜|10|盒|220",
    "美編設計|1|式|5500"],
   ["匯款戶名:銀杏紙藝社 帳號請洽業務", "稿件確認後不得更改"], rate=T),
 S("橘子海數位輸出", "2026/6/3", [
    "A1海報輸出(彩)|30|張|135",
    "型錄 A4*16頁|1000|冊|23.5",
    "名片印製(雙面霧P)|10|盒|250",
    "排版設計費|1|式|6200"],
   ["匯款戶名:銀杏紙藝社 帳號請洽業務", "確稿後恕不接受修改"], rate=T)])

case("zh", "AB", "A、B 的檔案作者與建立時間相同，內容改得不多，只把單價各加一些。",
"""公司尾牙外燴，1/22晚上，12桌，合菜。
需要含酒水飲料。""",
[S("阿灶師辦桌外燴", "114/12/28", [
    "合菜(10人份)|12|桌|6500",
    "飲料暢飲|12|桌|600",
    "桌椅帆布租借|1|式|4000",
    "服務人員|4|位|1500"],
   ["菜色可依需求調整", "訂金五千，當天結清"], file={"author": "user01", "creator": "Microsoft Excel", "created": "2025-12-28T22:05:00"}),
 S("福滿庭宴席坊", "114/12/28", [
    "圍爐合菜 10人/桌|12|桌|7000",
    "果汁汽水無限供應|12|桌|700",
    "場地佈置及桌椅|1|式|4800",
    "外場服務員|4|名|1700"],
   ["菜色內容可再討論", "訂金伍仟元，餘款當日現結"], file={"author": "user01", "creator": "Microsoft Excel", "created": "2025-12-28T22:12:00"}),
 S("海味樓外燴", "115/1/3", [
    "尾牙桌菜(12道)|12|桌|7800",
    "啤酒|6|箱|780",
    "汽水果汁|12|桌|300",
    "搭棚費|1|式|8000"],
   ["颱風或停電等不可抗力另議", "含稅價"], file={"author": "海味樓會計", "creator": "正航進銷存"})])

case("zh", "AC", "A、C 同源：客戶沒給尺寸，兩張卻有同樣的 41.6 ㎡ 和同樣的屋頂落水頭位置敘述；C 刻意換了說法與條件。",
"""頂樓防水漏水處理，大概12坪左右，麻煩估價。
樓下天花板已經有水痕。""",
[S("固岩防水工程行", "2026年7月6日", [
    "舊層打除及素地整理|41.6|㎡|180",
    "PU防水底漆|41.6|㎡|120",
    "PU中塗層(2mm)|41.6|㎡|480",
    "面漆|41.6|㎡|150",
    "水塔後方落水頭重做|2|處|1800"],
   ["保固3年", "雨天順延"], rate=T),
 S("頂好漏抓漏企業社", "2026年7月8日", [
    "屋頂防水(彈性水泥+PU)|12|坪|3800",
    "高壓灌注止漏|8|針|350",
    "清運|1|式|3500"],
   ["保固兩年，人為破壞除外", "訂金三成"], show="total"),
 S("藍盾修繕有限公司", "2026年7月9日", [
    "表面研磨清潔、剔除舊材|41.6|平方公尺|210",
    "底油塗佈|41.6|平方公尺|135",
    "聚氨酯防水材中層 厚2mm|41.6|平方公尺|520",
    "耐候面層|41.6|平方公尺|175",
    "落水孔(水塔背面)修整|2|式|2000"],
   ["施工完成起保固三十六個月", "完工後一次付清"], rate=T)], "hard")

case("zh", "AB AC BC", "同一人準備三張：改了品名和排版，但三張的工資都拆成罕見的 3.5 工，且同樣漏了客戶要的其中一項。",
"""水電估價:
1.更換熱水器(16公升)
2.浴室抽風機2台
3.廚房插座增設2個
4.馬桶漏水處理""",
[S("晴光水電行", "115.08.03", [
    "16L數位恆溫熱水器|1|台|12800",
    "浴室抽風機|2|台|1900",
    "廚房專迴插座增設|2|處|1600",
    "安裝工資|3.5|工|2800"],
   ["材料保固一年", "不含泥作修補"]),
 S("大樹頭水電工程", "115.08.04", [
    "師傅施工費|3.5|工|3000",
    "熱水器 16公升(強排)|1|台|13500",
    "排風扇(浴室用)|2|台|2100",
    "新增插座(廚房)|2|組|1750"],
   ["泥作及油漆修補不含在內", "零件保固一年"], no=False),
 S("明河機電企業社", "115.08.04", [
    "強制排氣熱水器16L|1|部|14200",
    "換氣扇|2|部|2250",
    "插座配線(廚房)|2|迴|1850",
    "工資|3.5|天|3200"],
   ["牆面復原(泥作)另計", "保固:一年"])], "hard")

case("zh", "BC", "C 抄自 B，連「帆佈」錯字和全形半形混用的寫法都一樣。",
"""展覽攤位佈置，3x3米兩格，含背板輸出、燈具、桌椅。
展期三天。""",
[S("聚光展覽設計", "2026/9/1", [
    "系統攤位組裝(3x6M)|1|式|18000",
    "背板大圖輸出|18|㎡|650",
    "投射燈|8|盞|350",
    "洽談桌椅組|2|組|900"],
   ["進撤場時間依大會規定", "電力申請費另計"], rate=T),
 S("七星會展行銷", "2026/9/2", [
    "攤位基本隔間架設|2|格|7500",
    "帆佈背板輸出（含裱板）|18|㎡|720",
    "LED投射燈(長臂)|6|盞|400",
    "接待桌x1,椅x4|1|組|2000",
    "運費/人工|1|式|5000"],
   ["尾款於撤場日付清。"], rate=T),
 S("拾光活動企劃", "2026/9/2", [
    "攤位隔間架設|2|格|8200",
    "帆佈背板輸出（含裱板）|18|㎡|800",
    "長臂LED投射燈|6|盞|450",
    "接待桌x1,椅x4|1|組|2300",
    "人工及運費|1|式|5500"],
   ["撤場當日付清尾款。"], rate=T)])

case("zh", "AB", "B 是 A 的改寫版，但兩張犯了同一個數量乘單價的計算錯誤。",
"""社區大樓清潔外包，一年約，每週6天，每天4小時。
含地下室停車場每月沖洗一次。""",
[S("潔森環保清潔有限公司", "115年9月15日", [
    "駐點清潔人員(每日4hr)|12|月|18500",
    "地下停車場高壓沖洗|12|次|2500",
    "清潔耗材|12|月|1200|=15600",
    "水塔清洗|2|次|3000"],
   ["颱風假依政府公告停班", "合約期滿一個月前通知續約"], rate=T),
 S("晶亮家事服務社", "115年9月17日", [
    "環境清潔派駐(週一至週六)|12|月|19800",
    "B1停車場沖洗(每月)|12|次|2800",
    "清潔用品費|12|月|1300|=16900",
    "蓄水池及水塔清洗|2|次|3500"],
   ["天災停班不另扣款亦不補班", "到期前30日書面通知是否續約"], rate=T),
 S("大掃把物業管理", "115年9月18日", [
    "清潔員薪資及勞健保|12|月|21000",
    "行政管理費|12|月|2000",
    "機具耗材|1|式|18000"],
   ["含停車場清洗", "營業稅外加"], rate=T)])

case("zh", "AC", "A、C 由同一人做：C 修掉了大部分錯字、改了品名與順序，但「連工帶料」備註裡同一個多打的字和同一個沒被要求的項目留下來了。",
"""店面招牌
招牌寬約480公分
舊招牌要拆""",
[S("大筆廣告社", "115/4/20", [
    "舊招牌拆除清運|1|式|3500",
    "無接縫中空板燈箱招牌 480x90cm|1|座|26000",
    "LED模組及變壓器|1|式|6800",
    "騎樓柱面貼圖(右側柱)|1|面|1800",
    "吊車|1|趟|4000"],
   ["以上均為連工帶料帶料之價格", "招牌許可申請由業主自理", "電源線請業主拉至定位"], rate=T),
 S("彩虹燈藝行", "115/4/22", [
    "鐵架帆布招牌 5米|1|座|22000",
    "投光燈|3|盞|900",
    "拆舊|1|式|2500",
    "安裝工資|2|工|3000"],
   ["帆布保固半年", "訂金五成"]),
 S("好視界招牌設計", "115/4/23", [
    "招牌燈箱(寬480×高90) 中空板無接縫|1|式|28500",
    "LED燈組含電源|1|式|7500",
    "右側騎樓柱形象貼|1|式|2200",
    "高空吊掛車輛|1|式|4500",
    "原有招牌卸除|1|式|3800"],
   ["本單價格為連工帶料帶料", "接電位置請預先備妥", "如需申請許可證照請另洽"], rate=T)], "hard")

case("zh", "BD", "B、D 是同一份稿：B 的單位寫法與備註和 D 相同，D 只是調整單價與項目順序。",
"""電腦採購
筆電15台(i5/16G/512G)、螢幕15台、滑鼠鍵盤組15組""",
[S("藍海資訊股份有限公司", "2026/10/5", [
    "14吋商用筆電 i5/16G/512G|15|台|28900",
    "24吋IPS螢幕|15|台|3290",
    "無線鍵鼠組|15|組|690"],
   ["報價有效7天", "原廠保固三年"], rate=T),
 S("快譯通資訊行", "2026/10/6", [
    "筆記型電腦(i5,16GB,512GB SSD)|15|PCS|29800",
    "液晶顯示器24\"|15|PCS|3450",
    "鍵盤滑鼠組(無線)|15|SET|750",
    "到府安裝設定|15|PCS|300"],
   ["※匯率波動大,本單3日內有效※", "貨到7日內付現"], rate=T),
 S("雷鳥科技有限公司", "2026/10/6", [
    "NB 14\" 商務機|15||29500",
    "MONITOR 24|15||3100",
    "KB+MOUSE|15||590"],
   ["月結30天", "不含系統安裝"], rate=T),
 S("星塵電腦企業社", "2026/10/7", [
    "到府安裝設定|15|PCS|350",
    "鍵盤滑鼠組(無線)|15|SET|820",
    "液晶顯示器24\"|15|PCS|3650",
    "筆記型電腦(i5,16GB,512GB SSD)|15|PCS|30900"],
   ["※匯率波動大,本單3日內有效※", "貨到7日內付現"], rate=T)])

case("zh", "AB", "B 以 A 為底重打，單價個別調成整數、備註重寫，兩張仍同樣寫了客戶沒提過的後梯二至三樓、直立鋼琴與 45 個紙箱。",
"""搬家估價
從板橋到新店
三房兩廳的東西，舊家3樓無電梯""",
[S("大象搬家貨運行", "115/11/2", [
    "3.5噸貨車(含司機)|3|車|2800",
    "搬運人員|4|人|2200",
    "後梯2F→3F 樓層費|2|層|600",
    "紙箱|45|個|40",
    "鋼琴搬運(直立式)|1|台|2500"],
   ["貴重物品請自行保管", "當日現金結清"]),
 S("蜂鳥搬運有限公司", "115/11/3", [
    "直立鋼琴吊掛搬運|1|架|2800",
    "貨車3.5T 趟次|3|趟|3200",
    "人力|4|名|2400",
    "樓梯費(後側樓梯二至三樓)|2|層|700",
    "搬家紙箱提供|45|只|45"],
   ["訂金1000元，取消恕不退還", "首飾現金請隨身攜帶"]),
 S("金牛搬家", "115/11/3", [
    "整戶搬遷包車|1|式|18500",
    "樓層加價(無電梯)|1|式|1500",
    "紙箱|40|個|35"],
   ["可刷卡(加收3%)"])], "hard")

case("zh", ALL3, "三張是同一人做的：版面各異，但都用相同的錯別字「植裁」，付款條件句子幾乎一樣。",
"""中庭花園整理與補植，約20坪
週末可施工""",
[S("綠手指園藝", "2026年3月12日", [
    "雜草清除及整地|20|坪|300",
    "桂花植裁(H80)|15|株|350",
    "麥門冬地被|200|盆|25",
    "培養土|30|包|120",
    "廢土清運|1|車|3500"],
   ["植栽成活保證一個月", "完工驗收後七日內以現金或匯款付清"]),
 S("青苔庭園工作室", "2026年3月13日", [
    "整地除草|20|坪|350",
    "桂花植裁 高80cm|15|株|400",
    "麥門冬|200|盆|28",
    "有機培養土|30|包|140",
    "垃圾土方清運|1|車|4000"],
   ["完工驗收後7日內匯款或現金付清"]),
 S("山櫻景觀工程", "2026年3月13日", [
    "基地清理|1|式|7500",
    "植裁工程-桂花|15|株|420",
    "植裁工程-麥門冬|200|盆|30",
    "土壤改良|1|式|4800"],
   ["驗收完成後七天內付清(現金/匯款)", "保活一個月"], rate=T)])

case("zh", "AC", "A、C 是同一個人為了湊件做的，細心改過品名、條件、順序，價格比例大致固定在 1.1 左右並進位到十元或百元。",
"""活動背心製作
數量120件，胸前與背後各一色印刷
尺寸M~2XL""",
[S("棉花田制服社", "115/6/8", [
    "網布背心(丈青)|120|件|160",
    "胸前單色網版印刷|120|件|25",
    "背面單色網版印刷|120|件|35",
    "開版費|2|版|600",
    "2XL尺寸加價|18|件|20"],
   ["確認打樣後14天交貨", "顏色以色票為準，螢幕色差恕不退換"], rate=T),
 S("太陽花服飾行", "115/6/9", [
    "志工背心 有口袋款|120|件|210",
    "雙面印刷(含版)|120|件|70",
    "運費|1|式|300"],
   ["工作天約10天", "訂金30%"], show="total"),
 S("七號倉庫團體服", "115/6/10", [
    "版費(前、後)|2|塊|700",
    "透氣網眼背心 深藍|120|件|180",
    "後背印花 一色|120|件|40",
    "前胸印花 一色|120|件|30",
    "加大碼(2XL)補差額|18|件|25"],
   ["打樣簽回起約兩週出貨", "印刷顏色依色卡，電腦螢幕略有差異不受理退貨"], rate=T)], "hard")

case("zh", "AB", "B 是 A 直接另存改抬頭，連編號「估字第0917號」都沒改。",
"",
[S("鐵匠鋁門窗行", "115/09/17", [
    "氣密窗更換(8mm強化)|3|樘|12500",
    "紗窗|3|片|800",
    "舊窗拆除及填縫|3|樘|1500"],
   ["估字第0917號", "丈量後另行確認尺寸"]),
 S("宏圖門窗工程", "115/09/18", [
    "氣密窗更換(8mm強化)|3|樘|13800",
    "紗窗|3|片|900",
    "舊窗拆除及填縫|3|樘|1700"],
   ["估字第0917號", "尺寸以現場丈量為準"]),
 S("晨露金屬企業社", "115/09/20", [
    "隔音氣密窗 含安裝|3|窗|15800",
    "廢料清運|1|式|1000",
    "紗窗另購|3|片|950"],
   ["保固一年，矽利康保固半年"], no=False)])

# =====================================================================
# 中文 - independent
# =====================================================================

case("zh", "", "三家照抄客戶的品名、順序與錯字「佈告欄按裝」，各自定價。",
"""請報價：
一、教室佈告欄按裝 6面
二、白板更換 4面
三、窗簾清洗 24片""",
[S("文昌教學設備行", "115/7/1", [
    "教室佈告欄按裝|6|面|1800",
    "白板更換|4|面|3200",
    "窗簾清洗|24|片|150"],
   ["含稅含安裝", "貨款請開立支票或匯款"]),
 S("小太陽文教用品社", "115/7/3", [
    "教室佈告欄按裝|6|面|2350",
    "白板更換|4|面|2900",
    "窗簾清洗|24|片|120",
    "舊品清運|1|式|800"],
   ["估價有效期限一個月"], rate=T),
 S("勤學企業有限公司", "115/7/4", [
    "教室佈告欄按裝|6|面|2100",
    "白板更換|4|面|3600",
    "窗簾清洗|24|片|180"],
   ["寒暑假施工", "保固一年"], rate=T)], "tricky")

case("zh", "", "三家都用坊間常見的免用發票估價單格式與「如蒙惠顧」套語，內容各自不同。",
"""浴室整修，磁磚、馬桶、洗手台換新。
房子屋齡約25年。""",
[S("阿明衛浴修繕", "115年2月8日", [
    "打除清運|1|式|12000",
    "防水|1|式|8000",
    "壁地磚含工|18|㎡|2400",
    "馬桶|1|座|6500",
    "面盆含龍頭|1|組|5500"],
   ["如蒙惠顧，請簽名回傳。", "本估價單有效期限為15天"], file={"author": "Administrator", "creator": "Microsoft Word"}),
 S("順發水電衛浴", "115年2月10日", [
    "拆除工程|1|工|9000",
    "泥作貼磚|1|式|38000",
    "和成牌二段式馬桶|1|座|7200",
    "洗臉盆+浴櫃|1|組|8800"],
   ["如蒙惠顧，請簽名回傳。", "磁磚花色另選"], file={"author": "Administrator", "creator": "Microsoft Word"}),
 S("佳居裝修工作室", "115年2月11日", [
    "衛浴整間翻修(含料)|1|式|85000",
    "暖風機(選配)|1|台|7800",
    "舊衛浴設備清運|1|式|4500"],
   ["如蒙惠顧，請簽名回傳。", "簽約30%、進場40%、完工30%"])], "tricky")

case("zh", "", "兩家都是同品牌經銷商，品名照原廠目錄、建議售價相同，其他服務與條件不同。",
"""事務機：需要 晨星 MX-3070 影印機一台，含掃描，另問耗材。
請報價。""",
[S("百川事務機器有限公司", "2026/4/14", [
    "晨星 MX-3070 A3彩色多功能複合機|1|台|78000",
    "雙面自動送稿機 DF-70|1|組|9800",
    "原廠黑色碳粉 TK-30K|2|支|2400",
    "運送安裝|1|式|0"],
   ["主機保固一年或影印10萬張", "價格含稅"], show="incl", rate=T),
 S("群峰辦公設備", "2026/4/15", [
    "晨星 MX-3070 A3彩色多功能複合機|1|台|78000",
    "雙面自動送稿機 DF-70|1|組|9800",
    "原廠彩色碳粉組 CMY|1|組|8400",
    "網路掃描設定及教育訓練|1|次|1500"],
   ["未稅價", "保固依原廠規定", "月結30天"], rate=T),
 S("宇宙租賃股份有限公司", "2026/4/17", [
    "MX-3070 租賃(36期)|36|月|2600",
    "黑白超印|0|張|0.35",
    "彩色超印|0|張|2.5"],
   ["月含黑白3000張、彩色500張", "提前解約收取剩餘租金50%"], rate=T)], "tricky")

case("zh", "", "三家獨立回覆同一份編號有誤(兩個3)的需求，各自照抄編號。",
"""活動餐盒需求
1 雞腿便當 80
2 排骨便當 60
3 素食便當 10
3 瓶裝茶 150""",
[S("老灶腳便當", "115/10/1", [
    "雞腿便當|80|個|110",
    "排骨便當|60|個|100",
    "素食便當|10|個|90",
    "瓶裝茶|150|瓶|20"],
   ["100個以上免運費"], no=[1, 2, 3, 3]),
 S("米香食堂", "10/2", [
    "雞腿便當|80|盒|120",
    "排骨便當|60|盒|110",
    "素食便當|10|盒|100",
    "瓶裝茶|150|瓶|18"],
   ["請三天前確認數量", "可開收據"], no=[1, 2, 3, 3]),
 S("金穗餐飲企業社", "2026-10-02", [
    "雞腿便當|80|份|100",
    "排骨便當|60|份|100",
    "素食便當|10|份|100",
    "瓶裝茶|150|瓶|15"],
   ["含稅", "發票隨貨"], no=[1, 2, 3, 3], show="incl", rate=T)], "tricky")

case("zh", "", "兩家都寫常見錯字「按裝」，工法、單位和價格結構完全不同。",
"""鐵皮屋頂漏水，車庫上方，想整修。
方便的話請先來看一下。""",
[S("大龍鐵工廠", "115/8/12", [
    "舊浪板拆除|9|坪|600",
    "烤漆浪板按裝|9|坪|2600",
    "水槽更換|6|米|650",
    "吊車|1|式|3500"],
   ["颱風損壞不在保固範圍"]),
 S("安居抓漏工程", "115/8/13", [
    "螺絲孔打矽利康|1|式|4500",
    "屋脊蓋板按裝|7|米|480",
    "防熱漆|30|㎡|260"],
   ["先做局部，仍漏再議", "保固半年"], rate=T)], "tricky")

case("zh", "", "三家遊覽車公司依市場行情開出相近整數價，條款是定型化契約常見文字，項目寫法各異。",
"""畢業旅行遊覽車
兩天一夜 台北-台南
約75人""",
[S("快樂行遊覽車客運", "115/3/2", [
    "43人座大巴(2天)|2|台|24000",
    "司機住宿|2|晚|1200",
    "停車及過路費|2|台|1400"],
   ["依交通部遊覽車租賃定型化契約辦理", "不含小費、停車費、過路費"]),
 S("寶島之星通運", "115/3/4", [
    "遊覽車租金(二日)|2|輛|25000",
    "過路停車費|2|輛|1500",
    "駕駛住宿補貼|2|晚|1500"],
   ["依交通部遊覽車租賃定型化契約辦理", "司機小費每車每日300元另付"]),
 S("翔鷹旅行社", "115/3/5", [
    "遊覽車 第一天|2|部|12500",
    "遊覽車 第二天|2|部|11500",
    "旅責險|75|人|45",
    "隨團服務員|1|名|4000"],
   ["訂金30%，出發前7日付清", "含稅"], show="incl", rate=T)], "tricky")

case("zh", "", "兩家清潔公司總價剛好相同，但組成完全不同，屬巧合。",
"""新屋裝潢後細清，室內約28坪。
含窗戶。""",
[S("白手套清潔社", "2026/5/6", [
    "裝潢後細清|28|坪|300",
    "窗溝及紗窗|8|扇|150",
    "地板打蠟|1|式|2400"],
   ["當日完工", "現場如超出坪數另計"]),
 S("淨空間居家服務", "2026/5/7", [
    "清潔人員(3人x7小時)|21|時|450",
    "藥劑及機具費|1|式|1200",
    "垃圾清運|1|式|1350"],
   ["滿意後付款"]),
 S("亮晶晶環保工程行", "2026/5/8", [
    "細清工程(室內)|28|坪|350",
    "陽台外推窗清潔|2|處|500",
    "垃圾清運|1|車|1800"],
   ["未含發票"])], "tricky")

case("zh", "", "三家各自的報價，其中一家有單純的加總錯誤。",
"""公司網路佈線，新增20個網路點，含機櫃。
請列明細。""",
[S("連線通資訊工程", "115/1/12", [
    "Cat.6 資訊點佈線|20|點|1600",
    "9U壁掛機櫃|1|座|2800",
    "24埠配線盤|1|片|1500",
    "測試及標示|20|點|100"],
   ["含線材及壓條", "保固一年"], rate=T),
 S("佈達科技", "115/1/14", [
    "網路佈線(明管)|20|點|2100",
    "機櫃12U(落地)|1|座|5600",
    "五金另料|1|式|1800"],
   ["完工提供測試報告"], rate=T, sub=48400),
 S("阿志弱電行", "115/1/15", [
    "拉線+面板|20|個|1500",
    "小機櫃|1|個|2500",
    "工資|2|天|3500"],
   ["做好再收錢"], no=False)])

case("zh", "", "兩家以同一套進銷存軟體列印，版面欄位與制式備註相同，但品項選擇與價格無關。",
"""倉庫層架，載重型，大約要6座。
請含安裝。""",
[S("高山鋼架有限公司", "115/11/20", [
    "角鋼層架 180x60x200 五層|6|座|3200",
    "運費|1|趟|1500",
    "組裝工資|6|座|350"],
   ["本公司貨品售出後，非瑕疵恕不退換。", "客戶簽收:"], rate=T,
   file={"creator": "鼎點進銷存 8.2", "author": "SALES"}),
 S("力霸倉儲設備行", "115/11/21", [
    "中量型料架 200x60x210 四層 (母)|1|座|5800",
    "中量型料架 (子架)|5|座|4600",
    "組裝工資|6|座|300"],
   ["本公司貨品售出後，非瑕疵恕不退換。", "客戶簽收:"], rate=T,
   file={"creator": "鼎點進銷存 8.2", "author": "SALES"}),
 S("三木物流器材", "115/11/24", [
    "免螺絲角鋼架(每層200kg)|6|組|2850",
    "層板加厚|30|片|120",
    "貨運配送|1|趟|1800"],
   ["自取另有優惠"], rate=T)], "tricky")

case("zh", "", "三家印刷廠各用自己的算法，沒有關聯。",
"""DM傳單 A5 雙面彩色 5000張，下週五要。
請含運。""",
[S("飛頁印刷", "115/4/7", [
    "A5 DM 雙銅150P 雙面|5000|張|0.6",
    "完稿檢查|1|式|0",
    "配送到府|1|趟|200"],
   ["急件另加10%"], rate=T),
 S("七彩合版中心", "115/4/7", [
    "合版A5傳單 100磅 5000份|1|款|2200",
    "宅配|1|件|150",
    "加急處理費|1|式|300"],
   ["上傳檔案後恕不修改", "先付款後製作"], show="total", no=False),
 S("老鉛字印刷所", "115/4/8", [
    "A5傳單 雙面四色|5|千張|620",
    "製版|2|版|300",
    "裁切|1|式|200"],
   ["下週四可取"], rate=T)])

case("zh", "", "兩家電梯保養廠商採用公會常見月費行情與類似法定條款，價格相同屬正常。",
"""大樓電梯保養，2部，8停，一年約。
請附保養方式。""",
[S("昇平電梯工程股份有限公司", "115/12/1", [
    "電梯定期保養(半責任)|24|台次|2500",
    "年度安全檢查代辦費|2|台|2000",
    "緊急通話裝置測試|2|台|500"],
   ["依建築物昇降設備設置及檢查管理辦法辦理", "零件更換另行報價"], rate=T),
 S("步步高機電有限公司", "115/12/3", [
    "昇降機保養費(每月兩部)|12|月|5000",
    "許可證申請規費|2|部|1800",
    "緊急叫修(免費)|1|式|0"],
   ["依建築物昇降設備設置及檢查管理辦法辦理", "鋼索、主機板等材料費另計"], rate=T),
 S("雲梯昇降機企業", "115/12/4", [
    "全責保養(含零件)|24|台次|3800",
    "車廂照明升級LED(選配)|2|台|900",
    "年度安檢代辦|2|台|1800"],
   ["含稅", "颱風天故障優先處理"], show="incl", rate=T)], "tricky")

case("zh", "", "兩家禮品商照客戶清單報價，常用的「連絡」寫法與整數價相同，但結構和價格各自不同。",
"""股東會紀念品
1.不鏽鋼環保杯 500個(印logo)
2.帆布提袋 500個""",
[S("禮尚往來贈品行", "115/3/30", [
    "不鏽鋼環保杯(印logo)|500|個|85",
    "帆布提袋|500|個|45",
    "版費|1|式|1500"],
   ["如有疑問請來電連絡", "大貨約25天"], rate=T),
 S("萬事興企業社", "115/4/1", [
    "304不鏽鋼杯 450ml 雷雕|500|入|110",
    "12安帆布袋 單色印|500|入|55",
    "禮盒外袋|500|入|6"],
   ["如有疑問請來電連絡", "數量誤差±3%"], rate=T),
 S("好禮多文創有限公司", "115/4/2", [
    "環保杯+提袋 組合|500|組|135",
    "個別包裝|500|組|8",
    "運費|1|式|0"],
   ["樣品確認後30天交貨"], rate=T)], "tricky")

case("zh", "", "三家消毒公司各自報價，寫法與範圍差異明顯。",
"""餐廳病媒防治，約45坪，希望每月一次。
請在打烊後施作。""",
[S("除蟲大師環衛", "2026/8/3", [
    "每月定期施作|12|次|1800",
    "捕蠅燈(租)|2|台|0",
    "首次全面消毒|1|次|3200"],
   ["出具施作紀錄供衛生稽查"]),
 S("安心消毒有限公司", "2026/8/4", [
    "年度合約(蟑螂、鼠害)|1|年|24000",
    "首次加強處理|1|次|2500",
    "鼠餌站設置|6|個|150"],
   ["含稅"], show="incl", rate=T),
 S("綠盾生物防治", "2026/8/4", [
    "病媒防治服務|45|坪|40",
    "捕蠅燈耗材|2|組|350",
    "鼠類防治餌劑站|5|處|120"],
   ["上列為單次費用", "藥劑均經環境部許可"], rate=T)], "")

case("zh", "", "兩家油漆行都用業界慣用語與相近行情價，其中一家以坪計、一家以平方公尺計。",
"""住家油漆，全室約30坪，天花板含。
家具不搬出去。""",
[S("彩筆油漆工程行", "115/5/18", [
    "全室批土打磨|1|式|9000",
    "乳膠漆 一底二度|95|坪|550",
    "傢俱防護|1|式|2000"],
   ["施工面積以實際丈量為準", "保固一年(壁癌除外)"]),
 S("老王油漆", "115/5/20", [
    "牆面+天花板 水泥漆|310|㎡|150",
    "壁癌處理|2|處|1500",
    "清潔|1|式|1500"],
   ["施工面積以實際丈量為準"], no=False),
 S("晴空塗裝設計", "115/5/21", [
    "虹牌乳膠漆(一底二面)|30|坪室內|1900",
    "矽利康收邊|1|式|2500",
    "窗框保護|1|式|1200"],
   ["訂金30%", "可指定色號兩色內不加價"], rate=T)], "tricky")

case("zh", "", "兩家照客戶給的型號尺寸報價，品名抄自需求(含筆誤「壓克利」)。",
"""壓克利標示牌 30x10cm 共25面，含安裝
內容文字我們提供""",
[S("點線面標示工坊", "115/9/8", [
    "壓克利標示牌 30x10cm|25|面|280",
    "安裝工資|1|式|2500",
    "舊牌拆除|1|式|500"],
   ["打樣一面確認後製作"], rate=T),
 S("老招牌刻印行", "115/9/9", [
    "壓克利標示牌 30x10cm|25|面|350",
    "含安裝|1|式|0",
    "設計費|1|式|800"],
   ["五天交貨"]),
 S("維京數位雕刻", "115/9/10", [
    "壓克利標示牌 30x10cm|25|面|240",
    "雙面膠黏貼施工|25|面|60",
    "車馬費|1|趟|600"],
   ["牆面不平另議"], rate=T)], "tricky")

# =====================================================================

def validate(cases):
    errs = []
    files = 0
    for c in cases:
        cid = c["id"]
        ids = [s["id"] for s in c["sheets"]]
        if set(c) != {"id", "lang", "truth", "why", "request", "sheets"}:
            errs.append((cid, "keys"))
        if c["lang"] not in ("en", "zh"):
            errs.append((cid, "lang"))
        if not 2 <= len(ids) <= 4:
            errs.append((cid, "sheet count"))
        r = c["request"]
        if r and not 1 <= len(r.split("\n")) <= 12:
            errs.append((cid, "request length"))
        pairs = {tuple(sorted(p)) for p in c["truth"]["shared"]}
        for a, b in pairs:
            if a not in ids or b not in ids or a == b:
                errs.append((cid, "bad pair"))
        for a, b in pairs:
            for x, y in pairs:
                u = {a, b, x, y}
                if len(u) == 3 and any(tuple(sorted((i, j))) not in pairs for i in u for j in u if i != j):
                    errs.append((cid, "not transitive"))
        if any("file" in s for s in c["sheets"]):
            files += 1
        for s in c["sheets"]:
            where = (cid, s["letterhead"])
            if not 1 <= len(s["lines"]) <= 14:
                errs.append(where + ("line count",))
            intended = s.pop("_intended")
            if intended:
                continue
            tot = D(0)
            for l in s["lines"]:
                if l["qty"] is not None:
                    if abs(D(l["qty"]) * D(l["unitPrice"]) - D(l["amount"])) > D("0.005"):
                        errs.append(where + ("amount",))
                tot += D(l["amount"] or 0)
            if "subtotal" in s and abs(D(s["subtotal"]) - tot) > D("0.001"):
                errs.append(where + ("subtotal",))
            if "total" in s:
                exp = D(s["subtotal"]) + D(s["tax"]) if "subtotal" in s else tot
                if abs(D(s["total"]) - exp) > D("0.001"):
                    errs.append(where + ("total",))
    if files > 12:
        errs.append(("all", "file metadata in %d cases" % files))
    return errs, files


def main():
    order = list(range(len(CASES)))
    random.Random(90417).shuffle(order)
    out, stats, tags = [], {}, {}
    for i, k in enumerate(order, 1):
        c = dict(CASES[k])
        tag = c.pop("_tag")
        d = {"id": "blind-%02d" % i}
        d.update(c)
        out.append(d)
        key = (d["lang"], "shared" if d["truth"]["shared"] else "independent")
        stats[key] = stats.get(key, 0) + 1
        if tag:
            tags[tag] = tags.get(tag, 0) + 1
            assert bool(d["truth"]["shared"]) == (tag == "hard"), (d["id"], tag)
    errs, files = validate(out)
    short = [(c["id"], s["letterhead"], len(s["lines"])) for c in out for s in c["sheets"] if len(s["lines"]) < 3]
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(path, encoding="utf-8") as f:
        loaded = json.load(f)
    print("cases", len(loaded), stats, "tags", tags, "file-meta cases", files)
    print("errors", errs)
    print("sheets under 3 lines", len(short), short)


if __name__ == "__main__":
    main()
