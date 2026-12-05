from __future__ import annotations

from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "test.yml"


def load_test_workflow() -> dict[object, object]:
    return yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))


def get_workflow_on_block(workflow: dict[object, object]) -> dict[str, object]:
    on_block = workflow.get("on")
    if isinstance(on_block, dict):
        return on_block
    legacy_on_block = workflow.get(True)
    if isinstance(legacy_on_block, dict):
        return legacy_on_block
    raise AssertionError("Workflow is missing the top-level 'on' block.")


def get_job(workflow: dict[object, object], job_name: str) -> dict[str, object]:
    jobs = workflow.get("jobs")
    if not isinstance(jobs, dict):
        raise AssertionError("Workflow is missing the jobs block.")
    job = jobs.get(job_name)
    if not isinstance(job, dict):
        raise AssertionError(f"Workflow is missing the '{job_name}' job.")
    return job


def get_step(job: dict[str, object], step_name: str) -> dict[str, object]:
    steps = job.get("steps")
    if not isinstance(steps, list):
        raise AssertionError("Job is missing steps.")
    for step in steps:
        if isinstance(step, dict) and step.get("name") == step_name:
            return step
    raise AssertionError(f"Job is missing step '{step_name}'.")


def test_ci_workflow_keeps_rom_validation_outside_actions() -> None:
    workflow = load_test_workflow()
    on_block = get_workflow_on_block(workflow)
    assert on_block["workflow_dispatch"] is None
    for job in workflow["jobs"].values():
        assert "self-hosted" not in job["runs-on"]


def test_ci_workflow_python_job_installs_yaml_for_workflow_validation_tests() -> None:
    workflow = load_test_workflow()
    job = get_job(workflow, "cemu-python")
    install_step = get_step(job, "Install Python test dependencies")

    assert "pyyaml" in str(install_step["run"]).lower()
