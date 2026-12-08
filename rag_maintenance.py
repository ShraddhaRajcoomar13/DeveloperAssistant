import argparse
import hashlib
import json
import logging
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("rag_maintenance.log"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


class RAGMaintenanceManager:
    def __init__(
        self,
        base_dir: Path = Path("."),
        chroma_dir: Path = Path("embeddings/chroma_db"),
        backup_root: Path = Path("backups/chroma_db"),
        state_file: Path = Path("rag_maintenance_state.json"),
        scripts_dir: Path | None = Path("rag_prep"),
    ):
        self.base_dir = base_dir.resolve()
        self.chroma_dir = (self.base_dir / chroma_dir).resolve()
        self.backup_root = (self.base_dir / backup_root).resolve()
        self.state_file = (self.base_dir / state_file).resolve()
        self.scripts_dir = (
            (self.base_dir / scripts_dir).resolve() if scripts_dir else None
        )
        self.backup_root.mkdir(parents=True, exist_ok=True)
        self.state = self._load_state()

    def _load_state(self) -> dict:
        if self.state_file.exists():
            return json.loads(self.state_file.read_text(encoding="utf-8"))
        return {
            "seen_hashes": [],
            "active_backup": None,
            "history": [],
        }

    def _save_state(self) -> None:
        self.state_file.write_text(
            json.dumps(self.state, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def _record_hash(record: dict) -> str:
        canonical = json.dumps(record, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def ingest_and_deduplicate(
        self,
        new_records_path: Path,
        target_jsonl_path: Path,
    ) -> tuple[int, int]:
        """Deduplicate approved records by content hash and append to target JSONL."""
        new_path = (self.base_dir / new_records_path).resolve()
        target_path = (self.base_dir / target_jsonl_path).resolve()

        if not new_path.exists():
            raise FileNotFoundError(f"New records file not found: {new_path}")

        target_path.parent.mkdir(parents=True, exist_ok=True)
        seen = set(self.state.get("seen_hashes", []))

        # Seed hashes from existing target file so pre-existing rows are never duplicated
        if target_path.exists():
            with target_path.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        seen.add(self._record_hash(json.loads(line)))
                    except json.JSONDecodeError:
                        logger.warning("Skipping malformed JSON line in %s", target_path)

        added = 0
        skipped = 0

        with new_path.open("r", encoding="utf-8") as src, target_path.open(
            "a", encoding="utf-8"
        ) as dst:
            for line_num, line in enumerate(src, start=1):
                raw = line.strip()
                if not raw:
                    continue
                try:
                    record = json.loads(raw)
                except json.JSONDecodeError:
                    logger.error("Invalid JSON at %s:%d; skipping.", new_path, line_num)
                    skipped += 1
                    continue

                rec_hash = self._record_hash(record)
                if rec_hash in seen:
                    skipped += 1
                    continue

                seen.add(rec_hash)
                dst.write(json.dumps(record, ensure_ascii=False) + "\n")
                added += 1

        self.state["seen_hashes"] = sorted(seen)
        self._save_state()
        logger.info("Deduplication complete: %d added, %d skipped.", added, skipped)
        return added, skipped

    def backup_index(self) -> Path:
        """Create a timestamped snapshot of the current ChromaDB directory."""
        if not self.chroma_dir.exists():
            logger.warning("ChromaDB directory does not exist yet at %s", self.chroma_dir)
            raise FileNotFoundError(f"Missing ChromaDB directory: {self.chroma_dir}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_root / f"chroma_db_{timestamp}"
        shutil.copytree(self.chroma_dir, backup_path)
        self.state["active_backup"] = str(backup_path)
        self._save_state()
        logger.info("Backed up ChromaDB to %s", backup_path)
        return backup_path

    def _resolve_script(self, script_name: str) -> Path:
        """Find a pipeline script in `base_dir`, then in `scripts_dir`.

        The scripts live in `rag_prep/`, but `cwd` stays at `base_dir` so
        their relative imports and data paths keep working.
        """
        script = Path(script_name)
        candidates = [self.base_dir / script]
        if not script.is_absolute() and self.scripts_dir is not None:
            candidates.append(self.scripts_dir / script)

        for candidate in candidates:
            if candidate.is_file():
                return candidate

        searched = ", ".join(str(c.parent) for c in candidates)
        raise FileNotFoundError(
            f"Script not found: {script_name} (looked in {searched})"
        )

    def _run_script(self, script_name: str, extra_args: list[str] | None = None) -> str:
        script_path = self._resolve_script(script_name)

        cmd = [sys.executable, str(script_path)] + (extra_args or [])
        logger.info("Running: %s", " ".join(cmd))
        completed = subprocess.run(
            cmd,
            cwd=str(self.base_dir),
            capture_output=True,
            text=True,
            check=True,
        )
        if completed.stdout:
            logger.info("[%s stdout]\n%s", script_name, completed.stdout.strip())
        if completed.stderr:
            logger.warning("[%s stderr]\n%s", script_name, completed.stderr.strip())
        return completed.stdout

    def rebuild_index(
        self,
        ingest_script: str = "ingest_doc_rag.py",
        collection: str | None = None,
    ) -> None:
        """Run the ingestion script to rebuild or update the vector index."""
        args = ["--collection", collection] if collection else []
        self._run_script(ingest_script, extra_args=args)
        logger.info("Vector index ingestion finished via %s.", ingest_script)

    def evaluate(
        self,
        retrieval_script: str = "evaluate_retrieval_rag.py",
        rag_eval_script: str = "evaluate_rag.py",
        baseline_script: str = "evaluate_no_rag.py",
    ) -> dict[str, str]:
        """Run retrieval, RAG classification, and baseline evaluation scripts."""
        outputs = {
            "retrieval": self._run_script(retrieval_script),
            "rag_classification": self._run_script(rag_eval_script),
            "no_rag_baseline": self._run_script(baseline_script),
        }
        return outputs

    def promote_or_rollback(
        self,
        promote: bool | None,
        eval_outputs: dict[str, str] | None = None,
        notes: str = "",
    ) -> bool:
        """Promote the updated index or roll back to the latest backup."""
        backup_str = self.state.get("active_backup")
        backup_path = Path(backup_str) if backup_str else None

        if promote is None:
            choice = input("Promote new index? [y/N]: ").strip().lower()
            promote = choice in {"y", "yes"}

        entry = {
            "timestamp": datetime.now().isoformat(),
            "status": "promoted" if promote else "rolled_back",
            "backup_used": str(backup_path) if backup_path else None,
            "notes": notes,
            "eval_summary": {
                k: v.strip().splitlines()[-1] if v and v.strip() else ""
                for k, v in (eval_outputs or {}).items()
            },
        }

        if promote:
            logger.info("New index PROMOTED.")
        else:
            if backup_path and backup_path.exists():
                if self.chroma_dir.exists():
                    shutil.rmtree(self.chroma_dir)
                shutil.copytree(backup_path, self.chroma_dir)
                logger.warning("Rolled back ChromaDB to %s", backup_path)
            else:
                logger.error("No valid backup found to roll back to.")

        self.state["history"].append(entry)
        self._save_state()
        return promote


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Maintain, evaluate, promote, or roll back the RAG vector index."
    )
    parser.add_argument(
        "--new-records",
        type=Path,
        default=None,
        help="Path to JSONL file containing newly cleaned & approved records.",
    )
    parser.add_argument(
        "--target-jsonl",
        type=Path,
        default=Path("train.jsonl"),
        help="Target knowledge source JSONL file (default: train.jsonl).",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=None,
        help="Optional collection name passed as --collection to ingest_doc_rag.py.",
    )
    parser.add_argument(
        "--skip-eval",
        action="store_true",
        help="Skip running evaluation scripts.",
    )
    parser.add_argument(
        "--promote",
        action="store_true",
        help="Automatically promote the new index without prompting.",
    )
    parser.add_argument(
        "--rollback",
        action="store_true",
        help="Automatically roll back to the latest backup without prompting.",
    )
    parser.add_argument(
        "--notes",
        type=str,
        default="",
        help="Optional release or rollback notes recorded in state history.",
    )
    parser.add_argument(
        "--scripts-dir",
        type=Path,
        default=Path("rag_prep"),
        help=(
            "Directory containing the pipeline scripts, relative to the project "
            "root (default: rag_prep)."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    manager = RAGMaintenanceManager(scripts_dir=args.scripts_dir)

    if args.new_records is not None:
        manager.ingest_and_deduplicate(args.new_records, args.target_jsonl)

    if manager.chroma_dir.exists():
        manager.backup_index()

    manager.rebuild_index(collection=args.collection)

    eval_outputs = None
    if not args.skip_eval:
        eval_outputs = manager.evaluate()

    if args.rollback:
        decision = False
    elif args.promote:
        decision = True
    else:
        decision = None

    manager.promote_or_rollback(promote=decision, eval_outputs=eval_outputs, notes=args.notes)


if __name__ == "__main__":
    main()