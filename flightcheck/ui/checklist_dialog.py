"""Dialog für Checklisten-Verwaltung"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QMessageBox, QDialogButtonBox, QGroupBox,
    QFormLayout, QLineEdit, QTextEdit, QComboBox, QCheckBox, QSpinBox,
    QAbstractItemView
)
from ..database.models import ChecklistItem
from ..database.repository import DatabaseRepository


class ChecklistItemDialog(QDialog):
    """Dialog zum Erstellen/Bearbeiten eines Checklistenpunkts"""

    def __init__(self, repository: DatabaseRepository, aircraft_id: int,
                 item: ChecklistItem | None = None, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft_id = aircraft_id
        self.item = item
        self.is_edit_mode = item is not None

        self.setWindowTitle("Checklistenpunkt bearbeiten" if self.is_edit_mode else "Neuer Checklistenpunkt")
        self.setMinimumWidth(450)
        self.setModal(True)

        self._setup_ui()
        if self.is_edit_mode:
            self._load_item_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # Formular
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        form_layout.setSpacing(12)

        # Titel (Pflichtfeld)
        self.edit_title = QLineEdit()
        self.edit_title.setPlaceholderText("z.B. Propeller prüfen, Akku laden, etc.")
        form_layout.addRow("Titel *:", self.edit_title)

        # Beschreibung
        self.edit_description = QTextEdit()
        self.edit_description.setMaximumHeight(80)
        self.edit_description.setPlaceholderText("Optionale Beschreibung...")
        form_layout.addRow("Beschreibung:", self.edit_description)

        # Kategorie
        self.edit_category = QComboBox()
        self.edit_category.setEditable(True)
        self.edit_category.addItems(["Pre-Flight", "Post-Flight", "Wartung", "Sonstiges"])
        self.edit_category.setCurrentText("Pre-Flight")
        form_layout.addRow("Kategorie:", self.edit_category)

        # Pflichtpunkt
        self.chk_mandatory = QCheckBox("Pflichtpunkt (muss vor Flug abgehakt sein)")
        form_layout.addRow("", self.chk_mandatory)

        # Sortierreihenfolge
        self.edit_sort_order = QSpinBox()
        self.edit_sort_order.setRange(0, 1000)
        self.edit_sort_order.setValue(0)
        form_layout.addRow("Reihenfolge:", self.edit_sort_order)

        layout.addLayout(form_layout)

        # Hinweis
        hint = QLabel("* Pflichtfeld")
        hint.setObjectName("subtitleLabel")
        layout.addWidget(hint)

        # Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def _load_item_data(self):
        """Lädt Checklistenpunkt-Daten in das Formular"""
        if not self.item:
            return

        self.edit_title.setText(self.item.title)
        self.edit_description.setPlainText(self.item.description)
        self.edit_category.setCurrentText(self.item.category)
        self.chk_mandatory.setChecked(self.item.is_mandatory)
        self.edit_sort_order.setValue(self.item.sort_order)

    def _on_accept(self):
        """Validiert und speichert den Checklistenpunkt"""
        title = self.edit_title.text().strip()

        if not title:
            QMessageBox.warning(self, "Fehler", "Bitte geben Sie einen Titel ein.")
            self.edit_title.setFocus()
            return

        if not self.item:
            self.item = ChecklistItem(aircraft_id=self.aircraft_id)

        self.item.title = title
        self.item.description = self.edit_description.toPlainText().strip()
        self.item.category = self.edit_category.currentText().strip()
        self.item.is_mandatory = self.chk_mandatory.isChecked()
        self.item.sort_order = self.edit_sort_order.value()

        self.accept()

    def get_item(self) -> ChecklistItem | None:
        """Gibt den erstellten/bearbeiteten Checklistenpunkt zurück"""
        return self.item


class ChecklistDialog(QDialog):
    """Dialog zur Verwaltung der Checkliste für ein Flugzeug"""

    def __init__(self, repository: DatabaseRepository, aircraft_id: int, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft_id = aircraft_id
        self.items: list[ChecklistItem] = []

        self.setWindowTitle("Checkliste verwalten")
        self.setMinimumSize(600, 500)
        self.setModal(True)

        self._setup_ui()
        self._load_items()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Checklisten-Verwaltung")
        title.setObjectName("titleLabel")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Liste
        self.list_widget = QListWidget()
        self.list_widget.setAlternatingRowColors(True)
        self.list_widget.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.list_widget.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.list_widget.model().rowsMoved.connect(self._on_items_reordered)
        layout.addWidget(self.list_widget)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)

        self.btn_new = QPushButton("Neu")
        self.btn_new.clicked.connect(self._on_new_item)
        button_layout.addWidget(self.btn_new)

        self.btn_edit = QPushButton("Bearbeiten")
        self.btn_edit.setObjectName("secondaryButton")
        self.btn_edit.clicked.connect(self._on_edit_item)
        self.btn_edit.setEnabled(False)
        button_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("Löschen")
        self.btn_delete.setObjectName("dangerButton")
        self.btn_delete.clicked.connect(self._on_delete_item)
        self.btn_delete.setEnabled(False)
        button_layout.addWidget(self.btn_delete)

        button_layout.addStretch()
        layout.addLayout(button_layout)

        # Dialog-Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

        # Selektions-Handler
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)

    def _load_items(self):
        """Lädt alle Checklistenpunkte"""
        self.items = self.repository.get_checklist_items(self.aircraft_id)
        self._refresh_list()

    def _refresh_list(self):
        """Aktualisiert die Listenanzeige"""
        self.list_widget.clear()
        for item in self.items:
            list_item = QListWidgetItem()
            list_item.setData(Qt.ItemDataRole.UserRole, item)

            # Anzeigetext
            text = item.title
            if item.is_mandatory:
                text = f"⚠ {text}"
            text += f" [{item.category}]"
            if item.description:
                text += f" - {item.description[:50]}..."

            list_item.setText(text)
            list_item.setToolTip(f"Pflicht: {'Ja' if item.is_mandatory else 'Nein'}\nKategorie: {item.category}\nReihenfolge: {item.sort_order}")
            self.list_widget.addItem(list_item)

    def _on_selection_changed(self, current, previous):
        """Handler für Selektionsänderung"""
        has_selection = current is not None
        self.btn_edit.setEnabled(has_selection)
        self.btn_delete.setEnabled(has_selection)

    def _on_new_item(self):
        """Erstellt neuen Checklistenpunkt"""
        dialog = ChecklistItemDialog(self.repository, self.aircraft_id, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_item = dialog.get_item()
            if new_item:
                self.repository.create_checklist_item(new_item)
                self._load_items()

    def _on_edit_item(self):
        """Bearbeitet ausgewählten Checklistenpunkt"""
        current = self.list_widget.currentItem()
        if not current:
            return

        item = current.data(Qt.ItemDataRole.UserRole)
        dialog = ChecklistItemDialog(self.repository, self.aircraft_id, item, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_item = dialog.get_item()
            if updated_item:
                self.repository.update_checklist_item(updated_item)
                self._load_items()

    def _on_delete_item(self):
        """Löscht ausgewählten Checklistenpunkt"""
        current = self.list_widget.currentItem()
        if not current:
            return

        item = current.data(Qt.ItemDataRole.UserRole)

        reply = QMessageBox.question(
            self,
            "Checklistenpunkt löschen",
            f"Möchten Sie den Checklistenpunkt '{item.title}' wirklich löschen?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.repository.delete_checklist_item(item.id)
            self._load_items()

    def _on_items_reordered(self):
        """Handler für Drag-and-Drop-Reihenfolge"""
        item_ids = []
        for i in range(self.list_widget.count()):
            list_item = self.list_widget.item(i)
            item = list_item.data(Qt.ItemDataRole.UserRole)
            if item:
                item_ids.append(item.id)

        if item_ids:
            self.repository.reorder_checklist_items(self.aircraft_id, item_ids)
            self._load_items()

    def _on_accept(self):
        """Speichert Änderungen und schließt Dialog"""
        self.accept()