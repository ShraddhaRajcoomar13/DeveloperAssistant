import json
import os
import sys
import threading
import traceback
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from email_reader import fetch_recent_emails, format_email_for_editor
from email_workflow import process_email
from log_health_agent import check_all_projects_health, format_health_report_text
from maintenance_workflow import process_maintenance_email

CONFIG_PATH = Path("workflow_ui_config.json")

DEFAULT_CONFIG = {
    "provider": "openai",
    "openai_model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini-2025-04-14"),
    "gemini_model": os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
    "workspace_root": str(Path("./maintenance_workspaces").resolve()),
    "projects": {
        "Supplier_ETL": {
            "location": str(Path("./sample_projects/Supplier_ETL").resolve()),
            "description": "Processes daily supplier CSV feeds into staging tables.",
        }
    },
    "logs_by_project": {
        "Supplier_ETL": [
            "2026-12-03 05:00:01 INFO Starting Supplier ETL job",
            "2026-12-03 05:00:04 ERROR FileNotFoundError: supplier_feed_20261203.csv not found",
        ]
    },
}

SAMPLE_EMAIL = """Subject: Supplier ETL Job Failed

Good morning,

The supplier ETL job failed overnight and yesterday's pricing updates are missing from the staging table. Please investigate and advise.

Thanks,
Operations"""

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #16181d;
    color: #e6e8ee;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}
QTabWidget::pane {
    border: 1px solid #2a2e39;
    border-radius: 6px;
    background-color: #1c1f26;
    padding: 8px;
}
QTabBar::tab {
    background-color: #16181d;
    color: #9aa1b2;
    padding: 8px 18px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #1c1f26;
    color: #ffffff;
    border: 1px solid #2a2e39;
    border-bottom: none;
}
QGroupBox {
    border: 1px solid #2a2e39;
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 12px;
    font-weight: 600;
    color: #cbd2e1;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
}
QLineEdit, QPlainTextEdit, QComboBox {
    background-color: #121418;
    color: #f0f2f7;
    border: 1px solid #2f3441;
    border-radius: 5px;
    padding: 6px;
    selection-background-color: #3b82f6;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus {
    border: 1px solid #4f8ff7;
}
QPushButton {
    background-color: #272c38;
    color: #e6e8ee;
    border: 1px solid #383f50;
    border-radius: 5px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #323949;
}
QPushButton#primaryBtn {
    background-color: #2563eb;
    border-color: #3b82f6;
    color: #ffffff;
}
QPushButton#primaryBtn:hover {
    background-color: #1d4ed8;
}
QPushButton#primaryBtn:disabled {
    background-color: #1e293b;
    color: #64748b;
    border-color: #2a2e39;
}
QLabel#badgeIdle {
    background-color: #262b36;
    color: #cbd2e1;
    padding: 4px 10px;
    border-radius: 4px;
    font-weight: 600;
}
QLabel#badgeRunning {
    background-color: #1e3a8a;
    color: #93c5fd;
    padding: 4px 10px;
    border-radius: 4px;
    font-weight: 600;
}
QLabel#badgeSuccess {
    background-color: #14532d;
    color: #86efac;
    padding: 4px 10px;
    border-radius: 4px;
    font-weight: 600;
}
QLabel#badgeError {
    background-color: #7f1d1d;
    color: #fca5a5;
    padding: 4px 10px;
    border-radius: 4px;
    font-weight: 600;
}
"""


class ApprovalDialog(QDialog):
    """Modal human-in-the-loop gate for maintenance_workflow.py."""

    def __init__(self, project_name: str, plan: dict, evaluation: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Human Approval Gate — {project_name}")
        self.resize(760, 540)

        layout = QVBoxLayout(self)

        header = QLabel(
            f"<b>Project:</b> {project_name} &nbsp;|&nbsp; "
            f"<b>Evaluator Decision:</b> {evaluation.get('decision', 'UNKNOWN')} &nbsp;|&nbsp; "
            f"<b>Implementation Allowed:</b> {evaluation.get('implementation_allowed', False)}"
        )
        layout.addWidget(header)

        splitter = QSplitter(Qt.Vertical)

        plan_box = QGroupBox("Proposed Maintenance Plan")
        plan_layout = QVBoxLayout(plan_box)
        plan_view = QPlainTextEdit(json.dumps(plan, indent=2))
        plan_view.setReadOnly(True)
        plan_layout.addWidget(plan_view)

        eval_box = QGroupBox("Independent Plan Evaluation")
        eval_layout = QVBoxLayout(eval_box)
        eval_view = QPlainTextEdit(json.dumps(evaluation, indent=2))
        eval_view.setReadOnly(True)
        eval_layout.addWidget(eval_view)

        splitter.addWidget(plan_box)
        splitter.addWidget(eval_box)
        layout.addWidget(splitter)

        buttons = QDialogButtonBox()
        approve_btn = buttons.addButton("Approve & Execute", QDialogButtonBox.AcceptRole)
        approve_btn.setObjectName("primaryBtn")
        buttons.addButton("Reject", QDialogButtonBox.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class EmailFetchWorker(QObject):
    fetched = Signal(list)
    failed = Signal(str)

    def __init__(self, days: int = 1, max_items: int = 25):
        super().__init__()
        self.days = days
        self.max_items = max_items

    def run(self):
        try:
            emails = fetch_recent_emails(days=self.days, max_items=self.max_items)
            self.fetched.emit(emails or [])
        except Exception:
            self.failed.emit(traceback.format_exc())


class LogHealthWorker(QObject):
    finished = Signal(dict)
    failed = Signal(str)

    def __init__(self, projects: dict, logs_by_project: dict, provider: str):
        super().__init__()
        self.projects = projects
        self.logs_by_project = logs_by_project
        self.provider = provider

    def run(self):
        try:
            report = check_all_projects_health(
                projects=self.projects,
                logs_by_project=self.logs_by_project,
                provider=self.provider,
            )
            self.finished.emit(report)
        except Exception:
            self.failed.emit(traceback.format_exc())


class WorkflowWorker(QObject):
    finished = Signal(dict)
    failed = Signal(str)
    approval_requested = Signal(str, dict, dict)

    def __init__(
        self,
        mode: str,
        email: str,
        projects: dict,
        logs_by_project: dict,
        workspace_root: str,
        provider: str,
    ):
        super().__init__()
        self.mode = mode
        self.email = email
        self.projects = projects
        self.logs_by_project = logs_by_project
        self.workspace_root = workspace_root
        self.provider = provider
        self._approval_event = threading.Event()
        self._approval_result = False

    def set_approval_decision(self, approved: bool):
        self._approval_result = approved
        self._approval_event.set()

    def _approval_callback(self, project_name: str, maintenance_plan: dict, plan_evaluation: dict) -> bool:
        self._approval_event.clear()
        self.approval_requested.emit(project_name, maintenance_plan, plan_evaluation)
        self._approval_event.wait()
        return self._approval_result

    def run(self):
        try:
            if self.mode == "email":
                result = process_email(
                    email=self.email,
                    projects=self.projects,
                    logs_by_project=self.logs_by_project,
                )
            else:
                result = process_maintenance_email(
                    email=self.email,
                    projects=self.projects,
                    logs_by_project=self.logs_by_project,
                    workspace_root=self.workspace_root,
                    provider=self.provider,
                    approval_callback=self._approval_callback,
                )
            self.finished.emit(result if isinstance(result, dict) else {"result": result})
        except Exception:
            self.failed.emit(traceback.format_exc())


class WorkflowStudio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Workflow Studio — Email Triage & Maintenance Automation")
        self.resize(1180, 760)
        self.thread: QThread | None = None
        self.worker: WorkflowWorker | None = None
        self.fetch_thread: QThread | None = None
        self.fetch_worker: EmailFetchWorker | None = None
        self.health_thread: QThread | None = None
        self.health_worker: LogHealthWorker | None = None
        self.fetched_emails: list[dict[str, Any]] = []
        self.last_result: dict[str, Any] = {}

        self._build_ui()
        self._load_config()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(10)

        # Top Action Bar
        top_bar = QHBoxLayout()
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("Email Triage (email_workflow.py)", "email")
        self.mode_combo.addItem("Maintenance & Code Execution (maintenance_workflow.py)", "maintenance")
        self.mode_combo.setMinimumWidth(360)

        self.run_btn = QPushButton("Run Workflow")
        self.run_btn.setObjectName("primaryBtn")
        self.run_btn.clicked.connect(self._run_workflow)

        self.health_btn = QPushButton("Check Log Health")
        self.health_btn.clicked.connect(self._check_log_health)

        self.clear_btn = QPushButton("Reset Sample Email")
        self.clear_btn.clicked.connect(lambda: self.email_input.setPlainText(SAMPLE_EMAIL))

        self.status_badge = QLabel("IDLE")
        self.status_badge.setObjectName("badgeIdle")

        top_bar.addWidget(QLabel("<b>Workflow:</b>"))
        top_bar.addWidget(self.mode_combo)
        top_bar.addWidget(self.run_btn)
        top_bar.addWidget(self.health_btn)
        top_bar.addWidget(self.clear_btn)
        top_bar.addStretch()
        top_bar.addWidget(self.status_badge)
        root.addLayout(top_bar)

        # Main Tabs (Clean, non-crowded navigation)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        # --- TAB 1: RUN & VIEW ---
        run_tab = QWidget()
        run_layout = QVBoxLayout(run_tab)
        splitter = QSplitter(Qt.Horizontal)

        left_group = QGroupBox("Incoming Email (Editable)")
        left_layout = QVBoxLayout(left_group)

        loader_row = QHBoxLayout()
        self.days_combo = QComboBox()
        self.days_combo.addItem("Last 1 day", 1)
        self.days_combo.addItem("Last 3 days", 3)
        self.days_combo.addItem("Last 7 days", 7)

        self.fetch_btn = QPushButton("Fetch Emails")
        self.fetch_btn.clicked.connect(self._fetch_emails)

        self.inbox_combo = QComboBox()
        self.inbox_combo.setMinimumWidth(220)
        self.inbox_combo.currentIndexChanged.connect(self._on_email_selected)

        loader_row.addWidget(self.days_combo)
        loader_row.addWidget(self.fetch_btn)
        loader_row.addWidget(self.inbox_combo, stretch=1)
        left_layout.addLayout(loader_row)

        self.email_input = QPlainTextEdit(SAMPLE_EMAIL)
        left_layout.addWidget(self.email_input)

        right_group = QGroupBox("Workflow Output & Drafted Response")
        right_layout = QVBoxLayout(right_group)

        meta_row = QHBoxLayout()
        self.category_label = QLabel("<b>Category:</b> —")
        self.project_label = QLabel("<b>Matched Project(s):</b> —")
        meta_row.addWidget(self.category_label)
        meta_row.addSpacing(20)
        meta_row.addWidget(self.project_label)
        meta_row.addStretch()
        right_layout.addLayout(meta_row)

        right_layout.addWidget(QLabel("Drafted Response / Action Summary (Editable):"))
        self.response_output = QPlainTextEdit()
        self.response_output.setPlaceholderText("Run a workflow to inspect or edit the drafted email response...")
        right_layout.addWidget(self.response_output)

        copy_row = QHBoxLayout()
        copy_btn = QPushButton("Copy Draft to Clipboard")
        copy_btn.clicked.connect(self._copy_response)
        copy_row.addStretch()
        copy_row.addWidget(copy_btn)
        right_layout.addLayout(copy_row)

        splitter.addWidget(left_group)
        splitter.addWidget(right_group)
        splitter.setSizes([520, 620])
        run_layout.addWidget(splitter)
        self.tabs.addTab(run_tab, "1. Run & View")

        # --- TAB 2: CONFIG & PROJECTS ---
        cfg_tab = QWidget()
        cfg_layout = QVBoxLayout(cfg_tab)

        runtime_group = QGroupBox("Runtime & Model Configuration")
        form = QFormLayout(runtime_group)

        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["openai", "gemini"])

        self.openai_model_edit = QLineEdit()
        self.gemini_model_edit = QLineEdit()

        ws_row = QHBoxLayout()
        self.workspace_edit = QLineEdit()
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_workspace)
        ws_row.addWidget(self.workspace_edit)
        ws_row.addWidget(browse_btn)

        form.addRow("LLM Provider:", self.provider_combo)
        form.addRow("OPENAI_MODEL:", self.openai_model_edit)
        form.addRow("GEMINI_MODEL:", self.gemini_model_edit)
        form.addRow("Workspace Root:", ws_row)
        cfg_layout.addWidget(runtime_group)

        json_splitter = QSplitter(Qt.Horizontal)

        proj_group = QGroupBox("projects (JSON)")
        proj_layout = QVBoxLayout(proj_group)
        self.projects_edit = QPlainTextEdit()
        proj_layout.addWidget(self.projects_edit)

        logs_group = QGroupBox("logs_by_project (JSON)")
        logs_layout = QVBoxLayout(logs_group)
        self.logs_edit = QPlainTextEdit()
        logs_layout.addWidget(self.logs_edit)

        json_splitter.addWidget(proj_group)
        json_splitter.addWidget(logs_group)
        cfg_layout.addWidget(json_splitter)

        cfg_actions = QHBoxLayout()
        save_cfg_btn = QPushButton("Save & Apply Config")
        save_cfg_btn.setObjectName("primaryBtn")
        save_cfg_btn.clicked.connect(self._save_config)
        reload_cfg_btn = QPushButton("Reload from Disk")
        reload_cfg_btn.clicked.connect(self._load_config)
        cfg_actions.addStretch()
        cfg_actions.addWidget(reload_cfg_btn)
        cfg_actions.addWidget(save_cfg_btn)
        cfg_layout.addLayout(cfg_actions)

        self.tabs.addTab(cfg_tab, "2. Config & Projects")

        # --- TAB 3: FULL JSON PAYLOAD ---
        inspect_tab = QWidget()
        inspect_layout = QVBoxLayout(inspect_tab)
        self.raw_json_output = QPlainTextEdit()
        self.raw_json_output.setReadOnly(True)
        self.raw_json_output.setPlaceholderText("Full workflow return dictionary (plans, evaluations, workspace manifest, test results) appears here.")
        inspect_layout.addWidget(self.raw_json_output)
        self.tabs.addTab(inspect_tab, "3. Full JSON Inspector")

        # --- TAB 4: LOG HEALTH ---
        health_tab = QWidget()
        health_layout = QVBoxLayout(health_tab)
        self.health_output = QPlainTextEdit()
        self.health_output.setReadOnly(True)
        self.health_output.setPlaceholderText("Click 'Check Log Health' to evaluate project logs and report health status per project.")
        health_layout.addWidget(self.health_output)
        self.tabs.addTab(health_tab, "4. Log Health")

    def _set_status(self, text: str, badge_name: str):
        self.status_badge.setText(text)
        self.status_badge.setObjectName(badge_name)
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)

    def _browse_workspace(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Maintenance Workspace Root", self.workspace_edit.text())
        if folder:
            self.workspace_edit.setText(folder)

    def _load_config(self):
        data = DEFAULT_CONFIG.copy()
        if CONFIG_PATH.exists():
            try:
                data.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
            except Exception as exc:
                QMessageBox.warning(self, "Config Load Warning", f"Could not parse {CONFIG_PATH}:\n{exc}")

        self.provider_combo.setCurrentText(data.get("provider", "openai"))
        self.openai_model_edit.setText(data.get("openai_model", ""))
        self.gemini_model_edit.setText(data.get("gemini_model", ""))
        self.workspace_edit.setText(data.get("workspace_root", ""))
        self.projects_edit.setPlainText(json.dumps(data.get("projects", {}), indent=2))
        self.logs_edit.setPlainText(json.dumps(data.get("logs_by_project", {}), indent=2))
        self._apply_env_vars()

    def _apply_env_vars(self):
        if self.openai_model_edit.text().strip():
            os.environ["OPENAI_MODEL"] = self.openai_model_edit.text().strip()
        if self.gemini_model_edit.text().strip():
            os.environ["GEMINI_MODEL"] = self.gemini_model_edit.text().strip()

    def _save_config(self) -> bool:
        try:
            projects = json.loads(self.projects_edit.toPlainText())
            logs = json.loads(self.logs_edit.toPlainText())
        except json.JSONDecodeError as exc:
            QMessageBox.critical(self, "Invalid JSON", f"Fix JSON formatting before saving:\n{exc}")
            return False

        payload = {
            "provider": self.provider_combo.currentText(),
            "openai_model": self.openai_model_edit.text().strip(),
            "gemini_model": self.gemini_model_edit.text().strip(),
            "workspace_root": self.workspace_edit.text().strip(),
            "projects": projects,
            "logs_by_project": logs,
        }
        CONFIG_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        self._apply_env_vars()
        self._set_status("CONFIG SAVED", "badgeSuccess")
        return True

    def _fetch_emails(self):
        self.fetch_btn.setEnabled(False)
        self._set_status("FETCHING EMAILS...", "badgeRunning")

        self.fetch_thread = QThread()
        self.fetch_worker = EmailFetchWorker(days=self.days_combo.currentData(), max_items=25)
        self.fetch_worker.moveToThread(self.fetch_thread)

        self.fetch_thread.started.connect(self.fetch_worker.run)
        self.fetch_worker.fetched.connect(self._on_emails_fetched)
        self.fetch_worker.failed.connect(self._on_email_fetch_failed)
        self.fetch_worker.fetched.connect(self.fetch_thread.quit)
        self.fetch_worker.failed.connect(self.fetch_thread.quit)
        self.fetch_thread.finished.connect(self.fetch_thread.deleteLater)

        self.fetch_thread.start()

    def _on_emails_fetched(self, emails: list[dict[str, Any]]):
        self.fetch_btn.setEnabled(True)
        self.fetched_emails = emails
        self.inbox_combo.blockSignals(True)
        self.inbox_combo.clear()

        if not emails:
            self.inbox_combo.addItem("No emails returned", -1)
            self.inbox_combo.blockSignals(False)
            self._set_status("0 EMAILS FOUND", "badgeIdle")
            return

        for idx, msg in enumerate(emails):
            subj = msg.get("subject", "(No Subject)")
            received = msg.get("received", "")
            label = f"[{received}] {subj}".strip() if received else subj
            self.inbox_combo.addItem(label, idx)

        self.inbox_combo.blockSignals(False)
        self._set_status(f"LOADED {len(emails)} EMAILS", "badgeSuccess")
        self._load_email_into_editor(0)

    def _on_email_selected(self, combo_index: int):
        msg_idx = self.inbox_combo.itemData(combo_index)
        if isinstance(msg_idx, int) and 0 <= msg_idx < len(self.fetched_emails):
            self._load_email_into_editor(msg_idx)

    def _load_email_into_editor(self, msg_idx: int):
        msg = self.fetched_emails[msg_idx]
        self.email_input.setPlainText(format_email_for_editor(msg))

    def _on_email_fetch_failed(self, error_trace: str):
        self.fetch_btn.setEnabled(True)
        self._set_status("FETCH ERROR", "badgeError")
        self.raw_json_output.setPlainText(error_trace)
        QMessageBox.warning(
            self,
            "Email Reader Error",
            "Could not fetch emails from email_reader.py. Check Tab 3 for details or edit the email manually.",
        )

    def _check_log_health(self):
        if not self._save_config():
            return

        projects = json.loads(self.projects_edit.toPlainText())
        logs_by_project = json.loads(self.logs_edit.toPlainText())

        self.health_btn.setEnabled(False)
        self._set_status("CHECKING LOGS...", "badgeRunning")

        self.health_thread = QThread()
        self.health_worker = LogHealthWorker(
            projects=projects,
            logs_by_project=logs_by_project,
            provider=self.provider_combo.currentText(),
        )
        self.health_worker.moveToThread(self.health_thread)

        self.health_thread.started.connect(self.health_worker.run)
        self.health_worker.finished.connect(self._on_log_health_finished)
        self.health_worker.failed.connect(self._on_log_health_failed)
        self.health_worker.finished.connect(self.health_thread.quit)
        self.health_worker.failed.connect(self.health_thread.quit)
        self.health_thread.finished.connect(self.health_thread.deleteLater)

        self.health_thread.start()

    def _on_log_health_finished(self, report: dict):
        self.health_btn.setEnabled(True)
        self._set_status("HEALTH CHECK DONE", "badgeSuccess")
        self.health_output.setPlainText(format_health_report_text(report))
        self.raw_json_output.setPlainText(json.dumps(report, indent=2, default=str))
        self.tabs.setCurrentWidget(self.health_output.parentWidget())

    def _on_log_health_failed(self, error_trace: str):
        self.health_btn.setEnabled(True)
        self._set_status("HEALTH CHECK ERROR", "badgeError")
        self.raw_json_output.setPlainText(error_trace)
        QMessageBox.critical(self, "Log Health Error", "Log health check failed. See Tab 3 for the traceback.")

    def _run_workflow(self):
        if not self._save_config():
            return

        email_text = self.email_input.toPlainText().strip()
        if not email_text:
            QMessageBox.warning(self, "Empty Email", "Please enter an email message to process.")
            return

        projects = json.loads(self.projects_edit.toPlainText())
        logs_by_project = json.loads(self.logs_edit.toPlainText())
        mode = self.mode_combo.currentData()

        self.run_btn.setEnabled(False)
        self._set_status("RUNNING...", "badgeRunning")

        self.thread = QThread()
        self.worker = WorkflowWorker(
            mode=mode,
            email=email_text,
            projects=projects,
            logs_by_project=logs_by_project,
            workspace_root=self.workspace_edit.text().strip(),
            provider=self.provider_combo.currentText(),
        )
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.approval_requested.connect(self._handle_approval_prompt)
        self.worker.finished.connect(self._on_workflow_finished)
        self.worker.failed.connect(self._on_workflow_failed)
        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def _handle_approval_prompt(self, project_name: str, plan: dict, evaluation: dict):
        dialog = ApprovalDialog(project_name, plan, evaluation, self)
        approved = dialog.exec() == QDialog.Accepted
        if self.worker:
            self.worker.set_approval_decision(approved)

    def _on_workflow_finished(self, result: dict):
        self.run_btn.setEnabled(True)
        self._set_status("COMPLETED", "badgeSuccess")
        self.last_result = result

        self.raw_json_output.setPlainText(json.dumps(result, indent=2, default=str))

        category = result.get("category") or result.get("classification", {}).get("category", "—")
        matched = result.get("matched_projects") or result.get("projects") or "—"
        self.category_label.setText(f"<b>Category:</b> {category}")
        self.project_label.setText(f"<b>Matched Project(s):</b> {matched}")

        draft_obj = result.get("email_response", {})
        if isinstance(draft_obj, dict) and draft_obj:
            subject = draft_obj.get("subject", "")
            body = draft_obj.get("body") or draft_obj.get("response") or json.dumps(draft_obj, indent=2)
            formatted = f"Subject: {subject}\n\n{body}" if subject else body
        elif isinstance(draft_obj, str):
            formatted = draft_obj
        else:
            formatted = json.dumps(result, indent=2, default=str)

        self.response_output.setPlainText(formatted)

    def _on_workflow_failed(self, error_trace: str):
        self.run_btn.setEnabled(True)
        self._set_status("ERROR", "badgeError")
        self.raw_json_output.setPlainText(error_trace)
        QMessageBox.critical(self, "Workflow Error", "Execution failed. Check Tab 3 (Full JSON Inspector) for the traceback.")

    def _copy_response(self):
        QApplication.clipboard().setText(self.response_output.toPlainText())
        self._set_status("COPIED DRAFT", "badgeSuccess")


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)
    window = WorkflowStudio()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
