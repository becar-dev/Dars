"""Inline keyboard factories."""

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

SERVICES = (
    "Business Card", "Banner", "Lamination", "Copy/Print",
    "Scanning", "Design", "Stationery Sale",
)
STATUSES = ("Asked price only", "Placed order", "Urgent client", "Returning customer")


def _keyboard(options: tuple[str, ...], prefix: str, columns: int = 1) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for index, label in enumerate(options):
        builder.button(text=label, callback_data=f"{prefix}:{index}")
    builder.button(text="❌ Cancel", callback_data="cancel")
    builder.adjust(columns)
    return builder.as_markup()


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Add New Customer", callback_data="menu:add")
    builder.button(text="📊 Today's Statistics", callback_data="menu:today")
    builder.button(text="📅 Weekly Statistics", callback_data="menu:weekly")
    builder.button(text="📦 Service Report", callback_data="menu:services")
    builder.adjust(1)
    return builder.as_markup()


def services_keyboard() -> InlineKeyboardMarkup:
    return _keyboard(SERVICES, "service", 2)


def statuses_keyboard() -> InlineKeyboardMarkup:
    return _keyboard(STATUSES, "status")
