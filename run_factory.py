#!/usr/bin/env python3
"""
run_factory.py — Deterministic Orchestrator for typed-agent-mbse (v0.2.0-runner)
Enforces meta/ontology.sysml, meta/git_governance.sysml, and meta/workflow.sysml.
Zero external dependencies (Python 3.11+ stdlib only).
"""

import argparse
import re
import subprocess
import sys
import tomllib
import shutil
from collections import deque
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "runtime" / "state.sysml"
EDGES_FILE = ROOT / "domain" / "edges.sysml"
MODELS_FILE = ROOT / "models.toml"

# Deterministic TermKind -> (VerificationRegime, ArbiterTool) binding (RegimeDerivationRule)
REGIME_BINDING = {
    "SysML_PartDef": ("Structural", "sysml-validate"),
    "SysML_PortDef": ("Structural", "sysml-validate"),
    "SysML_ItemDef": ("Structural", "sysml-validate"),
    "SysML_RequirementDef": ("Structural", "sysml-validate"),
    # "SysML_PartDef": ("Structural", "syside"),
    # "SysML_PortDef": ("Structural", "syside"),
    # "SysML_ItemDef": ("Structural", "syside"),
    # "SysML_RequirementDef": ("Structural", "syside"),
    "SysML_StateDef": ("Temporal", "tlc"),
    "SysML_ActionDef": ("Temporal", "tlc"),
    "SysML_ConstraintDef": ("Functional", "z3"),
    "Target_SourceCode": ("Functional", "z3"),
}

ROLE_TO_PROFILE = {
    "IntentParser": "FastSynthesizer",
    "ModelSynthesizer": "DeepReasoner",
    "RepairAgent": "FormalAuditor",
    "CodeEmitter": "DeepReasoner",
}


@dataclass
class WorkPackageState:
    wp_id: str
    sender: str
    receiver: str
    term_id: str
    term_kind: str
    target_file: str
    status: str
    is_valid: bool
    active_branch: str
    worktree_path: str


@dataclass
class Edge:
    edge_id: str
    source_id: str
    target_id: str
    kind: str


#def run_cmd(cmd: list[str], cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess:
#    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=check)

import shutil

def run_cmd(cmd: list[str], cwd: Path = ROOT, check: bool = True) -> subprocess.CompletedProcess:
    resolved_exe = shutil.which(cmd[0])
    if not resolved_exe:
        raise FileNotFoundError(
            f"Tool '{cmd[0]}' not found in PATH. Install it first (e.g., 'npm install -g {cmd[0]}')."
        )
    resolved_cmd = [resolved_exe, *cmd[1:]]
    return subprocess.run(resolved_cmd, cwd=cwd, text=True, capture_output=True, check=check)


def parse_state(state_path: Path) -> WorkPackageState:
    text = state_path.read_text(encoding="utf-8")

    def extract(pattern: str, default: str = "") -> str:
        m = re.search(pattern, text)
        return m.group(1) if m else default

    wp_id = extract(r'wpId\s*=\s*"([^"]+)"', "WP-001")
    sender = extract(r"sender\s*=\s*RoleKind::(\w+)", "ModelSynthesizer")
    receiver = extract(r"receiver\s*=\s*RoleKind::(\w+)", "VerifierRunner")
    status = extract(r"status\s*=\s*GateStatus::(\w+)", "InProgress")
    is_valid = extract(r"isValid\s*=\s*(true|false)", "false") == "true"
    branch = extract(r'activeBranch\s*=\s*"([^"]+)"', f"wp/{wp_id.lower()}-work")
    wt_path = extract(r'worktreePath\s*=\s*"([^"]+)"', f"../worktrees/{wp_id.lower()}")

    # Resolve target term details from domain/edges.sysml
    edges_text = EDGES_FILE.read_text(encoding="utf-8") if EDGES_FILE.exists() else ""
    term_id = extract(r"targetTerm\s*=\s*(\w+)", "termContract")
    term_block = re.search(rf"item\s+{term_id}\s*:\s*ArtifactTerm\s*\{{(.*?)\}}", edges_text, re.S)
    block_str = term_block.group(1) if term_block else ""
    t_id = re.search(r'termId\s*=\s*"([^"]+)"', block_str)
    t_kind = re.search(r"termKind\s*=\s*TermKind::(\w+)", block_str)
    t_file = re.search(r'filePath\s*=\s*"([^"]+)"', block_str)

    return WorkPackageState(
        wp_id=wp_id,
        sender=sender,
        receiver=receiver,
        term_id=t_id.group(1) if t_id else "T-UNKNOWN",
        term_kind=t_kind.group(1) if t_kind else "SysML_ConstraintDef",
        target_file=t_file.group(1) if t_file else "domain/contracts.sysml",
        status=status,
        is_valid=is_valid,
        active_branch=branch,
        worktree_path=wt_path,
    )


def evaluate_dependency_graph(edges_path: Path, mutated_term_id: str) -> tuple[bool, int, list[str]]:
    """
    Implements DependencyGraphEvaluator (meta/git_governance.sysml):
    - CyclePolicy::RejectImmediately
    - TraversalOrder::TopologicalKahn
    - FailurePolicy::AtomicReject
    """
    if not edges_path.exists():
        return True, 0, []

    text = edges_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"item\s+\w+\s*:\s*(RefinementEdge|DerivationEdge|JustificationEdge)\s*\{(.*?)\}",
        re.S,
    )
    edges: list[Edge] = []
    nodes: set[str] = set()

    for match in pattern.finditer(text):
        kind, body = match.group(1), match.group(2)
        eid = re.search(r'edgeId\s*=\s*"([^"]+)"', body)
        src = re.search(r'sourceTermId\s*=\s*"([^"]+)"', body)
        dst = re.search(r'targetTermId\s*=\s*"([^"]+)"', body)
        if eid and src and dst:
            e = Edge(eid.group(1), src.group(1), dst.group(1), kind)
            edges.append(e)
            nodes.update([e.source_id, e.target_id])

    # Kahn's topological sort for cycle detection
    in_degree = {n: 0 for n in nodes}
    adj: dict[str, list[Edge]] = {n: [] for n in nodes}
    for e in edges:
        adj[e.source_id].append(e)
        in_degree[e.target_id] += 1

    queue = deque([n for n, d in in_degree.items() if d == 0])
    visited = 0
    while queue:
        u = queue.popleft()
        visited += 1
        for e in adj[u]:
            in_degree[e.target_id] -= 1
            if in_degree[e.target_id] == 0:
                queue.append(e.target_id)

    if visited != len(nodes):
        return False, 0, ["CYCLE_DETECTED: Dependency graph violates DAG invariant."]

    # Collect downstream edges impacted by mutated_term_id
    impacted_edges: list[str] = []
    bfs = deque([mutated_term_id])
    seen = {mutated_term_id}
    while bfs:
        curr = bfs.popleft()
        for e in adj.get(curr, []):
            impacted_edges.append(e.edge_id)
            if e.target_id not in seen:
                seen.add(e.target_id)
                bfs.append(e.target_id)

    return True, len(impacted_edges), impacted_edges


def ensure_worktree(wp: WorkPackageState) -> Path:
    wt_dir = (ROOT / wp.worktree_path).resolve()
    if wt_dir.exists():
        return wt_dir

    wt_dir.parent.mkdir(parents=True, exist_ok=True)
    branches = run_cmd(["git", "branch", "--list", wp.active_branch]).stdout.strip()
    if branches:
        run_cmd(["git", "worktree", "add", str(wt_dir), wp.active_branch])
    else:
        run_cmd(["git", "worktree", "add", "-b", wp.active_branch, str(wt_dir), "main"])
    return wt_dir


def run_verifier(wp: WorkPackageState, workdir: Path) -> tuple[bool, str]:
    """Executes deterministic arbiter derived from TermKind (zero LLM tokens)."""
    regime, arbiter = REGIME_BINDING.get(wp.term_kind, ("Structural", "sysml-validate"))
    print(f"[VerifierRunner] Term={wp.term_id} | Kind={wp.term_kind} -> Regime={regime} | Arbiter={arbiter}")

    # 1. Always run structural & semantic validation first
    val = run_cmd(["sysml-validate", "meta/", "runtime/", "domain/"], cwd=workdir, check=False)
    if val.returncode != 0:
        return False, f"Structural failure (sysml-validate):\n{val.stderr or val.stdout}"

    # 2. Functional regime: discharge SMT-LIB2 witness via Python z3-solver
    if arbiter == "z3":
        smt_witness = workdir / "domain" / "witness.smt2"
        if smt_witness.exists():
            try:
                import z3
            except ImportError:
                return False, "[MISSING_ARBITER] Python package 'z3-solver' not installed (run: pip install z3-solver)."

            solver = z3.Solver()
            solver.from_file(str(smt_witness))
            result = solver.check()
            if result != z3.unsat:
                model_str = str(solver.model()) if result == z3.sat else "unknown"
                return False, f"Functional SMT failure (z3={result}): counterexample -> {model_str}"
            print("[VerifierRunner] Z3 SMT proof discharged (unsat -> safety invariant proved).")
        else:
            print(f"[VerifierRunner] Note: {smt_witness.name} not found yet; structural gate passed.")

    elif arbiter == "tlc":
        tla_witness = workdir / "domain" / "witness.tla"
        if tla_witness.exists():
            tlc_res = run_cmd(["tlc", str(tla_witness)], cwd=workdir, check=False)
            if tlc_res.returncode != 0:
                return False, f"Temporal model-checking failure (tlc):\n{tlc_res.stdout}"

    return True, "All enforced judgments valid."


# def run_structural_syside(workdir: Path) -> tuple[bool, str]:
#     """Validates all .sysml files in meta/, runtime/, domain/ using native Python Syside."""
#     try:
#         import syside
#     except ImportError:
#         return False, "[MISSING_ARBITER] Python package 'syside' not installed (run: pip install syside)."

#     sysml_files = [
#         str(p)
#         for folder in ("meta", "runtime", "domain")
#         if (workdir / folder).exists()
#         for p in sorted((workdir / folder).rglob("*.sysml"))
#     ]
#     if not sysml_files:
#         return False, "No .sysml files found in meta/, runtime/, or domain/."

#     _, diagnostics = syside.load_model(sysml_files)
#     errors = [
#         f"{d.path}:{d.range.start.line + 1}: {d.message}"
#         for d in diagnostics.parser
#     ] + [
#         f"{d.path}:{d.range.start.line + 1}: {d.message}"
#         for d in diagnostics.sema
#     ]
#     if errors:
#         return False, "Structural failure (syside):\n" + "\n".join(errors)
#     return True, f"Syside structural & semantic check passed ({len(sysml_files)} files)."


# def run_verifier(wp: WorkPackageState, workdir: Path) -> tuple[bool, str]:
#     """Executes deterministic arbiters (syside + z3-solver) with zero external binaries."""
#     regime, arbiter = REGIME_BINDING.get(wp.term_kind, ("Structural", "syside"))
#     print(f"[VerifierRunner] Term={wp.term_id} | Kind={wp.term_kind} -> Regime={regime} | Arbiter={arbiter}")

#     # 1. Always enforce Structural & Semantic SysML v2 validation via Syside
#     ok_struct, msg_struct = run_structural_syside(workdir)
#     if not ok_struct:
#         return False, msg_struct
#     print(f"[VerifierRunner] {msg_struct}")

#     # 2. Functional regime: discharge SMT-LIB2 witness via Python z3-solver
#     if arbiter == "z3":
#         smt_witness = workdir / "domain" / "witness.smt2"
#         if smt_witness.exists():
#             try:
#                 import z3
#             except ImportError:
#                 return False, "[MISSING_ARBITER] Python package 'z3-solver' not installed (run: pip install z3-solver)."

#             solver = z3.Solver()
#             solver.from_file(str(smt_witness))
#             result = solver.check()
#             if result != z3.unsat:
#                 model_str = str(solver.model()) if result == z3.sat else "unknown"
#                 return False, f"Functional SMT failure (z3={result}): counterexample -> {model_str}"
#             print("[VerifierRunner] Z3 SMT proof discharged (unsat -> safety invariant proved).")
#         else:
#             print(f"[VerifierRunner] Note: {smt_witness.name} not found yet; structural gate passed.")

#     elif arbiter == "tlc":
#         tla_witness = workdir / "domain" / "witness.tla"
#         if tla_witness.exists():
#             tlc_res = run_cmd(["tlc", str(tla_witness)], cwd=workdir, check=False)
#             if tlc_res.returncode != 0:
#                 return False, f"Temporal model-checking failure (tlc):\n{tlc_res.stdout}"

#     return True, "All enforced judgments valid."

def invoke_agent_cli(cli_tool: str, role: str, wp: WorkPackageState, workdir: Path, counterexample: str = "") -> None:
    """Dispatches the external coding agent CLI with a strict SysML-only prompt."""
    with open(MODELS_FILE, "rb") as f:
        models_cfg = tomllib.load(f)
    profile = ROLE_TO_PROFILE.get(role, "DeepReasoner")
    model_name = models_cfg.get("profiles", {}).get(profile, {}).get("default_model", "")

    prompt = (
        f"You are operating as RoleKind::{role} (profile={profile}, model={model_name}). "
        f"Read AGENTS.md, meta/, and runtime/state.sysml. "
        f"Execute your transition for WorkPackage {wp.wp_id} on {wp.target_file}. "
        f"Communicate strictly by updating SysML terms and runtime/state.sysml."
    )
    if counterexample:
        prompt += f"\n\nLOCALIZED COUNTEREXAMPLE TO REPAIR:\n{counterexample}"

    print(f"[Harness] Dispatching {cli_tool} for RoleKind::{role} in {workdir}...")
    cmd = [cli_tool, "-p", prompt]
    subprocess.run(cmd, cwd=workdir, check=True)


def squash_merge_to_main(wp: WorkPackageState, workdir: Path) -> None:
    """Enforces MergeReadinessRule: atomic squash merge to main and worktree cleanup."""
    print(f"[GitGovernance] Squash-merging {wp.active_branch} into main...")
    run_cmd(["git", "add", "."], cwd=workdir)
    run_cmd(["git", "commit", "--allow-empty", "-m", f"chore({wp.wp_id}): stage validated artifacts"], cwd=workdir)
    run_cmd(["git", "checkout", "main"], cwd=ROOT)
    run_cmd(["git", "merge", "--squash", wp.active_branch], cwd=ROOT)
    run_cmd(["git", "commit", "-m", f"{wp.wp_id}: verified {wp.term_id} [Proof-by-Construction]"], cwd=ROOT)
    run_cmd(["git", "worktree", "remove", "--force", str(workdir)], cwd=ROOT)
    run_cmd(["git", "branch", "-D", wp.active_branch], cwd=ROOT)
    print(f"[GitGovernance] {wp.wp_id} merged cleanly into main.")


def main() -> None:
    parser = argparse.ArgumentParser(description="typed-agent-mbse deterministic runner")
    parser.add_argument("--cli", default="gemini", choices=["gemini", "claude", "opencode"], help="Agent CLI harness")
    parser.add_argument("--max-repairs", type=int, default=3, help="Max Generate-Verify-Repair iterations")
    parser.add_argument("--dry-run", action="store_true", help="Run verification & DAG audit without invoking LLM CLI")
    args = parser.parse_args()

    wp = parse_state(STATE_FILE)
    print(f"=== typed-agent-mbse Runner | {wp.wp_id} | Receiver: {wp.receiver} | Status: {wp.status} ===")

    dag_ok, count, details = evaluate_dependency_graph(EDGES_FILE, wp.term_id)
    if not dag_ok:
        print(f"[ABORT] {details}", file=sys.stderr)
        sys.exit(1)
    print(f"[DependencyGraphEvaluator] DAG valid (0 cycles). Downstream edges to replay: {count} {details}")

    workdir = ROOT if args.dry_run else ensure_worktree(wp)
    counterexample = ""

    for attempt in range(1, args.max_repairs + 1):
        if wp.receiver != "VerifierRunner" and not args.dry_run:
            invoke_agent_cli(args.cli, wp.receiver, wp, workdir, counterexample)
            wp = parse_state(workdir / "runtime" / "state.sysml")

        valid, report = run_verifier(wp, workdir)
        if valid:
            print(f"[SUCCESS] {report}")
            if not args.dry_run and wp.status == "Validated":
                squash_merge_to_main(wp, workdir)
            break

        print(f"[REJECTED - Attempt {attempt}/{args.max_repairs}]\n{report}")
        counterexample = report
        wp.receiver = "RepairAgent"
    else:
        print("[FAILED] Max repair iterations reached without valid judgment.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
