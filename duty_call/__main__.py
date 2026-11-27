from datetime import datetime
import sys
import threading

from PySide6.QtCore import QEvent, QSize, Qt
from PySide6.QtWidgets import QMainWindow, QApplication, QMessageBox, QSizePolicy
from PySide6.QtCore import QTimer, QThread

from duty_call.table import build_students_table
from duty_call.tts import tts
from duty_call.types import DutyStudents

from .config import load_config

from .ui_MainWindow import Ui_MainWindow

class DutyCallWindow(QMainWindow, Ui_MainWindow):

    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        # 表格始终占满标题、时间之外的全部空间，字号再按这块实际区域计算；
        # sizeHint 不参与布局，避免内容反过来把窗口撑出屏幕。
        self.students.setMinimumSize(0, 0)
        self.students.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored
        )
        self.students.setWordWrap(True)
        self.verticalLayout_2.setStretchFactor(self.students, 1)
        self.students.installEventFilter(self)
        self.duty_students: DutyStudents = {}
        self._students_html = ""
        self._fit_size: tuple[int, int] | None = None
        self.datetime_update_timer = QTimer(self)
        self.datetime_update_timer.timeout.connect(self.update_datetime)
        self.datetime_update_timer.setInterval(1000)
        self.datetime_update_timer.start()

        try:
            self.config = load_config()
        except Exception as e:
            QMessageBox.critical(self, "加载配置失败", str(e))
            self.close()
        self.duty_students = self.get_duty_students()
        self.setup_duty_students()

        # 设置提醒定时器
        self.setup_reminder()
        # self.remind()


    def setup_reminder(self) -> None:
        """设置提醒定时器，使用singleShot设置一次性定时器"""
        dt = datetime.now()
        if not self.config.reminder.times:
            self.remind()
        for time in self.config.reminder.times:
            t = datetime.now().replace(hour=time[0], minute=time[1])
            if t > dt:
                QTimer.singleShot(round((t - dt).total_seconds() * 1000), self.remind)
                print(f"Set reminder at {t.isoformat()}")


    def restore_window(self) -> None:
        """取消最小化并把窗口提到最前。

        Windows 下 showMaximized() 不一定会清除已有的最小化状态，所以先
        显式 showNormal() 恢复再最大化铺满屏幕；raise_() 把窗口提到同级
        窗口最上层，activateWindow() 尝试赋予键盘焦点并激活。
        """
        if self.isMinimized():
            self.showNormal()
        self.showMaximized()
        self.raise_()
        self.activateWindow()

    def remind(self) -> None:
        self.restore_window()
        names = self.get_duty_student_list()
        text = self.config.reminder.text.format(self.config.reminder.name_separator.join(names))
        threading.Thread(target=tts, args=(text, self.config.reminder.volume)).start()
        QTimer.singleShot(self.config.reminder.alive_time * 1000, self.hide)

    def get_duty_student_list(self) -> list[str]:
        students = []
        for group in self.duty_students.values():
            for student in group:
                students.append(student)
        return students


    def setup_duty_students(self) -> None:
        self.fit_students_table(self.students.width(), self.students.height())

    def fit_students_table(self, width: int, height: int) -> None:
        """按表格标签的实际大小重建表格，字号随可用空间自动缩放。"""
        if width <= 0 or height <= 0 or not self.duty_students:
            return
        if (width, height) == self._fit_size:
            return
        self._fit_size = (width, height)
        html = build_students_table(self.duty_students, width, height)
        if html != self._students_html:
            self._students_html = html
            self.students.setText(html)

    def eventFilter(self, watched, event) -> bool:
        if watched is self.students and event.type() == QEvent.Type.Resize:
            self.fit_students_table(event.size().width(), event.size().height())
        return super().eventFilter(watched, event)

    def get_duty_students(self) -> DutyStudents:
        dt = datetime.now()
        weekday = dt.weekday()
        if not (schedule := self.config.schedule.get(str(weekday))):
            raise Exception("今天没有值日生")
        students = {}
        for work, student in schedule:
            work_name = self.config.workAlias.get(work, work)
            if work_name not in students:
                students[work_name] = []
            students[work_name].append(student)
        return students

        


    def update_datetime(self):
        dt = datetime.now()
        self.dt.setText(dt.strftime("%Y-%m-%d %H:%M:%S %A"))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DutyCallWindow()
    app.exec()