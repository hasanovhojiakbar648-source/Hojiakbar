import logging
import os
from dataclasses import dataclass, field
from typing import Dict, List

from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


LANG_UZ = "uz"
LANG_RU = "ru"
LANG_EN = "en"
LANGUAGE_LABELS = {
    "O'zbek": LANG_UZ,
    "Русский": LANG_RU,
    "English": LANG_EN,
}


TEXTS = {
    LANG_UZ: {
        "welcome": "Assalomu alaykum! Quiz botga xush kelibsiz.\nIltimos, ism va familiyangizni kiriting:",
        "name_saved": "Rahmat, {name}!",
        "choose_language": "Tilni tanlang:",
        "choose_test": "Test raqamini tanlang:",
        "invalid_language": "Iltimos, tugma orqali tilni tanlang.",
        "invalid_test": "Test raqamini tugma orqali tanlang.",
        "quiz_started": "Test #{test_no} boshlandi. Javobni tugmalar orqali tanlang.",
        "question": "Savol {current}/{total}:\n{question}",
        "correct": "To'g'ri javob!",
        "wrong": "Noto'g'ri. To'g'ri javob: {answer}",
        "finish_empty": "Faol test yo'q. Yangi test uchun /start ni bosing.",
        "finish_result": "Test yakunlandi!\nIsm: {name}\nBall: {score}/{total}",
        "test_done": "Barcha savollar tugadi.\nNatija: {score}/{total}\nYangi test uchun /start ni bosing.",
        "need_start": "Avval /start ni bosing.",
        "finish_button": "Finish",
        "start_button": "Start",
    },
    LANG_RU: {
        "welcome": "Добро пожаловать в Quiz-бот.\nВведите имя и фамилию:",
        "name_saved": "Спасибо, {name}!",
        "choose_language": "Выберите язык:",
        "choose_test": "Выберите номер теста:",
        "invalid_language": "Пожалуйста, выберите язык кнопкой.",
        "invalid_test": "Пожалуйста, выберите номер теста кнопкой.",
        "quiz_started": "Тест №{test_no} начался. Выберите ответ кнопкой.",
        "question": "Вопрос {current}/{total}:\n{question}",
        "correct": "Правильный ответ!",
        "wrong": "Неверно. Правильный ответ: {answer}",
        "finish_empty": "Активного теста нет. Нажмите /start.",
        "finish_result": "Тест завершен!\nИмя: {name}\nБаллы: {score}/{total}",
        "test_done": "Все вопросы завершены.\nРезультат: {score}/{total}\nДля нового теста нажмите /start.",
        "need_start": "Сначала нажмите /start.",
        "finish_button": "Finish",
        "start_button": "Start",
    },
    LANG_EN: {
        "welcome": "Welcome to Quiz bot.\nPlease enter your first and last name:",
        "name_saved": "Thanks, {name}!",
        "choose_language": "Choose a language:",
        "choose_test": "Choose a test number:",
        "invalid_language": "Please choose language using buttons.",
        "invalid_test": "Please choose a test number using buttons.",
        "quiz_started": "Test #{test_no} started. Choose answers using buttons.",
        "question": "Question {current}/{total}:\n{question}",
        "correct": "Correct answer!",
        "wrong": "Wrong. Correct answer: {answer}",
        "finish_empty": "No active test. Press /start.",
        "finish_result": "Test finished!\nName: {name}\nScore: {score}/{total}",
        "test_done": "All questions are done.\nResult: {score}/{total}\nPress /start for a new test.",
        "need_start": "Please press /start first.",
        "finish_button": "Finish",
        "start_button": "Start",
    },
}


TESTS = {
    LANG_UZ: {
        "1": [
            {
                "question": "O'zbekiston poytaxti qaysi shahar?",
                "options": ["Toshkent", "Samarqand", "Buxoro", "Andijon"],
                "answer": 0,
            },
            {
                "question": "2 + 5 = ?",
                "options": ["5", "6", "7", "8"],
                "answer": 2,
            },
        ],
        "2": [
            {
                "question": "Python qaysi turdagi til?",
                "options": ["Past darajali", "Dasturlash tili", "Ma'lumotlar bazasi", "Operatsion tizim"],
                "answer": 1,
            },
            {
                "question": "HTML nimani anglatadi?",
                "options": ["Hyper Text Markup Language", "High Text Machine Language", "Hyper Tool Markup Language", "None"],
                "answer": 0,
            },
        ],
    },
    LANG_RU: {
        "1": [
            {
                "question": "Столица Узбекистана?",
                "options": ["Ташкент", "Самарканд", "Бухара", "Андижан"],
                "answer": 0,
            },
            {
                "question": "3 + 4 = ?",
                "options": ["6", "7", "8", "9"],
                "answer": 1,
            },
        ],
        "2": [
            {
                "question": "Python это ...",
                "options": ["Язык программирования", "ОС", "База данных", "Редактор"],
                "answer": 0,
            },
            {
                "question": "Сколько дней в неделе?",
                "options": ["5", "6", "7", "8"],
                "answer": 2,
            },
        ],
    },
    LANG_EN: {
        "1": [
            {
                "question": "What is the capital of Uzbekistan?",
                "options": ["Tashkent", "Samarkand", "Bukhara", "Andijan"],
                "answer": 0,
            },
            {
                "question": "10 - 3 = ?",
                "options": ["6", "7", "8", "9"],
                "answer": 1,
            },
        ],
        "2": [
            {
                "question": "Which one is a programming language?",
                "options": ["Python", "Windows", "SQLite", "Chrome"],
                "answer": 0,
            },
            {
                "question": "How many continents are there?",
                "options": ["5", "6", "7", "8"],
                "answer": 2,
            },
        ],
    },
}


@dataclass
class UserState:
    step: str = "awaiting_name"
    full_name: str = ""
    language: str = LANG_UZ
    selected_test: str = ""
    active_questions: List[Dict] = field(default_factory=list)
    question_idx: int = 0
    score: int = 0


USER_STATES: Dict[int, UserState] = {}


def t(lang: str, key: str, **kwargs) -> str:
    return TEXTS.get(lang, TEXTS[LANG_UZ])[key].format(**kwargs)


def language_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [["O'zbek", "Русский", "English"]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def tests_keyboard(lang: str) -> ReplyKeyboardMarkup:
    test_numbers = sorted(TESTS[lang].keys())
    row = test_numbers + [TEXTS[lang]["finish_button"]]
    return ReplyKeyboardMarkup([row], resize_keyboard=True)


def answers_keyboard(lang: str, options: List[str]) -> ReplyKeyboardMarkup:
    rows = [[opt] for opt in options]
    rows.append([TEXTS[lang]["finish_button"]])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    USER_STATES[user_id] = UserState(step="awaiting_name")
    await update.message.reply_text(TEXTS[LANG_UZ]["welcome"], reply_markup=ReplyKeyboardRemove())


async def finish(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    state = USER_STATES.get(user_id)
    if not state or not state.active_questions:
        await update.message.reply_text(TEXTS[LANG_UZ]["finish_empty"], reply_markup=ReplyKeyboardRemove())
        return

    lang = state.language
    await update.message.reply_text(
        t(
            lang,
            "finish_result",
            name=state.full_name,
            score=state.score,
            total=len(state.active_questions),
        ),
        reply_markup=ReplyKeyboardRemove(),
    )
    state.active_questions = []
    state.step = "awaiting_test_number"
    state.question_idx = 0
    state.score = 0
    state.selected_test = ""
    await update.message.reply_text(t(lang, "choose_test"), reply_markup=tests_keyboard(lang))


async def send_next_question(update: Update, state: UserState) -> None:
    lang = state.language
    total = len(state.active_questions)
    current = state.question_idx + 1

    if state.question_idx >= total:
        await update.message.reply_text(
            t(lang, "test_done", score=state.score, total=total),
            reply_markup=ReplyKeyboardRemove(),
        )
        state.active_questions = []
        state.step = "awaiting_test_number"
        state.question_idx = 0
        state.score = 0
        state.selected_test = ""
        await update.message.reply_text(t(lang, "choose_test"), reply_markup=tests_keyboard(lang))
        return

    question = state.active_questions[state.question_idx]
    await update.message.reply_text(
        t(lang, "question", current=current, total=total, question=question["question"]),
        reply_markup=answers_keyboard(lang, question["options"]),
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_user or not update.message:
        return

    user_id = update.effective_user.id
    msg = update.message.text.strip()
    state = USER_STATES.get(user_id)

    if not state:
        await update.message.reply_text(TEXTS[LANG_UZ]["need_start"])
        return

    if msg.lower() == "/finish" or msg == TEXTS[state.language]["finish_button"]:
        await finish(update, context)
        return

    if state.step == "awaiting_name":
        state.full_name = msg
        state.step = "awaiting_language"
        await update.message.reply_text(
            t(LANG_UZ, "name_saved", name=state.full_name),
            reply_markup=ReplyKeyboardRemove(),
        )
        await update.message.reply_text(
            t(LANG_UZ, "choose_language"),
            reply_markup=language_keyboard(),
        )
        return

    if state.step == "awaiting_language":
        selected_lang = LANGUAGE_LABELS.get(msg)
        if not selected_lang:
            await update.message.reply_text(t(state.language, "invalid_language"), reply_markup=language_keyboard())
            return

        state.language = selected_lang
        state.step = "awaiting_test_number"
        await update.message.reply_text(
            t(state.language, "choose_test"),
            reply_markup=tests_keyboard(state.language),
        )
        return

    if state.step == "awaiting_test_number":
        if msg not in TESTS[state.language]:
            await update.message.reply_text(t(state.language, "invalid_test"), reply_markup=tests_keyboard(state.language))
            return

        state.selected_test = msg
        state.active_questions = TESTS[state.language][msg]
        state.question_idx = 0
        state.score = 0
        state.step = "in_quiz"
        await update.message.reply_text(t(state.language, "quiz_started", test_no=msg))
        await send_next_question(update, state)
        return

    if state.step == "in_quiz":
        question = state.active_questions[state.question_idx]
        options = question["options"]
        correct_answer = options[question["answer"]]

        if msg not in options:
            await update.message.reply_text(
                t(state.language, "wrong", answer=correct_answer),
                reply_markup=answers_keyboard(state.language, options),
            )
            return

        if msg == correct_answer:
            state.score += 1
            await update.message.reply_text(t(state.language, "correct"))
        else:
            await update.message.reply_text(t(state.language, "wrong", answer=correct_answer))

        state.question_idx += 1
        await send_next_question(update, state)
        return


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is required.")

    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("finish", finish))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
