from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.keyboards import final_keyboard, question_keyboard
from bot.logic import resolve_solution
from bot.quiz_data import (
    CONSULTATION_MESSAGE,
    FALLBACK_MESSAGE,
    QUESTIONS,
    SOLUTIONS,
    WELCOME_TEXT,
)
from bot.states import QuizStates

router = Router()


async def _reset_quiz_state(state: FSMContext) -> None:
    """Полный сброс состояния и данных квиза."""
    await state.clear()
    await state.set_state(QuizStates.q1)
    await state.set_data({})


async def _safe_edit_question(callback: CallbackQuery, question_key: str, *, back_to: str | None = None) -> None:
    if not callback.message:
        return

    try:
        await callback.message.edit_text(
            QUESTIONS[question_key]["text"],
            reply_markup=question_keyboard(question_key, back_to=back_to),
        )
    except TelegramBadRequest as exc:
        # Защита от быстрых повторных кликов по кнопкам.
        if "message is not modified" not in str(exc).lower():
            raise


async def _safe_edit_result(callback: CallbackQuery, result_text: str) -> None:
    if not callback.message:
        return

    try:
        await callback.message.edit_text(result_text, reply_markup=final_keyboard())
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


def _parse_callback(data: str, expected_prefix: str) -> str | None:
    if not data:
        return None
    prefix, sep, value = data.partition(":")
    if sep != ":" or prefix != expected_prefix or not value:
        return None
    return value


def _build_result(solution_key: str) -> str:
    solution = SOLUTIONS[solution_key]
    return (
        f"✅ Подходит: {solution['title']}\n\n"
        f"Почему: {solution['why']}\n"
        f"Следующий шаг: {solution['next_step']}"
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await _reset_quiz_state(state)
    await message.answer(WELCOME_TEXT)
    await message.answer(QUESTIONS["q1"]["text"], reply_markup=question_keyboard("q1"))


@router.callback_query(F.data.startswith("q1:"), QuizStates.q1)
async def handle_q1(callback: CallbackQuery, state: FSMContext) -> None:
    value = _parse_callback(callback.data, "q1")
    if value is None:
        await callback.answer("Не удалось прочитать выбор", show_alert=False)
        return

    await state.set_data({"q1": value})
    await state.set_state(QuizStates.q2)
    await _safe_edit_question(callback, "q2", back_to="q1")
    await callback.answer()


@router.callback_query(F.data.startswith("q2:"), QuizStates.q2)
async def handle_q2(callback: CallbackQuery, state: FSMContext) -> None:
    value = _parse_callback(callback.data, "q2")
    if value is None:
        await callback.answer("Не удалось прочитать выбор", show_alert=False)
        return

    await state.update_data(q2=value)
    await state.set_state(QuizStates.q3)
    await _safe_edit_question(callback, "q3", back_to="q2")
    await callback.answer()


@router.callback_query(F.data.startswith("q3:"), QuizStates.q3)
async def handle_q3(callback: CallbackQuery, state: FSMContext) -> None:
    value = _parse_callback(callback.data, "q3")
    if value is None:
        await callback.answer("Не удалось прочитать выбор", show_alert=False)
        return

    await state.update_data(q3=value)
    data = await state.get_data()
    solution_key = resolve_solution(data)
    result_text = _build_result(solution_key)

    await state.clear()
    await _safe_edit_result(callback, result_text)
    await callback.answer()


@router.callback_query(F.data == "nav:back:q1", QuizStates.q2)
async def go_back_to_q1(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    await state.set_data({"q1": data.get("q1")})
    await state.set_state(QuizStates.q1)
    await _safe_edit_question(callback, "q1")
    await callback.answer()


@router.callback_query(F.data == "nav:back:q2", QuizStates.q3)
async def go_back_to_q2(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    await state.set_data({"q1": data.get("q1"), "q2": data.get("q2")})
    await state.set_state(QuizStates.q2)
    await _safe_edit_question(callback, "q2", back_to="q1")
    await callback.answer()


@router.callback_query(F.data == "action:restart")
async def restart_quiz(callback: CallbackQuery, state: FSMContext) -> None:
    await _reset_quiz_state(state)
    await _safe_edit_question(callback, "q1")
    await callback.answer("Начали заново")


@router.callback_query(F.data == "action:consult")
async def get_consultation(callback: CallbackQuery) -> None:
    if callback.message:
        await callback.message.answer(CONSULTATION_MESSAGE)
    await callback.answer()


@router.callback_query()
async def unknown_callback(callback: CallbackQuery) -> None:
    await callback.answer("Неизвестная кнопка. Нажмите /start", show_alert=False)


@router.message()
async def unknown_message(message: Message) -> None:
    await message.answer(FALLBACK_MESSAGE)
