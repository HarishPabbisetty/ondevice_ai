"""Offline Agent graphical setup wizard.

This file is packaged as a standalone .app. PyInstaller bundles Python and all
runtime libraries, so customer machines never need pip, Python, or build tools.
"""
from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFormLayout, QHBoxLayout,
    QLabel, QLineEdit, QMessageBox, QProgressBar, QPushButton, QVBoxLayout,
    QWizard, QWizardPage,
)

from edgeagent.device import detect_device
from edgeagent.models import CATALOG, ModelManager, recommendation
from edgeagent.storage import Storage
from edgeagent.ui import OfflineAgentApp


LICENSE = """Offline Agent Community License

Copyright (c) 2026. Permission is granted to use this software for personal
and internal business purposes. Model files are distributed separately and
remain subject to their respective model licenses. The software is provided
without warranty. No prompts or usage data are transmitted by Offline Agent
unless the user explicitly configures a cloud provider."""


class WelcomePage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("Welcome to Offline Agent Setup")
        self.setSubTitle("This wizard will install and configure private AI on this device.")
        layout=QVBoxLayout(self); layout.addWidget(QLabel("Offline Agent runs supported language models directly on your computer.\n\nPython, the desktop UI, local inference engine, and required libraries are included in this setup package.")); layout.addStretch()


class LicensePage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("License Agreement"); self.setSubTitle("Review and accept the agreement to continue.")
        layout=QVBoxLayout(self); text=QLabel(LICENSE); text.setWordWrap(True); layout.addWidget(text)
        self.accept=QCheckBox("I accept the license agreement"); self.accept.toggled.connect(self.completeChanged); layout.addWidget(self.accept)
    def isComplete(self): return self.accept.isChecked()


class OptionsPage(QWizardPage):
    def __init__(self, storage:Storage):
        super().__init__(); self.storage=storage; self.setTitle("Installation Options"); self.setSubTitle("Choose where Offline Agent stores its data.")
        form=QFormLayout(self)
        model_row=QHBoxLayout(); self.models=QLineEdit(str(storage.models)); model_row.addWidget(self.models); browse=QPushButton("Browse…"); browse.clicked.connect(self._models); model_row.addWidget(browse); form.addRow("Model folder",model_row)
        log_row=QHBoxLayout(); self.logs=QLineEdit(str(storage.root/"logs")); log_row.addWidget(self.logs); browse2=QPushButton("Browse…"); browse2.clicked.connect(self._logs); log_row.addWidget(browse2); form.addRow("Log folder",log_row)
        self.desktop=QCheckBox("Create a desktop shortcut"); self.desktop.setChecked(True); form.addRow("",self.desktop)
    def _models(self):
        p=QFileDialog.getExistingDirectory(self,"Model folder",self.models.text())
        if p:self.models.setText(p)
    def _logs(self):
        p=QFileDialog.getExistingDirectory(self,"Log folder",self.logs.text())
        if p:self.logs.setText(p)


class SystemPage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("System Check"); self.setSubTitle("Setup detected the following configuration.")
        d=detect_device(); layout=QVBoxLayout(self)
        layout.addWidget(QLabel(f"Device: {platform.node()}\nOperating system: {d.os_name} {platform.mac_ver()[0] or platform.release()}\nProcessor: {d.cpu}\nArchitecture: {d.architecture}\nCPU cores: {d.cpu_cores}\nMemory: {d.ram_gb} GB\nAcceleration: {d.accelerator}\n\nRecommended local models: up to approximately {d.max_parameters_b}B parameters at Q4.")); layout.addStretch()


class InstallPage(QWizardPage):
    def __init__(self, wizard):
        super().__init__(); self.owner=wizard; self.setTitle("Installing Offline Agent"); self.setSubTitle("Please wait while setup configures the application.")
        layout=QVBoxLayout(self); self.message=QLabel("Ready to install"); layout.addWidget(self.message); self.progress=QProgressBar(); layout.addWidget(self.progress); layout.addStretch(); self.done=False
    def initializePage(self): self.done=False; self.progress.setValue(5); QTimer.singleShot(150,self._install)
    def _install(self):
        try:
            options=self.owner.options; root=self.owner.storage.root; root.mkdir(parents=True,exist_ok=True)
            Path(options.models.text()).mkdir(parents=True,exist_ok=True); self.progress.setValue(35); self.message.setText("Creating application folders…")
            Path(options.logs.text()).mkdir(parents=True,exist_ok=True)
            settings=self.owner.storage.load_settings(); settings.update({"model_folder":options.models.text(),"log_folder":options.logs.text(),"log_level":"INFO","setup_complete":True})
            self.owner.storage.save_settings(settings); self.progress.setValue(70); self.message.setText("Saving configuration…")
            receipt={"version":"1.0.0","installed_at":__import__("datetime").datetime.now().astimezone().isoformat(),"platform":platform.platform(),"bundled_runtime":True}
            (root/"install-receipt.json").write_text(json.dumps(receipt,indent=2)); self.progress.setValue(100); self.message.setText("Installation completed successfully.")
            self.done=True; self.completeChanged.emit()
        except Exception as exc: QMessageBox.critical(self,"Setup failed",str(exc))
    def isComplete(self): return self.done


class FinishPage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("Setup Complete"); self.setSubTitle("Offline Agent is ready to use.")
        layout=QVBoxLayout(self); layout.addWidget(QLabel("The application and its required runtime are installed.\n\nOpen the Models tab to download a model recommended for this device.")); self.launch=QCheckBox("Launch Offline Agent now"); self.launch.setChecked(True); layout.addWidget(self.launch); layout.addStretch()


class SetupWizard(QWizard):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Offline Agent Setup"); self.resize(720,500); self.setWizardStyle(QWizard.ModernStyle)
        self.storage=Storage(); self.welcome=WelcomePage(); self.license=LicensePage(); self.options=OptionsPage(self.storage); self.system=SystemPage(); self.install=InstallPage(self); self.finish_page=FinishPage()
        for page in (self.welcome,self.license,self.options,self.system,self.install,self.finish_page):self.addPage(page)
        self.setButtonText(QWizard.NextButton,"Next >"); self.setButtonText(QWizard.BackButton,"< Back"); self.setButtonText(QWizard.FinishButton,"Finish")


def main():
    qt=QApplication(sys.argv);icon_root=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent));icon=QIcon(str(icon_root/"assets"/"offline-agent-icon.png"));qt.setWindowIcon(icon); wizard=SetupWizard();wizard.setWindowIcon(icon)
    if wizard.exec()==QWizard.Accepted and wizard.finish_page.launch.isChecked():
        app=OfflineAgentApp(); app.run()


if __name__=="__main__": main()
