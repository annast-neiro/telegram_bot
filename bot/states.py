from aiogram.fsm.state import State, StatesGroup


class QuizStates(StatesGroup):
    q1 = State()
    q2 = State()
    q3 = State()
