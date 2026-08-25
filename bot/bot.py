import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiocryptopay import AioCryptoPay, Networks
from aiohttp import web
from dotenv import load_dotenv
from database import Database

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
CRYPTO_WALLET_KEY = os.getenv("CRYPTO_PAY_TOKEN")
API_PORT = int(os.getenv("API_PORT"))
DOWNLOAD_URL = os.getenv("DOWNLOAD_URL")
DEMO_VIDEO_FILE_ID = os.getenv("DEMO_VIDEO_FILE_ID")
SUPPORT_GROUP_ID = os.getenv("SUPPORT_GROUP_ID")


ADMIN_IDS = [8810050821, 7789671642]

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = Database()

crypto = AioCryptoPay(token=CRYPTO_WALLET_KEY, network=Networks.MAIN_NET)

class SupportStates(StatesGroup):
    waiting_for_message = State()

TEXTS = {
    'ru': {
        'start_text': (
            "🤖 **BJCounter — AI Assistant Overlay**\n\n"
            "Программа распознает карты на столе онлайн-казино в реальном времени с помощью нейросети "
            "и показывает счёт карт по базовой стратегии Hi-Lo.\n\n"
            "Ваш Telegram ID: `{user_id}`\n"
            "Стоимость подписки: **7.29 USDT**"
        ),
        'btn_lang': "🌐 Сменить язык / Change Language",
        'btn_details': "📖 Подробнее (Логика и Демо)",
        'btn_buy': "💳 Оплатить 7.29 USDT",
        'btn_download': "📥 Скачать программу",
        'btn_support': "🎧 Написать в поддержку",
        'btn_back': "⬅️ Назад",
        'lang_title': "Выберите язык / Choose language:",
        'details_text': (
            "🧠 **О модели и точности:**\n"
            "Программа привязывается к железу и Telegram ID.\n"
            "Только для Windows 10/11\n"
            "Модель обучена на массиве изображений столов разных онлайн-казино. "
            "Точность распознавания карт — около 97%.\n\n"
            "⚙️ **Алгоритм подсчёта v1.1:**\n"
            "В софт встроен трекинг объектов с заморозкой классов. Карта фиксируется только после того, как "
            "неподвижно пролежит на столе несколько кадров. Перекрытия руками дилера или временные блики в большинстве случаев "
            "не сбивают счётчик и не вызывают повторный зачёт.\n\n"
            "💡 **Рекомендации для максимальной точности:**\n"
            "• Выделяйте в окне захвата только рабочую область стола.\n"
            "• Для идеального срабатывания заходите на столы с минимальным количеством игроков (1–2 бокса или Heads-Up). "
            "Это сводит к нулю визуальный шум.\n\n"
            "📺 **Видео-демонстрация работы прикреплена ниже:**"
        ),
        'already_paid': "У вас уже есть активная подписка!",
        'invoice_created': "Счёт создан!\n\nСумма: **7.29 USDT**\nНажмите кнопку ниже для оплаты:",
        'check_pay': "🔄 Проверить оплату",
        'pay_success': "🎉 **Оплата успешно получена!**\n\nТеперь вы можете скачать программу.",
        'pay_failed': "❌ Оплата еще не поступила. Попробуйте через пару секунд.",
        'download_ok': "✅ **Доступ подтверждён!**\n\nСкачать архив: [BJCounter_v1.0.zip]({url})\n\nВаш ID для входа: `{user_id}`",
        'download_fail': "❌ У вас нет активной подписки. Сначала оплатите доступ."
    },
    'en': {
        'start_text': (
            "🤖 **BJ Counter — AI Assistant Overlay**\n\n"
            "The application detects dealer cards on screen in real-time using a custom neural network "
            "and calculates card count using the Hi-Lo basic strategy.\n\n"
            "Your Telegram ID: `{user_id}`\n"
            "Subscription price: **7.29 USDT**"
        ),
        'btn_lang': "🌐 Change Language / Сменить язык",
        'btn_details': "📖 Details (Logic & Demo)",
        'btn_buy': "💳 Pay 7.29 USDT",
        'btn_download': "📥 Download App",
        'btn_support': "🎧 Contact Support",
        'btn_back': "⬅️ Back",
        'lang_title': "Choose language / Выберите язык:",
        'details_text': (
            "🧠 **About Model & Accuracy:**\n"
            "The program is bound to your hardware and Telegram ID.\n"
            "Only for Windows 10/11\n"
            "The model is trained on a large dataset of various online casino tables. "
            "Card recognition accuracy is around 97%.\n\n"
            "⚙️ **Counting Algorithm v1.1:**\n"
            "Built-in object tracking with class locking. A card is only registered after "
            "remaining stationary on the table for several frames. Dealer hand overlaps or temporary glare "
            "will not mess up the count or trigger duplicate entries in most cases.\n\n"
            "💡 **Recommendations for Maximum Accuracy:**\n"
            "• Select only the active table area in the capture window.\n"
            "• For best results, join tables with a minimal number of players (1–2 seats or Heads-Up). "
            "This reduces visual noise to zero.\n\n"
            "📺 **Video demonstration attached below:**"
        ),
        'already_paid': "You already have an active subscription!",
        'invoice_created': "Invoice created!\n\nAmount: **7.29 USDT**\nClick below to proceed:",
        'check_pay': "🔄 Check Payment",
        'pay_success': "🎉 **Payment received!**\n\nYou can now download the app.",
        'pay_failed': "❌ Payment not detected yet. Try again in a few seconds.",
        'download_ok': "✅ **Access Granted!**\n\nDownload archive: [BJCounter_v1.0.zip]({url})\n\nYour login ID: `{user_id}`",
        'download_fail': "❌ Active subscription required."
    }
}

def get_main_keyboard(user_id, lang):
    t = TEXTS[lang]
    builder = ReplyKeyboardBuilder()

    return types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=t['btn_lang'], callback_data="open_lang")],
        [types.InlineKeyboardButton(text=t['btn_details'], callback_data="open_details")],
        [types.InlineKeyboardButton(text=t['btn_buy'], callback_data="buy")],
        [types.InlineKeyboardButton(text=t['btn_download'], callback_data="download")],
        [types.InlineKeyboardButton(text=t['btn_support'], callback_data="support")]
    ])

def get_admin_reply_keyboard(user_id):
    if user_id in ADMIN_IDS:
        builder = ReplyKeyboardBuilder()
        builder.button(text="📊 Статистика")
        return builder.as_markup(resize_keyboard=True)
    return types.ReplyKeyboardRemove()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username

    db.add_or_update_user(telegram_id=user_id, username=username)

    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    await message.answer(
        t['start_text'].format(user_id=user_id),
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(user_id, lang)
    )
    
    if user_id in ADMIN_IDS:
        await message.answer("🛠 Панель управления администратора:", reply_markup=get_admin_reply_keyboard(user_id))


@dp.message(lambda message: message.text == "📊 Статистика")
async def show_stats_handler(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    start_date = "2026-08-14"
    end_date = "2026-08-31"

    total_users = db.get_stats_registered(start_date, end_date)
    total_paid = db.get_stats_paid(start_date, end_date)

    stats_text = (
        f"Период: {start_date} — {end_date}\n\n"
        f"👥 Пришло людей (запустили /start): {total_users}\n"
        f"💰 Купили подписку (has_paid = 1): {total_paid}"
    )

    await message.answer(stats_text)

@dp.callback_query(lambda c: c.data == "open_lang")
async def process_open_lang(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang_ru"),
            types.InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang_en")
        ],
        [types.InlineKeyboardButton(text=t['btn_back'], callback_data="back_to_main")]
    ])

    await callback_query.message.edit_text(t['lang_title'], reply_markup=kb)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data.startswith("set_lang_"))
async def process_set_lang(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    new_lang = callback_query.data.split("_")[2]

    db.set_user_language(user_id, new_lang)
    t = TEXTS[new_lang]

    await callback_query.message.edit_text(
        t['start_text'].format(user_id=user_id),
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(user_id, new_lang)
    )
    await callback_query.answer("Language updated!")

@dp.callback_query(lambda c: c.data == "back_to_main")
async def process_back_main(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    try:
        await callback_query.message.delete()
    except Exception:
        pass

    await callback_query.message.answer(
        t['start_text'].format(user_id=user_id),
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(user_id, lang)
    )
    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "open_details")
async def process_open_details(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=t['btn_back'], callback_data="back_to_main")]
    ])

    await callback_query.answer()

    await callback_query.message.edit_text(
        t['details_text'],
        parse_mode="Markdown",
        disable_web_page_preview=True,
        reply_markup=kb
    )

    try:
        await callback_query.message.answer_video(video=DEMO_VIDEO_FILE_ID)
    except Exception as e:
        print(f"[ERROR] Ошибка отправки видео: {e}")

@dp.callback_query(lambda c: c.data == "buy")
async def process_buy(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT has_paid FROM users WHERE telegram_id = ?", (user_id,))
        row = cursor.fetchone()

    if row and row[0] == 1:
        await callback_query.message.answer(t['already_paid'])
        await callback_query.answer()
        return

    invoice = await crypto.create_invoice(
        asset='USDT',
        amount=7.29,
        description='BJ Counter Subscription',
        payload=str(user_id)
    )

    pay_url = invoice.bot_invoice_url if hasattr(invoice, 'bot_invoice_url') else invoice.mini_app_invoice_url

    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="💵 Link / Ссылка", url=pay_url)],
        [types.InlineKeyboardButton(text=t['check_pay'], callback_data=f"check_pay_{invoice.invoice_id}")],
        [types.InlineKeyboardButton(text=t['btn_back'], callback_data="back_to_main")]
    ])

    await callback_query.message.answer(t['invoice_created'], parse_mode="Markdown", reply_markup=kb)
    await callback_query.answer()

@dp.callback_query(lambda c: c.data.startswith("check_pay_"))
async def process_check_pay(callback_query: types.CallbackQuery):
    invoice_id = int(callback_query.data.split("_")[2])
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    try:
        invoices = await crypto.get_invoices(invoice_ids=invoice_id)
        invoice = invoices[0] if isinstance(invoices, list) else invoices

        if invoice and invoice.status == 'paid':
            db.add_or_update_user(telegram_id=user_id, username=callback_query.from_user.username, has_paid=1)
            await callback_query.message.answer(t['pay_success'], parse_mode="Markdown")
            await callback_query.answer("OK!")
        else:
            await callback_query.answer(t['pay_failed'], show_alert=True)

    except Exception as e:
        print(f"[ERROR] Check pay: {e}")
        await callback_query.answer("Error checking invoice.", show_alert=True)

@dp.callback_query(lambda c: c.data == "download")
async def process_download(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    lang = db.get_user_language(user_id)
    t = TEXTS[lang]

    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT has_paid FROM users WHERE telegram_id = ?", (user_id,))
        row = cursor.fetchone()

    if row and row[0] == 1:
        download_url = DOWNLOAD_URL
        await callback_query.message.answer(
            t['download_ok'].format(url=download_url, user_id=user_id),
            parse_mode="Markdown"
        )
    else:
        await callback_query.message.answer(t['download_fail'])

    await callback_query.answer()

@dp.callback_query(lambda c: c.data == "support")
async def process_support(callback_query: types.CallbackQuery, state: FSMContext):
    lang = db.get_user_language(callback_query.from_user.id)
    text = "Напишите ваше сообщение для поддержки:" if lang == 'ru' else "Please enter your message for support:"
    await callback_query.message.answer(text)
    await state.set_state(SupportStates.waiting_for_message)
    await callback_query.answer()

@dp.message(SupportStates.waiting_for_message)
async def forward_to_support(message: types.Message, state: FSMContext):
    await bot.forward_message(chat_id=SUPPORT_GROUP_ID, from_chat_id=message.chat.id, message_id=message.message_id)
    await message.answer("✅ Сообщение отправлено в поддержку!")
    await state.clear()

async def handle_check_license(request):
    try:
        data = await request.json()
        tg_id = int(data.get("telegram_id"))
        hwid = str(data.get("hwid"))

        success, msg = db.check_license(tg_id, hwid)

        if success:
            return web.json_response({"status": "success", "message": msg})
        else:
            return web.json_response({"status": "error", "message": msg}, status=403)

    except Exception:
        return web.json_response({"status": "error", "message": "Bad request"}, status=400)


async def main():
    app = web.Application()
    app.router.add_post('/api/check_license', handle_check_license)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', API_PORT)

    await site.start()
    print(f"[INFO] API Сервер запущен на {API_PORT}")

    print("[INFO] Telegram Бот запущен!")
    try:
        await dp.start_polling(bot)
    finally:
        await crypto.close()

if __name__ == "__main__":
    asyncio.run(main())