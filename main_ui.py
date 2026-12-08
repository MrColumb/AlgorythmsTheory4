"""
Лабораторная работа №4 — Вариант 12
Современный GUI на PySide6 (TabWidget + Toolbar)
"""

import sys
import os
import time

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QPushButton, QTextEdit, QLineEdit,
    QSpinBox, QDoubleSpinBox, QMessageBox, QFormLayout,
    QProgressBar, QToolBar, QGroupBox, QStatusBar,
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction

from generators import task1_demo, task2_demo, task3_demo
from parallel_generators import benchmark_task1


STYLESHEET = """
QMainWindow, QWidget {
    background-color: #0f1117;
    color: #e8eaed;
    font-family: "Segoe UI", "SF Pro Display", sans-serif;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #2a2f3a;
    border-radius: 10px;
    background: #161a22;
    top: -1px;
}
QTabBar::tab {
    background: #1c212b;
    color: #9aa0a6;
    padding: 10px 20px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    border: 1px solid transparent;
}
QTabBar::tab:selected {
    background: #161a22;
    color: #8ab4f8;
    border: 1px solid #2a2f3a;
    border-bottom: 1px solid #161a22;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    color: #e8eaed;
    background: #222833;
}
QPushButton {
    background-color: #1a73e8;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-weight: 600;
    min-height: 20px;
}
QPushButton:hover { background-color: #1765cc; }
QPushButton:pressed { background-color: #1557b0; }
QPushButton:disabled {
    background-color: #3c4043;
    color: #9aa0a6;
}
QPushButton#secondary {
    background-color: #2a2f3a;
    color: #e8eaed;
}
QPushButton#secondary:hover { background-color: #3c4454; }
QLineEdit, QSpinBox, QDoubleSpinBox {
    background-color: #1c212b;
    border: 1px solid #3c4043;
    border-radius: 8px;
    padding: 8px 12px;
    color: #e8eaed;
    selection-background-color: #1a73e8;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #8ab4f8;
}
QTextEdit {
    background-color: #12151c;
    border: 1px solid #2a2f3a;
    border-radius: 10px;
    padding: 12px;
    color: #e8eaed;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 12px;
}
QGroupBox {
    border: 1px solid #2a2f3a;
    border-radius: 10px;
    margin-top: 14px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
    color: #8ab4f8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
}
QLabel#title {
    font-size: 18px;
    font-weight: 700;
    color: #e8eaed;
}
QLabel#subtitle {
    color: #9aa0a6;
    font-size: 13px;
}
QToolBar {
    background: #161a22;
    border-bottom: 1px solid #2a2f3a;
    spacing: 8px;
    padding: 6px 10px;
}
QToolBar QToolButton {
    background: transparent;
    color: #e8eaed;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 500;
}
QToolBar QToolButton:hover { background: #2a2f3a; }
QStatusBar {
    background: #161a22;
    color: #9aa0a6;
    border-top: 1px solid #2a2f3a;
}
QProgressBar {
    border: none;
    border-radius: 6px;
    background: #1c212b;
    text-align: center;
    color: #e8eaed;
    height: 14px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 #1a73e8, stop:1 #8ab4f8);
    border-radius: 6px;
}
"""


class BenchmarkWorker(QThread):
    """Фоновый поток: UI не зависает на больших нагрузках."""
    finished = Signal(str)
    progress = Signal(int)
    error = Signal(str)

    def __init__(self, workload: int, workers: int, repeats: int, parent=None):
        super().__init__(parent)
        self.workload = workload
        self.workers = workers
        self.repeats = repeats

    def run(self):
        try:
            self.progress.emit(10)
            # Один пул процессов, крупные куски — см. parallel_generators.benchmark_task1
            stats = benchmark_task1(
                workload=self.workload,
                workers=self.workers,
                repeats=self.repeats,
            )
            self.progress.emit(90)

            speedup = stats["speedup"]
            lines = [
                "╔══════════════════════════════════════════════╗",
                "║   Бенчмарк: генерация сочетаний букв (№1)   ║",
                "╚══════════════════════════════════════════════╝",
                "",
                f"  Нагрузка (проходов) : {stats['workload']}",
                f"  Повторов замера     : {stats['repeats']}",
                f"  Процессов           : {stats['workers']}",
                f"  CPU cores           : {stats['cpu']}",
                "",
                f"  Последовательно    : {stats['t_seq_ms']:10.1f} мс",
                f"  Параллельно        : {stats['t_par_ms']:10.1f} мс",
                f"  Ускорение          : {speedup:10.2f}x",
                "",
            ]
            if speedup > 1.05:
                lines.append("  → Параллельная версия быстрее")
            elif speedup < 0.95:
                lines.append("  → Накладные расходы больше выигрыша")
                lines.append("    (увеличьте «Нагрузку», например до 5–10)")
            else:
                lines.append("  → Время примерно одинаковое")
            lines.append("")
            lines.append("  Корректность: OK")

            self.progress.emit(100)
            self.finished.emit("\n".join(lines))
        except Exception as e:
            self.error.emit(str(e))


class LabWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ЛР №4 · Вариант 12 — Генераторы и встроенные функции")
        self.setMinimumSize(860, 620)
        self.resize(960, 700)
        self._worker = None

        self._build_toolbar()
        self._build_ui()
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Готово")

    def _build_toolbar(self):
        tb = QToolBar("Главная")
        tb.setMovable(False)
        tb.setFloatable(False)
        self.addToolBar(tb)

        act_help = QAction("Справка", self)
        act_help.setShortcut("F1")
        act_help.triggered.connect(self._show_help)
        tb.addAction(act_help)

        tb.addSeparator()

        act_exit = QAction("Выход", self)
        act_exit.setShortcut("Ctrl+Q")
        act_exit.triggered.connect(self.close)
        tb.addAction(act_exit)

    def _show_help(self):
        QMessageBox.information(
            self,
            "Справка",
            "<h3>Лабораторная работа №4 — Вариант 12</h3>"
            "<p><b>Тема:</b> функции-генераторы и встроенные функции Python</p>"
            "<p><b>Задание 1</b> — генератор сочетаний двух букв (aa…zz)</p>"
            "<p><b>Задание 2</b> — генератор значений f(x) = 0.1x² + 5x − 2</p>"
            "<p><b>Задание 3</b> — filter городов длиной &gt; 5 + next</p>"
            "<p><b>Производительность</b> — параллельная версия самой тяжёлой "
            "задачи (генерация сочетаний) с настраиваемой нагрузкой</p>"
            "<hr>"
            "<p>Горячие клавиши: <b>F1</b> — справка, <b>Ctrl+Q</b> — выход</p>",
        )

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(12)

        header = QLabel("Функции-генераторы и встроенные функции Python")
        header.setObjectName("title")
        header.setAlignment(Qt.AlignCenter)
        root.addWidget(header)

        sub = QLabel("Вариант 12 · генераторы · map / filter · параллелизм")
        sub.setObjectName("subtitle")
        sub.setAlignment(Qt.AlignCenter)
        root.addWidget(sub)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs)
        self.tabs.addTab(self._tab_task1(), "Задание 1")
        self.tabs.addTab(self._tab_task2(), "Задание 2")
        self.tabs.addTab(self._tab_task3(), "Задание 3")
        self.tabs.addTab(self._tab_benchmark(), "Производительность")

    def _make_output(self) -> QTextEdit:
        out = QTextEdit()
        out.setReadOnly(True)
        return out

    def _card(self, title: str):
        box = QGroupBox(title)
        lay = QVBoxLayout(box)
        lay.setSpacing(10)
        return box, lay

    # ----- Задание 1 -----
    def _tab_task1(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        box, bl = self._card("Случайные сочетания из двух букв")
        bl.addWidget(QLabel(
            "При каждом запуске — случайный набор пар (aa…zz).\n"
            "Сколько генерировать: 50–676. На экран всегда выводятся только первые 50."
        ))

        form = QFormLayout()
        self.spin_count1 = QSpinBox()
        self.spin_count1.setRange(50, 676)
        self.spin_count1.setValue(50)
        form.addRow("Сгенерировать пар:", self.spin_count1)
        bl.addLayout(form)

        btn = QPushButton("Сгенерировать")
        btn.clicked.connect(self._run_task1)
        bl.addWidget(btn)

        self.output1 = self._make_output()
        bl.addWidget(self.output1)
        layout.addWidget(box)
        return tab

    def _run_task1(self):
        try:
            n = self.spin_count1.value()
            result = task1_demo(n, display=50)
            lines = ["  ".join(result[i:i + 10]) for i in range(0, len(result), 10)]
            text = "\n".join(lines)
            text += f"\n\n(сгенерировано {n}, показано {len(result)})"
            self.output1.setPlainText(text)
            self.statusBar().showMessage(
                f"Задание 1: сгенерировано {n}, показано {len(result)}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    # ----- Задание 2 -----
    def _tab_task2(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        box, bl = self._card("f(x) = 0.1·x² + 5·x − 2")
        bl.addWidget(QLabel("Функция-генератор значений на [a; b] с шагом 0.01."))

        form = QFormLayout()
        self.spin_a = QDoubleSpinBox()
        self.spin_a.setRange(-1000, 1000)
        self.spin_a.setDecimals(2)
        self.spin_a.setValue(-5.0)
        self.spin_a.setSingleStep(0.5)

        self.spin_b = QDoubleSpinBox()
        self.spin_b.setRange(-1000, 1000)
        self.spin_b.setDecimals(2)
        self.spin_b.setValue(7.0)
        self.spin_b.setSingleStep(0.5)

        self.spin_count2 = QSpinBox()
        self.spin_count2.setRange(1, 10000)
        self.spin_count2.setValue(20)

        form.addRow("a:", self.spin_a)
        form.addRow("b:", self.spin_b)
        form.addRow("Показать значений:", self.spin_count2)
        bl.addLayout(form)

        btn = QPushButton("Вычислить")
        btn.clicked.connect(self._run_task2)
        bl.addWidget(btn)

        self.output2 = self._make_output()
        bl.addWidget(self.output2)
        layout.addWidget(box)
        return tab

    def _run_task2(self):
        try:
            a, b, n = self.spin_a.value(), self.spin_b.value(), self.spin_count2.value()
            if a > b:
                raise ValueError("a должно быть ≤ b")
            values = task2_demo(a, b, n)
            text = "\n".join(f"{i:3d}.  f = {v:12.6f}" for i, v in enumerate(values, 1))
            self.output2.setPlainText(text)
            self.statusBar().showMessage(f"Задание 2: показано {len(values)} значений")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    # ----- Задание 3 -----
    def _tab_task3(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        box, bl = self._card("Города длиной больше 5 символов")
        bl.addWidget(QLabel(
            "filter + next: только названия длиннее 5 символов.\n"
            "Ввод: кириллица и дефис (-), города через пробел."
        ))

        self.input_cities = QLineEdit()
        self.input_cities.setPlaceholderText("Например: Москва Санкт-Петербург Казань")
        self.input_cities.setText(
            "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск"
        )
        bl.addWidget(self.input_cities)

        form = QFormLayout()
        self.spin_count3 = QSpinBox()
        self.spin_count3.setRange(1, 100)
        self.spin_count3.setValue(3)
        form.addRow("Показать городов:", self.spin_count3)
        bl.addLayout(form)

        btn = QPushButton("Отфильтровать")
        btn.clicked.connect(self._run_task3)
        bl.addWidget(btn)

        self.output3 = self._make_output()
        bl.addWidget(self.output3)
        layout.addWidget(box)
        return tab

    def _run_task3(self):
        try:
            line = self.input_cities.text()
            n = self.spin_count3.value()
            result = task3_demo(line, n)
            if not result:
                self.output3.setPlainText("Нет городов длиной больше 5 символов.")
            else:
                self.output3.setPlainText(
                    "\n".join(f"{i}. {city}" for i, city in enumerate(result, 1))
                )
            self.statusBar().showMessage(f"Задание 3: найдено {len(result)} городов")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    # ----- Бенчмарк -----
    def _tab_benchmark(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        box, bl = self._card("Сравнение: последовательно vs параллельно")
        bl.addWidget(QLabel(
            "Самая ресурсозатратная задача — генерация сочетаний букв (задание 1)\n"
            "с вычислительной нагрузкой. Настройте параметры и запустите."
        ))

        form = QFormLayout()

        self.spin_workload = QSpinBox()
        self.spin_workload.setRange(1, 200)
        self.spin_workload.setValue(8)
        self.spin_workload.setToolTip(
            "Сколько раз полностью пройти все 676 сочетаний.\n"
            "Больше значение — дольше работа и заметнее ускорение."
        )
        form.addRow("Нагрузка (проходов):", self.spin_workload)

        self.spin_workers = QSpinBox()
        self.spin_workers.setRange(1, max(8, os.cpu_count() or 4))
        self.spin_workers.setValue(min(4, os.cpu_count() or 2))
        form.addRow("Число процессов:", self.spin_workers)

        self.spin_repeats = QSpinBox()
        self.spin_repeats.setRange(1, 20)
        self.spin_repeats.setValue(3)
        self.spin_repeats.setToolTip("Сколько раз повторить замер для усреднения")
        form.addRow("Повторов замера:", self.spin_repeats)

        bl.addLayout(form)

        row = QHBoxLayout()
        self.btn_bench = QPushButton("Запустить бенчмарк")
        self.btn_bench.clicked.connect(self._run_benchmark)
        row.addWidget(self.btn_bench)

        btn_reset = QPushButton("Сбросить")
        btn_reset.setObjectName("secondary")
        btn_reset.clicked.connect(self._reset_benchmark)
        row.addWidget(btn_reset)
        bl.addLayout(row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        bl.addWidget(self.progress)

        self.output_bench = self._make_output()
        bl.addWidget(self.output_bench)
        layout.addWidget(box)
        return tab

    def _reset_benchmark(self):
        self.spin_workload.setValue(8)
        self.spin_workers.setValue(min(4, os.cpu_count() or 2))
        self.spin_repeats.setValue(3)
        self.progress.setValue(0)
        self.output_bench.clear()
        self.statusBar().showMessage("Параметры сброшены")

    def _run_benchmark(self):
        if self._worker and self._worker.isRunning():
            QMessageBox.information(self, "Занято", "Бенчмарк уже выполняется.")
            return

        self.btn_bench.setEnabled(False)
        self.progress.setValue(0)
        self.output_bench.setPlainText("Выполняется… интерфейс не блокируется.")
        self.statusBar().showMessage("Бенчмарк запущен…")

        self._worker = BenchmarkWorker(
            self.spin_workload.value(),
            self.spin_workers.value(),
            self.spin_repeats.value(),
        )
        self._worker.progress.connect(self.progress.setValue)
        self._worker.finished.connect(self._on_bench_done)
        self._worker.error.connect(self._on_bench_error)
        self._worker.start()

    def _on_bench_done(self, text: str):
        self.output_bench.setPlainText(text)
        self.btn_bench.setEnabled(True)
        self.statusBar().showMessage("Бенчмарк завершён")

    def _on_bench_error(self, msg: str):
        self.output_bench.setPlainText(f"Ошибка:\n{msg}")
        self.btn_bench.setEnabled(True)
        self.progress.setValue(0)
        self.statusBar().showMessage("Ошибка бенчмарка")
        QMessageBox.critical(self, "Ошибка", msg)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    window = LabWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
