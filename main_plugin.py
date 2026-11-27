# -*- coding: utf-8 -*-

import os
import requests
import urllib3
import re
from datetime import datetime

from qgis.core import (
    QgsVectorLayer, QgsProject, QgsCoordinateTransform,
    QgsCoordinateReferenceSystem, QgsFillSymbol,
    QgsFeature, QgsGeometry, QgsFields, QgsField, QgsPointXY,
    QgsPalLayerSettings, QgsTextFormat, QgsTextBufferSettings,
    QgsVectorLayerSimpleLabeling, QgsSingleSymbolRenderer
)
from qgis.PyQt.QtCore import QVariant, Qt, QXmlStreamReader
from qgis.PyQt.QtGui import QFont, QColor, QIntValidator, QIcon
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QCheckBox, QLineEdit,
    QSlider, QLabel, QPushButton,
    QScrollArea, QWidget, QGroupBox, QGridLayout, QComboBox, QMessageBox, QStyle, QStyleOptionSlider, QAction
)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

KOLORY_STREF = {
    "CTR": (0, 93, 163), "TMA": (30, 144, 255), "ATZ": (70, 130, 180),
    "MCTR": (50, 205, 50), "MTMA": (0, 250, 154), "MATZ": (127, 255, 0),
    "P": (220, 20, 60), "D": (255, 69, 0), "R": (247, 126, 17), "RMZ": (210, 105, 30), "ADIZ": (128, 0, 0),
    "TRA": (186, 85, 211), "TSA": (139, 0, 139), "MRT": (219, 112, 147), "TFR": (75, 0, 130),
    "DRAP": (255, 0, 0), "DRAR": (255, 140, 0), "DRAI": (255, 215, 0),
    "RPA": (0, 191, 255), "AREA": (65, 105, 225), "NW": (25, 25, 112)
}

STRUKTURA_GRUP = {
    "G1": ["CTR", "MCTR", "TMA", "MTMA", "ATZ", "MATZ"],
    "G2": ["P", "D", "R", "RMZ", "ADIZ"],
    "G3": ["TRA", "TSA", "MRT", "TFR"],
    "G4": ["DRAP", "DRAR", "DRAI", "RPA", "AREA", "NW"]
}

I18N = {
    "pl": {
        "title": "PANSA DroneMap Downloader v1.2.1",
        "header": "<h2>Panel Pobierania Stref Przestrzeni Powietrznej i Stref Geograficznych PAŻP</h2>",
        "settings_tip": "Ustawienia klucza API",
        "info_tip": "Instrukcja i objaśnienia wtyczki",
        "lang_btn": "EN",
        "fir_title": "Filtrowanie struktur obszarowych (FIR)",
        "fir_chk": "Pobieraj i wyświetlaj strefy FIR EPWW (np. NW - Navigational Warning)",
        "height_title": "Maksymalna wysokość strefy (max AGL)",
        "geo_title": "Analiza zasięgu (Wyszukiwanie przecinających się stref)",
        "geo_mask": "Maska / Bufor lotów:",
        "geo_offset": "Offset od granic warstwy (bufor w metrach):",
        "geo_all": "— Cała Polska (Brak filtrowania) —",
        "btn_run": "Pobierz i przefiltruj struktury przestrzeni",
        "btn_running": "Pobieranie i przetwarzanie danych...",
        "no_selection": "Nie wybrano żadnej klasy stref do pobrania.",
        "no_selection_title": "Brak wyboru",
        "G1": "Strefy Kontrolowane i Lotniskowe",
        "G2": "Strefy Stałe i Ograniczeń",
        "G3": "Strefy Elastyczne AMC",
        "G4": "Strefy Geograficzne UAS (Drony)",
        "DRAP_name": "DRA-P – Zakaz BSP",
        "DRAR_name": "DRA-R – Ograniczenia",
        "DRAI_name": "DRA-I – Informacyjne",
        "generic_name": "Struktura",
        "err_step1_title": "Błąd Autoryzacji (Krok 1)",
        "err_step1_msg": "Nie udało się uzyskać tokenu sesyjnego.\nUpewnij się, że klucz API w ustawieniach (⚙) jest poprawny.\n\nSzczegóły: {e}",
        "err_step2_title": "Błąd Pobierania Danych (Krok 2)",
        "err_step2_msg": "Błąd podczas pobierania pliku KML z serwera PAŻP.\nSprawdź połączenie sieciowe.\n\nSzczegóły: {e}",
        "warn_500_title": "Błąd serwera 500 – pobieranie bez filtracji",
        "warn_500_msg": "Serwer PAŻP zwrócił błąd 500 (Internal Server Error) dla zapytania z filtracją:\n\n{url}\n\nZ tego powodu wtyczka pobierze całość stref jednym, uproszczonym zapytaniem (bez filtrowania po stronie serwera):\n\n{full_url}\n\nWybrane klasy stref, maksymalna wysokość i maska zostaną zastosowane lokalnie, już po pobraniu danych.",
        "err_step3_title": "Błąd Formatowania XML (Krok 3)",
        "err_step3_msg": "Pobrana treść nie jest poprawnym plikiem XML/KML.\nByć może serwer PAŻP zwrócił komunikat o błędzie systemowym.\n\nSzczegóły: {e}",
        "err_step3_empty": "Serwer PAŻP nie zwrócił żadnych obiektów przestrzennych dla wybranych filtrów.",
        "err_step3_empty_title": "Brak Struktur (Krok 3)",
        "err_step4_empty": "Żadna strefa przestrzeni nie spełnia kryteriów wysokości lub nie przecina się z wybraną maską obszaru lotów.",
        "err_step4_empty_title": "Brak Wyników (Krok 4)",
        "root_group_name": "Strefy PAŻP ({suffix}) @ {time}",
        "root_suffix_all": "Pełna przestrzeń",
        "root_suffix_val": "do {val}m AGL",
        "layer_prefix": "Klasa",
        "field_name": "Nazwa",
        "field_type": "Typ",
        "field_rest": "Restrykcja",
        "api_dialog_title": "Ustawienia zaawansowane API",
        "api_dialog_label": "<b>Klucz API DroneMap (PANSA):</b>",
        "api_dialog_sub": "Klucz ten służy do autoryzacji zapytań w api.dronemap.pansa.pl",
        "save": "Zapisz",
        "cancel": "Anuluj",
        "help_title": "Instrukcja obsługi wtyczki",
        "help_text": "<h3>Jak działa wtyczka:</h3>"
                    "1. <b>Kategorie stref:</b> Wybierz kategorie stref przestrzeni powietrznej lub stref geograficznych zaznaczając odpowiednie pola. Kliknięcie nagłówka grupy zaznacza/odznacza wszystkie jej elementy.<br><br>"
                    "2. <b>Strefy FIR EPWW:</b> Domyślnie strefy obszarowe obejmujące całą Polskę (np. NAVIGATIONAL WARNING FIR EPWW) nie są pobierane. Możesz zaznaczyć to pole, jeżeli chcesz je pobrać.<br><br>"
                    "3. <b>Maksymalna wysokość:</b> Określ maksymalną wysokość w metrach, do której mają zostać pobrane zaznaczone strefy.<br><br>"
                    "4. <b>Zasięg przestrzenny:</b> Możesz ograniczyć zakres pobierania do maski / bufora. W tym celu użyj warstwy poligonowej (wcześniej utworzonej) - wszystkie zaznaczone wcześniej strefy, które przecinają się z tym zakresem, zostaną pobrane. Możesz zwiększyć offset od granic bufora, aby zobaczyć szerszy kontekst.<br><br>"
                    "5. <b>Etykiety w QGIS:</b> Po przybliżeniu się do skali mniejszej niż 1:100 000 wyświetlane są nazwy stref, ich kategorie oraz zasięgi pionowe.<br><br>"
                    "<b>Zastrzeżenie prawne (Disclaimer)</b>:<br><br>Właścicielem oraz nadrzędnym administratorem udostępnianych danych o strukturach przestrzeni powietrznej i strefach geograficznych UAS jest Polska Agencja Żeglugi Powietrznej (PAŻP/PANSA). Skrypt/wtyczka pełni wyłącznie funkcję narzędzia integrującego i wizualizującego dane pobierane w czasie rzeczywistym z publicznych interfejsów API DroneMap za pomocą oprogramowania QGIS.<br>Autor wtyczki nie rości sobie żadnych praw autorskich do prezentowanych struktur przestrzennych, ani nie ponosi żadnej odpowiedzialności za aktualność, kompletność, błędy w danych serwerowych oraz za jakiekolwiek bezpośrednie lub pośrednie następstwa ich użycia w planowaniu i wykonywaniu operacji bezzałogowych statków powietrznych (BSP). Dane pobierane przez narzędzie mają charakter wyłącznie informacyjny i poglądowy. Przed każdym lotem operator BSP ma bezwzględny obowiązek zweryfikować stan przestrzeni powietrznej oraz uzyskać wymagane zgody/warunki lotu w oficjalnych systemach operacyjnych PAŻP (np. DroneTower/PansaUTM lub bezpośrednio w ASM1/AMC)."
    },
    "en": {
        "title": "PANSA DroneMap Downloader v1.2.1",
        "header": "<h2>PANSA Airspace and UAS Geozones Downloader Panel</h2>",
        "settings_tip": "API Key Settings",
        "info_tip": "Plugin Instructions and Explanations",
        "lang_btn": "PL",
        "fir_title": "Airspace Structure Filtering (FIR)",
        "fir_chk": "Download and display FIR EPWW zones (e.g., NW - Navigational Warning)",
        "height_title": "Maximum Zone Altitude (max AGL)",
        "geo_title": "Spatial Analysis (Intersecting Zones Search)",
        "geo_mask": "Flight Mask / Buffer Layer:",
        "geo_offset": "Layer Buffer Offset (distance in meters):",
        "geo_all": "— All Poland (No filtering) —",
        "btn_run": "Download and Filter Airspace Structures",
        "btn_running": "Downloading and processing data...",
        "no_selection": "No zone classes selected for download.",
        "no_selection_title": "No Selection",
        "G1": "Controlled and Aerodrome Zones",
        "G2": "Prohibited and Restricted Zones",
        "G3": "Flexible AMC Structures",
        "G4": "UAS Geographical Zones (Drones)",
        "DRAP_name": "DRA-P – UAS Prohibited",
        "DRAR_name": "DRAR – UAS Restricted",
        "DRAI_name": "DRA-I – UAS Information",
        "generic_name": "Structure",
        "err_step1_title": "Authorization Error (Step 1)",
        "err_step1_msg": "Failed to obtain session token.\nMake sure the API Key in settings (⚙) is correct.\n\nDetails: {e}",
        "err_step2_title": "Data Download Error (Step 2)",
        "err_step2_msg": "Error downloading KML file from PANSA server.\nCheck your network connection.\n\nDetails: {e}",
        "warn_500_title": "Server error 500 – downloading without filtering",
        "warn_500_msg": "The PANSA server returned error 500 (Internal Server Error) for the filtered request:\n\n{url}\n\nBecause of this, the plugin will download all zones with a single simplified request (no server-side filtering):\n\n{full_url}\n\nSelected zone classes, maximum altitude and the mask will be applied locally after the download.",
        "err_step3_title": "XML Format Error (Step 3)",
        "err_step3_msg": "Downloaded content is not a valid XML/KML file.\nPANSA server might have returned a system error.\n\nDetails: {e}",
        "err_step3_empty": "PANSA server returned no spatial objects for the selected filters.",
        "err_step3_empty_title": "No Structures (Step 3)",
        "err_step4_empty": "No airspace zone meets the altitude criteria or intersects with the selected flight mask.",
        "err_step4_empty_title": "No Results (Step 4)",
        "root_group_name": "PANSA Airspace ({suffix}) @ {time}",
        "root_suffix_all": "Full Airspace",
        "root_suffix_val": "up to {val}m AGL",
        "layer_prefix": "Class",
        "field_name": "Name",
        "field_type": "Type",
        "field_rest": "Restriction",
        "api_dialog_title": "Advanced API Settings",
        "api_dialog_label": "<b>DroneMap API Key (PANSA):</b>",
        "api_dialog_sub": "This key is used to authorize requests at api.dronemap.pansa.pl",
        "save": "Save",
        "cancel": "Cancel",
        "help_title": "Plugin Instruction Manual",
        "help_text": "<h3>How the plugin works:</h3>"
                    "1. <b>Zone Categories:</b> Select the categories of airspace zones or geographical zones by checking the corresponding boxes. Clicking a group header selects/deselects all its items.<br><br>"
                    "2. <b>FIR EPWW Zones:</b> By default, regional zones covering the entire country (e.g., NAVIGATIONAL WARNING FIR EPWW) are not downloaded. Check this box if you want to include them.<br><br>"
                    "3. <b>Maximum Altitude:</b> Define the maximum altitude in meters up to which the selected zones should be retrieved.<br><br>"
                    "4. <b>Spatial Coverage:</b> You can limit the download area using a polygon mask / buffer layer. All previously checked zones intersecting this geometry will be imported. You can add a buffer offset to retain more geographic context.<br><br>"
                    "5. <b>QGIS Map Labels:</b> Zooming closer than 1:100,000 activates the dynamic labeling showcasing zone names, categories, and vertical limits.<br><br>"
                    "<b>Legal Disclaimer</b>:<br><br>The primary owner and administrator of the provided data regarding airspace structures and UAS geographical zones is the Polish Air Navigation Services Agency (PAŻP/PANSA). This script/plugin functions solely as an integration and visualization tool for data retrieved in real-time from the public DroneMap API interfaces using QGIS software.<br>The author of this plugin claims no copyright over the presented spatial structures and assumes no liability or responsibility for the accuracy, completeness, server data errors, or any direct or indirect consequences arising from the use of this data in planning and executing Unmanned Aircraft System (UAS / drone) operations. The data retrieved by this tool is for informational and reference purposes only. Prior to every flight, the UAS operator is strictly required to verify the actual airspace status and obtain all mandatory approvals/flight conditions within the official operational systems of PANSA (e.g., DroneTower/PansaUTM or directly via ASM1/AMC)."
    }
}


class ApiKeyConfigDialog(QDialog):
    def __init__(self, current_key, lang, parent=None):
        super().__init__(parent)
        self.lang = lang
        self.setWindowTitle(I18N[self.lang]["api_dialog_title"])
        self.resize(450, 130)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel(I18N[self.lang]["api_dialog_label"]))
        self.txt_key = QLineEdit(current_key)
        layout.addWidget(self.txt_key)

        layout.addWidget(QLabel(f"<small style='color:#666;'>{I18N[self.lang]['api_dialog_sub']}</small>"))

        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton(I18N[self.lang]["save"])
        self.btn_cancel = QPushButton(I18N[self.lang]["cancel"])
        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)

    def get_key(self):
        return self.txt_key.text().strip()


class DronemapModernDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.current_lang = "pl"
        self.pansa_api_key = "4b705300-8dfa-11ee-b9d1-0242ac120002"
        self.is_updating_switches = False

        self.resize(750, 860)

        self.setStyleSheet("""
            QDialog { background-color: #f8f9fa; }
            QLabel { color: #333333; font-family: 'Segoe UI', Arial; font-size: 12px; }
            QGroupBox {
                border: 1px solid #dcdcdc;
                border-radius: 6px; margin-top: 15px; padding: 15px 10px 10px 10px;
                background-color: #ffffff;
            }
            QLineEdit { padding: 5px; border: 1px solid #ccc; border-radius: 4px; background: white; font-size: 12px; }
            QComboBox { padding: 5px; border: 1px solid #ccc; border-radius: 4px; background: white; font-size: 12px; }
            QComboBox QAbstractItemView { selection-background-color: #dee2e6; selection-color: #333333; background-color: white; color: #333333; }
            QCheckBox { font-family: 'Segoe UI', Arial; font-size: 12px; color: #333333; }

            QCheckBox#GroupMasterCheckbox {
                font-size: 14px;
                font-weight: bold;
                color: #005d82;
            }
            QCheckBox#GroupMasterCheckbox::indicator {
                width: 18px;
                height: 18px;
            }
        """)

        self.main_layout = QVBoxLayout(self)

        header_layout = QHBoxLayout()
        self.header_label = QLabel()

        self.btn_info = QPushButton("ⓘ")
        self.btn_info.setFixedSize(30, 30)
        self.btn_info.setStyleSheet("QPushButton { font-size: 15px; font-weight: bold; background: #e9ecef; border: 1px solid #ccc; border-radius: 15px; } QPushButton:hover { background: #dee2e6; }")
        self.btn_info.clicked.connect(self.show_help)

        self.btn_lang = QPushButton()
        self.btn_lang.setFixedSize(45, 30)
        self.btn_lang.setStyleSheet("QPushButton { font-weight: bold; background: #e9ecef; border: 1px solid #ccc; border-radius: 4px; } QPushButton:hover { background: #dee2e6; }")
        self.btn_lang.clicked.connect(self.toggle_language)

        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setFixedSize(30, 30)
        self.btn_settings.setStyleSheet("QPushButton { font-size: 16px; background: #e9ecef; border: 1px solid #ccc; border-radius: 4px; } QPushButton:hover { background: #dee2e6; }")
        self.btn_settings.clicked.connect(self.open_settings)

        header_layout.addWidget(self.header_label)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_info)
        header_layout.addWidget(self.btn_lang)
        header_layout.addWidget(self.btn_settings)
        self.main_layout.addLayout(header_layout)

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)

        self.group_boxes = {}
        self.group_checkboxes = {}
        self.switches = {}
        self.group_relations = {}

        for g_id, strefy in STRUKTURA_GRUP.items():
            group_container = QWidget()
            container_layout = QVBoxLayout(group_container)
            container_layout.setContentsMargins(0, 5, 0, 5)
            container_layout.setSpacing(2)

            master_chk = QCheckBox()
            master_chk.setObjectName("GroupMasterCheckbox")
            master_chk.setChecked(True)
            container_layout.addWidget(master_chk)

            box = QGroupBox()
            box_layout = QGridLayout()
            box_layout.setContentsMargins(15, 15, 15, 15)
            box_layout.setHorizontalSpacing(20)

            self.group_checkboxes[g_id] = master_chk
            self.group_relations[g_id] = strefy

            child_list = []
            for idx, skrot in enumerate(strefy):
                sw = QCheckBox()
                sw.setChecked(True)
                self.switches[skrot] = (sw, skrot)
                child_list.append(sw)

                row = idx // 2
                col = idx % 2
                box_layout.addWidget(sw, row, col)

                sw.stateChanged.connect(lambda _, gid=g_id: self.on_child_switch_changed(gid))

            master_chk.clicked.connect(lambda checked, gid=g_id: self.on_master_switch_clicked(gid, checked))

            box.setLayout(box_layout)
            container_layout.addWidget(box)

            self.scroll_layout.addWidget(group_container)
            self.group_boxes[g_id] = box

        self.scroll.setWidget(self.scroll_content)
        self.main_layout.addWidget(self.scroll)

        self.fir_box = QGroupBox()
        fir_layout = QVBoxLayout()
        self.chk_show_fir = QCheckBox()
        self.chk_show_fir.setChecked(False)
        fir_layout.addWidget(self.chk_show_fir)
        self.fir_box.setLayout(fir_layout)
        self.main_layout.addWidget(self.fir_box)

        self.h_box = QGroupBox()
        h_v_layout = QVBoxLayout()

        self.slider_row_widget = QWidget()
        h_layout = QHBoxLayout(self.slider_row_widget)
        h_layout.setContentsMargins(0, 0, 0, 0)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(500)
        self.slider.setSingleStep(50)
        self.slider.setPageStep(50)
        self.slider.setValue(120)
        self.slider.setTickInterval(50)
        self.slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        self.txt_height = QLineEdit("120")
        self.txt_height.setFixedWidth(65)
        self.txt_height.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_height.setValidator(QIntValidator(0, 9999, self))

        self.slider.valueChanged.connect(self.sync_slider_to_txt)
        self.txt_height.textChanged.connect(self.sync_txt_to_slider)

        h_layout.addWidget(self.slider, 70)
        h_layout.addWidget(self.txt_height, 20)
        h_layout.addWidget(QLabel(" m"), 10)
        h_v_layout.addWidget(self.slider_row_widget)

        self.labels_row_widget = QWidget()
        labels_row_layout = QHBoxLayout(self.labels_row_widget)
        labels_row_layout.setContentsMargins(0, 0, 0, 0)

        self.labels_container = QWidget()
        self.labels_container.setFixedHeight(20)
        self.tick_labels = []

        for val in range(0, 501, 50):
            lbl_txt = f"{val}" if val < 500 else "500+"
            lbl = QLabel(lbl_txt, self.labels_container)
            lbl.setStyleSheet("font-size: 10px; color: #666; font-weight: normal;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setFixedWidth(40)
            self.tick_labels.append((val, lbl))

        labels_row_layout.addWidget(self.labels_container, 70)
        labels_row_layout.addSpacing(20)
        labels_row_layout.addSpacing(10)

        h_v_layout.addWidget(self.labels_row_widget)
        self.h_box.setLayout(h_v_layout)
        self.main_layout.addWidget(self.h_box)

        self.geo_box = QGroupBox()
        geo_layout = QGridLayout()

        self.lbl_geo_mask = QLabel()
        self.combo_layers = QComboBox()

        self.lbl_geo_offset = QLabel()
        self.txt_offset = QLineEdit("0")
        self.txt_offset.setFixedWidth(80)
        self.txt_offset.setAlignment(Qt.AlignmentFlag.AlignCenter)

        geo_layout.addWidget(self.lbl_geo_mask, 0, 0)
        geo_layout.addWidget(self.combo_layers, 0, 1)
        geo_layout.addWidget(self.lbl_geo_offset, 1, 0)
        geo_layout.addWidget(self.txt_offset, 1, 1)

        self.geo_box.setLayout(geo_layout)
        self.main_layout.addWidget(self.geo_box)

        self.btn_run = QPushButton()
        self.btn_run.setStyleSheet("""
            QPushButton {
                background-color: #28a745; color: white; font-weight: bold;
                font-size: 14px; padding: 12px; border: none; border-radius: 5px; margin-top: 5px;
            }
            QPushButton:hover { background-color: #218838; }
            QPushButton:disabled { background-color: #6c757d; }
        """)
        self.btn_run.clicked.connect(self.procesuj)
        self.main_layout.addWidget(self.btn_run)

        self.refresh_ui_labels()

    def on_master_switch_clicked(self, group_id, is_checked):
        if self.is_updating_switches:
            return
        self.is_updating_switches = True
        target_state = Qt.CheckState.Checked if is_checked else Qt.CheckState.Unchecked
        for skrot in self.group_relations[group_id]:
            sw, _ = self.switches[skrot]
            sw.setCheckState(target_state)
        self.is_updating_switches = False

    def on_child_switch_changed(self, group_id):
        if self.is_updating_switches:
            return
        self.is_updating_switches = True
        child_codes = self.group_relations[group_id]
        checked_count = sum(1 for c in child_codes if self.switches[c][0].isChecked())
        master_box = self.group_checkboxes[group_id]
        if checked_count == 0:
            master_box.setCheckState(Qt.CheckState.Unchecked)
        elif checked_count == len(child_codes):
            master_box.setCheckState(Qt.CheckState.Checked)
        else:
            master_box.setCheckState(Qt.CheckState.PartiallyChecked)
        self.is_updating_switches = False

    def show_help(self):
        lang = self.current_lang
        msg = QMessageBox(self)
        msg.setWindowTitle(I18N[lang]["help_title"])
        msg.setText(I18N[lang]["help_text"])
        msg.setIcon(QMessageBox.Icon.Information)
        msg.exec()

    def toggle_language(self):
        self.current_lang = "en" if self.current_lang == "pl" else "pl"
        self.refresh_ui_labels()

    def refresh_ui_labels(self):
        lang = self.current_lang
        self.setWindowTitle(I18N[lang]["title"])
        self.header_label.setText(I18N[lang]["header"])
        self.btn_settings.setToolTip(I18N[lang]["settings_tip"])
        self.btn_info.setToolTip(I18N[lang]["info_tip"])
        self.btn_lang.setText(I18N[lang]["lang_btn"])

        for g_id, box in self.group_boxes.items():
            self.group_checkboxes[g_id].setText(I18N[lang][g_id])

        for skrot, (sw, _) in self.switches.items():
            if skrot == "DRAP":
                label_txt = I18N[lang]["DRAP_name"]
            elif skrot == "DRAR":
                label_txt = I18N[lang]["DRAR_name"]
            elif skrot == "DRAI":
                label_txt = I18N[lang]["DRAI_name"]
            else:
                label_txt = f"{skrot} – {I18N[lang]['generic_name']} {skrot}"
            sw.setText(label_txt)

        self.fir_box.setTitle(I18N[lang]["fir_title"])
        self.chk_show_fir.setText(I18N[lang]["fir_chk"])
        self.h_box.setTitle(I18N[lang]["height_title"])
        self.geo_box.setTitle(I18N[lang]["geo_title"])
        self.lbl_geo_mask.setText(I18N[lang]["geo_mask"])
        self.lbl_geo_offset.setText(I18N[lang]["geo_offset"])

        current_idx = self.combo_layers.currentIndex()
        self.combo_layers.clear()
        self.combo_layers.addItem(I18N[lang]["geo_all"], None)
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsVectorLayer) and layer.isSpatial():
                self.combo_layers.addItem(layer.name(), layer.id())
        if current_idx >= 0 and current_idx < self.combo_layers.count():
            self.combo_layers.setCurrentIndex(current_idx)

        self.btn_run.setText(I18N[lang]["btn_run"])

    def open_settings(self):
        dlg = ApiKeyConfigDialog(self.pansa_api_key, self.current_lang, self)
        if dlg.exec():
            self.pansa_api_key = dlg.get_key()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reposition_tick_labels()

    def showEvent(self, event):
        super().showEvent(event)
        self.reposition_tick_labels()

    def reposition_tick_labels(self):
        container_width = self.labels_container.width()
        if container_width <= 0:
            return
        opt = QStyleOptionSlider()
        self.slider.initStyleOption(opt)
        style = self.slider.style()
        rect_groove = style.subControlRect(QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderGroove, self.slider)
        rect_handle = style.subControlRect(QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderHandle, self.slider)
        half_handle = rect_handle.width() / 2.0
        start_x = rect_groove.left() + half_handle
        end_x = rect_groove.right() - half_handle
        usable_width = end_x - start_x
        for val, lbl in self.tick_labels:
            fraction = val / 500.0
            tick_x = start_x + (fraction * usable_width)
            label_x = int(tick_x - (lbl.width() / 2.0))
            lbl.move(label_x, 0)

    def sync_slider_to_txt(self, val):
        if val != 120 and val % 50 != 0 and val < 500:
            val = round(val / 50) * 50
            self.slider.blockSignals(True)
            self.slider.setValue(val)
            self.slider.blockSignals(False)
        self.txt_height.blockSignals(True)
        self.txt_height.setText(str(val))
        self.txt_height.blockSignals(False)

    def sync_txt_to_slider(self, text):
        if not text.isdigit():
            return
        val = int(text)
        self.slider.blockSignals(True)
        if val >= 500:
            self.slider.setValue(500)
        else:
            self.slider.setValue(val)
        self.slider.blockSignals(False)

    def procesuj(self):
        lang = self.current_lang
        wybrane_klasy = [skrot for skrot, (sw, _) in self.switches.items() if sw.isChecked()]
        if not wybrane_klasy:
            QMessageBox.warning(self, I18N[lang]["no_selection_title"], I18N[lang]["no_selection"])
            return
        try:
            max_alt = int(self.txt_height.text().strip())
        except ValueError:
            max_alt = self.slider.value()
        layer_id = self.combo_layers.currentData()
        show_fir = self.chk_show_fir.isChecked()
        try:
            offset_m = float(self.txt_offset.text())
        except ValueError:
            offset_m = 0.0

        self.btn_run.setEnabled(False)
        self.btn_run.setText(I18N[lang]["btn_running"])
        self.btn_settings.setEnabled(False)
        self.btn_lang.setEnabled(False)
        self.repaint()

        sukces = pobierz_oraz_rozbij_strefy(max_alt, wybrane_klasy, layer_id, offset_m, show_fir, self.pansa_api_key, lang)
        if sukces:
            self.accept()
        else:
            self.btn_run.setEnabled(True)
            self.btn_run.setText(I18N[lang]["btn_run"])
            self.btn_settings.setEnabled(True)
            self.btn_lang.setEnabled(True)


def aplikuj_styl_i_etykiety_v32(vlayer, klasa, lang):
    rgb = KOLORY_STREF.get(klasa, (0, 118, 163))
    props = {
        'color': f'{rgb[0]},{rgb[1]},{rgb[2]},51',
        'outline_color': f'{rgb[0]},{rgb[1]},{rgb[2]},255',
        'outline_style': 'solid', 'outline_width': '0.4', 'style': 'solid'
    }
    vlayer.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple(props)))
    label_type_field = "Typ" if lang == "pl" else "Type"
    settings = QgsPalLayerSettings()
    settings.isExpression = True
    settings.fieldName = f"Nazwa || '\\n(' || {label_type_field} || ', ' || Min_Raw || ' - ' || Max_Raw || ')'"

    text_format = QgsTextFormat()
    waga_bold = QFont.Weight.Bold if hasattr(QFont, 'Weight') else QFont.Bold
    text_format.setFont(QFont("Segoe UI", 9, waga_bold))
    text_format.setColor(QColor(rgb[0], rgb[1], rgb[2]))

    luminance = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])
    buffer_settings = QgsTextBufferSettings()
    buffer_settings.setEnabled(True)
    buffer_settings.setSize(1.1)
    buffer_settings.setColor(QColor(15, 15, 15, 230) if luminance > 130 else QColor(245, 245, 245, 230))
    text_format.setBuffer(buffer_settings)
    settings.setFormat(text_format)
    settings.scaleVisibility = True
    settings.minimumScale = 100000
    settings.maximumScale = 0
    vlayer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    vlayer.setLabelsEnabled(True)

    lbl_type = "Typ" if lang == "pl" else "Type"
    lbl_range = "Zakres" if lang == "pl" else "Range"
    html_tip = (
        f"<div style='font-family: \"Segoe UI\", sans-serif; font-size: 12px; padding: 4px; "
        f"background-color: #ffffff; border: 1px solid #ccc; border-radius: 4px; color: #333;'>"
        f"<b>[% \"Nazwa\" %]</b><br/>"
        f"<span style='color: #666;'>{lbl_type}: [% \"{lbl_type}\" %] | {lbl_range}: [% \"Min_Raw\" %] - [% \"Max_Raw\" %]</span>"
        f"</div>"
    )
    vlayer.setMapTipTemplate(html_tip)
    vlayer.setMapTipsEnabled(True)
    vlayer.triggerRepaint()


def parse_altitude_to_meters(alt_str):
    alt_str = alt_str.strip().upper()
    if alt_str in ["GND", "0"]:
        return 0.0
    fl_match = re.match(r"FL\s*(\d+)", alt_str)
    if fl_match:
        return float(fl_match.group(1)) * 100 * 0.3048
    num_match = re.search(r"([\d\.]+)\s*(FT|M)?", alt_str)
    if not num_match:
        return 0.0
    val = float(num_match.group(1))
    if num_match.group(2) == "FT":
        return val * 0.3048
    return val


def parse_pansa_description(desc_text):
    attrs = {"Restriction": "N/A", "Type": "N/A", "Min": "0 ft", "Max": "0 ft"}
    if not desc_text:
        return attrs
    for part in desc_text.split(","):
        if ":" in part:
            k, v = part.split(":", 1)
            attrs[k.strip()] = v.strip()
    return attrs


def parse_kml_placemarks(kml_text):
    """Safe KML parsing with Qt's QXmlStreamReader (no xml.etree).

    QXmlStreamReader never resolves external entities. Any DTD / DOCTYPE
    declaration is rejected outright, which also rules out entity-expansion
    ("billion laughs") attacks. Returns a list of dicts with the keys
    'name', 'description' and 'coordinates' (raw text of the first
    <coordinates> element found inside the Placemark).
    """
    reader = QXmlStreamReader(kml_text)
    placemarks = []
    current = None
    stack = []
    buf = ""

    while not reader.atEnd():
        reader.readNext()
        if reader.isDTD():
            raise ValueError("DTD/DOCTYPE declarations are not allowed in KML.")
        if reader.isStartElement():
            tag = reader.name()
            stack.append(tag)
            buf = ""
            if tag == "Placemark":
                current = {"name": None, "description": "", "coordinates": None}
        elif reader.isCharacters():
            buf += reader.text()
        elif reader.isEndElement():
            tag = reader.name()
            if current is not None:
                parent = stack[-2] if len(stack) >= 2 else None
                if tag == "name" and parent == "Placemark":
                    current["name"] = buf
                elif tag == "description" and parent == "Placemark":
                    current["description"] = buf
                elif tag == "coordinates" and current["coordinates"] is None and buf.strip():
                    current["coordinates"] = buf
                elif tag == "Placemark":
                    placemarks.append(current)
                    current = None
            if stack:
                stack.pop()
            buf = ""

    if reader.hasError():
        raise ValueError(reader.errorString())
    return placemarks


def parse_kml_geometry_v32(coords_text):
    if not coords_text:
        return None
    coord_strings = re.split(r'\s+', coords_text.strip())
    pts = []
    for token in coord_strings:
        if not token:
            continue
        parts = token.split(',')
        if len(parts) >= 2:
            try:
                pts.append(QgsPointXY(float(parts[0]), float(parts[1])))
            except ValueError:
                continue
    if len(pts) >= 3:
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        return QgsGeometry.fromPolygonXY([pts])
    return None


def pobierz_oraz_rozbij_strefy(user_max_alt, wybrane_klasy, layer_id, offset_m, show_fir, api_key_to_use, lang):
    disable_filter = (user_max_alt >= 500)
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Gecko/20100101 Firefox/151.0',
        'Accept': 'application/json',
        'x-api-key': api_key_to_use,
        'Origin': 'https://dronemap.pansa.pl',
        'Referer': 'https://dronemap.pansa.pl/',
    })
    try:
        response_login = session.post("https://api.dronemap.pansa.pl/v1/front/login", data={}, verify=False, timeout=15)
        response_login.raise_for_status()
        token_bearer = response_login.json().get('token') or response_login.json().get('access_token')
        if not token_bearer:
            raise ValueError("No token in response.")
    except Exception as e:
        QMessageBox.critical(None, I18N[lang]["err_step1_title"], I18N[lang]["err_step1_msg"].format(e=e))
        return False

    session.headers.update({'Authorization': f'Bearer {token_bearer}', 'Accept': 'application/vnd.google-earth.kml+xml'})
    lista_api = []
    for k in wybrane_klasy:
        if k == "DRAP":
            lista_api.extend(["DRAP", "DRA-P", "ATZ1KM", "ATZ6KM", "CTR1KM", "CTR6KM", "MCTR2KM"])
        elif k == "DRAR":
            lista_api.extend(["DRAR", "DRA-R"])
        elif k == "DRAI":
            lista_api.extend(["DRAI", "DRA-I"])
        else:
            lista_api.append(k)
    typy_str = ",".join(list(set(lista_api)))
    api_alt_param = 3000 if disable_filter else user_max_alt
    url_kml = f"https://api.dronemap.pansa.pl/v1/kml/filtered?extrude=false&types={typy_str}&max={api_alt_param}"

    url_kml_full = "https://api.dronemap.pansa.pl/v1/kml?extrude=false"

    try:
        response_kml = session.get(url_kml, verify=False, timeout=60)
        if response_kml.status_code == 500:
            # Fallback: serwer nie radzi sobie z endpointem /filtered -> pobierz całość
            # bez filtracji; filtrowanie klas/wysokości/maski odbywa się lokalnie niżej.
            QMessageBox.warning(
                None, I18N[lang]["warn_500_title"],
                I18N[lang]["warn_500_msg"].format(url=url_kml, full_url=url_kml_full)
            )
            response_kml = session.get(url_kml_full, verify=False, timeout=120)
        response_kml.raise_for_status()
        kml_content = response_kml.content.decode('utf-8')
    except Exception as e:
        QMessageBox.critical(None, I18N[lang]["err_step2_title"], I18N[lang]["err_step2_msg"].format(e=e))
        return False

    try:
        placemarks = parse_kml_placemarks(kml_content)
    except Exception as e:
        QMessageBox.critical(None, I18N[lang]["err_step3_title"], I18N[lang]["err_step3_msg"].format(e=e))
        return False

    if len(placemarks) == 0:
        QMessageBox.information(None, I18N[lang]["err_step3_empty_title"], I18N[lang]["err_step3_empty"])
        return False

    wirtualny_bufor_geom = None
    if layer_id:
        filter_layer = QgsProject.instance().mapLayer(layer_id)
        if filter_layer and filter_layer.featureCount() > 0:
            raw_geoms = [f.geometry() for f in filter_layer.getFeatures() if f.hasGeometry()]
            if raw_geoms:
                zbiorcza_geom = QgsGeometry.unaryUnion(raw_geoms)
                crs_src = filter_layer.crs()
                if offset_m > 0:
                    crs_metryczny = QgsCoordinateReferenceSystem("EPSG:2180")
                    xform_to_m = QgsCoordinateTransform(crs_src, crs_metryczny, QgsProject.instance())
                    zbiorcza_geom.transform(xform_to_m)
                    zbiorcza_geom = zbiorcza_geom.buffer(offset_m, 5)
                    xform_back = QgsCoordinateTransform(crs_metryczny, QgsCoordinateReferenceSystem("EPSG:4326"), QgsProject.instance())
                    zbiorcza_geom.transform(xform_back)
                else:
                    if crs_src.authid() != "EPSG:4326":
                        xform_wgs84 = QgsCoordinateTransform(crs_src, QgsCoordinateReferenceSystem("EPSG:4326"), QgsProject.instance())
                        zbiorcza_geom.transform(xform_wgs84)
                wirtualny_bufor_geom = zbiorcza_geom

    layer_features = {}
    for pm in placemarks:
        name_txt = pm["name"] if pm["name"] is not None else "No name"
        desc_txt = pm["description"] or ""
        if "FIR EPWW" in name_txt.upper() and not show_fir:
            continue

        attributes = parse_pansa_description(desc_txt)
        zone_type = attributes.get("Type", "UNKNOWN")
        if zone_type == "UNKNOWN":
            continue
        min_m = parse_altitude_to_meters(attributes.get("Min", "0 ft"))
        if not disable_filter and min_m > user_max_alt:
            continue

        gui_key = zone_type
        if zone_type in ["DRA-P", "ATZ1KM", "ATZ6KM", "CTR1KM", "CTR6KM", "MCTR2KM"]:
            gui_key = "DRAP"
        elif zone_type == "DRA-R":
            gui_key = "DRAR"
        elif zone_type == "DRA-I":
            gui_key = "DRAI"
        # Lokalna filtracja klas (konieczna w trybie fallback, nieszkodliwa w trybie normalnym)
        if gui_key not in wybrane_klasy:
            continue

        geom = parse_kml_geometry_v32(pm["coordinates"])
        if geom and not geom.isEmpty():
            if wirtualny_bufor_geom and not geom.intersects(wirtualny_bufor_geom):
                continue
            feat = QgsFeature()
            feat.setGeometry(geom)
            feat.setAttributes([
                name_txt, zone_type, attributes.get("Restriction", "N/A"),
                attributes.get("Min", "0 ft"), attributes.get("Max", "0 ft"),
                round(min_m, 1), parse_altitude_to_meters(attributes.get("Max", "0 ft"))
            ])

            if gui_key not in layer_features:
                layer_features[gui_key] = []
            layer_features[gui_key].append(feat)

    if sum(len(feats) for feats in layer_features.values()) == 0:
        QMessageBox.warning(None, I18N[lang]["err_step4_empty_title"], I18N[lang]["err_step4_empty"])
        return False

    root_group = QgsProject.instance().layerTreeRoot()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    suffix = I18N[lang]["root_suffix_all"] if disable_filter else I18N[lang]["root_suffix_val"].format(val=user_max_alt)
    group_name = I18N[lang]["root_group_name"].format(suffix=suffix, time=timestamp)

    pansa_group = root_group.addGroup(group_name)
    pansa_group_clone = pansa_group.clone()
    root_group.insertChildNode(1, pansa_group_clone)
    root_group.removeChildNode(pansa_group)
    pansa_group = pansa_group_clone

    fields = QgsFields()
    fields.append(QgsField(I18N[lang]["field_name"], QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField("Typ", QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField("Type", QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField(I18N[lang]["field_rest"], QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField("Min_Raw", QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField("Max_Raw", QVariant.Type(QVariant.String) if hasattr(QVariant, 'Type') else QVariant.String))
    fields.append(QgsField("Min_m", QVariant.Type(QVariant.Double) if hasattr(QVariant, 'Type') else QVariant.Double))
    fields.append(QgsField("Max_m", QVariant.Type(QVariant.Double) if hasattr(QVariant, 'Type') else QVariant.Double))
    crs = QgsCoordinateReferenceSystem("EPSG:4326")

    for g_id, skroty_stref in STRUKTURA_GRUP.items():
        aktywne_warstwy = {k: layer_features[k] for k in skroty_stref if k in layer_features}
        if aktywne_warstwy:
            sub_group = pansa_group.addGroup(I18N[lang][g_id])
            for g_key, features in aktywne_warstwy.items():
                lyr_name = f"{I18N[lang]['layer_prefix']} {g_key}"
                lyr = QgsVectorLayer(f"Polygon?crs={crs.authid()}", lyr_name, "memory")
                lyr.dataProvider().addAttributes(fields)
                lyr.updateFields()
                for f in features:
                    orig_attrs = f.attributes()
                    f.setAttributes([orig_attrs[0], orig_attrs[1], orig_attrs[1], orig_attrs[2], orig_attrs[3], orig_attrs[4], orig_attrs[5], orig_attrs[6]])
                lyr.dataProvider().addFeatures(features)
                lyr.updateExtents()
                QgsProject.instance().addMapLayer(lyr, False)
                sub_group.addLayer(lyr)
                aplikuj_styl_i_etykiety_v32(lyr, g_key, lang)
    return True


# --- INTEGRACJA JAKO WTYCZKA QGIS ---
class PANSADroneMapDownloaderPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        if os.path.exists(icon_path):
            icon = QIcon(icon_path)
        else:
            icon = QIcon()

        self.action = QAction(
            icon,
            "PANSA DroneMap Downloader v1.2.1",
            self.iface.mainWindow()
        )
        self.action.triggered.connect(self.run)

        # Dodanie do menu i paska narzędzi we wtyczkach
        self.iface.addPluginToMenu("PANSA DroneMap", self.action)
        self.iface.addVectorToolBarIcon(self.action)

    def unload(self):
        if self.action:
            self.iface.removePluginMenu("PANSA DroneMap", self.action)
            self.iface.removeVectorToolBarIcon(self.action)

    def run(self):
        dialog = DronemapModernDialog()
        dialog.exec()
