from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.quiz_data import QUESTIONS


def question_keyboard(question_key: str, *, back_to: str | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for text, callback_data in QUESTIONS[question_key]["options"]:
        builder.button(text=text, callback_data=callback_data)

    if back_to:
        builder.button(text="⬅️ Назад", callback_data=f"nav:back:{back_to}")

    builder.adjust(1)
    return builder.as_markup()


def final_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Пройти заново", callback_data="action:restart")
    builder.button(text="Обсудить задачу", callback_data="action:consult")
    builder.adjust(1)
    return builder.as_markup()
