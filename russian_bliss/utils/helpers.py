from datetime import datetime
from PyQt6.QtWidgets import QTableWidgetItem
from PyQt6.QtCore import Qt

class SortableItem(QTableWidgetItem):
    """Элемент таблицы, который корректно сортирует числа, даты и строки"""
    def __lt__(self, other):
        if isinstance(other, SortableItem):
            my_val = self.data(Qt.ItemDataRole.UserRole)
            other_val = other.data(Qt.ItemDataRole.UserRole)
            if my_val is not None and other_val is not None:
                return my_val < other_val
        return super().__lt__(other)

def format_rub(value: float) -> str:
    return f"{value:,.2f} ₽".replace(",", " ")

def format_datetime(dt_str: str) -> str:
    if not dt_str: return ""
    try:
        return datetime.fromisoformat(dt_str).strftime("%d.%m.%Y %H:%M")
    except:
        return dt_str

def parse_date(date_str: str) -> datetime:
    try: return datetime.strptime(date_str, "%Y-%m-%d")
    except: return datetime.min

def parse_time(time_str: str) -> datetime:
    try: return datetime.strptime(time_str, "%H:%M")
    except: return datetime.min