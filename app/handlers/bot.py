"""Commands, customer FSM, and report handlers."""

import re

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.db.database import Database
from app.keyboards.inline import SERVICES, STATUSES, main_menu_keyboard, services_keyboard, statuses_keyboard
from app.states.customer_flow import CustomerFlow

router = Router(name=__name__)


async def show_menu(message: Message, text: str = "PrintShop Micro-CRM\nChoose an action:") -> None:
    await message.answer(text, reply_markup=main_menu_keyboard())


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_menu(message)


@router.callback_query(F.data == "menu:add")
async def add_customer(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(CustomerFlow.service)
    await callback.message.edit_text("Select a service:", reply_markup=services_keyboard())
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Cancelled.", reply_markup=main_menu_keyboard())
    await callback.answer()


@router.callback_query(CustomerFlow.service, F.data.startswith("service:"))
async def select_service(callback: CallbackQuery, state: FSMContext) -> None:
    index = int(callback.data.split(":")[1])
    if index >= len(SERVICES):
        await callback.answer("Invalid service", show_alert=True)
        return
    await state.update_data(service=SERVICES[index])
    await state.set_state(CustomerFlow.status)
    await callback.message.edit_text("Select customer status:", reply_markup=statuses_keyboard())
    await callback.answer()


@router.callback_query(CustomerFlow.status, F.data.startswith("status:"))
async def select_status(callback: CallbackQuery, state: FSMContext) -> None:
    index = int(callback.data.split(":")[1])
    if index >= len(STATUSES):
        await callback.answer("Invalid status", show_alert=True)
        return
    await state.update_data(status=STATUSES[index])
    await state.set_state(CustomerFlow.amount)
    await callback.message.edit_text("Enter the order amount (0 or a positive whole number):")
    await callback.answer()


@router.message(CustomerFlow.amount)
async def save_amount(message: Message, state: FSMContext, db: Database) -> None:
    value = (message.text or "").strip()
    if not re.fullmatch(r"[0-9]+", value) or int(value) > 9_223_372_036_854_775_807:
        await message.answer("⚠️ Please enter a numeric amount (0 or a positive whole number).")
        return
    data = await state.get_data()
    await db.add_customer(data["service"], data["status"], int(value))
    await state.clear()
    await show_menu(message, "Customer successfully saved ✅")


@router.callback_query(F.data == "menu:today")
async def today(callback: CallbackQuery, db: Database) -> None:
    stats = await db.today_statistics()
    text = ("📊 Today's Statistics\n\n"
            f"Total visitors: {stats['visitors']}\n"
            f"Real orders: {stats['orders']}\n"
            f"Price inquiries: {stats['inquiries']}\n"
            f"Total revenue: {stats['revenue']}")
    await callback.message.edit_text(text, reply_markup=main_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "menu:weekly")
async def weekly(callback: CallbackQuery, db: Database) -> None:
    stats = await db.weekly_statistics()
    text = ("📅 Weekly Statistics (last 7 days)\n\n"
            f"Total visitors: {stats['visitors']}\n"
            f"Total revenue: {stats['revenue']}\n"
            f"Most requested service: {stats['top_service']} ({stats['top_requests']})")
    await callback.message.edit_text(text, reply_markup=main_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "menu:services")
async def services_report(callback: CallbackQuery, db: Database) -> None:
    rows = await db.service_report()
    lines = ["📦 Service Report", ""]
    if not rows:
        lines.append("No customer interactions recorded yet.")
    for row in rows:
        lines.extend((f"• {row['service']}", f"  Requests: {row['requests']} | Orders: {row['orders']} | Revenue: {row['revenue']}"))
    await callback.message.edit_text("\n".join(lines), reply_markup=main_menu_keyboard())
    await callback.answer()
