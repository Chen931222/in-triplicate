# -*- coding: utf-8 -*-
import json, random, os, itertools, re, copy
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = []
SLIPS = []  # (key, sheet, what) deliberate arithmetic slips


def money(x, zh):
    q = Decimal("1") if zh else Decimal("0.01")
    v = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return int(v) if v == v.to_integral_value() else float(v)


def S(name, date, lines, notes=(), tax=None, mode="ex", nums=True, file=None, total=None, sub=None):
    return dict(name=name, date=date, lines=lines, notes=list(notes), tax=tax, mode=mode,
                nums=nums, file=file, total=total, sub=sub)


# Further printed lines, hand-written, appended to the sheets (index 0 = A).
EXTRA = {
 # ---- shared, en
 "SE1": {0: [("Exterior weather louvre 450mm", 1, "no", 85), ("Core hole through brick wall", 1, "no", 210), ("Anti-vibration mounts", 4, "no", 12), ("Removal of old canopy", 1, "no", 160), ("Grease-rated access panel", 2, "no", 48), ("Airflow test and certificate", 1, "no", 130)],
         1: [("Exterior weather louvre 450mm", 1, "no", 93.50), ("Core hole through brick wall", 1, "no", 231), ("Anti-vibration mounts", 4, "no", 13.20), ("Removal of old canopy", 1, "no", 176), ("Grease-rated access panel", 2, "no", 52.80), ("Airflow test and certificate", 1, "no", 143)],
         2: [("Strip out existing extract", None, None, None, 195)]},
 "SE4": {0: [("Bird mesh around array", 28, "m", 14), ("Monitoring dongle", 1, "ea", 110), ("Grid connection paperwork", 1, "lot", 150)],
         1: [("Pigeon-proofing mesh", 28, "m", 15.12), ("Wi-Fi monitoring module", 1, "ea", 118.80), ("Network application & paperwork", 1, "lot", 162)],
         2: [("Bird guard mesh", 28, "m", 15.68), ("Monitoring", 1, "ea", 123.20), ("DNSP application", 1, "lot", 168)]},
 "SE6": {2: [("USB of full-resolution files", 1, "ea", 35)]},
 "SE7": {0: [("Disposal of packaging", 1, "trip", 40)], 2: []},
 "SE9": {1: [("Weekly inspection tags", 8, "wk", 0)]},
 "SE10": {0: [("Annual filter service kit", 1, "kit", 65)],
          2: [("One-off deep clean on takeover", 1, "once", 120), ("Test kit refills", 1, "yr", 40)]},
 "SE12": {0: [("Year-end accountant liaison", 1, "once", 300)]},
 "SE15": {0: [("Cable containment to comms room", 18, "m", 13.50), ("Labelling and as-built plan", 1, "lot", 150), ("Ceiling access equipment", 2, "day", 45), ("1U brush bar", 2, "ea", 14), ("PDU 6-way", 1, "ea", 38)],
          1: [("Brush strip 1U", 2, "ea", 16), ("Rack PDU, 6 socket", 1, "ea", 42), ("Podium steps hire", 2, "day", 40)],
          2: [("1U brush panels", 2, "no", 18), ("6-way PDU", 1, "no", 46), ("Access equipment", 2, "no", 50)]},
 # ---- shared, zh
 "SZ1": {0: [("地面清潔整平", 45, "坪", 150), ("踢腳板更新", 38, "m", 95), ("辦公桌椅搬移復位", 1, "式", 6000)],
         1: [("地面清潔整平", 45, "坪", 162), ("踢腳板更新", 38, "m", 103), ("辦公桌椅搬移復位", 1, "式", 6480)],
         2: [("踢腳板", 36, "m", 110)]},
 "SZ2": {1: [("現場整理清潔", 1, "式", 3000), ("工資", 1, "式", 9000)]},
 "SZ3": {0: [("室外機清洗", 10, "台", 400)]},
 "SZ6": {0: [("高溫矽膠線", 1, "組", 450)]},
 "SZ8": {0: [("喇叭線材及電源延長", 1, "式", 1200), ("追光燈", 1, "台", 1500), ("煙霧機", 1, "台", 800), ("器材運送", 1, "趟", 2000), ("彩排支援", 2, "小時", 800), ("筆電播放設備", 1, "組", 1000), ("舞台監聽喇叭", 2, "支", 700)],
         1: [("線材電源", 1, "式", 1500), ("追蹤燈", 1, "式", 1800), ("舞台煙機", 1, "式", 1000), ("貨車運輸", 1, "式", 2500), ("彩排", 1, "式", 1800), ("音樂播放電腦", 1, "式", 1200), ("返送喇叭", 1, "式", 1600)],
         2: [("運費", 1, "趟", 2000)]},
 "SZ9": {0: [("排水天溝清理", 1, "式", 4500)], 1: [("高空作業車", 1, "式", 12000)]},
 "SZ10": {0: [("雙月營業稅申報", 6, "期", 0)]},
 "SZ11": {2: [("遙控器加購", 2, "個", 600)]},
 "SZ14": {0: [("蟑螂凝膠餌劑補點", 4, "次", 600)]},
 "SZ15": {2: [("打樣", 1, "式", 0), ("封面霧膜加工", 500, "本", 2)]},
 # ---- independent, en
 "IE1": {0: [("Gripper rods", 34, "m", 3), ("Dispose of old underlay", 1, "load", 45)],
         1: [("Gripper and adhesive", 1, "lot", 120)],
         2: [("Furniture moving", 1, "no", 80), ("Floor levelling compound", 2, "bag", 34)]},
 "IE2": {0: [("Internal window boards", 4, "ea", 38), ("Trickle vents", 6, "ea", 12), ("FENSA certificate", 1, "ea", 20), ("Make good plaster reveals", 8, "ea", 35), ("Lead flashing over bay", 1, "job", 140), ("Restrictor hinges, bedrooms", 3, "ea", 18), ("Silicone and external sealing", 8, "ea", 9), ("Sheeting and protection", 1, "job", 45)],
         2: [("Trickle vents to habitable rooms", None, None, None, 80), ("Replacement window boards where needed", None, None, None, 160)]},
 "IE4": {1: [("Packing materials kit", 1, "job", 45)]},
 "IE5": {2: [("Scaffold tower", 1, None, 120), ("Waste removal", 1, None, 80)]},
 "IE6": {0: [("Transport charge", 4, "trip", 25)], 1: [("Chemical overhaul if required", 2, "unit", 120)]},
 "IE8": {2: [("Delivery", 1, None, 150)]},
 "IE9": {1: [("Caulking and prep", 1, "lot", 90)], 2: [("Dust sheets and tape", 1, None, 30)]},
 "IE10": {2: [("Patch leads (box of 50)", 1, None, 60)]},
 "IE11": {1: [("Stump grind (optional)", 1, "job", 110)]},
 "IE12": {0: [("Bottled water", 45, "ea", 1.25)], 1: [("Cookie tray", 2, "ea", 24)], 2: [("Delivery", 1, "ea", 40)]},
 "IE13": {0: [("Filter backwash & basket empty", 4, "visit", 0)], 1: [("Filter check", 4, "wk", 0)], 2: [("Filter cartridge (quarterly, averaged)", 1, "month", 25)]},
 "IE14": {0: [("Delivery", 1, "ea", 9.50), ("Hard proof", 1, "ea", 0)],
          1: [("Setup", 1, "ea", 0)]},
 "IE15": {1: [("Gate latch and hinges refit", 1, None, 45)]},
 # ---- independent, zh
 "IZ1": {0: [("門扇安裝", 2, "樘", 6500), ("開關插座移位", 6, "處", 600), ("地面保護", 1, "式", 2000), ("清潔", 1, "式", 3000)],
         1: [("矽酸鈣板封板(單面)", 56, "平方公尺", 420), ("隔音棉填充", 28, "平方公尺", 180), ("燈具開孔", 12, "孔", 80), ("保護工程", 1, "式", 2500), ("細清", 1, "式", 3500), ("門框補強", 2, "處", 800), ("矽利康收邊", 1, "式", 1200), ("天花板維修孔", 2, "個", 450), ("現場監工管理", 1, "式", 6000)],
         2: [("水電配合", 1, "式", 5000)]},
 "IZ2": {0: [("到府服務費", 1, "次", 500)], 2: [("逆滲透膜更換(建議)", 2, "支", 900), ("到府費", 1, "次", 300)]},
 "IZ3": {0: [("舊簾拆除", 3, "窗", 200)]},
 "IZ5": {0: [("緊急對講機測試", 2, "部", 500)], 2: [("年度安檢代辦", 2, "部", 3200), ("車廂照明更換", 2, "組", 800)]},
 "IZ6": {2: [("外拍迎娶加時", 2, "小時", 3000)]},
 "IZ8": {1: [("水質檢驗(大腸桿菌、濁度)", 1, "式", 2200)]},
 "IZ9": {2: [("教育訓練", 1, "場", 3000)]},
 "IZ11": {0: [("附飲料", 120, "瓶", 15)]},
 "IZ13": {1: [("旅行平安險", 38, "人", 45)], 2: [("停車過路費", 1, "式", 2500)]},
 "IZ14": {0: [("水質調整劑", 1, "瓶", 350)], 1: [("燈管檢查", 1, "次", 0)], 2: [("過濾棉", 2, "片", 80), ("硝化菌", 1, "瓶", 250)]},
}


def C(key, lang, shared, why, request, *sheets):
    zh = lang == "zh"
    out = []
    for i, s in enumerate(sheets):
        sid = "ABCD"[i]
        add = EXTRA.get(key, {}).get(i, [])
        if add:
            if s["nums"] not in (True, False):
                last = s["nums"][-1]
                s["nums"] = list(s["nums"]) + [last + k + 1 for k in range(len(add))]
            s["lines"] = s["lines"] + add
        lines = []
        for j, t in enumerate(s["lines"]):
            name, qty, unit, price = t[:4]
            if len(t) == 5:
                amt = t[4]
                if qty is not None and price is not None and money(qty * price, zh) != amt:
                    SLIPS.append((key, sid, "line %d" % (j + 1)))
            else:
                amt = money(qty * price, zh)
            if s["nums"] is True:
                no = j + 1
            elif s["nums"] is False:
                no = None
            else:
                no = s["nums"][j]
            lines.append(dict(no=no, name=name, qty=qty, unit=unit, unitPrice=price, amount=amt))
        if s["nums"] not in (True, False):
            assert len(s["nums"]) == len(lines), (key, sid)
        summed = money(sum(l["amount"] or 0 for l in lines), zh)
        sub = summed if s["sub"] is None else s["sub"]
        if s["sub"] is not None and s["sub"] != summed:
            SLIPS.append((key, sid, "subtotal"))
        rate = s["tax"] or 0
        sh = dict(id=sid, letterhead=s["name"], date=s["date"], lines=lines)
        mode = s["mode"]
        if mode == "ex":
            tv = money(sub * rate, zh)
            tot = money(sub + tv, zh)
            sh["subtotal"] = sub
            if s["tax"] is not None:
                sh["tax"] = tv
            sh["total"] = tot
        elif mode == "total":
            tot = money(sub + money(sub * rate, zh), zh)
            sh["total"] = tot
        elif mode == "incl":
            tot = sub
            if s["tax"] is not None:
                sh["tax"] = money(sub * rate / (1 + rate), zh)
            sh["total"] = tot
        elif mode == "bare":
            tot = None
        else:
            raise ValueError(mode)
        if s["total"] is not None:
            if s["total"] != tot:
                SLIPS.append((key, sid, "total"))
            sh["total"] = s["total"]
        sh["notes"] = s["notes"]
        if s["file"]:
            sh["file"] = s["file"]
        out.append(sh)
    CASES.append(dict(key=key, lang=lang, truth=dict(shared=[list(p) for p in shared]), why=why,
                      request=request, sheets=out))


# ====================================================================
# SHARED, ENGLISH (15)
# ====================================================================

C("SE1", "en", [("A", "B")],
  "One installer made A and B from the same file, changing only letterhead and marking prices up by a flat percentage; a note typo survives in both. C is genuine.",
  "Hi - need quotes to replace the extraction in our cafe kitchen. Canopy approx 2.4m over the range and fryer, new fan, ducting out the back wall. Must be done on a Monday (closed).",
  S("Copperpot Ventilation Ltd", "3 November 2026", [
      ("Stainless steel wall canopy 2400 x 1100", 1, "no", 1180),
      ("Baffle filters 495 x 495", 5, "no", 34),
      ("In-line centrifugal fan 400mm", 1, "no", 865),
      ("Galvanised ductwork incl. bends", 6.5, "m", 92),
      ("Fan speed controller", 1, "no", 145),
      ("Installation, 2 engineers", 1, "day", 720)],
    ["All work carried out on a Monday as requsted.", "Electrical final connection by others.", "50% deposit, balance on completion."], tax=0.2),
  S("Halden Air Systems", "5 November 2026", [
      ("Stainless steel wall canopy 2400 x 1100", 1, "no", 1298),
      ("Baffle filters 495 x 495", 5, "no", 37.40),
      ("In-line centrifugal fan 400mm", 1, "no", 951.50),
      ("Galvanised ductwork incl. bends", 6.5, "m", 101.20),
      ("Fan speed controller", 1, "no", 159.50),
      ("Installation, 2 engineers", 1, "day", 792)],
    ["All work carried out on a Monday as requsted.", "Electrical final connection by others.", "50% deposit, balance on completion."], tax=0.2),
  S("Fernleigh Catering Services", "10/11/2026", [
      ("Supply & fit extraction canopy, 2.4m, s/s 304", None, None, None, 2150),
      ("Fan unit and motor", None, None, None, 1090),
      ("Ducting to rear wall with weather louvre", None, None, None, 680),
      ("Commissioning and airflow report", None, None, None, 240)],
    ["Price held for 28 days.", "We can attend Mondays by arrangement."], tax=0.2, nums=False))

C("SE2", "en", [("B", "C")],
  "Careful author: B and C were built from one sheet, then items renamed, reordered, repriced unevenly and terms rewritten, but both carry the same unrequested odd-sized item and the same measured quantities split the same way.",
  "We want the garage floor epoxied. Double garage, currently bare concrete with a few oil stains. Please quote.",
  S("Brackenfold Coatings", "Oct 14, 2026", [
      ("Diamond grind and vacuum", 412, "sq ft", 1.10),
      ("Oil stain degreasing", 1, "lot", 95),
      ("Crack filling", 23, "lin ft", 4),
      ("100% solids epoxy base coat with flake", 412, "sq ft", 3.25),
      ("Polyaspartic clear top coat", 412, "sq ft", 1.60)],
    ["Keep vehicles off for 72 hours.", "5 year warranty against peeling.", "Quote good for 30 days."], tax=0.0, mode="total"),
  S("Quillstone Floor Co.", "10/19/2026", [
      ("Surface preparation (mechanical grind)", 387, "SF", 1.35),
      ("Flake epoxy system - base", 387, "SF", 3.40),
      ("UV-stable topcoat", 387, "SF", 1.55),
      ("Repair cracks & joints", 31, "LF", 3.75),
      ("Step riser and face, coated to match", 14, "LF", 9.50),
      ("Moisture test (calcium chloride), 2 points", 2, "ea", 45)],
    ["Allow three days before parking on the new floor.", "Warranty: five years, adhesion only.", "50% to book."], mode="total", nums=False),
  S("Marlow Ridge Surfaces LLC", "October 21, 2026", [
      ("CaCl moisture testing x2 locations", 2, "test", 55),
      ("Grinding / profile concrete", 387, "sqft", 1.20),
      ("Crack and control joint fill", 31, "ft", 4.25),
      ("Epoxy basecoat, full broadcast flake", 387, "sqft", 3.60),
      ("Clear polyaspartic finish coat", 387, "sqft", 1.45),
      ("Coat entry step (riser + face)", 14, "ft", 11)],
    ["No parking for 3 days after final coat.", "Payment due in full on completion day.", "Pricing valid through Nov 30."], mode="total"))

C("SE3", "en", [("A", "C")],
  "A lazy author copied A into C, changed the header and a few prices and left the first firm's name inside one note.",
  "Quote for 30 polo shirts with our club logo embroidered on the chest, mixed sizes, navy. Plus 30 caps if not too dear.",
  S("Larkspur Teamwear", "8 Sept 2026", [
      ("Navy polo, 220gsm, sizes S-XXL", 30, "ea", 14.50),
      ("Left chest embroidery", 30, "ea", 4.20),
      ("Logo digitising (one-off)", 1, "ea", 35),
      ("Navy 6-panel cap with front logo", 30, "ea", 9.80),
      ("Delivery", 1, "ea", 12)],
    ["Larkspur Teamwear will send a sew-out photo for approval before bulk run.", "Lead time 12 working days."], tax=0.2),
  S("Ottercroft Print & Stitch", "09/09/2026", [
      ("Polo shirts navy", 30, None, 18.95),
      ("Caps navy", 30, None, 11.50),
      ("Logo setup", 1, None, 25),
      ("Carriage", 1, None, 9.50)],
    ["One logo position, up to 8,000 stitches.", "Allow 3 weeks.", "No VAT - not registered."], mode="total", nums=False),
  S("Pennygate Embroidery", "11 Sept 2026", [
      ("Navy polo, 220gsm, sizes S-XXL", 30, "ea", 15.75),
      ("Left chest embroidery", 30, "ea", 4.50),
      ("Logo digitising (one-off)", 1, "ea", 35),
      ("Navy 6-panel cap with front logo", 30, "ea", 10.50),
      ("Delivery", 1, "ea", 12)],
    ["Larkspur Teamwear will send a sew-out photo for approval before bulk run.", "Lead time 14 working days."], tax=0.2))

C("SE4", "en", [("A", "B"), ("A", "C"), ("B", "C")],
  "All three came from one person: same spreadsheet with round percentage mark-ups, identical line order and the same PDF author on all files.",
  "Need solar quote for our house - roof faces north, about 6.6kW, single phase. Interested in battery later, not now.",
  S("Sunbilby Solar", "02/10/2026", [
      ("440W mono panels", 15, "ea", 185),
      ("5kW single phase hybrid inverter", 1, "ea", 1650),
      ("Tin roof mounting kit", 1, "kit", 620),
      ("Isolators, cable and switchboard work", 1, "lot", 540),
      ("CEC accredited installation", 1, "lot", 1400)],
    ["Price is after STC rebate.", "10 yr workmanship warranty."], tax=0.1, file={"author": "Darren K", "creator": "Microsoft Excel", "created": "2026-10-02T21:14:00"}),
  S("Red Gum Energy Co", "04/10/2026", [
      ("440 W monocrystalline module", 15, "ea", 199.80),
      ("Hybrid inverter 5 kW (1-phase)", 1, "ea", 1782),
      ("Roof rail & clamp set (metal roof)", 1, "kit", 669.60),
      ("Electrical balance of system", 1, "lot", 583.20),
      ("Install by accredited electrician", 1, "lot", 1512)],
    ["STC discount already applied.", "Workmanship covered for ten years."], tax=0.1, file={"author": "Darren K", "creator": "Microsoft Excel", "created": "2026-10-02T21:22:00"}),
  S("Wattlebird Electrical", "07/10/2026", [
      ("Solar panel 440W", 15, "ea", 207.20),
      ("Inverter, 5kW hybrid", 1, "ea", 1848),
      ("Mounting hardware", 1, "kit", 694.40),
      ("Switchboard, isolators, cabling", 1, "lot", 604.80),
      ("Labour - installation and commissioning", 1, "lot", 1568)],
    ["Includes rebate.", "10 year warranty on our install."], tax=0.1, file={"author": "Darren K", "creator": "Microsoft Excel", "created": "2026-10-02T21:31:00"}))

C("SE5", "en", [("A", "C")],
  "Hard: the author rewrote C thoroughly (merged two lines into one, converted a lump sum, rounded prices, new terms) but C still repeats A's wrong student count and the same odd coach-and-entry arithmetic.",
  "Year 5 residential trip, 2 nights, 58 pupils + 6 staff, coast or outdoor centre, May 2027. Please quote per head and any extras.",
  S("Gullwing Learning Journeys", "21 September 2026", [
      ("Full board accommodation, 2 nights", 56, "pupil", 118),
      ("Instructor-led activity sessions (6)", 56, "pupil", 54),
      ("Coach, 70 seater, return", 1, "coach", 1285),
      ("Rockpooling guide, half day", 2, "session", 135),
      ("Staff places", 6, "adult", 0),
      ("Booking & risk assessment pack", 1, "fee", 75)],
    ["Deposit £25 per pupil to secure dates.", "Free staff places at 1:10.", "Balance 8 weeks before travel."], mode="total"),
  S("Heathcock Outdoor Centre", "25 September 2026", [
      ("Residential package per child (2 nights, all meals, activities)", 58, "child", 189),
      ("Adult places", 6, "adult", 40),
      ("Coach hire (our partner operator)", 1, None, 1140)],
    ["Non-refundable £500 holding fee.", "Kit hire included."], mode="total", nums=False),
  S("Tidepool Educational Travel", "29/09/26", [
      ("Board, lodging and activity programme", 56, "per pupil", 179),
      ("Return coach transport", 1, "item", 1285),
      ("Marine guide (2 x half day)", 2, "item", 135),
      ("Administration", 1, "item", 75)],
    ["Teachers travel free.", "Provisional hold for 14 days, then 15% deposit.", "Prices exclude personal insurance."], mode="total", nums=False))

C("SE6", "en", [("A", "B")],
  "The photographer's friend made a second quote from the first: reordered lines and changed wording and amounts, but both repeat the same garbled phrase about usage rights.",
  "Looking for a photographer for our company's 25th anniversary evening, 14 November, approx 5 hours, 120 guests. Want edited photos within 2 weeks.",
  S("Amberlane Photography", "Sept 30, 2026", [
      ("Event coverage, 5 hrs", 5, "hr", 180),
      ("Second shooter (arrivals + speeches)", 2, "hr", 95),
      ("Editing & colour grading", 1, "pkg", 280),
      ("Online private gallery, 12 months", 1, "pkg", 45)],
    ["Event date: Saturday 14 November 2026.", "Images licensed for internal and for the promotional of the client use.", "Delivery within 10 business days."], mode="total"),
  S("Studio Nightjar", "Oct 2, 2026", [
      ("Private web gallery (1 year)", 1, None, 60),
      ("Post-production", 1, None, 325),
      ("Lead photographer - five hours", 1, None, 1050),
      ("Assistant photographer, 2 hours", 1, None, 220)],
    ["Booking for Saturday 14 November 2026.", "Licence: images for internal and for the promotional of the client use.", "Full payment 7 days before event."], mode="total", nums=False),
  S("Ferrous Frame Co.", "10/01/2026", [
      ("Anniversary event photography up to 6 hours, one photographer, 300+ edited images", 1, "event", 1400),
      ("Rush preview set (20 images next morning)", 1, "ea", 150)],
    ["25% retainer to reserve the date.", "Usage: company internal and marketing; no resale."], mode="total"))

C("SE7", "en", [("B", "C")],
  "Hard: one person produced B and C with different layouts and prices; the only strong links are the same unusual warranty exclusion wording and the same off-catalogue chair dimension detail, plus the same miscounted armrest upgrade quantity.",
  "24 ergonomic task chairs for new office on level 3. Adjustable arms preferred. Delivery and assembly please. Budget around S$250 each.",
  S("Kestrel Office Supplies Pte Ltd", "12 Oct 2026", [
      ("Mesh task chair, model KT-200, 2D arms", 24, "pc", 228),
      ("Delivery to level 3 with assembly", 1, "trip", 120)],
    ["1 year warranty.", "Stock available, delivery in 5 working days."], tax=0.09),
  S("Lionfern Workspace", "14/10/2026", [
      ("Ergo chair, high mesh back, seat height 43-53cm", 24, "unit", 214),
      ("3D armrest upgrade", 22, "unit", 18),
      ("Assembly on site", 24, "unit", 6),
      ("Transport (lift access required)", 1, "lot", 90)],
    ["Warranty 24 months; gas lift and castors excluded if used on unprotected concrete or tile grout lines.", "COD."], tax=0.09),
  S("Orchid Quay Furnishing", "18 October 2026", [
      ("Executive mesh chair c/w lumbar, seat ht. 43-53cm, installed", 24, "no.", 241),
      ("Upgrade to 3D adjustable arms", 22, "no.", 20),
      ("Delivery charge", 1, "no.", 100)],
    ["Two-year warranty. Castors & gas lift not covered where chairs are used on bare concrete or over tile grout lines.", "Payment 30 days from invoice."], tax=0.09, nums=False))

C("SE8", "en", [("A", "B")],
  "Two of the aircon quotes were typed from one sheet: prices nudged and company terms differ, yet both contain the same line-number gap and the same wrong line extension.",
  "3 bedroom HDB, need system 3 aircon replaced. Remove old unit, install new, check piping.",
  S("Frostfinch Cooling", "6/11/2026", [
      ("Dismantle and dispose existing system", 1, "set", 80),
      ("System 3 inverter, 5-tick (9k+9k+12k BTU)", 1, "set", 2650),
      ("Copper piping with insulation", 36, "ft", 12, 442),
      ("Drain pipe replacement", 3, "point", 45),
      ("Vacuum, gas charge & commissioning", 1, "lot", 150)],
    ["1 year workmanship, 5 years compressor.", "Night work not included."], tax=0.09, nums=[1, 2, 3, 5, 6]),
  S("Tembusu Aircon Services", "8/11/2026", [
      ("Remove & dispose old system", 1, "set", 100),
      ("New System 3 inverter 5 ticks 9/9/12", 1, "set", 2780),
      ("Insulated copper pipe", 36, "ft", 12, 442),
      ("New drainage pipe", 3, "pt", 50),
      ("Vacuuming and testing", 1, "lot", 120)],
    ["Workmanship warranty: 12 months.", "50% upon confirmation."], tax=0.09, nums=[1, 2, 3, 5, 6]),
  S("Merlion Breeze Engineering", "09 Nov 2026", [
      ("Supply & install System 3 inverter aircon, incl. removal of old", 1, "set", 3150),
      ("Replace piping and trunking", 1, "lot", 520),
      ("Chemical flush of retained drain", 1, "lot", 60)],
    ["Free 3 servicing visits in first year."], tax=0.09))

C("SE9", "en", [("A", "C"), ("A", "B"), ("B", "C")],
  "Hard: one scaffolder dressed up three quotes with different formats; totals sit in a suspiciously neat ladder and all repeat an idiosyncratic 'lift' description and the same misspelt street name that the buyer spelled correctly.",
  "Scaffold needed for re-roof at 17 Penhallow Terrace. Front and rear, two storey semi. Start mid-January.",
  S("Trigpoint Scaffolding", "1 December 2026", [
      ("Front elevation, 2 lifts with roof edge protection, Penhallow Terace", None, None, None, 780),
      ("Rear elevation, 2 lifts with roof edge protection", None, None, None, 720),
      ("Tin hat over rear bay", None, None, None, 450)],
    ["Hire period 8 weeks, then £65 per week.", "Price excludes VAT."], tax=0.2, nums=False),
  S("B. Harrow Access Ltd", "03.12.26", [
      ("Erect and dismantle independent scaffold to 17 Penhallow Terace (front & back, to eaves, edge protection)", 1, "job", 1690),
      ("Temporary roof over back bay window", 1, "job", 480)],
    ["First 8 weeks included. Extra weeks £70.", "Payment on erection."], tax=0.2),
  S("Northfell Scaffold Hire", "December 4th 2026", [
      ("Scaffold front - 2 lifts", 1, None, 910),
      ("Scaffold rear - 2 lifts", 1, None, 860),
      ("Tin hat (rear bay)", 1, None, 520),
      ("Delivery to Penhallow Terace and collection", 1, None, 80)],
    ["8 wk hire. £75/wk thereafter.", "We are fully insured."], tax=0.2, nums=False))

C("SE10", "en", [("B", "D")],
  "Of four aquarium quotes, B and D were written by one person: same visit timing breakdown, same odd spelling and same plural mistake, with prices and order changed.",
  "Our dental clinic has a 450 litre tropical tank in reception. Looking for monthly maintenance.",
  S("Coral Hatch Aquatics", "7 Aug 2026", [
      ("Monthly service visit (water change, glass, filter)", 12, "visit", 85),
      ("Water testing and report", 12, "visit", 10)],
    ["Fish and plant replacements charged at cost.", "Cancel with 30 days notice."], mode="total"),
  S("The Glass Reef Company", "11/08/2026", [
      ("Fortnightly algae check, 20 mins", 12, "month", 28),
      ("Monthly water change of 25%, gravel vaccum", 12, "month", 62),
      ("Filter medias rinse / replace", 12, "month", 14),
      ("Emergency call-out allowance", 2, "call", 70)],
    ["Electrics and lighting tubes not incl.", "Invoiced quaterly in advance."], mode="total"),
  S("Bubblewright Ltd", "12th August 2026", [
      ("Aquarium care plan - Silver (1 visit per month, 90 mins)", 12, "mth", 105)],
    ["Includes consumables.", "Free initial health check."], mode="total", nums=False),
  S("Nimble Newt Pet Services", "14/08/2026", [
      ("25% water change with gravel vaccum", 12, "mo", 69),
      ("Filter medias, rinse or replace", 12, "mo", 16),
      ("Mid-month algae check (20 min)", 12, "mo", 25),
      ("Call-outs (allow 2)", 2, "ea", 75)],
    ["Billed quaterly, up front.", "Lamps and electrical faults excluded."], mode="total"))

C("SE11", "en", [("A", "B")],
  "A sign maker produced a 'competitor' by copying the file and recolouring it; the file metadata betrays the same author and a creation time minutes apart although visible text was rewritten.",
  "",
  S("Bright Badger Signs", "18 November 2026", [
      ("Fascia tray sign 4200 x 600, aluminium composite", 1, "ea", 760),
      ("Cut vinyl lettering & logo", 1, "set", 185),
      ("Projecting hanging sign 600 dia", 1, "ea", 240),
      ("Survey and fitting", 1, "job", 260)],
    ["Planning consent is the client's responsibility.", "50% with order."], tax=0.2, file={"author": "workshop-PC2", "creator": "QuickBooks", "created": "2026-11-18T16:02:11"}),
  S("Slate & Serif Signwrights", "20 November 2026", [
      ("ACM folded tray fascia, 4.2m x 0.6m", 1, None, 845),
      ("Vinyl graphics", 1, None, 165),
      ("Round swing sign with bracket", 1, None, 285),
      ("Installation incl. site visit", 1, None, 295)],
    ["Any permissions required to be obtained by customer.", "Half up front, half on fitting."], tax=0.2, nums=False, file={"author": "workshop-PC2", "creator": "QuickBooks", "created": "2026-11-18T16:09:47"}),
  S("Kingsmere Display", "23/11/2026", [
      ("Illuminated fascia, trough light, 4m", 1, "ea", 1490),
      ("Hanging sign, double sided", 1, "ea", 310),
      ("Fit", 1, "ea", 350)],
    ["Electrician's certificate included."], tax=0.2, file={"author": "Accounts", "creator": "Sage 50", "created": "2026-11-23T09:40:00"}))

C("SE12", "en", [("B", "C")],
  "Hard: the bookkeeper's second quote was restructured from monthly to annual and reworded, but every annual figure is exactly twelve times the other sheet's monthly price times the same factor, with the same unusual software migration hours.",
  "Small bakery, 7 staff, need bookkeeping: monthly reconciliation, payroll, quarterly BAS. Currently on spreadsheets.",
  S("Ledgerwren Bookkeeping", "1 Oct 2026", [
      ("Fixed monthly package (bookkeeping, payroll to 10 staff, BAS prep)", 12, "month", 690),
      ("Xero setup", 1, "once", 500)],
    ["BAS lodged by our registered agent.", "Month to month, no lock-in."], tax=0.1),
  S("Abacus Possum Pty Ltd", "6 Oct 2026", [
      ("Monthly bank & supplier reconciliation", 12, "mth", 320),
      ("Payroll processing incl. STP (7 employees)", 12, "mth", 210),
      ("Quarterly BAS", 4, "qtr", 240),
      ("Migration from spreadsheets to cloud ledger (hours)", 11, "hr", 95),
      ("Year-end handover pack to accountant", 1, "ea", 350)],
    ["Software subscription billed direct to you.", "Fees reviewed each July."], tax=0.1),
  S("Numbat & Co Accounts", "9 October 2026", [
      ("Annual reconciliation services", 1, "year", 4224),
      ("Annual payroll service, Single Touch included", 1, "year", 2772),
      ("Activity statements (four per year)", 1, "year", 1056),
      ("Data migration, 11 hours", 1, "once", 1150),
      ("EOFY pack for your tax agent", 1, "once", 385)],
    ["Direct debit on the 15th of each month.", "You keep ownership of your software file."], tax=0.1, nums=False))

C("SE13", "en", [("A", "B")],
  "Two gardening quotes share one draft: the author changed labour rates and company terms but kept the identical plant schedule quantities nobody else would choose and a forgotten revision label.",
  "Front garden tidy and replant. Hedge needs cutting back, lawn is mostly moss, would like low maintenance planting in the two beds.",
  S("Mosswick Gardens", "4/15/2026", [
      ("Reduce and shape privet hedge", 1, "job", 180),
      ("Scarify, treat and overseed lawn", 38, "m2", 4.50),
      ("Lavender 'Hidcote' 2L", 17, "ea", 8.50),
      ("Hebe 3L", 7, "ea", 12),
      ("Carex 'Evergold' 1L", 23, "ea", 5.25),
      ("Bark mulch 70L", 9, "bag", 8)],
    ["rev2 - client copy", "Green waste removed."], tax=None, mode="total"),
  S("Thistledown Landscapes", "4/18/2026", [
      ("Hedge cut back hard and tidied", 1, "job", 220),
      ("Lawn renovation (moss kill, scarify, seed)", 38, "m2", 5.20),
      ("Lavandula Hidcote, 2 litre", 17, "ea", 9.00),
      ("Hebe shrubs 3 litre", 7, "ea", 13.50),
      ("Carex Evergold grasses", 23, "ea", 6.00),
      ("Mulching bark", 9, "bag", 9.50)],
    ["rev2 - client copy", "All waste taken away."], mode="total"),
  S("Robin & Rake", "20 April 2026", [
      ("Hedge trimming", 4, "hr", 30),
      ("Moss removal and returf lawn", 40, "m2", 14),
      ("Plants for two beds (allowance)", 1, "sum", 350),
      ("Labour planting", 8, "hr", 30),
      ("Skip bag disposal", 1, "ea", 95)],
    ["Payable on the day."], mode="total", nums=False))

C("SE14", "en", [("A", "C")],
  "Hard: C was deliberately disguised (items renamed, metric changed to imperial-style descriptions, prices non-uniformly altered, typo fixed) but the window measurements to the millimetre and their unusual listing order are identical to A while the honest B measured differently.",
  "Plantation shutters for the front bay (3 windows) and the two bedroom windows. White. Please come and measure.",
  S("Louvrecraft Interiors", "2 March 2026", [
      ("Bay centre window 1486 x 1312, 89mm louvre", 1, "set", 612),
      ("Bedroom 2 window 904 x 1057", 1, "set", 318),
      ("Bay left 537 x 1309", 1, "set", 254),
      ("Bay right 541 x 1310", 1, "set", 256),
      ("Master bedroom 1193 x 1055", 1, "set", 402),
      ("Fitting", 5, "window", 35)],
    ["Hardwood, painted brilliant white.", "Manufacture time 8-10 weeks.", "Deposit requried to order: 40%."], tax=0.2),
  S("Sycamore & Slat", "5 March 2026", [
      ("Front bay shutters, 3 panels sets, tracked around bay", 1, "bay", 1240),
      ("Bedroom shutters - front", 1.3, "m2", 310),
      ("Bedroom shutters - rear", 0.96, "m2", 310),
      ("Installation", 1, "visit", 150)],
    ["ABS composite, moisture proof.", "6 weeks delivery."], tax=0.2),
  S("Windowmere Shutter Co", "9th March 2026", [
      ("Full-height shutter, bay middle (W1486 H1312)", 1, None, 668),
      ("Full-height shutter, second bedroom (W904 H1057)", 1, None, 335),
      ("Full-height shutter, bay LH (W537 H1309)", 1, None, 289),
      ("Full-height shutter, bay RH (W541 H1310)", 1, None, 289),
      ("Full-height shutter, main bedroom (W1193 H1055)", 1, None, 431),
      ("Survey & install", 1, None, 195)],
    ["Solid timber in pure white finish, 3.5\" blades.", "Approx. 9 weeks from order.", "40% deposit required to order."], tax=0.2, nums=False))

C("SE15", "en", [("B", "C")],
  "Data cabling: B and C are one person's; line structure was kept and prices edited, and C's author changed the trunking length from the one in B without recalculating the amount.",
  "Need 18 data points run to desks plus 2 for wifi access points in ceiling. Comms cabinet in store room. Suspended ceiling throughout.",
  S("Packetpine Networks", "22 Sep 2026", [
      ("Cat6 data points, installed and tested", 20, "pt", 110),
      ("12U wall cabinet", 1, "ea", 190),
      ("24 port patch panel", 1, "ea", 65),
      ("Patch leads", 40, "ea", 3)],
    ["Fluke test results supplied.", "Excludes switches."], tax=0.2),
  S("Ferretline Comms", "24 Sep 2026", [
      ("Cat6 outlet to desk position", 18, "ea", 98),
      ("Cat6 outlet to ceiling for AP", 2, "ea", 125),
      ("Wall mounted cab 12U with shelf", 1, "ea", 235),
      ("Patch panel 24-way Cat6", 1, "ea", 72),
      ("Containment / trunking to store room", 15, "m", 11),
      ("Testing, labelling & as-built drawing", 1, "lot", 180)],
    ["Work during office hours.", "Switches and router by others."], tax=0.2),
  S("Bluejay Structured Cabling", "28/09/2026", [
      ("Desk data drops, Cat6", 18, "no", 104),
      ("Ceiling AP drops, Cat6", 2, "no", 130),
      ("12U cabinet incl. shelf", 1, "no", 220),
      ("24 way patch panel", 1, "no", 80),
      ("Trunking run to comms room", 18, "m", 12, 180),
      ("Test, label, drawings", 1, "no", 165)],
    ["Price assumes clear access above ceiling tiles.", "14 day payment terms."], tax=0.2))

# ====================================================================
# SHARED, CHINESE (15)
# ====================================================================

C("SZ1", "zh", [("A", "B")],
  "同一人做兩家：B 只換抬頭並把每個單價加 8%，備註的錯字原封不動。",
  "公司辦公室要換方塊地毯，約45坪，舊的要拆掉運走，希望週末施工。",
  S("禾嶼地材行", "115年10月6日", [
      ("舊地毯拆除清運", 45, "坪", 250),
      ("尼龍方塊地毯 50x50", 45, "坪", 1500),
      ("水性感壓膠", 3, "桶", 850),
      ("施工工資", 45, "坪", 350),
      ("收邊壓條", 12, "支", 180)],
    ["以上報價不含稅。", "假日施工不另外加價，需提前一週預約時閒。", "訂金三成，完工付清。"], tax=0.05),
  S("松果室內工程有限公司", "115年10月8日", [
      ("舊地毯拆除清運", 45, "坪", 270),
      ("尼龍方塊地毯 50x50", 45, "坪", 1620),
      ("水性感壓膠", 3, "桶", 918),
      ("施工工資", 45, "坪", 378),
      ("收邊壓條", 12, "支", 194)],
    ["以上報價不含稅。", "假日施工不另外加價，需提前一週預約時閒。", "訂金三成，完工付清。"], tax=0.05),
  S("大灣地毯批發", "2026/10/09", [
      ("方塊地毯連工帶料", 46, "坪", 2100),
      ("拆舊及清運", 1, "式", 12000)],
    ["含稅價。", "地面不平需整平另計。"], mode="incl", tax=0.05))

C("SZ2", "zh", [("A", "C")],
  "困難：同一人改寫品名、調整順序、價格湊整、備註全部重打，但兩張都多列了需求沒提的同一項目，且同樣的奇特數量拆法。",
  "社區兒童遊戲區沙坑要換新沙，沙坑大約4公尺乘5公尺，深30公分。請報價。",
  S("青橙景觀工程行", "115/09/15", [
      ("舊沙挖除清運", 6, "m3", 1800),
      ("水洗石英砂(遊戲場用)", 7.4, "噸", 3200),
      ("底層透水不織布", 23, "m2", 90),
      ("沙坑邊框橡膠護條更換", 18, "m", 420),
      ("重金屬及大腸桿菌檢驗", 1, "次", 6500),
      ("人工鋪設整平", 3, "工", 2800)],
    ["檢驗報告於完工後14個工作天提供。", "雨天順延。"], tax=0.05),
  S("百川園藝企業社", "115年9月18日", [
      ("沙坑換沙(含清運舊沙)", 1, "式", 38000),
      ("遊戲沙", 8, "立方", 2500)],
    ["現金或匯款。", "報價一個月內有效。"], tax=0.05, nums=False),
  S("晨露環境維護有限公司", "2026年9月20日", [
      ("遊戲場專用細砂 進場", 7.4, "公噸", 3400),
      ("原有砂土清除外運", 6, "立方公尺", 2000),
      ("更新邊緣防撞條", 18, "公尺", 450),
      ("鋪設抗沉陷透水布", 23, "平方公尺", 100),
      ("施工人力", 3, "人日", 3000),
      ("砂質送驗(生菌、重金屬)", 1, "式", 7000)],
    ["本公司保固一年。", "付款方式：驗收後開立30日票。", "如遇天候不佳另行約期。"], tax=0.05, nums=False))

C("SZ3", "zh", [("B", "C")],
  "粗心：C 是從 B 改的，抬頭換了但備註仍出現 B 的公司匯款戶名。",
  "",
  S("向陽冷氣行", "10月2日", [
      ("分離式冷氣清洗(壁掛)", 8, "台", 1500),
      ("吊隱式清洗", 2, "台", 3000)],
    ["清洗約需半天。"], mode="total"),
  S("北極熊空調企業社", "115.10.03", [
      ("壁掛式室內機拆洗", 8, "台", 1800),
      ("吊隱式室內機清洗", 2, "台", 3200),
      ("室外機高壓清洗", 10, "台", 300),
      ("排水管疏通", 1, "式", 1200)],
    ["匯款戶名：北極熊空調企業社", "清洗後保固排水不漏三個月。"], mode="total"),
  S("涼夏工程有限公司", "115.10.05", [
      ("壁掛式室內機拆洗", 8, "台", 2000),
      ("吊隱式室內機清洗", 2, "台", 3500),
      ("室外機高壓清洗", 10, "台", 350),
      ("排水管疏通", 1, "式", 1500)],
    ["匯款戶名：北極熊空調企業社", "保固三個月。"], mode="total"))

C("SZ4", "zh", [("A", "B"), ("A", "C"), ("B", "C")],
  "三張出自同一人：同一份表套不同行號，項目順序一致、價格按固定比例，且三張同一個合計算錯方式(漏加最後一項)。",
  "幼兒園要做班服，大班加中班共62人，T恤印園徽，另外老師8件。",
  S("小樹苗服飾行", "2026/8/3", [
      ("兒童純棉T恤", 62, "件", 160),
      ("成人純棉T恤(老師)", 8, "件", 220),
      ("胸前網版印刷", 70, "件", 40),
      ("製版費", 1, "式", 1000),
      ("姓名貼燙印", 62, "件", 20),
      ("個別分裝袋", 70, "個", 5),
      ("打樣", 1, "件", 300),
      ("運費", 1, "式", 200)],
    ["尺寸表確認後12天交貨。"], mode="total", total=17370),
  S("彩虹屋制服社", "2026/8/4", [
      ("兒童純棉T恤", 62, "件", 176),
      ("成人純棉T恤(老師)", 8, "件", 242),
      ("胸前網版印刷", 70, "件", 44),
      ("製版費", 1, "式", 1100),
      ("姓名貼燙印", 62, "件", 22),
      ("個別分裝袋", 70, "個", 5.5),
      ("打樣", 1, "件", 330),
      ("運費", 1, "式", 220)],
    ["確認尺寸後約兩週交貨。"], mode="total", total=19107),
  S("布穀鳥團體服", "2026/8/5", [
      ("兒童純棉T恤", 62, "件", 184),
      ("成人純棉T恤(老師)", 8, "件", 253),
      ("胸前網版印刷", 70, "件", 46),
      ("製版費", 1, "式", 1150),
      ("姓名貼燙印", 62, "件", 23),
      ("個別分裝袋", 70, "個", 6),
      ("打樣", 1, "件", 345),
      ("運費", 1, "式", 230)],
    ["14天交貨，急件另議。"], mode="total", total=19993))

C("SZ5", "zh", [("A", "B")],
  "困難：作者把 B 改成不同版型、改價、改備註，但兩張都把同一個需求拆成同樣的怪分項並用相同的非慣用詞「昇降平台車台班」，錯把樓層寫成七樓。",
  "大樓六樓外牆招牌拆除及外牆磁磚剝落修補，請安排勘查後報價。",
  S("鐵山高空工程行", "115年11月10日", [
      ("昇降平台車台班(含操作手)", 1, "班", 9500),
      ("七樓既有招牌切割拆除", 1, "式", 8000),
      ("磁磚敲除(空鼓區)", 3.6, "m2", 1200),
      ("彈性水泥打底防水", 3.6, "m2", 900),
      ("磁磚復貼(近似色)", 3.6, "m2", 2600),
      ("人行道交維圍籬", 1, "式", 3000)],
    ["磁磚色差難免，敬請見諒。", "不含路權申請。"], tax=0.05),
  S("雲梯修繕有限公司", "2026/11/13", [
      ("舊招牌拆卸運棄(位置：七樓)", None, None, None, 9500),
      ("剝落磁磚打除、防水打底、重貼 約3.6平方公尺", None, None, None, 19800),
      ("昇降平台車台班", None, None, None, 11000),
      ("安全圍籬及交通指揮", None, None, None, 4000)],
    ["工期一天。", "道路使用許可由甲方自理。", "完工後現金支付。"], tax=0.05, nums=False),
  S("安固營造工坊", "115/11/14", [
      ("蜘蛛人繩索作業", 2, "人日", 7000),
      ("招牌拆除", 1, "式", 6000),
      ("外牆磁磚修補(約4平方公尺)", 4, "m2", 4500)],
    ["保固一年。"], tax=0.05))

C("SZ6", "zh", [("B", "C")],
  "烘焙烤箱維修：B、C 同一人做，型號都打錯同一個字元，且工時與零件排列一致，價格稍改。",
  "店裡的三層烤箱中層下火不熱，型號 HB-306D，麻煩報價檢修。",
  S("麥香機械行", "115/6/2", [
      ("到府檢測", 1, "次", 800),
      ("下火電熱管更換 (HB-306D)", 2, "支", 1350),
      ("工資", 1, "式", 1500)],
    ["零件保固半年。"], tax=0.05),
  S("阿爐設備企業社", "115年6月3日", [
      ("出勤檢查費", 1, "次", 1000),
      ("HB-3060 中層下火發熱管", 3, "支", 1280),
      ("固態繼電器 40A", 1, "個", 950),
      ("高溫配線更新", 1, "組", 600),
      ("拆裝測試工資", 2.5, "時", 700)],
    ["舊品若需退還請先告知。"], tax=0.05),
  S("金爐食品機械有限公司", "115年6月5日", [
      ("出勤檢查", 1, "次", 1200),
      ("HB-3060 下火加熱管(中層)", 3, "支", 1420),
      ("SSR固態繼電器40A", 1, "個", 1100),
      ("耐高溫線材換新", 1, "組", 700),
      ("維修工時", 2.5, "小時", 750)],
    ["更換下來的舊零件若要留存，請事先說明。"], tax=0.05))

C("SZ7", "zh", [("A", "C")],
  "困難：A、C 出自同一人，品名、順序、備註都改過，但兩張的車輛與人力配置完全相同，且 C 的單價是 A 單價各自加上整百的金額，並同樣漏了需求中的鋼琴。",
  "12/20搬家，三房公寓五樓(有電梯)搬到透天二樓，有一台直立鋼琴，請估價。",
  S("大象搬家服務行", "115年11月28日", [
      ("3.5噸貨車", 2, "車次", 3200),
      ("搬運人員", 4, "人", 2400),
      ("大型家具拆裝", 5, "件", 400),
      ("紙箱及包材", 40, "個", 45),
      ("透天樓層費(二樓)", 1, "式", 1000)],
    ["貴重物品請自行保管。", "雨天照常作業。"], mode="total"),
  S("蝸牛安心搬運有限公司", "2026/11/29", [
      ("搬家基本車資", 2, "車", 3500),
      ("專業搬運師傅", 3, "位", 2800),
      ("鋼琴搬運(直立式)", 1, "台", 3000),
      ("打包材料", 1, "式", 1500)],
    ["訂金2000元，改期請於三日前通知。"], mode="total"),
  S("飛毛腿貨運企業社", "115/12/01", [
      ("人力(含司機)", 4, "名", 2600),
      ("貨車 3.5T", 2, "趟", 3500),
      ("包裝耗材(紙箱)", 40, "只", 55),
      ("床組衣櫃拆組", 5, "件", 500),
      ("二樓搬上費", 1, "筆", 1200)],
    ["現金、珠寶、證件恕不代搬。", "當日完工後付清。"], mode="total", nums=False))

C("SZ8", "zh", [("A", "B")],
  "活動音響：A、B 同一檔案，檔案屬性作者相同、建立時間相近，內容則改了品名與價格。",
  "公司尾牙1/23晚上，餐廳包場約200人，需要音響、麥克風、燈光。",
  S("聲浪活動企劃社", "115年12月2日", [
      ("主喇叭含腳架", 4, "支", 1500),
      ("超低音", 2, "支", 1800),
      ("無線手握麥克風", 4, "支", 600),
      ("數位混音台", 1, "台", 2500),
      ("LED帕燈", 12, "顆", 300),
      ("音控人員", 1, "名", 3500)],
    ["進場時間下午三點。", "超時每小時1,000元。"], tax=0.05, file={"author": "阿宏", "creator": "Microsoft® Word 2019", "created": "2026-12-02T23:05:00"}),
  S("星夜燈光音響有限公司", "115年12月3日", [
      ("全音域喇叭組", 1, "式", 7200),
      ("重低音喇叭", 1, "式", 4200),
      ("無線麥克風(4支)", 1, "式", 2800),
      ("控台設備", 1, "式", 3000),
      ("舞台燈光", 1, "式", 4500),
      ("現場技術人員", 1, "式", 4000)],
    ["下午三時進場架設。", "逾時另計。"], tax=0.05, nums=False, file={"author": "阿宏", "creator": "Microsoft® Word 2019", "created": "2026-12-02T23:19:00"}),
  S("好聲音樂器行", "115年12月4日", [
      ("PA音響系統(200人)", 1, "套", 12000),
      ("無線麥克風", 6, "支", 500),
      ("燈光套組", 1, "套", 6000),
      ("工程人員", 2, "人", 2500)],
    ["訂金50%。"], tax=0.05, file={"author": "USER", "creator": "Microsoft® Excel® 2021", "created": "2026-12-04T11:30:00"}))

C("SZ9", "zh", [("A", "C"), ("A", "B"), ("B", "C")],
  "困難：一人為三家做報價，三張版型與品名都不同、價格不成比例，但三張都用同一個需求裡沒有的面積 87.5 坪與同樣誤寫的地址門牌。",
  "廠房鐵皮屋頂要做隔熱防水，地址是工業一路128號，請派人丈量報價。",
  S("固頂防水工程行", "115/7/8", [
      ("屋面高壓清洗除鏽", 87.5, "坪", 180),
      ("螺絲頭及接縫補強", 1, "式", 8500),
      ("隔熱防水塗料三道", 87.5, "坪", 1250)],
    ["施工地點：工業一路182號", "保固三年。"], tax=0.05),
  S("大晴天隔熱有限公司", "115年7月10日", [
      ("反射隔熱漆工程(含底漆、中塗、面漆)，面積87.5坪", 1, "式", 138000),
      ("鏽蝕處理", 1, "式", 16000)],
    ["工地：工業一路182號廠房", "保固五年，每年回訪一次。"], tax=0.05, nums=False),
  S("鱷魚漆建材行", "2026年7月11日", [
      ("底漆(防鏽)", 87.5, "坪", 320),
      ("隔熱中塗", 87.5, "坪", 620),
      ("耐候面漆", 87.5, "坪", 560),
      ("高空安全措施", 1, "式", 12000),
      ("清洗整理", 1, "式", 14000)],
    ["案場：工業一路182號", "雨季期間工期順延。"], tax=0.05))

C("SZ10", "zh", [("B", "C")],
  "記帳服務：C 由 B 改寫，換了名稱與付款條件，但兩張都有同樣的罕見收費結構與同一句語病。",
  "新開的工作室(行號)，想找記帳士處理每兩個月營業稅和年度結算。",
  S("誠算記帳士事務所", "115年3月4日", [
      ("每月記帳服務費", 12, "月", 2000),
      ("年度結算申報", 1, "次", 6000)],
    ["發票購買代辦免費。"], mode="total"),
  S("金算盤會計服務社", "115年3月6日", [
      ("帳務處理費(月)", 13, "月", 1600),
      ("營業稅申報(雙月)", 6, "期", 300),
      ("扣繳憑單製作", 3, "份", 200),
      ("年度結算", 1, "式", 4500)],
    ["第13個月為年終結帳費用。", "憑證請於單月5日前寄送到本所以利作業之進行申報。"], mode="total"),
  S("明帳事務所", "115年3月9日", [
      ("記帳費", 13, "個月", 1800),
      ("雙月營業稅申報", 6, "次", 350),
      ("各類所得扣繳憑單", 3, "張", 250),
      ("結算申報服務", 1, "年", 5000)],
    ["每年收13個月(含年終結帳)。", "單月5日前請將憑證寄送到本所以利作業之進行申報。", "費用按季預收。"], mode="total", nums=False))

C("SZ11", "zh", [("A", "B")],
  "困難：鐵捲門兩張由同一人製作，B 改了品名、單位與大多數價格並刪掉一行併入他項，但併項金額正好是 A 兩行之和，且尺寸寫法相同的非現場慣用值。",
  "店面鐵捲門故障，想整組換新改電動，門寬大約三米。",
  S("合力鐵工廠", "115年5月11日", [
      ("舊鐵捲門拆除", 1, "式", 2500),
      ("不鏽鋼鐵捲門片 W3120×H2870", 9, "m2", 2800),
      ("300kg電動捲門機", 1, "組", 7800),
      ("遙控器及控制盒", 1, "組", 1650),
      ("防壓安全裝置", 1, "組", 2350),
      ("安裝工資", 1, "式", 4500)],
    ["電源配線需由客戶預留。", "馬達保固一年。"], tax=0.05),
  S("永昌門業行", "115年5月14日", [
      ("白鐵捲門(寬312cm 高287cm)", 1, "樘", 27900),
      ("電動馬達300公斤級", 1, "台", 8600),
      ("遙控組＋防夾感應", 1, "套", 4000),
      ("拆舊、安裝", 1, "式", 7000)],
    ["馬達一年保固，門片三年。", "插座電源請自備。"], tax=0.05, nums=False),
  S("鴻安捲門有限公司", "2026/5/15", [
      ("電動鐵捲門整組(含安裝) 約300x290", 1, "組", 46000),
      ("舊門拆運", 1, "式", 3000)],
    ["訂金三成。"], tax=0.05))

C("SZ12", "zh", [("A", "C")],
  "監視器：C 是 A 的改版，調了順序與價格，但兩張的硬碟錄影天數備註是同一句語病，並留著同樣的型號與贈品寫法。",
  "倉庫要裝監視器，門口2支、室內6支，要能手機看，錄影保存至少30天。",
  S("鷹眼科技行", "115/8/19", [
      ("500萬畫素網路攝影機 EC-5M", 8, "支", 1900),
      ("8路NVR錄影主機", 1, "台", 4800),
      ("監控硬碟 4TB", 2, "顆", 3100),
      ("POE交換器", 1, "台", 1800),
      ("佈線工資", 8, "點", 1500)],
    ["硬碟2顆4TB合計約可錄影30天以上天數。", "贈送:手機遠端設定+網路線頭"], tax=0.05),
  S("守望者安控有限公司", "115/8/21", [
      ("紅外線攝影機(4MP)", 8, "台", 2200),
      ("錄影主機含8TB硬碟", 1, "套", 13500),
      ("線材及安裝", 1, "式", 14000)],
    ["可手機APP觀看。", "保固一年。"], tax=0.05),
  S("夜貓資訊工程", "115/8/22", [
      ("配線施工", 8, "點", 1650),
      ("網路攝影機 EC-5M (5MP)", 8, "支", 2150),
      ("PoE供電交換器", 1, "台", 2100),
      ("NVR主機(8CH)", 1, "台", 5200),
      ("4TB監控級硬碟", 2, "顆", 3400)],
    ["2顆4TB硬碟合計約可錄影30天以上天數。", "贈送:手機遠端設定+網路線頭"], tax=0.05))

C("SZ13", "zh", [("A", "B")],
  "困難：園藝養護兩張出自同一人，價格與品名都改過，但兩張對「每月」服務用同樣的11次計價並扣掉同一個二月，且盆栽數同樣比現場多出一盆。",
  "辦公室盆栽租賃加每月養護，目前想放大盆8盆、小盆15盆。",
  S("綠手指花藝社", "115年1月6日", [
      ("大型盆栽租賃(每盆每月)x11個月", 88, "盆月", 280),
      ("桌上型盆栽租賃x11個月", 176, "盆月", 90),
      ("到府養護", 11, "次", 1200)],
    ["二月春節期間不計費亦不派員。", "枯損免費更換。"], tax=0.05),
  S("森活植栽有限公司", "115年1月9日", [
      ("落地植栽 8盆，租期11個月", 1, "式", 27600),
      ("小品盆栽 16盆，租期11個月", 1, "式", 17600),
      ("定期澆灌修剪(2月停)", 11, "回", 1500)],
    ["農曆年節當月(二月)暫停服務、不收費。", "植物狀況不佳一週內換新。", "半年一付。"], tax=0.05, nums=False),
  S("花漾空間設計", "115年1月10日", [
      ("大盆植栽月租", 96, "盆月", 300),
      ("小盆植栽月租", 180, "盆月", 100),
      ("養護費(含於租金)", 12, "月", 0)],
    ["合約一年。"], tax=0.05))

C("SZ14", "zh", [("B", "C")],
  "除蟲消毒：B、C 由同一人快速製作，只改抬頭、日期與單價，仍保留同樣的全形半形混用與簡繁混字。",
  "餐廳每季消毒除蟲，約60坪，有蟑螂和老鼠問題。",
  S("潔衛環保社", "115.04.07", [
      ("季度消毒(含藥劑)", 4, "次", 2500),
      ("老鼠防治站", 6, "個", 350)],
    ["附消毒證明。"], mode="total"),
  S("淨安病媒防治有限公司", "115.04.09", [
      ("殘效噴灑＋凝胶餌劑　60坪", 4, "次", 2800),
      ("鼠餌站設置　(含每季補藥)", 8, "站", 300),
      ("首次加強防治", 1, "次", 1800)],
    ["施作后請通風２小時。", "附衛生局核可之藥剂證明。"], mode="total"),
  S("百毒不侵企業社", "115.04.10", [
      ("殘效噴灑＋凝胶餌劑　60坪", 4, "次", 3000),
      ("鼠餌站設置　(含每季補藥)", 8, "站", 350),
      ("首次加強防治", 1, "次", 2000)],
    ["施作后請通風２小時。", "附衛生局核可之藥剂證明。"], mode="total"))

C("SZ15", "zh", [("A", "B")],
  "印刷：A、B 同一人改的，紙張與價格改了一些，但交期備註裡提到同一個錯的週幾且數量打樣寫法一致。",
  "年度成果手冊印刷，A4、48頁含封面、500本，1月15日前要拿到。",
  S("墨香印刷企業社", "115年12月14日", [
      ("封面 250磅銅版紙 雙面彩印+霧P", 500, "本", 9),
      ("內頁 100磅雪銅 彩色 44頁", 500, "本", 62),
      ("騎馬釘裝訂", 500, "本", 4),
      ("數位打樣(1式2份)", 1, "式", 600)],
    ["1/15(四)前送達指定地點一處。", "稿件確認後不得更改，如有更改費用另計。"], tax=0.05),
  S("彩印坊有限公司", "115年12月16日", [
      ("封面250P銅西 霧膜", 500, "本", 10),
      ("內文100P雪銅44P", 500, "本", 66),
      ("裝訂(騎馬釘)", 500, "本", 4.5),
      ("打樣費(1式2份)", 1, "式", 500)],
    ["預計1/15(四)交貨。", "校稿簽回後恕不修改。"], tax=0.05),
  S("快可印數位", "115年12月16日", [
      ("A4成果手冊 48頁 全彩 騎馬釘", 500, "本", 78)],
    ["含稅含運。", "簽樣後7個工作天出貨。"], mode="incl", tax=0.05, nums=False))

# ====================================================================
# INDEPENDENT, ENGLISH (15)
# ====================================================================

C("IE1", "en", [],
  "Honest competitors who copied the buyer's item list, including the buyer's misspelling and skipped number, and priced independently.",
  "Please quote the following:\n1. Remove exsisting carpet - 62 sqm\n2. New underlay 62 sqm\n3. Wool blend carpet 62 sqm\n5. Door trims x 4\n6. Stairs - 13 steps",
  S("Redfern Floorhouse", "3/8/2026", [
      ("Remove exsisting carpet", 62, "sqm", 6),
      ("New underlay", 62, "sqm", 11),
      ("Wool blend carpet", 62, "sqm", 89),
      ("Door trims", 4, "ea", 25),
      ("Stairs", 13, "step", 45)],
    ["Quote valid for 30 days.", "Furniture moving not included."], tax=0.1, nums=[1, 2, 3, 5, 6]),
  S("Koala Bay Carpets", "05/08/2026", [
      ("Remove exsisting carpet", 62, "sqm", 5.50),
      ("New underlay", 62, "sqm", 12.50),
      ("Wool blend carpet (Highland Loop range)", 62, "sqm", 94),
      ("Door trims", 4, "ea", 30),
      ("Stairs", 13, "step", 40),
      ("Tip fees", 1, "load", 110)],
    ["Valid 30 days.", "We can move light furniture at no charge."], tax=0.1, nums=[1, 2, 3, 5, 6, 7]),
  S("Ironbark Flooring Group", "10 Aug 2026", [
      ("Uplift & dispose carpet", 62, "m2", 8),
      ("Supply and lay underlay", 62, "m2", 10),
      ("Carpet, 80/20 wool", 65, "m2", 86),
      ("Trims", 4, "no", 22),
      ("Stair surcharge", 13, "no", 38)],
    ["Includes 5% cutting waste.", "30% deposit."], tax=0.1))

C("IE2", "en", [],
  "Two installers used the same popular invoicing template with identical boilerplate; their content, pricing and measurements differ.",
  "Replace 8 windows with double glazed uPVC, 1930s semi. White inside and out.",
  S("Hazelmere Glazing", "12/09/2026", [
      ("Casement window, front ground bay", 3, "ea", 455),
      ("Casement window, first floor", 3, "ea", 410),
      ("Obscure glazed bathroom window", 1, "ea", 365),
      ("Kitchen window", 1, "ea", 430),
      ("Removal & disposal of old frames", 8, "ea", 30)],
    ["Thank you for your business!", "Payment is due within 14 days of the invoice date.", "This quote is valid for 30 days."], tax=0.2, file={"creator": "QuickBooks", "author": "Admin", "created": "2026-09-12T10:11:00"}),
  S("Pewter Fox Windows Ltd", "15/09/2026", [
      ("uPVC A-rated windows, supply (8 units, see schedule)", 1, "set", 3280),
      ("Fitting, two fitters", 2, "day", 480),
      ("Cills and trims", 8, "ea", 28),
      ("FENSA registration", 1, "ea", 25),
      ("Skip", 1, "ea", 220)],
    ["Thank you for your business!", "Payment is due within 14 days of the invoice date.", "This quote is valid for 30 days."], tax=0.2, file={"creator": "QuickBooks", "author": "Admin", "created": "2026-09-15T17:48:00"}),
  S("Old Mill Window Company", "18 September 2026", [
      ("8no. white uPVC windows supplied and fitted incl. making good", None, None, None, 4875)],
    ["10 year insurance backed guarantee.", "25% deposit."], mode="total", nums=False))

C("IE3", "en", [],
  "Same branded oven sold at the manufacturer's list price with the same common misspelling 'recieved'; otherwise unrelated quotes.",
  "Deck oven for our new bakery: 3 deck, takes 2 trays per deck, three phase. We've seen the Fornaio F32 but open to others.",
  S("Crumb & Forge Equipment", "1/12/2026", [
      ("Fornaio F32 3-deck electric oven", 1, "ea", 7450),
      ("Stand with tray runners", 1, "ea", 620),
      ("Delivery (kerbside)", 1, "ea", 180)],
    ["Order confirmed once deposit is recieved.", "2 year parts warranty (manufacturer)."], tax=0.2),
  S("Millstone Catering Supplies", "3 December 2026", [
      ("Fornaio F32 deck oven, 400V", 1, "unit", 7450),
      ("Matching underframe", 1, "unit", 585),
      ("Canopy hood for F32", 1, "unit", 940),
      ("Positioning and commissioning", 1, "unit", 395)],
    ["Lead time 5-6 weeks from when payment is recieved.", "Electrical supply to be provided by your electrician."], tax=0.2),
  S("Proofer's Pal Ltd", "04-12-2026", [
      ("Reconditioned Stoneback 3x2 deck oven", 1, "ea", 3900),
      ("Delivery and install", 1, "ea", 450),
      ("6 month warranty", 1, "ea", 0)],
    ["Viewing welcome."], tax=0.2, nums=False))

C("IE4", "en", [],
  "Three removal firms quoting to the buyer's inventory wording; two happen to land on the same total by coincidence with different breakdowns.",
  "Moving from 2 bed flat in Austin to Round Rock, Saturday 6 June. Sofa, queen bed, dining table + 4 chairs, approx 30 boxes. 2nd floor no elevator.",
  S("Armadillo Moving Co.", "5/18/2026", [
      ("2 movers + truck, hourly (4 hr min)", 6, "hr", 140),
      ("Stair fee, 2nd floor", 1, None, 60),
      ("Travel fee", 1, None, 80),
      ("Wardrobe boxes", 4, None, 15)],
    ["Time billed portal to portal.", "Card payments add 3%."], mode="total"),
  S("Lonestar Haulers", "05/20/2026", [
      ("Flat rate local move (2BR)", 1, "job", 975),
      ("Stairs surcharge", 1, "job", 65)],
    ["Includes basic valuation coverage $0.60/lb.", "Deposit $100."], mode="total", nums=False),
  S("Two Mules Relocation", "May 21, 2026", [
      ("3-man crew", 5, "hr", 165),
      ("26 ft truck", 1, "day", 150),
      ("Shrink wrap & pads", 1, "lot", 65)],
    ["We do not move propane, paint or plants.", "Cash, check or Zelle."], mode="total"))

C("IE5", "en", [],
  "Competitors measured the same roof on site so areas match; one supplier made an honest addition slip.",
  "Gutter replacement and fascia boards on bungalow, white uPVC.",
  S("Drainwell Roofline", "7 July 2026", [
      ("Strip existing gutters and fascias", 31, "m", 8),
      ("uPVC fascia 200mm", 31, "m", 24),
      ("Half round gutter 112mm", 31, "m", 16),
      ("Downpipes", 3, "ea", 55),
      ("Vented soffit", 31, "m", 14)],
    ["10 year guarantee on materials and labour."], tax=0.2),
  S("Jackdaw Home Improvements", "9 July 2026", [
      ("Remove old and dispose", 1, "job", 240),
      ("New fascia and soffit boards, white", 31, "m", 41),
      ("Guttering incl. brackets", 31, "m", 18),
      ("Rainwater pipes", 3, "ea", 48),
      ("Access tower hire", 1, "week", 160)],
    ["Payment on completion.", "Any rotten rafter ends charged extra."], tax=0.2, sub=2313),
  S("P. Merriweather Roofline", "13/07/2026", [
      ("Supply & fit white uPVC roofline, approx 31m, inc. gutters and 3 downpipes", 1, None, 2150)],
    ["No VAT.", "Can start w/c 3rd August."], mode="total", nums=False))

C("IE6", "en", [],
  "Look-alikes from the same market: round prices, standard warranty and validity wording, same scope from the request.",
  "Annual servicing for 14 split air con units in our tuition centre, quarterly visits.",
  S("Polarkite Aircon", "3 Jan 2026", [
      ("General servicing, wall mounted FCU (4 visits)", 56, "unit", 25),
      ("Chemical wash (if required, estimate 4 units)", 4, "unit", 80)],
    ["Quotation valid for 30 days.", "Gas top-up chargeable separately.", "Payment within 30 days."], tax=0.09),
  S("Gekko Cool Pte Ltd", "05/01/2026", [
      ("Quarterly servicing contract, 14 units", 4, "visit", 350),
      ("Condenser high-pressure wash, yearly", 14, "unit", 10)],
    ["Quotation valid for 30 days.", "Gas top up, parts and chemical wash chargeable separately."], tax=0.09),
  S("Sunbird M&E Services", "8 January 2026", [
      ("Preventive maintenance per unit per visit", 56, "no.", 22),
      ("Transport per visit", 4, "no.", 30),
      ("Free chemical wash, 2 units per year", 2, "no.", 0)],
    ["Payment within 30 days.", "Response within 48 hrs for breakdowns."], tax=0.09, nums=False))

C("IE7", "en", [],
  "Three DJs/event sound firms use common wording and the buyer's item names in the buyer's order, with independent prices.",
  "Sound for our village fete, 11 July, 11am-5pm:\n- PA for main arena\n- 2 radio mics\n- someone to operate\n- generator (no mains on field)",
  S("Fieldmouse Events Audio", "2 June 2026", [
      ("PA for main arena", 1, "day", 260),
      ("2 radio mics", 2, "ea", 25),
      ("Operator (someone to operate)", 1, "day", 180),
      ("Generator", 1, "day", 95)],
    ["Outdoor equipment subject to weather.", "Cancellation inside 14 days: 50%."], mode="total"),
  S("Big Marquee Sound", "4/6/26", [
      ("PA for main arena", 1, None, 350),
      ("2 radio mics", 1, None, 40),
      ("Someone to operate", 6, None, 28),
      ("Generator", 1, None, 120),
      ("Fuel", 1, None, 30),
      ("Mileage 22 miles each way", 44, None, 0.45)],
    ["Cancellation within 14 days charged at 50%.", "We have £5m public liability."], mode="total", nums=False),
  S("Hollyhock PA Hire", "06 June 2026", [
      ("Arena PA system w/ 4 horn speakers", 1, "hire", 295),
      ("Radio microphone", 2, "hire", 30),
      ("Engineer on site 10-5", 1, "hire", 200),
      ("Silent inverter generator 3kVA", 1, "hire", 85)],
    ["Balance due on the day."], mode="total"))

C("IE8", "en", [],
  "Two quotes share the same accounting software metadata and generic author, a common situation; everything substantive differs.",
  "",
  S("Stoat & Sons Joinery", "14 April 2026", [
      ("Oak veneer reception desk, L-shaped 2.4 x 1.6m", 1, "ea", 2850),
      ("Cable management and grommets", 1, "set", 120),
      ("Delivery and fitting", 1, "job", 340)],
    ["50% deposit with order.", "6-8 weeks lead time."], tax=0.2, file={"creator": "Xero", "author": "Office", "created": "2026-04-14T08:52:00"}),
  S("Blackthorn Fitted Interiors", "17 April 2026", [
      ("Design and drawings", 1, "fee", 250),
      ("Birch ply reception counter with laminate top", 1, "ea", 2200),
      ("LED plinth lighting", 4, "m", 45),
      ("Install (2 joiners)", 1, "day", 520)],
    ["50% deposit with order.", "Lead time approx. 7 weeks."], tax=0.2, file={"creator": "Xero", "author": "Office", "created": "2026-04-17T19:03:00"}),
  S("Vellum Workshop", "20/04/2026", [
      ("Solid oak counter, bespoke", 1, None, 4200),
      ("Fitting", 1, None, 400)],
    ["Finished in hardwax oil."], tax=0.2, nums=False))

C("IE9", "en", [],
  "All three reproduce the buyer's unusual quantities and room names, since the buyer supplied the measurements.",
  "Repaint: Hall (walls 48 m2), Lounge (walls 41 m2, ceiling 22 m2), Kids room (walls 33 m2). We'll supply paint colour codes.",
  S("Magpie Decorators", "11/05/2026", [
      ("Hall - walls", 48, "m2", 14),
      ("Lounge - walls", 41, "m2", 14),
      ("Lounge - ceiling", 22, "m2", 16),
      ("Kids room - walls", 33, "m2", 14),
      ("Paint and sundries", 1, "lot", 185)],
    ["Two coats throughout.", "Minor filling included."], mode="total"),
  S("Heronsgate Painting", "13 May 2026", [
      ("Hall (walls 48 m2)", 48, "m2", 15),
      ("Lounge (walls 41 m2, ceiling 22 m2)", 63, "m2", 15),
      ("Kids room (walls 33 m2)", 33, "m2", 15)],
    ["Price includes paint, two coats.", "Please clear small items before we arrive."], mode="total"),
  S("Jo Pennyfeather, decorator", "15th May", [
      ("Labour, all rooms", 4, "days", 210),
      ("Materials", 1, None, 160)],
    ["Minor filling included, anything bigger we'll talk about first."], mode="total", nums=False))

C("IE10", "en", [],
  "Honest quotes from three IT cabling firms; two use the same distributor's part description text for the same switch and the same round labour rate.",
  "Replace office network switch (we have 40 devices, need PoE for phones) and tidy the rack.",
  S("Cobalt Heron IT", "2/2/2026", [
      ("NetBarn GS-48P 48-Port Gigabit PoE+ Managed Switch, 370W", 1, "ea", 689),
      ("Rack tidy, relabel and re-patch", 4, "hr", 75),
      ("0.5m patch leads", 48, "ea", 2.40)],
    ["Out of hours work at no extra cost.", "E&OE."], tax=0.2),
  S("Ampersand Networks Ltd", "4 Feb 2026", [
      ("NetBarn GS-48P 48-Port Gigabit PoE+ Managed Switch, 370W", 1, "no", 742),
      ("Engineer time - install, configure VLANs for voice", 3, "hr", 75),
      ("Cable management bars", 3, "no", 18),
      ("Patch cables", 50, "no", 1.95)],
    ["E&OE.", "Hardware payable with order."], tax=0.2),
  S("Ratchet & Byte", "06/02/2026", [
      ("48 port PoE switch (refurbished, 1 yr wty)", 1, None, 320),
      ("Fit and tidy, fixed price", 1, None, 280)],
    ["Old switch recycled free."], mode="total", nums=False))

C("IE11", "en", [],
  "Tree surgeons who both use the standard British Standard wording; one has an honest line extension slip.",
  "Large beech in back garden overhanging neighbour. Crown reduction. Also remove dead conifer by the shed.",
  S("Woodpecker Tree Care", "3 February 2026", [
      ("Beech crown reduction by approx 25%, to BS3998", 1, "tree", 720),
      ("Fell and remove dead conifer", 1, "tree", 180),
      ("Stump grinding", 1, "stump", 90)],
    ["All work to BS3998:2010.", "Check for TPO with the council is included.", "Arisings removed from site."], tax=0.2),
  S("Tall Order Arborists", "6/2/2026", [
      ("2x climbers + groundsman", 1.5, "day", 650, 925),
      ("Chipper and waste disposal", 1, "job", 140)],
    ["Works carried out in accordance with BS3998.", "Logs can be left if wanted."], mode="total"),
  S("R. Oakeshott Tree Services", "9th Feb 2026", [
      ("Beech - reduce crown 2 to 2.5m all round", None, None, None, 650),
      ("Conifer by shed - take down", None, None, None, 150),
      ("Clear away", None, None, None, 100)],
    ["Fully insured.", "No VAT charged."], mode="total", nums=False))

C("IE12", "en", [],
  "Catering quotes built on the buyer's headcount with market-standard per-head prices that coincide.",
  "Lunch for 45 at our training day, 19 Feb. 6 vegetarian, 2 gluten free. Drop off by 12:15.",
  S("Parsley Post Catering", "1/29/2026", [
      ("Sandwich & salad platter lunch", 45, "head", 14),
      ("Fruit platters", 3, "ea", 30),
      ("Delivery", 1, "ea", 25)],
    ["Dietary requirements catered for at no extra charge.", "Final numbers 3 business days ahead."], tax=0.0825),
  S("The Hungry Pelican", "01/30/2026", [
      ("Boxed lunch", 45, "pp", 14),
      ("Cold drinks", 45, "pp", 2),
      ("Delivery & setup", 1, "ea", 35)],
    ["GF and veg boxes labelled.", "Final headcount due 72 hours before."], tax=0.0825),
  S("Juniper Table", "Feb 2, 2026", [
      ("Hot buffet (2 mains, rice, salad)", 45, "person", 19),
      ("Disposable chafers & cutlery", 1, "set", 60)],
    ["50% deposit."], tax=0.0825))

C("IE13", "en", [],
  "Two gardeners-cum-pool firms independently quoting a simple job with round numbers; nearly identical because the job is tiny.",
  "Weekly pool clean, 8x4m pool, chlorine.",
  S("Bluebottle Pools", "4 Nov 2026", [
      ("Weekly clean & water test", 4, "visit", 80),
      ("Chemicals", 1, "month", 40)],
    ["GST inclusive.", "No contract."], mode="incl", tax=0.1),
  S("Sandpiper Pool Care", "6/11/2026", [
      ("Pool service (weekly)", 4, "wk", 80),
      ("Chemicals (average)", 1, "mth", 40)],
    ["All prices include GST.", "No lock in contract. Pay monthly."], mode="incl", tax=0.1),
  S("Dune Lane Maintenance", "09.11.26", [
      ("Full service fortnightly + quick skim alternate weeks", 1, "month", 310),
      ("Initial green-to-clean if needed", 1, "once", 0)],
    ["Chemicals included."], mode="incl", tax=0.1, nums=False))

C("IE14", "en", [],
  "Four printers answering a detailed spec; similar descriptions because they paste the spec, prices scattered.",
  "1000 x A5 flyers double sided on 150gsm silk\n250 x A2 posters\n2 x pull up banners 850x2000",
  S("Inkfinch Press", "8 Oct 2026", [
      ("A5 flyers double sided 150gsm silk", 1000, "ea", 0.06),
      ("A2 posters", 250, "ea", 0.72),
      ("Pull up banners 850x2000", 2, "ea", 52)],
    ["Artwork supplied print ready with 3mm bleed."], tax=0.2),
  S("Papertrail Print Co", "8/10/2026", [
      ("1000 x A5 flyers, D/S, 150gsm silk", 1, "job", 74),
      ("250 x A2 posters, 170gsm", 1, "job", 210),
      ("Pull up banners 850x2000", 2, "ea", 48)],
    ["Artwork to be supplied print ready with 3mm bleed.", "Free local delivery."], tax=0.2),
  S("Quoll Digital", "12.10.2026", [
      ("A5 flyers 1,000", 1, None, 58),
      ("A2 posters 250", 1, None, 265),
      ("Roller banner 85cm", 2, None, 65),
      ("Courier", 1, None, 12)],
    ["Proof by email, 48hr turnaround after approval."], tax=0.2, nums=False),
  S("Heron & Halftone", "13 October 2026", [
      ("Flyers A5 2pp", 1000, None, 0.08),
      ("Posters A2", 250, None, 0.95),
      ("Pull-up banner incl. case", 2, None, 60)],
    ["30 day account on approval."], tax=0.2))

C("IE15", "en", [],
  "Fence contractors count the same number of bays on site and use the same merchant's standard panel names.",
  "Storm took down the side fence, about 18m. Replace with closeboard or panels, concrete posts.",
  S("Ashgrove Fencing", "14 January 2026", [
      ("Lap panel 6ft x 5ft", 10, "ea", 42),
      ("Concrete slotted post 8ft", 11, "ea", 24),
      ("Concrete gravel board 6ft", 10, "ea", 18),
      ("Postmix", 22, "bag", 6.50),
      ("Labour and removal", 1, "job", 480)],
    ["Weather dependent.", "Payment on completion."], mode="total"),
  S("Hedgehog Property Maintenance", "16/01/2026", [
      ("Take down and tip old fence", 1, None, 150),
      ("Closeboard fencing with concrete posts, 18m", 18, "m", 72)],
    ["Payment on completion please."], mode="total", nums=False),
  S("Crowfoot Timber & Fencing", "19 Jan 2026", [
      ("Concrete slotted post 8ft", 11, "no", 27),
      ("Concrete gravel board 6ft", 10, "no", 16),
      ("Lap panel 6ft x 5ft", 10, "no", 39),
      ("Installation", 2, "day", 320),
      ("Waste", 1, "load", 90)],
    ["Posts set in concrete, allow 24h to cure.", "Weather dependent."], tax=0.2))

# ====================================================================
# INDEPENDENT, CHINESE (15)
# ====================================================================

C("IZ1", "zh", [],
  "三家照買方清單抄寫品名與順序(含買方打錯的「輕剛架」寫法)，各自定價。",
  "請依下列項目報價：\n1.舊有隔間拆除\n2.輕鋼架隔間 28平方公尺\n3.礦纖天花版 40平方公尺\n4.油漆粉刷\n5.廢棄物清運",
  S("宏圖室內裝修行", "115年8月3日", [
      ("舊有隔間拆除", 1, "式", 8000),
      ("輕鋼架隔間", 28, "m2", 1350),
      ("礦纖天花版", 40, "m2", 750),
      ("油漆粉刷", 1, "式", 14000),
      ("廢棄物清運", 1, "車", 5500)],
    ["本報價有效期限30天。", "不含消防及水電工程。"], tax=0.05),
  S("木星裝璜工程有限公司", "115/8/5", [
      ("舊有隔間拆除", 1, "式", 6500),
      ("輕鋼架隔間", 28, "平方公尺", 1480),
      ("礦纖天花版", 40, "平方公尺", 680),
      ("油漆粉刷(一底二度)", 96, "平方公尺", 160),
      ("廢棄物清運", 2, "車", 4000)],
    ["有效期限30天。", "付款：訂金30%、進場40%、驗收30%。"], tax=0.05),
  S("老陳統包", "8/6", [
      ("舊有隔間拆除＋廢棄物清運", 1, "式", 15000),
      ("輕鋼架隔間", 28, "㎡", 1200),
      ("礦纖天花版", 40, "㎡", 700),
      ("油漆粉刷", 1, "式", 12000)],
    ["實做實算。"], mode="total", nums=False))

C("IZ2", "zh", [],
  "三家用詞是業界制式條款、價格因同一市場而接近，都含稅整數價。",
  "飲水機濾心更換加保養，共5台。",
  S("清泉水科技行", "115/2/10", [
      ("三道濾心更換", 5, "台", 1200),
      ("機台清潔消毒", 5, "台", 300)],
    ["以上價格含稅。", "保固期間非人為損壞免費維修。"], mode="incl", tax=0.05),
  S("好水淨水企業社", "115年2月11日", [
      ("濾心組(PP+活性碳+樹脂)", 5, "組", 1150),
      ("保養工資", 5, "台", 350),
      ("水質檢測", 1, "次", 0)],
    ["含稅。", "保固期間非人為損壞免費維修。"], mode="incl", tax=0.05),
  S("源頭活水有限公司", "115年2月12日", [
      ("飲水機定期保養(含濾心)", 5, "台", 1600)],
    ["含稅價，月結30天。"], mode="incl", tax=0.05, nums=False))

C("IZ3", "zh", [],
  "三家都現場丈量得到相同窗戶尺寸(才數)，品名用窗簾業通稱，定價各異；一家有誠實的加總筆誤。",
  "客廳和兩間房間要做窗簾，想要遮光。",
  S("布可思議窗簾行", "115.3.18", [
      ("客廳落地窗 蛇形簾(遮光) 300x240", 80, "才", 95),
      ("主臥 羅馬簾 150x120", 20, "才", 110),
      ("次臥 捲簾 120x120", 16, "才", 75),
      ("軌道", 1, "式", 1500),
      ("安裝", 1, "式", 800)],
    ["訂製品恕不退換。", "約10個工作天。"], mode="total"),
  S("陽光織品有限公司", "2026/3/20", [
      ("客廳雙層簾(遮光布+紗) W300×H240", 1, "窗", 12800),
      ("主臥遮光簾 W150×H120", 1, "窗", 2600),
      ("次臥遮光捲簾 W120×H120", 1, "窗", 1400)],
    ["含軌道與安裝。", "訂金五成，訂製品恕不退換。"], mode="total", total=17800),
  S("小熊家飾", "3月21日", [
      ("遮光落地簾", 80, "才", 80),
      ("遮光捲簾(主臥、次臥)", 36, "才", 70),
      ("配件工資", 1, "式", 2000)],
    ["可到府看樣布。"], mode="total", nums=False))

C("IZ4", "zh", [],
  "三家都用同一套常見開立系統與制式欄位，檔案屬性類似但內容獨立。",
  "活動用帳篷租借：3x3公尺10頂、長桌20張、塑膠椅80張，4/18一天。",
  S("歡樂篷租賃行", "115年3月30日", [
      ("3x3帳篷", 10, "頂", 800),
      ("長桌(180cm)", 20, "張", 120),
      ("塑膠椅", 80, "張", 15),
      ("運費(來回)", 1, "式", 2500)],
    ["押金5,000元，歸還無損退還。", "風力過大請自行收起帳篷。"], tax=0.05, file={"creator": "Microsoft Excel", "author": "user", "created": "2026-03-30T14:20:00"}),
  S("台灣好棚有限公司", "115年4月1日", [
      ("帳篷 3×3M (含沙袋)", 10, "組", 950),
      ("會議長桌", 20, "張", 100),
      ("紅色塑膠椅", 80, "張", 12),
      ("搬運搭設工資", 1, "式", 3500)],
    ["需付訂金30%。", "雨天照常計費。"], tax=0.05, file={"creator": "Microsoft Excel", "author": "user", "created": "2026-04-01T09:05:00"}),
  S("阿財辦桌器材", "4/2", [
      ("帳篷", 10, None, 700),
      ("桌子", 20, None, 100),
      ("椅子", 80, None, 10),
      ("車資", 2, None, 1500)],
    ["現金。"], mode="total", nums=False))

C("IZ5", "zh", [],
  "兩家電梯保養商品項相似且都常見地把「帳」寫成「賬」，其他獨立。",
  "社區兩部電梯年度保養合約。",
  S("昇安電梯工程有限公司", "115年11月5日", [
      ("電梯定期保養(每部每月)", 24, "部月", 2200),
      ("年度安全檢查代辦", 2, "部", 3500)],
    ["每月匯款至本公司賬戶。", "24小時叫修服務。", "零件更換另行報價。"], tax=0.05),
  S("上樓機電股份有限公司", "115/11/9", [
      ("保養費 2部×12月", 24, "次", 2500),
      ("安檢規費及代辦", 2, "部", 3000),
      ("緊急照明電池更換", 2, "組", 900)],
    ["請於次月10日前入賬。", "全天候叫修，30分鐘內到場。"], tax=0.05),
  S("頂峰昇降設備行", "2026.11.10", [
      ("全責保養(含一般零件)", 12, "月", 6800)],
    ["鋼索、主機不含在全責範圍。"], tax=0.05, nums=False))

C("IZ6", "zh", [],
  "三家攝影師的項目自然類似、價格整數，且都用常見的「原檔不提供」條款。",
  "婚禮紀錄，3/14宴客(午宴)，要平面攝影加錄影。",
  S("時光膠囊影像", "115年1月15日", [
      ("平面攝影(宴客)", 1, "場", 16000),
      ("動態錄影(單機)", 1, "場", 18000),
      ("相本 10x10", 1, "本", 3500)],
    ["訂金5,000元。", "原始檔恕不提供。", "交件約60天。"], mode="total"),
  S("拾光映像工作室", "115年1月18日", [
      ("婚宴平面紀錄 攝影師1位", 1, "式", 15000),
      ("婚宴動態紀錄 雙機", 1, "式", 26000),
      ("交通費", 1, "式", 1000)],
    ["原檔恕不提供。", "訂金不退，可延期一次。"], mode="total"),
  S("喜鵲攝影", "1/20", [
      ("午宴平面+錄影套裝", 1, "套", 32000),
      ("快剪快播", 1, "支", 8000)],
    ["精修80張，全部毛片調色交付。"], mode="total", nums=False))

C("IZ7", "zh", [],
  "三家依買方指定型號報同一牌價，數量與品名一致屬正常。",
  "要買投影機跟布幕裝在會議室：投影機指定 ViewStar PX-750，布幕100吋電動。",
  S("視界科技有限公司", "115/9/1", [
      ("ViewStar PX-750 投影機", 1, "台", 23900),
      ("100吋電動布幕", 1, "組", 4500),
      ("吊架及HDMI線", 1, "式", 1800),
      ("安裝配線", 1, "式", 3500)],
    ["原廠保固三年。", "本報價單有效期限15天。"], tax=0.05),
  S("大眼仔影音行", "115年9月2日", [
      ("ViewStar PX-750", 1, "台", 23900),
      ("電動布幕100\"(16:10)", 1, "支", 3900),
      ("天吊架", 1, "支", 900),
      ("HDMI光纖線15M", 1, "條", 1600),
      ("施工費", 1, "式", 3000)],
    ["原廠保固三年(燈泡一年)。"], tax=0.05),
  S("立捷辦公設備", "2026/9/3", [
      ("投影機 ViewStar PX-750", 1, "台", 22500),
      ("布幕 100吋 電動", 1, "幅", 5200),
      ("安裝", 1, "式", 4000)],
    ["貨到付款。", "有效期限15天。"], tax=0.05, nums=False))

C("IZ8", "zh", [],
  "三家清潔公司都照社區公告坪數與項目抄寫，含同樣常見的「佈置/布置」與制式注意事項。",
  "社區大樓年度水塔清洗：地下室水塔2座(各20噸)、頂樓水塔3座(各10噸)。",
  S("藍海清潔企業社", "115年10月20日", [
      ("地下水塔清洗 20噸", 2, "座", 2500),
      ("頂樓水塔清洗 10噸", 3, "座", 1500),
      ("水質檢驗", 1, "式", 2000)],
    ["清洗當日停水約4小時，請事先公告住戶。", "附清洗前後照片。"], tax=0.05),
  S("淨淨環保工程有限公司", "115/10/22", [
      ("地下室水塔(20噸)清洗消毒", 2, "座", 2800),
      ("頂樓水塔(10噸)清洗消毒", 3, "座", 1500)],
    ["施工當日會停水，請管委會提前公告。", "提供清洗前中後照片。"], tax=0.05),
  S("好厝邊清潔行", "115.10.23", [
      ("水塔清洗(大)", 2, "座", 2200),
      ("水塔清洗(小)", 3, "座", 1200),
      ("馬達檢查", 1, "次", 500)],
    ["停水前一天幫忙貼公告。"], mode="total", nums=False))

C("IZ9", "zh", [],
  "兩家用相同的免費網路報價範本與制式備註，但品項結構、價格、數量估算皆獨立。",
  "網站改版，原本的公司官網太舊，要手機版，約10個頁面。",
  S("點點數位設計", "115年4月7日", [
      ("視覺設計", 10, "頁", 3500),
      ("RWD切版", 10, "頁", 2000),
      ("後台系統建置", 1, "式", 30000),
      ("主機網域(一年)", 1, "年", 4000)],
    ["感謝您的詢價，期待為您服務！", "本報價單自開立日起30日內有效。", "確認後請簽名回傳。"], tax=0.05, file={"creator": "Google Docs", "created": "2026-04-07T11:00:00"}),
  S("熊貓網頁工作室", "115年4月9日", [
      ("網站企劃與架構", 1, "式", 8000),
      ("版型設計(首頁+內頁)", 1, "式", 28000),
      ("程式開發(WordPress)", 1, "式", 25000),
      ("資料搬移上架", 12, "頁", 500)],
    ["感謝您的詢價，期待為您服務！", "本報價單自開立日起30日內有效。", "確認後請簽名回傳。"], tax=0.05, file={"creator": "Google Docs", "created": "2026-04-09T22:41:00"}),
  S("雲端方舟資訊", "115/4/10", [
      ("官網改版專案", 1, "案", 88000),
      ("年度維護", 1, "年", 12000)],
    ["分三期付款。"], tax=0.05))

C("IZ10", "zh", [],
  "三家防水抓漏依同一現場狀況提出不同工法，僅用語通用；其中一家單項乘算誠實筆誤。",
  "浴室漏水到樓下天花板，請來看。",
  S("滴水不漏抓漏工程", "115/5/20", [
      ("熱顯像儀檢測", 1, "次", 3000),
      ("浴室打除至結構層", 1, "式", 12000),
      ("防水層施作", 14, "m2", 1200),
      ("磁磚鋪貼(含料)", 14, "m2", 2800)],
    ["防水保固兩年。", "磁磚花色由屋主挑選。"], tax=0.05),
  S("阿明水電行", "5/21", [
      ("抓漏測試(試水)", 1, "次", 2000),
      ("更換排水管", 3, "m", 800, 2600),
      ("填縫及局部防水", 1, "式", 6500)],
    ["若仍漏再議。"], mode="total", nums=False),
  S("固安防水有限公司", "115年5月23日", [
      ("高壓灌注止漏(PU發泡)", 25, "針", 450),
      ("浴缸周邊矽利康重打", 1, "式", 2500),
      ("樓下天花板油漆修復", 1, "式", 4500)],
    ["保固一年，免打除。"], tax=0.05))

C("IZ11", "zh", [],
  "三家便當訂單依買方人數，單價都是行情整數，內容相似屬自然。",
  "研習會訂便當 120個，葷100素20，11/12中午送到。",
  S("阿嬤的灶腳便當", "11/1", [
      ("排骨便當", 100, "個", 100),
      ("素食便當", 20, "個", 100)],
    ["滿50個免運。", "請三天前確認數量。"], mode="total"),
  S("豐味餐盒有限公司", "115年11月2日", [
      ("雞腿餐盒(葷)", 100, "盒", 110),
      ("蔬食餐盒(素)", 20, "盒", 100),
      ("附湯", 120, "份", 10)],
    ["請三天前確認數量。", "可開立發票(已含稅)。"], mode="incl", tax=0.05),
  S("飯飯之交", "115/11/3", [
      ("葷食便當", 100, "個", 90),
      ("素食便當", 20, "個", 90),
      ("運費", 1, "趟", 200)],
    ["11:30前送達。"], mode="total", nums=False))

C("IZ12", "zh", [],
  "三家系統櫃依設計圖尺寸報價，因買方附圖所以尺寸一致；板材用業界通稱。",
  "依附圖做系統櫃：電視櫃W240、衣櫃W180×H240、書櫃W120×H200。",
  S("好收納系統家具", "115年6月10日", [
      ("電視櫃 W240", 8, "尺", 3200),
      ("衣櫃 W180×H240", 6, "尺", 6500),
      ("書櫃 W120×H200", 4, "尺", 4200),
      ("五金(緩衝鉸鍊)", 1, "式", 3800)],
    ["採用E1級塑合板。", "丈量後下單約30天安裝。"], tax=0.05),
  S("木匠兄妹設計", "115年6月12日", [
      ("系統電視矮櫃(240cm)", 1, "座", 22000),
      ("系統衣櫃(180×240cm)含抽屜3個", 1, "座", 42000),
      ("開放式書櫃(120×200cm)", 1, "座", 15000)],
    ["板材為E1低甲醛。", "簽約50%。"], tax=0.05),
  S("優格櫥櫃行", "6/13", [
      ("電視櫃", 240, "cm", 95),
      ("衣櫃", 180, "cm", 220),
      ("書櫃", 120, "cm", 135),
      ("運送安裝", 1, "式", 3000)],
    ["F1板材升級另加10%。"], mode="total", nums=False))

C("IZ13", "zh", [],
  "三家遊覽車依同一行程，油資過路費寫法是業界慣例，金額接近。",
  "員工旅遊 5/9-5/10 台中到花蓮兩天一夜，約38人。",
  S("順風通運有限公司", "115年4月2日", [
      ("43人座遊覽車", 2, "天", 13000),
      ("司機住宿", 1, "晚", 1200),
      ("過路停車費", 1, "式", 2000)],
    ["司機小費請自理。", "依法令每日行車時間不得超過11小時。"], tax=0.05),
  S("快樂行遊覽車客運", "115.4.3", [
      ("大型巴士(45座)二日", 1, "台", 28000),
      ("司機食宿", 1, "式", 1500)],
    ["含油資、過路費，停車費實支實付。", "依法令司機每日行車時間不得超過11小時。"], tax=0.05),
  S("山海旅運", "115/4/5", [
      ("中型巴士改大車 台中花蓮來回", 2, "日", 14000),
      ("乘客保險", 38, "人", 30)],
    ["訂金6000元。"], tax=0.05, nums=False))

C("IZ14", "zh", [],
  "兩家水族維護因市場行情單價相同、合計相同屬巧合，品項寫法與條件完全不同。",
  "公司大廳魚缸(5尺)每月保養。",
  S("魚樂無窮水族館", "115年7月1日", [
      ("每月到府保養(換水、刷缸、濾材清洗)", 2, "次", 900),
      ("飼料", 1, "罐", 200)],
    ["魚隻死亡不賠償，可代購。"], mode="total"),
  S("深藍水族企業社", "7/3", [
      ("魚缸清潔維護費(月)", 1, "月", 1600),
      ("硝化菌及水質穩定劑", 1, "組", 400)],
    ["月底收款。", "濾材每半年更換另計。"], mode="total", nums=False),
  S("珊瑚礁景觀缸", "2026/7/4", [
      ("5尺缸月保養", 1, "月", 2500)],
    ["每月兩次，含耗材。"], tax=0.05))

C("IZ15", "zh", [],
  "四家太陽能熱水器報價都照原廠規格抄寫容量與片數，價格與條件各自不同。",
  "民宿要裝太陽能熱水器，6個房間，現在用瓦斯。",
  S("日日熱能源行", "115年8月25日", [
      ("太陽能集熱板", 6, "片", 9500),
      ("不鏽鋼儲熱桶 500L", 1, "座", 28000),
      ("管路配置", 1, "式", 12000),
      ("安裝工資", 1, "式", 8000)],
    ["可協助申請政府補助。", "集熱板保固五年。"], tax=0.05),
  S("晴空綠能有限公司", "115/8/27", [
      ("太陽能熱水系統 500L/6片", 1, "套", 98000),
      ("電熱輔助加熱器", 1, "組", 4500),
      ("屋頂支架(抗風)", 1, "式", 9000)],
    ["可協助申請政府補助。", "整組保固五年，電熱管一年。"], tax=0.05),
  S("南風水電材料行", "8/28", [
      ("500公升熱水器含6片板", 1, "組", 92000),
      ("配管", 30, "米", 350),
      ("吊車", 1, "趟", 4000)],
    ["瓦斯熱水器可保留當備用。"], mode="total", nums=False),
  S("熱浪科技", "2026年8月30日", [
      ("真空管式集熱器(30管)", 4, "組", 16000),
      ("儲水桶 600公升", 1, "座", 36000),
      ("系統安裝含配管", 1, "式", 22000),
      ("智慧控制器", 1, "個", 3500)],
    ["保固三年。", "付款：訂金40%。"], tax=0.05))


# ====================================================================
# shuffle, write, validate
# ====================================================================
# Buyer requests as they were actually typed (several lines). "|" = line break.
REQUESTS = {
 "SE1": "Hi - need quotes to replace the extraction in our cafe kitchen.|Canopy approx 2.4m over the range and fryer|New fan|Ducting out the back wall|Must be done on a Monday (we're closed).",
 "SE2": "We want the garage floor epoxied.|Double garage, currently bare concrete with a few oil stains.|Please quote.",
 "SE3": "Quote please for club kit:|30 polo shirts, navy, mixed sizes|our logo embroidered on the chest|plus 30 caps if not too dear",
 "SE4": "Need solar quote for our house.|Roof faces north|About 6.6kW|Single phase|Interested in battery later, not now.",
 "SE5": "Year 5 residential trip, May 2027.|2 nights|58 pupils + 6 staff|Coast or outdoor centre|Please quote per head and any extras.",
 "SE6": "Looking for a photographer for our company's 25th anniversary evening.|Saturday 14 November, approx 5 hours|About 120 guests|Want edited photos within 2 weeks.",
 "SE7": "24 ergonomic task chairs for new office on level 3.|Adjustable arms preferred.|Delivery and assembly please.|Budget around S$250 each.",
 "SE8": "3 bedroom HDB, need system 3 aircon replaced.|Remove old unit, install new|Check piping",
 "SE9": "Scaffold needed for re-roof at 17 Penhallow Terrace.|Front and rear, two storey semi.|Start mid-January.",
 "SE10": "Our dental clinic has a 450 litre tropical tank in reception.|Looking for monthly maintenance.",
 "SE12": "Small bakery, 7 staff, need bookkeeping:|- monthly reconciliation|- payroll|- quarterly BAS|Currently on spreadsheets.",
 "SE13": "Front garden tidy and replant.|Hedge needs cutting back|Lawn is mostly moss|Would like low maintenance planting in the two beds.",
 "SE14": "Plantation shutters, white:|front bay (3 windows)|two bedroom windows|Please come and measure.",
 "SE15": "Need 18 data points run to desks|plus 2 for wifi access points in ceiling.|Comms cabinet in store room.|Suspended ceiling throughout.",
 "SZ1": "公司辦公室要換方塊地毯，約45坪。|舊的要拆掉運走。|希望週末施工。",
 "SZ2": "社區兒童遊戲區沙坑要換新沙。|沙坑大約4公尺乘5公尺|深30公分|請報價。",
 "SZ4": "幼兒園要做班服：|大班加中班共62人|T恤印園徽|另外老師8件",
 "SZ5": "大樓六樓外牆：|招牌拆除|外牆磁磚剝落修補|請安排勘查後報價。",
 "SZ6": "店裡的三層烤箱中層下火不熱。|型號 HB-306D|麻煩報價檢修。",
 "SZ7": "12/20搬家，請估價。|三房公寓五樓(有電梯)|搬到透天二樓|有一台直立鋼琴",
 "SZ8": "公司尾牙1/23晚上，餐廳包場。|約200人|需要音響、麥克風、燈光。",
 "SZ9": "廠房鐵皮屋頂要做隔熱防水。|地址是工業一路128號|請派人丈量報價。",
 "SZ10": "新開的工作室(行號)，想找記帳士。|每兩個月營業稅|年度結算",
 "SZ11": "店面鐵捲門故障。|想整組換新改電動|門寬大約三米",
 "SZ12": "倉庫要裝監視器：|門口2支、室內6支|要能手機看|錄影保存至少30天",
 "SZ13": "辦公室盆栽租賃加每月養護。|目前想放大盆8盆|小盆15盆",
 "SZ14": "餐廳每季消毒除蟲。|約60坪|有蟑螂和老鼠問題",
 "SZ15": "年度成果手冊印刷：|A4、48頁含封面|500本|1月15日前要拿到",
 "IE2": "Replace 8 windows with double glazed uPVC.|1930s semi.|White inside and out.",
 "IE3": "Deck oven for our new bakery:|3 deck, takes 2 trays per deck|three phase|We've seen the Fornaio F32 but open to others.",
 "IE4": "Moving from 2 bed flat in Austin to Round Rock, Saturday 6 June.|Sofa|Queen bed|Dining table + 4 chairs|approx 30 boxes|2nd floor, no elevator",
 "IE5": "Gutter replacement and fascia boards on bungalow.|White uPVC.",
 "IE6": "Annual servicing for 14 split air con units in our tuition centre.|Quarterly visits.",
 "IE9": "Repaint:|Hall (walls 48 m2)|Lounge (walls 41 m2, ceiling 22 m2)|Kids room (walls 33 m2)|We'll supply paint colour codes.",
 "IE10": "Replace office network switch.|We have 40 devices, need PoE for phones.|And tidy the rack.",
 "IE11": "Large beech in back garden overhanging neighbour. Crown reduction.|Also remove dead conifer by the shed.",
 "IE12": "Lunch for 45 at our training day, 19 Feb.|6 vegetarian, 2 gluten free.|Drop off by 12:15.",
 "IE13": "Weekly pool clean.|8x4m pool, chlorine.",
 "IE15": "Storm took down the side fence, about 18m.|Replace with closeboard or panels|Concrete posts",
 "IZ15": "民宿要裝太陽能熱水器。|6個房間|現在用瓦斯",
 "IZ2": "飲水機濾心更換加保養|共5台",
 "IZ3": "客廳和兩間房間要做窗簾。|想要遮光。",
 "IZ4": "活動用帳篷租借，4/18一天：|3x3公尺帳篷10頂|長桌20張|塑膠椅80張",
 "IZ5": "社區兩部電梯|年度保養合約",
 "IZ6": "婚禮紀錄：|3/14宴客(午宴)|要平面攝影加錄影",
 "IZ7": "會議室要買投影機跟布幕並安裝：|投影機指定 ViewStar PX-750|布幕100吋電動",
 "IZ8": "社區大樓年度水塔清洗：|地下室水塔2座(各20噸)|頂樓水塔3座(各10噸)",
 "IZ9": "公司官網改版：|原本的太舊|要手機版|約10個頁面",
 "IZ10": "浴室漏水到樓下天花板。|請來看。",
 "IZ11": "研習會訂便當 120個|葷100素20|11/12中午送到",
 "IZ12": "依附圖做系統櫃：|電視櫃W240|衣櫃W180×H240|書櫃W120×H200",
 "IZ13": "員工旅遊 5/9-5/10|台中到花蓮兩天一夜|約38人",
 "IZ14": "公司大廳魚缸(5尺)|每月保養",
}

# Buyers who only received two quotes: index of the sheet that is not part of the case.
DROP = {"SE1": 2, "SE13": 2, "SZ6": 0, "SZ13": 2, "IE8": 2, "IE13": 2, "IE15": 1, "IZ2": 2, "IZ5": 2}
WHY = {
 "SE1": "One installer made A and B from the same file, changing only letterhead and marking prices up by a flat percentage; a note typo survives in both.",
 "SZ6": "烘焙烤箱維修：兩張由同一人做，型號都打錯同一個字元，且工時與零件排列一致，價格稍改。",
 "IZ2": "兩家用詞是業界制式條款、價格因同一市場而接近，都含稅整數價。",
}


def finish(case, rng):
    """Apply requests, drop sheets, then put the pile in a random order (letters follow)."""
    key = case["key"]
    request = REQUESTS[key].replace("|", "\n") if key in REQUESTS else case["request"]
    why = WHY.get(key, case["why"])
    sheets = [s for i, s in enumerate(case["sheets"]) if DROP.get(key) != i]
    rng.shuffle(sheets)
    ren = {s["id"]: "ABCD"[i] for i, s in enumerate(sheets)}
    gone = [x for x in "ABCD"[:len(case["sheets"])] if x not in ren]
    assert not any(x in p for p in case["truth"]["shared"] for x in gone), key
    why = re.sub(r"(?<![A-Za-z0-9])[ABCD](?![A-Za-z0-9])(?! (?:lazy|sign) )",
                 lambda m: ren.get(m.group(0), m.group(0)), why)
    shared = sorted(sorted(ren[x] for x in p) for p in case["truth"]["shared"])
    for i, s in enumerate(sheets):
        s["id"] = "ABCD"[i]
    slips = [(k, ren[sid] if k == key else sid, w) for k, sid, w in SLIPS if k == key]
    return dict(case, request=request, why=why, sheets=sheets, truth=dict(shared=shared)), slips


def build():
    cases = CASES[:]
    rng = random.Random(41877)
    rng.shuffle(cases)
    out, mapping, slips = [], {}, []
    order = random.Random(9026)
    for i, c in enumerate(cases, 1):
        cid = "three-%02d" % i
        mapping[c["key"]] = cid
        c, sl = finish(copy.deepcopy(c), order)
        slips += sl
        d = dict(id=cid, lang=c["lang"], truth=c["truth"], why=c["why"], request=c["request"], sheets=c["sheets"])
        out.append(d)
    SLIPS[:] = slips
    return out, mapping


def validate(cases, mapping):
    num = (int, float)
    assert len(cases) == 60
    assert [c["id"] for c in cases] == ["three-%02d" % i for i in range(1, 61)]
    files = 0
    for c in cases:
        cid = c["id"]
        assert set(c) == {"id", "lang", "truth", "why", "request", "sheets"}, cid
        assert c["lang"] in ("en", "zh") and isinstance(c["request"], str) and c["why"], cid
        ids = [s["id"] for s in c["sheets"]]
        assert 2 <= len(ids) <= 4 and ids == list("ABCD"[:len(ids)]), cid
        assert len({s["letterhead"] for s in c["sheets"]}) == len(ids), cid
        pairs = {tuple(sorted(p)) for p in c["truth"]["shared"]}
        assert all(len(set(p)) == 2 and set(p) <= set(ids) for p in pairs), cid
        # transitivity
        for p, q in itertools.combinations(pairs, 2):
            x = set(p) ^ set(q)
            if set(p) & set(q):
                assert tuple(sorted(x)) in pairs, cid
        files += any("file" in s for s in c["sheets"])
        for s in c["sheets"]:
            assert set(s) <= {"id", "letterhead", "date", "lines", "subtotal", "tax", "total", "notes", "file"}, cid
            assert s["letterhead"] and s["date"] and s["lines"], cid
            assert all(isinstance(n, str) for n in s["notes"]), cid
            for k in ("subtotal", "tax", "total"):
                assert k not in s or isinstance(s[k], num), cid
            if "file" in s:
                assert set(s["file"]) <= {"author", "creator", "created"}, cid
            for l in s["lines"]:
                assert set(l) == {"no", "name", "qty", "unit", "unitPrice", "amount"}, cid
                assert l["name"] and (l["no"] is None or isinstance(l["no"], int)), cid
                assert l["unit"] is None or isinstance(l["unit"], str), cid
                for k in ("qty", "unitPrice", "amount"):
                    assert l[k] is None or isinstance(l[k], num), cid
    assert files <= 12, files
    sh = [c for c in cases if c["truth"]["shared"]]
    assert len(sh) == 30
    for c in cases:
        assert all(3 <= len(x["lines"]) <= 14 for x in c["sheets"]), c["id"]
        assert c["request"] == "" or 2 <= len(c["request"].split("\n")) <= 12, (c["id"], c["request"])
    for lang in ("en", "zh"):
        print(lang, "shared", sum(c["lang"] == lang for c in sh),
              "independent", sum(c["lang"] == lang and not c["truth"]["shared"] for c in cases))
    print("cases with file metadata:", files)
    print("line-count range:", min(len(s["lines"]) for c in cases for s in c["sheets"]),
          max(len(s["lines"]) for c in cases for s in c["sheets"]))
    for key, sid, what in SLIPS:
        print("slip", mapping[key], key, sid, what)


if __name__ == "__main__":
    cases, mapping = build()
    validate(cases, mapping)
    with open(os.path.join(HERE, "cases.json"), "w", encoding="utf-8") as f:
        json.dump(cases, f, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as f:
        assert len(json.load(f)) == 60
    import collections
    print("quotes per case:", sorted(collections.Counter(len(c["sheets"]) for c in cases).items()))
    print("shared pair positions:", sorted(collections.Counter("".join(p) for c in cases for p in c["truth"]["shared"]).items()))
    print("OK")
    print({k: mapping[k] for k in ("SE5", "SE7", "SE9", "SE12", "SE14", "SE2", "SZ2", "SZ5", "SZ7", "SZ9", "SZ11", "SZ13")})
