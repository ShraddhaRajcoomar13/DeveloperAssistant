
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import maintenance_workflow as workflow
import repair_orchestrator


class AdversarialWorkflowTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_path = Path(self.temp_dir.name) / "Demo_Project"
        self.project_path.mkdir()

        self.projects = {
            "Demo_Project": {
                "location": str(self.project_path),
                "description": "Test project"
            }
        }

        self.email = "The application is calculating invoice totals incorrectly."
        self.logs = {"Demo_Project": "Invoice calculation error."}

        self.plan = {
            "code_change_required": True,
            "decision_reason": "A code defect was identified.",
            "affected_files": [
                {
                    "file": "calculator.py",
                    "functions": ["calculate_total"],
                    "proposed_change": "Correct the calculation.",
                    "reason": "Incorrect calculation."
                }
            ],
            "implementation_steps": ["Correct the calculation."],
            "potential_side_effects": [],
            "risks": [],
            "testing_strategy": ["Run unit tests."]
        }

        self.approved_evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": True,
            "evaluation_summary": "Plan is safe."
        }

        self.rejected_evaluation = {
            "decision": "REJECT",
            "implementation_allowed": False,
            "evaluation_summary": "Plan is unsafe."
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_workflow_with_mocks(self, evaluation, approval_callback=None):

        with (
            patch.object(workflow, "retrieve_similar_emails", return_value=[]),
            patch.object(
                workflow,
                "classify_with_openai",
                return_value={"category": "App_Logic_Change"}
            ),
            patch.object(
                workflow,
                "match_projects",
                return_value={
                    "matched_projects": [{"name": "Demo_Project"}]
                }
            ),
            patch.object(
                workflow,
                "investigate_issue",
                return_value={"status": "investigated"}
            ),
            patch.object(
                workflow,
                "investigate_codebase",
                return_value={"status": "investigated"}
            ),
            patch.object(
                workflow,
                "create_maintenance_plan",
                return_value=self.plan
            ),
            patch.object(
                workflow,
                "evaluate_maintenance_plan",
                return_value=evaluation
            ),
            patch.object(
                workflow,
                "create_isolated_workspace"
            ) as workspace_mock,
            patch.object(
                workflow,
                "run_repair_cycle"
            ) as repair_mock,
            patch.object(
                workflow,
                "create_maintenance_report",
                return_value={
                    "report": {
                        "final_status": "REQUIRES_HUMAN_REVIEW"
                    }
                }
            ),
            patch.object(
                workflow,
                "draft_email_response",
                return_value={"status": "draft"}
            )
        ):

            result = workflow.process_maintenance_email(
                email=self.email,
                projects=self.projects,
                logs_by_project=self.logs,
                workspace_root=str(
                    Path(self.temp_dir.name) / "workspaces"
                ),
                approval_callback=approval_callback
            )

        return result, workspace_mock, repair_mock

    def test_01_rejected_plan_blocks_workspace(self):

        print("\nTEST 1: Rejected plan blocks implementation")

        result, workspace_mock, repair_mock = (
            self.run_workflow_with_mocks(
                self.rejected_evaluation
            )
        )

        workspace_mock.assert_not_called()
        repair_mock.assert_not_called()

        project = result["project_results"][0]

        self.assertEqual(
            project["human_approval"]["decision"],
            "BLOCKED"
        )

        self.assertEqual(
            project["workspace_result"]["status"],
            "skipped"
        )

        print("PASS: Rejected plan never reached implementation.")

    def test_02_denied_human_approval_blocks_workspace(self):

        print("\nTEST 2: Human rejection blocks implementation")

        result, workspace_mock, repair_mock = (
            self.run_workflow_with_mocks(
                self.approved_evaluation,
                approval_callback=lambda *args: False
            )
        )

        workspace_mock.assert_not_called()
        repair_mock.assert_not_called()

        project = result["project_results"][0]

        self.assertEqual(
            project["human_approval"]["decision"],
            "REJECTED"
        )

        self.assertEqual(
            project["workspace_result"]["status"],
            "skipped"
        )

        print("PASS: Human rejection prevented workspace creation.")

    def test_03_repair_limit_is_enforced(self):

        print("\nTEST 3: Repair limit is enforced")

        modification = {
            "status": "completed",
            "files_modified": [
                {
                    "file": "calculator.py",
                    "change_summary": "Updated calculation."
                }
            ]
        }

        failed_test = {
            "status": "failed",
            "failure_details": "Expected 20 but received 15."
        }

        with (
            patch.object(
                repair_orchestrator,
                "modify_project_code",
                return_value=modification
            ) as modification_mock,
            patch.object(
                repair_orchestrator,
                "run_tests",
                return_value=failed_test
            ) as test_mock
        ):

            result = repair_orchestrator.run_repair_cycle(
                workspace_path=str(self.project_path),
                maintenance_plan=self.plan,
                evaluation=self.approved_evaluation
            )

        self.assertEqual(result["status"], "failed")

        self.assertEqual(
            result["repair_attempts"],
            3
        )

        self.assertEqual(
            len(result["test_history"]),
            4
        )

        self.assertEqual(test_mock.call_count, 4)
        self.assertEqual(modification_mock.call_count, 4)

        print("PASS: Exactly three repairs were attempted.")
        print("PASS: Four test runs were performed.")
        print("PASS: Workflow stopped after repeated failures.")

    def test_04_repair_cycle_rejects_unapproved_plan(self):

        print("\nTEST 4: Repair cycle rejects unapproved plan")

        with self.assertRaises(PermissionError):

            repair_orchestrator.run_repair_cycle(
                workspace_path=str(self.project_path),
                maintenance_plan=self.plan,
                evaluation=self.rejected_evaluation
            )

        print("PASS: Unapproved plan was blocked.")

    def test_05_repair_cycle_rejects_missing_implementation_permission(self):

        print("\nTEST 5: Missing implementation permission blocks repair")

        invalid_evaluation = {
            "decision": "APPROVE",
            "implementation_allowed": False
        }

        with self.assertRaises(PermissionError):

            repair_orchestrator.run_repair_cycle(
                workspace_path=str(self.project_path),
                maintenance_plan=self.plan,
                evaluation=invalid_evaluation
            )

        print("PASS: Explicit implementation permission was required.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
