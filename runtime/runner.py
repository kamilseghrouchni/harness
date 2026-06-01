"""Harness orchestrator.

Reads `.harness/config.json` from the project root and drives the
planner → contract negotiation → generator ↔ evaluator loop. Writes
all state to disk; surfaces meaningful events via `progress.jsonl`.

Role invocation is delegated to a pluggable adapter. The default adapter
uses the Claude Agent SDK; an alternative adapter can shell out to the
Claude Code CLI or a custom provider. Wire your adapter by setting
`HARNESS_ROLE_ADAPTER=module.path:invoke` in the environment.

Usage:
    python runner.py --project /path/to/project [--resume] [--iteration N] [--dry]
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from handoff import (
    HandoffSchemaError,
    read_contract,
    write_contract,
    write_handoff,
    write_plan,
    write_verdict,
)
from log import last_event, log, read_events
from pivot import archive_attempt, detect_plateau, should_pivot, update_failure_counts


def load_config(project_root: Path) -> dict[str, Any]:
    path = project_root / ".harness" / "config.json"
    if not path.exists():
        sys.exit(f"no .harness/config.json at {project_root}. Run /instantiate-harness.")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_role_adapter() -> Callable[..., dict[str, Any]]:
    spec = os.environ.get("HARNESS_ROLE_ADAPTER")
    if not spec:
        return _stub_adapter
    module_path, func_name = spec.split(":")
    mod = importlib.import_module(module_path)
    return getattr(mod, func_name)


def _stub_adapter(role: str, prompt_path: Path, context: dict[str, Any]) -> dict[str, Any]:
    """Stub adapter — returns a structured 'please wire me' payload.

    Replace by setting HARNESS_ROLE_ADAPTER to your invocation function.
    """
    return {
        "_stub": True,
        "role": role,
        "prompt_path": str(prompt_path),
        "context_keys": sorted(context.keys()),
        "note": "set HARNESS_ROLE_ADAPTER env var to a real adapter",
    }


def negotiate_contract(
    state_dir: Path,
    iteration: int,
    plan: dict[str, Any],
    rubric: dict[str, Any],
    config: dict[str, Any],
    invoke: Callable[..., dict[str, Any]],
    project_root: Path,
) -> dict[str, Any]:
    max_rounds = 3
    proposed = invoke(
        "generator",
        project_root / config["paths"]["generator_prompt"],
        {"phase": "propose_contract", "plan": plan, "rubric": rubric, "iteration": iteration},
    )
    write_handoff(state_dir, iteration, "generator", "evaluator", "contract_proposal", proposed)
    log(state_dir, "contract_proposed", iter=iteration)

    for _ in range(max_rounds):
        critique = invoke(
            "evaluator",
            project_root / config["paths"]["evaluator_prompt"],
            {
                "phase": "critique_contract",
                "proposal": proposed,
                "rubric": rubric,
                "iteration": iteration,
            },
        )
        if critique.get("agreed"):
            contract = critique.get("contract", proposed)
            contract["agreed_by"] = ["generator", "evaluator"]
            contract["agreed_at"] = datetime.now(timezone.utc).isoformat()
            write_contract(state_dir, iteration, contract)
            write_handoff(state_dir, iteration, "evaluator", "generator", "contract_agreed", contract)
            log(state_dir, "contract_agreed", iter=iteration)
            return contract
        write_handoff(state_dir, iteration, "evaluator", "generator", "contract_critique", critique)
        proposed = invoke(
            "generator",
            project_root / config["paths"]["generator_prompt"],
            {
                "phase": "revise_contract",
                "previous": proposed,
                "critique": critique,
                "iteration": iteration,
            },
        )
        write_handoff(state_dir, iteration, "generator", "evaluator", "contract_proposal", proposed)

    contract = proposed
    contract["agreed_by"] = ["generator", "evaluator"]
    contract["agreed_at"] = datetime.now(timezone.utc).isoformat()
    write_contract(state_dir, iteration, contract)
    log(state_dir, "contract_agreed", iter=iteration, note="forced after max rounds")
    return contract


def run_iteration(
    project_root: Path,
    state_dir: Path,
    iteration: int,
    plan: dict[str, Any],
    rubric: dict[str, Any],
    config: dict[str, Any],
    invoke: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    log(state_dir, "iteration_start", iter=iteration)

    contract = negotiate_contract(
        state_dir, iteration, plan, rubric, config, invoke, project_root
    )

    artifact = invoke(
        "generator",
        project_root / config["paths"]["generator_prompt"],
        {"phase": "build", "contract": contract, "plan": plan, "iteration": iteration},
    )
    write_handoff(state_dir, iteration, "generator", "evaluator", "artifact_ready", artifact)
    log(state_dir, "artifact_ready", iter=iteration)

    verdict = invoke(
        "evaluator",
        project_root / config["paths"]["evaluator_prompt"],
        {
            "phase": "grade",
            "contract": contract,
            "artifact": artifact,
            "rubric": rubric,
            "calibration_dir": project_root / config["paths"]["calibration_dir"],
            "iteration": iteration,
        },
    )
    write_verdict(state_dir, iteration, verdict)
    log(
        state_dir,
        "verdict",
        iter=iteration,
        pass_=verdict.get("iteration_pass"),
        fails=[
            cv["criterion_id"]
            for cv in verdict.get("criteria_verdicts", [])
            if not cv.get("pass")
        ],
    )
    return verdict


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--iteration", type=int, default=None)
    parser.add_argument("--dry", action="store_true")
    args = parser.parse_args()

    project_root = args.project.resolve()
    config = load_config(project_root)
    state_dir = project_root / config["paths"]["state_dir"]
    state_dir.mkdir(parents=True, exist_ok=True)

    if args.dry:
        try:
            with (project_root / config["paths"]["rubric"]).open("r", encoding="utf-8") as f:
                json.load(f)
            print("dry: config + rubric + paths valid")
            return 0
        except Exception as e:
            print(f"dry: failed — {e}")
            return 1

    invoke = get_role_adapter()

    with (project_root / config["paths"]["rubric"]).open("r", encoding="utf-8") as f:
        rubric = json.load(f)

    plan_path = state_dir / "plan.json"
    if not args.resume or not plan_path.exists():
        plan = invoke(
            "planner",
            project_root / config["paths"]["planner_prompt"],
            {"user_prompt": config["user_prompt"], "rubric": rubric},
        )
        write_plan(state_dir, plan)
        log(state_dir, "plan_written", deliverables=len(plan.get("deliverables", [])))
    else:
        with plan_path.open("r", encoding="utf-8") as f:
            plan = json.load(f)

    if args.iteration is not None:
        verdict = run_iteration(project_root, state_dir, args.iteration, plan, rubric, config, invoke)
        return 0 if verdict.get("iteration_pass") else 1

    pivot_threshold = config["pivot"]["consecutive_failure_threshold"]
    plateau_threshold = config["pivot"]["plateau_threshold"]
    max_iters = config["budget"]["max_iterations"]

    start_iter = 1
    if args.resume:
        last = last_event(state_dir, "iteration_start")
        if last:
            start_iter = int(last.get("iter", 0)) + 1

    counts: dict[str, int] = {}
    verdicts: list[dict[str, Any]] = []

    for iteration in range(start_iter, max_iters + 1):
        try:
            verdict = run_iteration(project_root, state_dir, iteration, plan, rubric, config, invoke)
        except HandoffSchemaError as e:
            log(state_dir, "halt_fail", iter=iteration, reason=f"handoff schema: {e}")
            return 2

        verdicts.append(verdict)

        if verdict.get("iteration_pass"):
            log(state_dir, "halt_success", iter=iteration)
            return 0

        counts = update_failure_counts(counts, verdict)
        do_pivot, stuck_on = should_pivot(counts, pivot_threshold)
        if do_pivot or detect_plateau(verdicts, plateau_threshold):
            archive_attempt(state_dir, iteration)
            log(state_dir, "pivot", iter=iteration, reason=stuck_on or "plateau")
            counts = {}

    log(state_dir, "halt_budget", iter=max_iters, reason="max_iterations reached")
    return 3


if __name__ == "__main__":
    sys.exit(main())
