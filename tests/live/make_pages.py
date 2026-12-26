"""Draws the pages the live check sends to the reader: three phone-like photos (Chinese) and two PDFs (English). All companies are invented."""
import json, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.pdfgen import canvas
here = Path(__file__).parent
rnd = random.Random(7)
F = 'C:/Windows/Fonts/'
zh = {
 'A': dict(head='查無此行水電', font='kaiu.ttf', lines=[(1,'舊燈具拆除',6,300),(2,'LED平板燈安裝',12,1450),(3,'專用迴路配線',2,3800),(5,'總開關箱更換',1,9600),(6,'完工測試',1,1500)], notes=['保故期一年','施工約 3 個工作天']),
 'B': dict(head='並無此人電機', font='msjh.ttc', lines=[(1,'拆除既有燈具',6,350),(2,'平板燈（LED）',12,1390),(3,'新增專用迴路',2,4200),(4,'配電箱更新',1,8800),(5,'測試及清潔',1,2000)], notes=['保固兩年，燈具依原廠','付款：完工後七日內']),
 'C': dict(head='子虛工程有限公司', font='simsun.ttc', lines=[(1,'燈具拆除工資',6,336),(2,'平板燈具及安裝',12,1624),(3,'專用迴路',2,4256),(5,'開關箱汰換',1,10752),(6,'測試',1,1680)], notes=['完工後保故一年','報價有效期 15 天']),
}
for k, q in zh.items():
    im = Image.new('RGB', (1240, 1500), (252, 251, 246)); d = ImageDraw.Draw(im)
    big, mid = ImageFont.truetype(F + q['font'], 58), ImageFont.truetype(F + q['font'], 36)
    d.text((90, 90), q['head'], font=big, fill=(25, 25, 30)); d.text((960, 110), '報價單', font=mid, fill=(25, 25, 30))
    y = 240
    for x, t in ((90, '項次'), (210, '品名'), (760, '數量'), (900, '單價'), (1060, '金額')): d.text((x, y), t, font=mid, fill=(25, 25, 30))
    total = 0
    for no, name, n, p in q['lines']:
        y += 78; d.line((80, y - 14, 1170, y - 14), fill=(120, 120, 130), width=2); total += n * p
        for x, t in ((100, str(no)), (210, name), (780, str(n)), (900, f'{p:,}'), (1060, f'{n * p:,}')): d.text((x, y), t, font=mid, fill=(25, 25, 30))
    y += 90; d.line((80, y - 14, 1170, y - 14), fill=(60, 60, 70), width=3); d.text((900, y), '總計', font=mid, fill=(25, 25, 30)); d.text((1040, y), f'{total:,}', font=mid, fill=(25, 25, 30))
    for n in q['notes']: y += 80; d.text((90, y), n, font=mid, fill=(25, 25, 30))
    desk = Image.new('RGB', (1600, 1900), (112, 84, 60)); page = im.convert('RGBA').rotate(rnd.uniform(-4, 4), expand=True, resample=Image.BICUBIC); desk.paste(page, (150, 160), page)
    shade = Image.new('L', desk.size, 255); ImageDraw.Draw(shade).polygon([(0, 0), (700, 0), (200, 1900), (0, 1900)], fill=165)
    desk = Image.composite(desk, Image.new('RGB', desk.size, (20, 18, 25)), shade.filter(ImageFilter.GaussianBlur(120))).filter(ImageFilter.GaussianBlur(0.9))
    desk.save(here / f'zh-{k}.jpg', quality=78); q['total'] = total
en = {
 'A': dict(head='Nobody Signs', lines=[(1,'Take down old fascia',1,180.00),(2,'New shop sign, aluminium',1,1240.00),(3,'LED trough light',2,215.00),(4,'Vinyl for window',3,64.00)], notes=['Made in our own workshop.','Fixed with stainles bolts.']),
 'B': dict(head='Wasnt There Graphics', lines=[(1,'Remove existing sign',1,150.00),(2,'Aluminium tray sign',1,1395.00),(3,'Trough lights',2,189.00),(4,'Window vinyl',3,72.50)], notes=['Lead time three weeks.']),
}
for k, q in en.items():
    c = canvas.Canvas(str(here / f'en-{k}.pdf'), pagesize=(595, 842)); c.setAuthor('' if k == 'B' else 'nobody'); c.setFont('Helvetica-Bold', 20); c.drawString(50, 780, q['head']); c.setFont('Helvetica', 11); c.drawString(480, 784, 'QUOTATION'); y = 730
    for x, t in ((50, 'No.'), (90, 'Item'), (350, 'Qty'), (410, 'Unit price'), (490, 'Amount')): c.drawString(x, y, t)
    total = 0
    for no, name, n, p in q['lines']:
        y -= 24; total += n * p
        for x, t in ((50, str(no)), (90, name), (350, str(n)), (410, f'{p:,.2f}'), (490, f'{n * p:,.2f}')): c.drawString(x, y, t)
    y -= 30; c.drawString(410, y, 'Total'); c.drawString(490, y, f'{total:,.2f}'); q['total'] = total
    for n in q['notes']: y -= 26; c.drawString(50, y, n)
    c.save()
json.dump({'zh': zh, 'en': en}, open(here / 'truth.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
