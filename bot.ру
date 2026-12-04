import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Вставьте токен от @BotFather
BOT_TOKEN = "9072183234:AAH_LpzKuddkMdNPXTfiuVXrQWn19FHhmgM"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ---------- Вопросы и баллы ----------
# Каждый вопрос: текст + варианты (текст кнопки, тип кожи, которому даётся балл)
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

# Хранилище ответов пользователей: {user_id: [тип1, тип2, ...]}
user_answers = {}

# ---------- Клавиатуры ----------
def start_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="Начать тест", callback_data="start_test")
    return kb.as_markup()

def question_keyboard(q_index: int):
    kb = InlineKeyboardBuilder()
    for opt_text, skin_type in QUESTIONS[q_index]["options"]:
        kb.button(text=opt_text, callback_data=f"ans:{q_index}:{skin_type}")
    kb.adjust(1)  # кнопки в столбик
    return kb.as_markup()

def result_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="Пройти ещё раз", callback_data="start_test")
    return kb.as_markup()

# ---------- Хендлеры ----------
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я помогу определить тип кожи и подобрать уход.\n"
        "⚠️ Это не медицинская диагностика. При стойких проблемах обратитесь к дерматологу.\n\n"
        "Начнём?",
        reply_markup=start_keyboard(),
    )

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

    # Сохраняем ответ
    user_answers.setdefault(user_id, []).append(skin_type)

    next_index = q_index + 1

    if next_index < len(QUESTIONS):
        # Следующий вопрос
        await callback.message.edit_text(
            QUESTIONS[next_index]["text"],
            reply_markup=question_keyboard(next_index),
        )
    else:
        # Подсчёт результата
        answers = user_answers.get(user_id, [])
        scores = {}
        for t in answers:
            scores[t] = scores.get(t, 0) + 1

        # Тип с максимумом; при равенстве — приоритет «чувствительная»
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
            "⚠️ Это не медицинская рекомендация. При стойких проблемах обратитесь к дерматологу."
        )
        await callback.message.edit_text(text, reply_markup=result_keyboard(), parse_mode="HTML")

        # Очищаем ответы пользователя
        user_answers.pop(user_id, None)

    await callback.answer()

# ---------- Запуск ----------
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
