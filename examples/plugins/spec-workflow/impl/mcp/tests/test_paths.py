from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from spec_workflow_mcp.errors import SpecError
from spec_workflow_mcp.paths import (
    batch_display,
    normalize_batch_key,
    resolve_batch,
    resolve_batches_dir,
    resolve_root
)
from support import make_batch, make_root


class PathsTest(unittest.TestCase):
    def test_missing_root_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SpecError) as ctx:
                resolve_root(str(Path(tmp) / "nope"))
        self.assertEqual(ctx.exception.code, "SPEC_ROOT_MISSING")

    def test_root_requires_spec_process(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SpecError) as ctx:
                resolve_root(tmp)
        self.assertEqual(ctx.exception.code, "SPEC_ROOT_MISSING")

    def test_batches_dir_default_and_override(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            self.assertEqual(resolve_batches_dir(root), (root / "spec").resolve())
            external = Path(tmp) / "external"
            external.mkdir()
            self.assertEqual(resolve_batches_dir(root, str(external)), external.resolve())

    def test_batch_key_forms(self) -> None:
        self.assertEqual(normalize_batch_key("P-001"), "p001")
        self.assertEqual(normalize_batch_key("p001-demo"), "p001-demo")
        self.assertIsNone(normalize_batch_key(""))

    def test_resolve_batch_by_dir_and_pid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batches = resolve_batches_dir(root)
            self.assertEqual(resolve_batch(root, batches, "p001-demo", None).name, "p001-demo")
            self.assertEqual(resolve_batch(root, batches, "P-001", None).name, "p001-demo")

    def test_batch_ambiguous(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            make_batch(root, "p001-other")
            with self.assertRaises(SpecError) as ctx:
                resolve_batch(root, resolve_batches_dir(root), "P-001", None)
        self.assertEqual(ctx.exception.code, "BATCH_AMBIGUOUS")

    def test_batch_traversal_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            with self.assertRaises(SpecError) as ctx:
                resolve_batch(root, resolve_batches_dir(root), "../escape", None)
        self.assertEqual(ctx.exception.code, "BATCH_NOT_FOUND")

    def test_batch_absolute_and_device_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batches = resolve_batches_dir(root)
            for bad in (str(Path(tmp).resolve()), "CON", "nul.txt"):
                with self.assertRaises(SpecError) as ctx:
                    resolve_batch(root, batches, bad, None)
                self.assertEqual(ctx.exception.code, "BATCH_NOT_FOUND")

    def test_batch_symlink_escape_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batches = resolve_batches_dir(root)
            outside = Path(tmp) / "outside"
            outside.mkdir()
            link = batches / "p001-link"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("symlink creation not permitted on this host")
            with self.assertRaises(SpecError) as ctx:
                resolve_batch(root, batches, "p001-link", None)
        self.assertEqual(ctx.exception.code, "BATCH_NOT_FOUND")

    def test_config_file_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            config = Path(tmp) / "config.json"
            config.write_text(
                json.dumps(
                    {
                        "specRoot": str(root),
                        "batchesDir": str(root / "spec"),
                        "activeBatch": "p001-demo",
                    }
                ),
                encoding="utf-8",
            )
            saved = {key: os.environ.pop(key, None) for key in ("SPEC_ROOT", "SPEC_BATCHES_DIR", "SPEC_ACTIVE_BATCH")}
            saved_config = os.environ.get("SPEC_WORKFLOW_CONFIG")
            os.environ["SPEC_WORKFLOW_CONFIG"] = str(config)
            try:
                self.assertEqual(resolve_root(), root.resolve())
                batches = resolve_batches_dir(root)
                self.assertEqual(batches, (root / "spec").resolve())
                self.assertEqual(resolve_batch(root, batches).name, "p001-demo")
            finally:
                if saved_config is None:
                    os.environ.pop("SPEC_WORKFLOW_CONFIG", None)
                else:
                    os.environ["SPEC_WORKFLOW_CONFIG"] = saved_config
                for key, value in saved.items():
                    if value is not None:
                        os.environ[key] = value

    def test_batch_display(self) -> None:
        self.assertEqual(batch_display("p001-demo"), "P-001")
        self.assertEqual(batch_display("other-batch"), "other-batch")


if __name__ == "__main__":
    unittest.main()
