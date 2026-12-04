import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Берем токен из переменных Railway (не вставляйте токен сюда напрямую!)
BOT_TOKEN = os.getenv("BOT_TOKEN")

# ⚠️ ВАЖНО: ВСТАВЬТЕ СЮДА ВАШ ID ИЗ @userinfobot (цифры без кавычек!)
ADMIN_ID = 7722896014

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ---------- Вопросы для теста ----------
QUESTIONS = [
    {
        "text": "Вопрос 1 из 5. Что вы чувствуете через 30 минут после умывания?",
        "options": [
            ("Стянутость, шелушение", "сухая"),
            ("Блеск", "жирная"),
            ("Комфортно", "нормальная"),
            ("Покраснение, жжение", "чувствительная"),
        ],
    },
    {
        "text": "Вопрос 2 из 5. Где заметен блеск?",
        "options": [
            ("Везде", "жирная"),
            ("Только Т-зона", "комбинированная"),
            ("Нигде", "нормальная"),
            ("Не замечаю", "чувствительная"),
        ],
    },
    {
        "text": "Вопрос 3 из 5. Как часто появляются высыпания?",
        "options": [
            ("Часто", "жирная"),
            ("Иногда в Т-зоне", "комбинированная"),
            ("Редко", "нормальная"),
            ("После новых средств", "чувствительная"),
        ],
    },
    {
        "text": "Вопрос 4 из 5. Как кожа реагирует на новые средства?",
        "options": [
            ("Сухость и шелушение", "сухая"),
            ("Блеск усиливается", "жирная"),
            ("Спокойно", "нормальная"),
            ("Покраснение, жжение", "чувствительная"),
        ],
    },
    {
        "text": "Вопрос 5 из 5. Какие у вас поры?",
        "options": [
            ("Незаметны", "нормальная"),
            ("Расширены в Т-зоне", "комбинированная"),
            ("Расширены везде", "жирная"),
            ("Не обращаю внимания", "чувствительная"),
        ],
    },
]

# ---------- База рекомендаций ----------
RECOMMENDATIONS = {
    "сухая": {
        "components": "керамиды, гиалуроновая кислота, глицерин, масло ши, сквалан",
        "morning": "мягкое очищение → увлажняющий крем → SPF",
        "evening": "очищение → питательный крем или бальзам",
    },
    "жирная": {
        "components": "ниацинамид, салициловая кислота, цинк, лёгкие увлажнители (гель)",
        "morning": "гель для умывания → лёгкий флюид → SPF",
        "evening": "очищение → сыворотка с ниацинамидом (2–3 раза в неделю)",
    },
    "комбинированная": {
        "components": "ниацинамид, гиалуроновая кислота, лёгкие масла (жожоба), PHA-кислоты",
        "morning": "мягкое очищение → лёгкий крем → SPF",
        "evening": "очищение → увлажняющая сыворотка (на сухие зоны — крем плотнее)",
    },
    "нормальная": {
        "components": "гиалуроновая кислота, пантенол, антиоксиданты (витамин E), SPF",
        "morning": "очищение → увлажняющий крем → SPF",
        "evening": "очищение → увлажняющий крем",
    },
    "чувствительная": {
        "components": "пантенол, центелла азиатская, аллантоин, минимум отдушек и спирта",
        "morning": "мицеллярная вода → успокаивающий крем → SPF (минеральный)",
        "evening": "мягкое очищение → крем с пантенолом",
    },
}

user_answers = {}

# ---------- Функция для отправки статистики ----------
async def send_stats_notification(message: Message, action: str, details: str = ""):
    try:
        user = message.from_user
        username = f"@{user.username}" if user.username else f"{user.first_name}"
        text = f"📊 <b>Статистика</b>\n\nДействие: {action}\nПользователь: {username}\nID: {user.id}"
        if details:
            text += f"\nДетали: {details}"
        await bot.send_message(ADMIN_ID, text, parse_mode="HTML")
    except Exception as e:
        print(f"Не удалось отправить статистику: {e}")

# ---------- Клавиатуры ----------
def main_menu_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="📋 Пройти тест на тип кожи", callback_data="start_test")
    kb.button(text="❓ Задать вопрос по уходу", callback_data="ask_question")
    kb.adjust(1)
    return kb.as_markup()

def question_keyboard(q_index: int):
    kb = InlineKeyboardBuilder()
    for opt_text, skin_type in QUESTIONS[q_index]["options"]:
        kb.button(text=opt_text, callback_data=f"ans:{q_index}:{skin_type}")
    kb.adjust(1)
    return kb.as_markup()

def result_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="🔄 Пройти тест ещё раз", callback_data="start_test")
    kb.button(text="🏠 В главное меню", callback_data="main_menu")
    kb.adjust(1)
    return kb.as_markup()

# ---------- Хендлеры ----------
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await send_stats_notification(message, "Нажал /start")
    await message.answer(
        "Привет! Я твой помощник по уходу за кожей. 🧴\n"
        "Я могу определить твой тип кожи и подсказать, какие компоненты и уход тебе подойдут.\n\n"
        "⚠️ Я не врач. При серьёзных проблемах обратись к дерматологу.\n\n"
        "Выбери действие:",
        reply_markup=main_menu_keyboard(),
    )

@dp.callback_query(F.data == "main_menu")
async def show_main_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "Выбери действие:",
        reply_markup=main_menu_keyboard(),
    )
    await callback.answer()

@dp.callback_query(F.data == "start_test")
async def start_test(callback: CallbackQuery):
    user_answers[callback.from_user.id] = []
    await callback.message.edit_text(
        QUESTIONS[0]["text"],
        reply_markup=question_keyboard(0),
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("ans:"))
async def handle_answer(callback: CallbackQuery):
    _, q_index_str, skin_type = callback.data.split(":")
    q_index = int(q_index_str)
    user_id = callback.from_user.id

    user_answers.setdefault(user_id, []).append(skin_type)
    next_index = q_index + 1

    if next_index < len(QUESTIONS):
        await callback.message.edit_text(
            QUESTIONS[next_index]["text"],
            reply_markup=question_keyboard(next_index),
        )
    else:
        answers = user_answers.get(user_id, [])
        scores = {}
        for t in answers:
            scores[t] = scores.get(t, 0) + 1

        priority = ["чувствительная", "сухая", "жирная", "комбинированная", "нормальная"]
        max_score = max(scores.values())
        candidates = [t for t, s in scores.items() if s == max_score]
        result_type = next(t for t in priority if t in candidates)

        rec = RECOMMENDATIONS[result_type]
        text = (
            f"Готово! Ваш тип кожи — <b>{result_type}</b>.\n\n"
            f"<b>Подходящие компоненты:</b> {rec['components']}\n\n"
            f"<b>Утро:</b> {rec['morning']}\n"
            f"<b>Вечер:</b> {rec['evening']}\n\n"
            "⚠️ Это не медицинская рекомендация."
        )
        await callback.message.edit_text(text, reply_markup=result_keyboard(), parse_mode="HTML")
        
        # Уведомление о результате теста
        await send_stats_notification(callback.message, "Прошел тест", result_type)
        user_answers.pop(user_id, None)

    await callback.answer()

@dp.callback_query(F.data == "ask_question")
async def ask_question(callback: CallbackQuery):
    await callback.message.edit_text(
        "Напиши свой вопрос по уходу за кожей (например: 'Что делать с сухостью?' или 'Какой крем подойдет для жирной кожи?').",
        reply_markup=None
    )
    await callback.answer()

# ---------- Обработчик текста (Чат) ----------
@dp.message(F.text)
async def chat_handler(message: Message):
    text = message.text.lower()
    
    # Уведомление о вопросе пользователя
    question_preview = message.text[:50] + "..." if len(message.text) > 50 else message.text
    await send_stats_notification(message, "Написал вопрос", question_preview)

    if "сухость" in text or "сухая" in text or "шелушение" in text:
        await message.answer("При сухости и шелушении коже не хватает липидов (жиров).\nСовет: используй мягкое очищение без мыла, а после — крем с керамидами, скваланом или маслом ши. Избегай спирта и агрессивных кислот.")
    elif "жирная" in text or "блеск" in text or "прыщ" in text or "акне" in text:
        await message.answer("Для жирной кожи важно не пересушивать её (иначе сала станет ещё больше).\nСовет: очищение гелем, лёгкий увлажняющий флюид и сыворотка с ниацинамидом или салициловой кислотой (2-3 раза в неделю).")
    elif "красн" in text or "чувствит" in text or "раздраж" in text:
        await message.answer("Чувствительной коже нужен минимализм.\nСовет: мицеллярная вода, успокаивающий крем с пантенолом или центеллой. Избегай отдушек и скрабов.")
    elif "уход" in text or "умываться" in text or "очищение" in text:
        await message.answer("Базовый уход состоит из 3 шагов:\n1. Очищение (мягкое средство)\n2. Увлажнение (крем или сыворотка)\n3. Защита (SPF днём).\nНе нужно много средств, главное — регулярность.")
    elif "спф" in text or "солнц" in text:
        await message.answer("Солнцезащитный крем (SPF 30+) нужен каждый день, даже зимой и в облачную погоду. Он защищает от старения и пигментации. Наноси его утром последним шагом.")
    elif "привет" in text:
        await message.answer("Привет! 👋 Напиши, что тебя беспокоит в коже, или пройди тест в главном меню (команда /start).")
    else:
        await message.answer("Я пока не знаю ответа на этот вопрос. Попробуй спросить про сухость, жирность, чувствительность или базовый уход. Или нажми /start, чтобы пройти тест.")

# ---------- Запуск ----------
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
