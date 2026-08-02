import json
import re
import logging
import os

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ============ SOZLAMALAR ============
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8701886666:AAHfUOwLq08YFHvAXNPmP2fyPyrL-kK_6p0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDOOR_FILE = os.path.join(BASE_DIR, "indoor_data.json")
OUTDOOR_FILE = os.path.join(BASE_DIR, "outdoor_data.json")

# ============ MA'LUMOTLARNI YUKLASH ============
with open(INDOOR_FILE, encoding="utf-8") as f:
    _indoor_raw = json.load(f)
    INDOOR_BY_NUMBER = _indoor_raw["by_number"]
    INDOOR_BY_SAP = _indoor_raw["by_sap"]

with open(OUTDOOR_FILE, encoding="utf-8") as f:
    _outdoor_raw = json.load(f)
    OUTDOOR_BY_NUMBER = _outdoor_raw["by_number"]
    OUTDOOR_BY_SAP = _outdoor_raw["by_sap"]

# ============ HOLATLAR ============
WAITING_INDOOR, WAITING_OUTDOOR = range(2)

# ============ TARJIMALAR ============
TEXTS = {
    "ru": {
        "choose_lang": "🌐 Выберите язык / Tilni tanlang / Choose language:",
        "welcome": "Добро пожаловать! 👋\nЭтот бот проверяет совместимость внутреннего и внешнего блоков кондиционера.\n\nВыберите способ проверки:",
        "check_serial_btn": "🔍 Проверить по серийному номеру",
        "check_sap_btn": "🔢 Проверить по SAP коду",
        "change_lang_btn": "🌐 Сменить язык",
        "ask_indoor_serial": "Введите серийный номер 1-го кондиционера (внутренний блок):",
        "ask_outdoor_serial": "Теперь введите серийный номер 2-го кондиционера (внешний блок):",
        "ask_indoor_sap": "Введите SAP код 1-го кондиционера (внутренний блок), например: FKN0020BEL-IN",
        "ask_outdoor_sap": "Теперь введите SAP код 2-го кондиционера (внешний блок):",
        "invalid_code": "⚠️ Не удалось распознать код из этого номера. Проверьте и отправьте ещё раз.",
        "indoor_not_found": "❌ Внутренний блок с кодом «{code}» не найден в базе. Проверьте номер и попробуйте снова.",
        "outdoor_not_found": "❌ Внешний блок с кодом «{code}» не найден в базе. Проверьте номер и попробуйте снова.",
        "no_match_data": "⚠️ Данные о совместимости не определены.\nПожалуйста, обратитесь к технологу для уточнения совместимости.",
        "match_yes": "✅ Соответствие найдено! Кондиционеры совместимы.\n\nВнутренний блок: {in_des}\nВнешний блок: {out_des}\nКод комплектности: {code}",
        "match_no": "❌ Соответствие не совпадает. Кондиционеры НЕ совместимы.\n\nВнутренний блок: {in_des} (код: {in_code})\nВнешний блок: {out_des} (код: {out_code})",
        "check_again_btn": "🔄 Проверить ещё раз",
        "main_menu_btn": "🏠 Главное меню",
    },
    "en": {
        "choose_lang": "🌐 Choose language / Tilni tanlang / Выберите язык:",
        "welcome": "Welcome! 👋\nThis bot checks compatibility between indoor and outdoor AC units.\n\nChoose a check method:",
        "check_serial_btn": "🔍 Check by serial number",
        "check_sap_btn": "🔢 Check by SAP code",
        "change_lang_btn": "🌐 Change language",
        "ask_indoor_serial": "Enter the serial number of the 1st unit (indoor):",
        "ask_outdoor_serial": "Now enter the serial number of the 2nd unit (outdoor):",
        "ask_indoor_sap": "Enter the SAP code of the 1st unit (indoor), e.g.: FKN0020BEL-IN",
        "ask_outdoor_sap": "Now enter the SAP code of the 2nd unit (outdoor):",
        "invalid_code": "⚠️ Could not read a valid code from this number. Please check and send again.",
        "indoor_not_found": "❌ Indoor unit with code «{code}» was not found in the database. Please check and try again.",
        "outdoor_not_found": "❌ Outdoor unit with code «{code}» was not found in the database. Please check and try again.",
        "no_match_data": "⚠️ Compatibility data is not defined.\nPlease contact the technologist to clarify compatibility.",
        "match_yes": "✅ Match found! The units are compatible.\n\nIndoor unit: {in_des}\nOutdoor unit: {out_des}\nCompleteness code: {code}",
        "match_no": "❌ Match not found. The units are NOT compatible.\n\nIndoor unit: {in_des} (code: {in_code})\nOutdoor unit: {out_des} (code: {out_code})",
        "check_again_btn": "🔄 Check again",
        "main_menu_btn": "🏠 Main menu",
    },
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Choose language / Выберите язык:",
        "welcome": "Xush kelibsiz! 👋\nBu bot konditsanerning ichki va tashqi blok mosligini tekshiradi.\n\nTekshirish usulini tanlang:",
        "check_serial_btn": "🔍 Seriya raqami bilan tekshirish",
        "check_sap_btn": "🔢 SAP kod bilan tekshirish",
        "change_lang_btn": "🌐 Tilni o'zgartirish",
        "ask_indoor_serial": "1-konditsaner (ichki blok) seriya raqamini yuboring:",
        "ask_outdoor_serial": "Endi 2-konditsaner (tashqi blok) seriya raqamini yuboring:",
        "ask_indoor_sap": "1-konditsaner (ichki blok) SAP kodini yuboring, masalan: FKN0020BEL-IN",
        "ask_outdoor_sap": "Endi 2-konditsaner (tashqi blok) SAP kodini yuboring:",
        "invalid_code": "⚠️ Bu raqamdan kod aniqlanmadi. Tekshirib qaytadan yuboring.",
        "indoor_not_found": "❌ «{code}» kodli ichki blok bazada topilmadi. Raqamni tekshirib qaytadan yuboring.",
        "outdoor_not_found": "❌ «{code}» kodli tashqi blok bazada topilmadi. Raqamni tekshirib qaytadan yuboring.",
        "no_match_data": "⚠️ Moslik ma'lumotlari aniqlanmadi.\nIltimos, moslikni aniqlashtirish uchun texnologga murojaat qilishingizni so'raymiz.",
        "match_yes": "✅ Moslik topildi! Bu konditsanerlar mos keladi.\n\nIchki blok: {in_des}\nTashqi blok: {out_des}\nKomplekt kodi: {code}",
        "match_no": "❌ Moslik to'g'ri kelmadi. Bu konditsanerlar mos kelmaydi.\n\nIchki blok: {in_des} (kod: {in_code})\nTashqi blok: {out_des} (kod: {out_code})",
        "check_again_btn": "🔄 Qayta tekshirish",
        "main_menu_btn": "🏠 Bosh menyu",
    },
}


def t(context: ContextTypes.DEFAULT_TYPE, key: str) -> str:
    lang = context.user_data.get("lang", "uz")
    return TEXTS[lang][key]


def extract_serial_code(serial: str):
    """Seriya raqamidan 5 harfli asosiy kodni ajratib olish."""
    s = re.sub(r"[^A-Za-z0-9]", "", serial).upper()
    m = re.match(r"^\d+([A-Z0-9]{5})", s)
    if m:
        return m.group(1)
    if len(s) >= 5:
        return s[:5]
    return None


def normalize_sap(sap: str):
    s = sap.strip().upper()
    return s if s else None


def lang_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇺🇿 O'zbek", callback_data="lang_uz"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def main_menu_keyboard(context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(t(context, "check_serial_btn"), callback_data="check_serial")],
        [InlineKeyboardButton(t(context, "check_sap_btn"), callback_data="check_sap")],
        [InlineKeyboardButton(t(context, "change_lang_btn"), callback_data="change_lang")],
    ]
    return InlineKeyboardMarkup(keyboard)


def after_result_keyboard(context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "serial")
    again_cb = "check_serial" if mode == "serial" else "check_sap"
    keyboard = [
        [InlineKeyboardButton(t(context, "check_again_btn"), callback_data=again_cb)],
        [InlineKeyboardButton(t(context, "main_menu_btn"), callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


# ============ HANDLERLAR ============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        TEXTS["uz"]["choose_lang"], reply_markup=lang_keyboard()
    )
    return ConversationHandler.END


async def language_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = query.data.split("_")[1]
    context.user_data["lang"] = lang
    await query.edit_message_text(
        t(context, "welcome"), reply_markup=main_menu_keyboard(context)
    )
    return ConversationHandler.END


async def change_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        TEXTS["uz"]["choose_lang"], reply_markup=lang_keyboard()
    )
    return ConversationHandler.END


async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        t(context, "welcome"), reply_markup=main_menu_keyboard(context)
    )
    return ConversationHandler.END


def _clear_check_state(context: ContextTypes.DEFAULT_TYPE):
    for k in ("indoor_designation", "indoor_komplekt"):
        context.user_data.pop(k, None)


async def check_start_serial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["mode"] = "serial"
    _clear_check_state(context)
    await query.edit_message_text(t(context, "ask_indoor_serial"))
    return WAITING_INDOOR


async def check_start_sap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["mode"] = "sap"
    _clear_check_state(context)
    await query.edit_message_text(t(context, "ask_indoor_sap"))
    return WAITING_INDOOR


def _lookup_indoor(context, raw_text):
    mode = context.user_data.get("mode", "serial")
    if mode == "serial":
        code = extract_serial_code(raw_text)
        if not code:
            return None, None
        return code, INDOOR_BY_NUMBER.get(code)
    else:
        code = normalize_sap(raw_text)
        if not code:
            return None, None
        return code, INDOOR_BY_SAP.get(code)


def _lookup_outdoor(context, raw_text):
    mode = context.user_data.get("mode", "serial")
    if mode == "serial":
        code = extract_serial_code(raw_text)
        if not code:
            return None, None
        return code, OUTDOOR_BY_NUMBER.get(code)
    else:
        code = normalize_sap(raw_text)
        if not code:
            return None, None
        return code, OUTDOOR_BY_SAP.get(code)


async def receive_indoor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw_text = update.message.text.strip()
    mode = context.user_data.get("mode", "serial")
    code, record = _lookup_indoor(context, raw_text)

    if code is None:
        await update.message.reply_text(t(context, "invalid_code"))
        return WAITING_INDOOR

    if not record:
        await update.message.reply_text(t(context, "indoor_not_found").format(code=code))
        return WAITING_INDOOR

    context.user_data["indoor_designation"] = record.get("designation", "")
    context.user_data["indoor_komplekt"] = record.get("komplekt", "")

    ask_key = "ask_outdoor_serial" if mode == "serial" else "ask_outdoor_sap"
    await update.message.reply_text(t(context, ask_key))
    return WAITING_OUTDOOR


async def receive_outdoor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw_text = update.message.text.strip()
    code, record = _lookup_outdoor(context, raw_text)

    if code is None:
        await update.message.reply_text(t(context, "invalid_code"))
        return WAITING_OUTDOOR

    if not record:
        await update.message.reply_text(t(context, "outdoor_not_found").format(code=code))
        return WAITING_OUTDOOR

    outdoor_designation = record.get("designation", "")
    outdoor_komplekt = record.get("komplekt", "")
    indoor_designation = context.user_data.get("indoor_designation", "")
    indoor_komplekt = context.user_data.get("indoor_komplekt", "")

    # 3-holat: ikkala blok ham topildi, lekin komplekt kodi bo'sh (yetarli emas)
    if not indoor_komplekt or not outdoor_komplekt:
        await update.message.reply_text(
            t(context, "no_match_data"), reply_markup=after_result_keyboard(context)
        )
        return ConversationHandler.END

    # 1-holat: moslik topildi
    if indoor_komplekt.strip().upper() == outdoor_komplekt.strip().upper():
        msg = t(context, "match_yes").format(
            in_des=indoor_designation,
            out_des=outdoor_designation,
            code=indoor_komplekt,
        )
    # 2-holat: moslik to'g'ri kelmadi
    else:
        msg = t(context, "match_no").format(
            in_des=indoor_designation,
            in_code=indoor_komplekt,
            out_des=outdoor_designation,
            out_code=outdoor_komplekt,
        )

    await update.message.reply_text(msg, reply_markup=after_result_keyboard(context))
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        t(context, "welcome"), reply_markup=main_menu_keyboard(context)
    )
    return ConversationHandler.END


def main():
    application = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(check_start_serial, pattern="^check_serial$"),
            CallbackQueryHandler(check_start_sap, pattern="^check_sap$"),
        ],
        states={
            WAITING_INDOOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_indoor)],
            WAITING_OUTDOOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_outdoor)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(language_chosen, pattern="^lang_"))
    application.add_handler(CallbackQueryHandler(change_lang, pattern="^change_lang$"))
    application.add_handler(CallbackQueryHandler(main_menu, pattern="^main_menu$"))
    application.add_handler(conv_handler)

    logger.info("Bot ishga tushdi...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
