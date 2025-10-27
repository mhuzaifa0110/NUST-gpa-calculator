from PyQt5 import QtWidgets, QtCore


GRADE_POINTS = {
	"A": 4.0,
	"B+": 3.5,
	"B": 3.0,
	"C+": 2.5,
	"C": 2.0,
	"F": 0.0,
	"XF": 0.0,
}

IGNORED_GRADES = {"I", "W", "Q", "T"}

ALL_GRADES = [
	"A",
	"B+",
	"B",
	"C+",
	"C",
	"F",
	"XF",
	"I",
	"W",
	"Q",
	"T",
]


def calculate_gpa(grade_and_credits):
	quality_points = 0.0
	credit_sum = 0.0
	for grade, credits in grade_and_credits:
		if grade in IGNORED_GRADES:
			continue
		points = GRADE_POINTS.get(grade)
		if points is None:
			continue
		if credits and credits > 0:
			quality_points += points * credits
			credit_sum += credits
	if credit_sum == 0:
		return 0.0, 0.0, 0.0
	return quality_points / credit_sum, credit_sum, quality_points


class CourseRowWidget(QtWidgets.QWidget):
	changed = QtCore.pyqtSignal()

	def __init__(self, parent=None):
		super().__init__(parent)
		layout = QtWidgets.QHBoxLayout(self)
		layout.setContentsMargins(0, 0, 0, 0)
		layout.setSpacing(6)

		self.course_edit = QtWidgets.QLineEdit()
		self.course_edit.setPlaceholderText("Course name (optional)")

		self.grade_combo = QtWidgets.QComboBox()
		self.grade_combo.addItems(ALL_GRADES)

		self.credit_spin = QtWidgets.QDoubleSpinBox()
		self.credit_spin.setRange(0.0, 60.0)
		self.credit_spin.setSingleStep(0.5)
		self.credit_spin.setDecimals(1)
		self.credit_spin.setValue(0.0)

		self.remove_btn = QtWidgets.QPushButton("Remove")

		layout.addWidget(self.course_edit, 1)
		layout.addWidget(self.grade_combo)
		layout.addWidget(self.credit_spin)
		layout.addWidget(self.remove_btn)

		self.grade_combo.currentIndexChanged.connect(self._emit_changed)
		self.credit_spin.valueChanged.connect(self._emit_changed)
		self.remove_btn.clicked.connect(self._remove_self)

	def _emit_changed(self):
		self.changed.emit()

	def _remove_self(self):
		p = self.parent()
		self.setParent(None)
		self.deleteLater()
		self.changed.emit()

	def get_data(self):
		grade = self.grade_combo.currentText().strip()
		credits = float(self.credit_spin.value())
		return grade, credits


class SemesterWidget(QtWidgets.QWidget):
	changed = QtCore.pyqtSignal()

	def __init__(self, index: int, parent=None):
		super().__init__(parent)
		self.index = index

		main_layout = QtWidgets.QVBoxLayout(self)
		main_layout.setContentsMargins(8, 8, 8, 8)
		main_layout.setSpacing(6)

		# Header row
		head_layout = QtWidgets.QHBoxLayout()
		self.title_label = QtWidgets.QLabel(f"Semester {index}")
		self.sgpa_label = QtWidgets.QLabel("SGPA: 0.000 (0.0 cr)")
		self.add_course_btn = QtWidgets.QPushButton("Add Course")
		self.remove_sem_btn = QtWidgets.QPushButton("Remove Semester")
		head_layout.addWidget(self.title_label)
		head_layout.addStretch(1)
		head_layout.addWidget(self.sgpa_label)
		head_layout.addSpacing(12)
		head_layout.addWidget(self.add_course_btn)
		head_layout.addWidget(self.remove_sem_btn)
		main_layout.addLayout(head_layout)

		# Column headers
		cols = QtWidgets.QHBoxLayout()
		cols.addWidget(QtWidgets.QLabel("Course Name"), 1)
		cols.addWidget(QtWidgets.QLabel("Grade"))
		cols.addWidget(QtWidgets.QLabel("Credit Hours"))
		cols.addSpacing(64)
		main_layout.addLayout(cols)

		# Rows container
		self.rows_container = QtWidgets.QWidget()
		self.rows_layout = QtWidgets.QVBoxLayout(self.rows_container)
		self.rows_layout.setContentsMargins(0, 0, 0, 0)
		self.rows_layout.setSpacing(4)
		main_layout.addWidget(self.rows_container)

		self.add_course_btn.clicked.connect(self.add_course)
		self.remove_sem_btn.clicked.connect(self._remove_self)

		self.add_course()
		self.add_course()

	def add_course(self):
		row = CourseRowWidget(self.rows_container)
		row.changed.connect(self._emit_changed)
		self.rows_layout.addWidget(row)
		self._emit_changed()

	def _emit_changed(self):
		self.changed.emit()

	def _remove_self(self):
		self.setParent(None)
		self.deleteLater()
		self.changed.emit()

	def get_courses(self):
		courses = []
		for i in range(self.rows_layout.count()):
			item = self.rows_layout.itemAt(i)
			w = item.widget()
			if isinstance(w, CourseRowWidget):
				courses.append(w.get_data())
		return courses

	def update_sgpa(self):
		gpa, credits, _ = calculate_gpa(self.get_courses())
		self.sgpa_label.setText(f"SGPA: {gpa:.3f} ({credits:.1f} cr)")

	def set_index(self, index: int):
		self.index = index
		self.title_label.setText(f"Semester {index}")


class MainWindow(QtWidgets.QMainWindow):
	def __init__(self):
		super().__init__()
		self.setWindowTitle("NUST GPA/CGPA Calculator (PyQt5)")
		self.resize(960, 640)

		central = QtWidgets.QWidget()
		self.setCentralWidget(central)
		root = QtWidgets.QVBoxLayout(central)
		root.setSpacing(8)
		root.setContentsMargins(10, 10, 10, 10)

		title = QtWidgets.QLabel("GPA Calculator (NUST)")
		font = title.font()
		font.setPointSize(14)
		font.setBold(True)
		title.setFont(font)
		root.addWidget(title)

		# Scroll area with semesters
		self.scroll_widget = QtWidgets.QWidget()
		self.semesters_layout = QtWidgets.QVBoxLayout(self.scroll_widget)
		self.semesters_layout.setContentsMargins(0, 0, 0, 0)
		self.semesters_layout.setSpacing(8)
		self.semesters_layout.addStretch(1)

		scroll = QtWidgets.QScrollArea()
		scroll.setWidgetResizable(True)
		scroll.setWidget(self.scroll_widget)
		root.addWidget(scroll, 1)

		# Actions
		actions = QtWidgets.QHBoxLayout()
		self.add_sem_btn = QtWidgets.QPushButton("Add Semester")
		actions.addWidget(self.add_sem_btn)
		actions.addStretch(1)
		root.addLayout(actions)

		# Bottom cumulative
		bottom = QtWidgets.QGroupBox("Cumulative CGPA")
		bottom_layout = QtWidgets.QGridLayout(bottom)
		self.prior_cgpa_spin = QtWidgets.QDoubleSpinBox()
		self.prior_cgpa_spin.setRange(0.0, 10.0)
		self.prior_cgpa_spin.setSingleStep(0.01)
		self.prior_cgpa_spin.setDecimals(2)
		self.prior_credits_spin = QtWidgets.QDoubleSpinBox()
		self.prior_credits_spin.setRange(0.0, 1000.0)
		self.prior_credits_spin.setSingleStep(0.5)
		self.prior_credits_spin.setDecimals(1)
		self.current_credits_label = QtWidgets.QLabel("0.0")
		self.cgpa_label = QtWidgets.QLabel("0.000")
		cgpa_font = self.cgpa_label.font()
		cgpa_font.setBold(True)
		self.cgpa_label.setFont(cgpa_font)
		self.reset_btn = QtWidgets.QPushButton("Reset All")

		row = 0
		bottom_layout.addWidget(QtWidgets.QLabel("Prior CGPA"), row, 0)
		bottom_layout.addWidget(self.prior_cgpa_spin, row, 1)
		bottom_layout.addWidget(QtWidgets.QLabel("Prior Credits"), row, 2)
		bottom_layout.addWidget(self.prior_credits_spin, row, 3)
		bottom_layout.addWidget(QtWidgets.QLabel("Current Credits"), row, 4)
		bottom_layout.addWidget(self.current_credits_label, row, 5)
		row += 1
		bottom_layout.addWidget(QtWidgets.QLabel("Computed CGPA"), row, 0)
		bottom_layout.addWidget(self.cgpa_label, row, 1)
		bottom_layout.addWidget(self.reset_btn, row, 5)
		root.addWidget(bottom)

		# Signals
		self.add_sem_btn.clicked.connect(self.add_semester)
		self.prior_cgpa_spin.valueChanged.connect(self.recompute_all)
		self.prior_credits_spin.valueChanged.connect(self.recompute_all)
		self.reset_btn.clicked.connect(self.reset_all)

		self.semesters = []
		self.add_semester()

	def add_semester(self):
		# insert before stretch: the last item in layout is a stretch
		index = len(self.semesters) + 1
		sem = SemesterWidget(index, self.scroll_widget)
		sem.changed.connect(self.recompute_all)
		self.semesters_layout.insertWidget(self.semesters_layout.count() - 1, sem)
		self.semesters.append(sem)
		self.recompute_all()

	def _cleanup_semesters(self):
		self.semesters = [s for s in self.semesters if s is not None and s.parent() is not None]
		for i, s in enumerate(self.semesters, start=1):
			s.set_index(i)

	def reset_all(self):
		for s in list(self.semesters):
			s.setParent(None)
			s.deleteLater()
		self.semesters.clear()
		self.prior_cgpa_spin.setValue(0.0)
		self.prior_credits_spin.setValue(0.0)
		self.current_credits_label.setText("0.0")
		self.cgpa_label.setText("0.000")
		self.add_semester()

	def recompute_all(self):
		self._cleanup_semesters()
		total_quality = 0.0
		total_credits = 0.0
		for s in self.semesters:
			gpa, credits, quality = calculate_gpa(s.get_courses())
			s.update_sgpa()
			total_quality += quality
			total_credits += credits
		self.current_credits_label.setText(f"{total_credits:.1f}")

		prior_cgpa = float(self.prior_cgpa_spin.value())
		prior_credits = float(self.prior_credits_spin.value())
		combined_quality = total_quality + (prior_cgpa * prior_credits)
		combined_credits = total_credits + prior_credits
		cgpa = 0.0 if combined_credits <= 0 else (combined_quality / combined_credits)
		self.cgpa_label.setText(f"{cgpa:.3f}")


def main():
	app = QtWidgets.QApplication([])
	win = MainWindow()
	win.show()
	app.exec_()


if __name__ == "__main__":
	main()


