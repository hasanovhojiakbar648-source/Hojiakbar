# Telegram Quiz Bot (UZ/RU/EN)

Bu loyiha 3 tilda ishlaydigan Telegram quiz bot:
- Ism-familiya qabul qiladi
- Til tanlaydi: O'zbek / Русский / English
- Test raqamini tanlaydi
- Tanlangan test bo'yicha quiz savollarni beradi
- `start` va `finish` funksiyalari mavjud

## 1) Bot token olish

1. Telegram'da `@BotFather` ga kiring
2. `/newbot` buyrug'i bilan bot yarating
3. Olingan tokenni saqlang

## 2) O'rnatish

```bash
cd telegram-quiz-bot
python -m venv .venv
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:BOT_TOKEN="SIZNING_TOKENINGIZ"
python bot.py
```

Linux/macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN="SIZNING_TOKENINGIZ"
python bot.py
```

## 3) Ishlatish

Telegram bot chatida:
- `/start` -> ism-familiya kiriting
- tilni tanlang
- test raqamini tanlang
- savollarga javob bering
- istalgan vaqtda `/finish` yoki `Finish` tugmasi bilan yakunlang

## Eslatma

Savollar `bot.py` ichidagi `TESTS` obyektida turadi. O'zingizga mos testlarni shu yerda ko'paytirishingiz mumkin.
