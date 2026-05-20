from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget
from PyQt6.QtCore import Qt
from utils.helpers import SortableItem, format_datetime, parse_date

class HistoryTab(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Дата", "Клиент", "Статус", "Завершён"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        layout.addWidget(self.table)

    def refresh(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        cl_map = {c.id: c.name for c in self.db.clients}
        for o in sorted(self.db.history, key=lambda x: x.completed_at or "", reverse=True):
            r = self.table.rowCount()
            self.table.insertRow(r)
            item_id = SortableItem(str(o.id)); item_id.setData(Qt.ItemDataRole.UserRole, o.id); self.table.setItem(r, 0, item_id)
            item_date = SortableItem(o.date); item_date.setData(Qt.ItemDataRole.UserRole, parse_date(o.date)); self.table.setItem(r, 1, item_date)
            self.table.setItem(r, 2, SortableItem(cl_map.get(o.client_id, "?")))
            self.table.setItem(r, 3, SortableItem(o.status))
            self.table.setItem(r, 4, SortableItem(format_datetime(o.completed_at)))
        self.table.setSortingEnabled(True)