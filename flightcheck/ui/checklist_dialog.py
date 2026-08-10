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
from flightcheck.i18n import tr, register_observer, unregister_observer


class ChecklistItemDialog(QDialog):
    """Dialog zum Erstellen/Bearbeiten eines Checklistenpunkts"""

    def __init__(self, repository: DatabaseRepository, aircraft_id: int,
                 item: ChecklistItem | None = None, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft_id = aircraft_id
        self.item = item
        self.is_edit_mode = item is not None

        self.setMinimumWidth(450)
        self.setModal(True)

        self._setup_ui()
        register_observer(self._retranslate_ui)
        self._retranslate_ui()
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
        self.edit_title.setPlaceholderText(tr("ph.checklist_title"))
        form_layout.addRow(tr("label.name"), self.edit_title)  # reuse label.name for 'Name' like field

        # Beschreibung
        self.edit_description = QTextEdit()
        self.edit_description.setMaximumHeight(80)
        self.edit_description.setPlaceholderText(tr("ph.checklist_description"))
        form_layout.addRow(tr("label.notes_short"), self.edit_description)

        # Kategorie
        self.edit_category = QComboBox()
        self.edit_category.setEditable(True)
        self._populate_category_options()
        self.edit_category.setCurrentText(tr("option.category.preflight"))
        form_layout.addRow(tr("label.type"), self.edit_category)

        # Pflichtpunkt
        self.chk_mandatory = QCheckBox(tr("label.mandatory_item"))
        form_layout.addRow("", self.chk_mandatory)

        # Sortierreihenfolge
        self.edit_sort_order = QSpinBox()
        self.edit_sort_order.setRange(0, 1000)
        self.edit_sort_order.setValue(0)
        form_layout.addRow(tr("label.order"), self.edit_sort_order)

        layout.addLayout(form_layout)

        # Hinweis
        hint = QLabel(tr("hint.required"))
        hint.setObjectName("subtitleLabel")
        layout.addWidget(hint)

        # Buttons
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self._on_accept)
        self.button_box.rejected.connect(self.reject)
        layout.addWidget(self.button_box)

    def _populate_category_options(self):
        current_text = self.edit_category.currentText()
        self.edit_category.blockSignals(True)
        self.edit_category.clear()
        self.edit_category.addItems([
            tr("option.category.preflight"),
            tr("option.category.postflight"),
            tr("option.category.maintenance"),
            tr("option.category.other")
        ])
        if current_text:
            idx = self.edit_category.findText(current_text)
            if idx >= 0:
                self.edit_category.setCurrentIndex(idx)
            else:
                self.edit_category.setCurrentText(current_text)
        self.edit_category.blockSignals(False)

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
            QMessageBox.warning(self, tr("title.error"), tr("msg.title_required"))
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

    def _retranslate_ui(self):
        self.setWindowTitle(tr("title.checklist_item_edit") if self.is_edit_mode else tr("title.checklist_item_new"))
        self.edit_title.setPlaceholderText(tr("ph.checklist_title"))
        self.edit_description.setPlaceholderText(tr("ph.checklist_description"))
        self._populate_category_options()
        self.chk_mandatory.setText(tr("label.mandatory_item"))
        self.edit_sort_order.setPrefix("")
        self._update_button_box_texts()

    def _update_button_box_texts(self):
        ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)
        cancel_button = self.button_box.button(QDialogButtonBox.StandardButton.Cancel)
        if ok_button:
            ok_button.setText(tr("btn.ok"))
        if cancel_button:
            cancel_button.setText(tr("btn.cancel"))


class ChecklistDialog(QDialog):
    """Dialog zur Verwaltung der Checkliste für ein Flugzeug"""

    def __init__(self, repository: DatabaseRepository, aircraft_id: int, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.aircraft_id = aircraft_id
        self.items: list[ChecklistItem] = []

        self.setMinimumSize(600, 500)
        self.setModal(True)

        self._setup_ui()
        register_observer(self._retranslate_ui)
        self._retranslate_ui()
        self._load_items()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel(tr("title.checklist_manage"))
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

        self.btn_new = QPushButton(tr("btn.new"))
        self.btn_new.clicked.connect(self._on_new_item)
        button_layout.addWidget(self.btn_new)

        self.btn_edit = QPushButton(tr("btn.edit"))
        self.btn_edit.setObjectName("secondaryButton")
        self.btn_edit.clicked.connect(self._on_edit_item)
        self.btn_edit.setEnabled(False)
        button_layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton(tr("btn.delete"))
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
            list_item.setToolTip(
                f"{tr('list.tooltip.required' if item.is_mandatory else 'list.tooltip.optional')}\n"
                f"{tr('list.tooltip.category', category=item.category)}\n"
                f"{tr('list.tooltip.order', order=item.sort_order)}"
            )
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
            tr("title.checklist_manage"),
            tr("msg.delete_checklist_item_confirm", name=item.title),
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

    def _retranslate_ui(self):
        self.setWindowTitle(tr("title.checklist_manage"))
        # update header title
        for w in self.findChildren(QLabel):
            if w.objectName() == "titleLabel":
                w.setText(tr("title.checklist_manage"))
            if w.objectName() == "subtitleLabel":
                w.setText(tr("hint.required"))
        self.btn_new.setText(tr("btn.new"))
        self.btn_edit.setText(tr("btn.edit"))
        self.btn_delete.setText(tr("btn.delete"))
        self._update_button_box_texts()
        self._refresh_list()

    def _update_button_box_texts(self):
        ok_button = self.button_box.button(QDialogButtonBox.StandardButton.Ok)
        cancel_button = self.button_box.button(QDialogButtonBox.StandardButton.Cancel)
        if ok_button:
            ok_button.setText(tr("btn.ok"))
        if cancel_button:
            cancel_button.setText(tr("btn.cancel"))

    def closeEvent(self, event):
        try:
            unregister_observer(self._retranslate_ui)
        except Exception:
            pass
        super().closeEvent(event)
