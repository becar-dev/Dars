"""FSM states for logging a customer interaction."""

from aiogram.fsm.state import State, StatesGroup


class CustomerFlow(StatesGroup):
    service = State()
    status = State()
    amount = State()
