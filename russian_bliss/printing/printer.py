from datetime import datetime
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, 
    QMessageBox, QFileDialog, QTextBrowser
)
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog

class RouteSheetPrinter(QDialog):
    def __init__(self, html_content: str, parent=None):
        super().__init__(parent)
        self.html = html_content
        self.setWindowTitle("Предпросмотр маршрутного листа")
        self.resize(900, 700)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # ✅ QTextBrowser отображает HTML и поддерживает прокрутку
        self.preview = QTextBrowser()
        self.preview.setHtml(self.html)
        self.preview.setReadOnly(True)
        self.preview.setStyleSheet("font-size: 12pt; padding: 10px;")
        layout.addWidget(self.preview)

        self.btn_print = QPushButton("🖨 Печать")
        self.btn_pdf = QPushButton("💾 Сохранить в PDF")
        self.btn_close = QPushButton("Закрыть")
        
        self.btn_print.clicked.connect(self._print)
        self.btn_pdf.clicked.connect(self._save_pdf)
        self.btn_close.clicked.connect(self.close)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.btn_print)
        btn_layout.addWidget(self.btn_pdf)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_close)
        layout.addLayout(btn_layout)

    def _print(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == dialog.DialogCode.Accepted:
            # ✅ Печатаем документ из браузера
            self.preview.document().print(printer)
            QMessageBox.information(self, "Готово", "Документ отправлен на печать.")

    def _save_pdf(self):
        now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        default_name = f"маршрутный_лист_{now}.pdf"

        result = QFileDialog.getSaveFileName(
            self, "Сохранить PDF", default_name, "PDF Files (*.pdf)"
        )
        path = result[0] if isinstance(result, tuple) else result
        
        if not path:
            return

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(path)
        self.preview.document().print(printer)
        QMessageBox.information(self, "Готово", f"PDF сохранён в:\n{path}")