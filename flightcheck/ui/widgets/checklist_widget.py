"""Checklisten-Widget für FlightCheck"""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QGroupBox, QCheckBox, QMessageBox
)
from ...database.models import ChecklistItem
from ...database.repository import DatabaseRepository
from flightcheck.i18n import tr, register_observer, unregister_observer


class ChecklistWidget(QWidget):
    """Widget zur Anzeige und Verwaltung von Checklisten"""

    checklist_changed = pyqtSignal()  # Signal wenn Checkliste sich ändert

    def __init__(self, repository: DatabaseRepository, parent=None):
        super().__init__(parent)
        self.repository = repository
        self.current_aircraft_id = None
        self._setup_ui()
        register_observer(self._retranslate_ui)
        self._retranslate_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Header
        header_layout = QHBoxLayout()
        self.title_label = QLabel(tr("title.checklist"))
        self.title_label.setObjectName("titleLabel")
        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Info Label
        self.info_label = QLabel(tr("msg.select_aircraft"))
        self.info_label.setObjectName("subtitleLabel")
        layout.addWidget(self.info_label)

        # Checkliste
        self.list_widget = QListWidget()
        self.list_widget.setAlternatingRowColors(True)
        layout.addWidget(self.list_widget)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)

        self.btn_manage = QPushButton(tr("btn.manage_checklist"))
        self.btn_manage.setObjectName("secondaryButton")
        self.btn_manage.clicked.connect(self._on_manage_checklist)
        self.btn_manage.setEnabled(False)
        button_layout.addWidget(self.btn_manage)

        layout.addLayout(button_layout)

    def set_aircraft(self, aircraft_id: int | None):
        """Setzt das aktuelle Flugzeug und lädt die Checkliste"""
        self.current_aircraft_id = aircraft_id
        if aircraft_id:
            self.info_label.setText(tr("msg.checklist_for_selected"))
            self.btn_manage.setEnabled(True)
            self._load_checklist()
        else:
            self.info_label.setText(tr("msg.select_aircraft"))
            self.btn_manage.setEnabled(False)
            self.list_widget.clear()

    def _load_checklist(self):
        """Lädt die Checkliste für das aktuelle Flugzeug"""
        if not self.current_aircraft_id:
            return

        self.list_widget.clear()
        items = self.repository.get_checklist_items(self.current_aircraft_id)

        if not items:
            item = QListWidgetItem(tr("msg.no_checklist_defined"))
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
            self.list_widget.addItem(item)
            return

        for checklist_item in items:
            self._add_checklist_item(checklist_item)

    def _add_checklist_item(self, item: ChecklistItem):
        """Fügt einen Checklistenpunkt zur Liste hinzu"""
        list_item = QListWidgetItem()
        list_item.setData(Qt.ItemDataRole.UserRole, item)

        # Widget für den Listeneintrag
        widget = QWidget()
        widget_layout = QHBoxLayout(widget)
        widget_layout.setContentsMargins(8, 4, 8, 4)
        widget_layout.setSpacing(8)

        # Checkbox
        checkbox = QCheckBox()
        checkbox.setChecked(False)
        checkbox.setProperty("checklist_item_id", item.id)
        checkbox.stateChanged.connect(self._on_checkbox_changed)
        widget_layout.addWidget(checkbox)

        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(item.title)
        title_label.setStyleSheet("font-weight: 500;")
        text_layout.addWidget(title_label)

        if item.description:
            desc_label = QLabel(item.description)
            desc_label.setObjectName("subtitleLabel")
            desc_label.setWordWrap(True)
            text_layout.addWidget(desc_label)

        # Kategorie und Pflicht-Indikator
        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(8)

        cat_label = QLabel(f"[{item.category}]")
        cat_label.setObjectName("subtitleLabel")
        meta_layout.addWidget(cat_label)

        if item.is_mandatory:
            mandatory_label = QLabel(tr("label.mandatory_marker"))
            mandatory_label.setStyleSheet("color: #f44336; font-weight: 600; font-size: 11px;")
            meta_layout.addWidget(mandatory_label)

        meta_layout.addStretch()
        text_layout.addLayout(meta_layout)

        widget_layout.addLayout(text_layout)
        widget_layout.addStretch()

        list_item.setSizeHint(widget.sizeHint())
        self.list_widget.addItem(list_item)
        self.list_widget.setItemWidget(list_item, widget)

    def _on_checkbox_changed(self, state):
        """Handler für Checkbox-Änderungen"""
        self.checklist_changed.emit()

    def get_checked_item_ids(self) -> list[int]:
        """Gibt die IDs der abgehakten Checklistenpunkte zurück"""
        checked_ids = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            if widget:
                checkbox = widget.findChild(QCheckBox)
                if checkbox and checkbox.isChecked():
                    checklist_item = item.data(Qt.ItemDataRole.UserRole)
                    if checklist_item:
                        checked_ids.append(checklist_item.id)
        return checked_ids

    def set_checked_items(self, checked_ids: list[int]):
        """Setzt die abgehakten Punkte basierend auf IDs"""
        checked_set = set(checked_ids)
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            if widget:
                checkbox = widget.findChild(QCheckBox)
                if checkbox:
                    item_id = checkbox.property("checklist_item_id")
                    checkbox.setChecked(item_id in checked_set)

    def are_all_mandatory_checked(self) -> bool:
        """Prüft ob alle Pflichtpunkte abgehakt sind"""
        if not self.current_aircraft_id:
            return True

        mandatory_items = self.repository.get_mandatory_checklist_items(self.current_aircraft_id)
        if not mandatory_items:
            return True

        mandatory_ids = {item.id for item in mandatory_items}
        checked_ids = set(self.get_checked_item_ids())
        return mandatory_ids.issubset(checked_ids)

    def get_missing_mandatory_titles(self) -> list[str]:
        """Gibt Titel der fehlenden Pflichtpunkte zurück"""
        if not self.current_aircraft_id:
            return []

        mandatory_items = self.repository.get_mandatory_checklist_items(self.current_aircraft_id)
        checked_ids = set(self.get_checked_item_ids())

        missing = []
        for item in mandatory_items:
            if item.id not in checked_ids:
                missing.append(item.title)
        return missing

    def _on_manage_checklist(self):
        """Öffnet Dialog zur Checklisten-Verwaltung"""
        if not self.current_aircraft_id:
            return

        from ..checklist_dialog import ChecklistDialog
        dialog = ChecklistDialog(self.repository, self.current_aircraft_id, parent=self)
        if dialog.exec() == ChecklistDialog.DialogCode.Accepted:
            self._load_checklist()
            self.checklist_changed.emit()

    def refresh(self):
        """Aktualisiert die Checkliste"""
        self._load_checklist()

    def _retranslate_ui(self):
        try:
            self.title_label.setText(tr("title.checklist"))
            self.btn_manage.setText(tr("btn.manage_checklist"))
            if self.current_aircraft_id:
                self.info_label.setText(tr("msg.checklist_for_selected"))
            else:
                self.info_label.setText(tr("msg.select_aircraft"))
        except Exception:
            pass

    def closeEvent(self, event):
        try:
            unregister_observer(self._retranslate_ui)
        except Exception:
            pass
        super().closeEvent(event)
