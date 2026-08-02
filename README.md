# Konditsaner moslik bot

Ichki va tashqi blok konditsanerlar mosligini tekshiruvchi Telegram bot.

## Fayllar

- `bot.py` — botning asosiy kodi
- `indoor_data.json` — ichki blok kodlari bazasi (549 ta)
- `outdoor_data.json` — tashqi blok kodlari bazasi (501 ta)
- `requirements.txt` — kerakli kutubxonalar

## Ishga tushirish

1. Python 3.9+ o'rnatilgan bo'lishi kerak.
2. Shu papkada terminal oching va kutubxonani o'rnating:

```bash
pip install -r requirements.txt
```

3. Botni ishga tushiring:

```bash
python bot.py
```

Token `bot.py` faylida allaqachon yozilgan (siz yuborgan token). Xavfsizlik uchun tavsiya: tokenni environment variable orqali berish yaxshiroq:

```bash
export BOT_TOKEN="8701886666:AAHfUOwLq08YFHvAXNPmP2fyPyrL-kK_6p0"
python bot.py
```

## Bot qanday ishlaydi

1. `/start` — til tanlash (RU / EN / UZ)
2. Bosh menyuda 2 ta tekshirish usuli tanlanadi:
   - **Seriya raqami bilan tekshirish** — seriya raqamidan 5 harfli kod ajratib olinadi
   - **SAP kod bilan tekshirish** — to'liq SAP kod (masalan `FKN0020BEL-IN`) kiritiladi
3. 1-konditsaner (ichki blok) kodi so'raladi
4. 2-konditsaner (tashqi blok) kodi so'raladi
5. Bot 3 xil natija berishi mumkin:
   - ✅ **Mos keladi** — ikkala blokning КОМПЛЕКТНОСТЬ kodi bir xil (masalan ikkalasi ham `C5`)
   - ❌ **Mos kelmaydi** — kodlar boshqa-boshqa (masalan biri `C5`, ikkinchisi `X3`)
   - ⚠️ **Ma'lumotlari aniqlanmadi** — kod bazada topildi, lekin uning КОМПЛЕКТНОСТЬ katakchasi bo'sh (bunday holda foydalanuvchiga texnologga murojaat qilish tavsiya etiladi)

## Kod ajratish mantig'i

**Seriya raqami rejimi:** boshidagi raqamlar (masalan `113`) tashlab, keyingi 5 ta belgi (harf/raqam aralash) asosiy kod sifatida olinadi:

`113EWAAXN600308` → `EWAAX`

**SAP kod rejimi:** butun kiritilgan matn (masalan `FKN0020BEL-IN`) to'g'ridan-to'g'ri qidiriladi.

## Moslik tekshirish mantig'i

- Ikkala faylda ham **"КОМПЛЕКТНОСТЬ"** ustuni bor (masalan: `C5`, `A3`, `M3`).
- Ichki blokning kodi (NUMBER yoki FOREIGN/SAP) orqali uning КОМПЛЕКТНОСТЬ qiymati topiladi.
- Tashqi blokning kodi orqali ham uning КОМПЛЕКТНОСТЬ qiymati topiladi.
- Ikkalasi solishtiriladi:
  - Bir xil → ✅ mos
  - Har xil → ❌ mos emas
  - Bittasi (yoki ikkalasi) bo'sh → ⚠️ ma'lumot yetarli emas, texnologga murojaat

## Muhim eslatma

`indoor_data.json` va `outdoor_data.json` fayllari sizning joriy Excel fayllaringizdan tayyorlangan (ham NUMBER, ham SAP/FOREIGN kod bo'yicha qidiruv jadvallari bilan). Agar kelajakda fayllar yangilansa, menga yangi XML/Excel fayllarni yuboring — men ularni qayta JSON formatga o'tkazib beraman.

Statistika: 549 ichki blokdan 514 tasida, 501 tashqi blokdan 474 tasida КОМПЛЕКТНОСТЬ kodi bor. Qolganlari uchun bot "texnologga murojaat qiling" javobini beradi.
