import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from bootstrap import (
    BUNDLE,
    CORE_POLICY_REVISION,
    CORE_POLICY_SOURCE_COMMIT,
    BootstrapError,
    install_bundle,
)


class BootstrapInstallTests(unittest.TestCase):
    def test_bundle_metadata_matches_canonical_policy(self):
        """Keep bundle provenance and policy revision aligned with the source."""
        metadata = tomllib.loads(Path("env/bundle.toml").read_text(encoding="utf-8"))[
            "bundle"
        ]
        source_policy = Path("governance/core-principles.md").read_text(
            encoding="utf-8"
        )

        self.assertEqual(metadata["core_policy_revision"], CORE_POLICY_REVISION)
        self.assertEqual(metadata["source_commit"], CORE_POLICY_SOURCE_COMMIT)
        self.assertNotIn("source_repository", metadata)
        self.assertIn(f"Policy revision: {CORE_POLICY_REVISION}", source_policy)
        self.assertIn(
            f"Policy revision: {CORE_POLICY_REVISION}",
            BUNDLE["governance/core-principles.md"],
        )

    def test_installs_bundle_and_preserves_existing_gitignore(self):
        """Install all managed files and preserve unrelated ignore rules."""
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "new-project"
            target.mkdir()
            gitignore = target / ".gitignore"
            gitignore.write_text("node_modules/\n", encoding="utf-8")

            install_bundle(target)

            self.assertIn("node_modules/", gitignore.read_text(encoding="utf-8"))
            self.assertIn("/memory/", gitignore.read_text(encoding="utf-8"))
            self.assertTrue((target / "AGENTS.md").is_file())
            agents = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn("Source repository:", agents)
            self.assertIn(f"Source commit: {CORE_POLICY_SOURCE_COMMIT}", agents)
            self.assertIn(
                f"Policy revision: {CORE_POLICY_REVISION}",
                (target / "governance/core-principles.md").read_text(encoding="utf-8"),
            )
            self.assertTrue((target / ".github/workflows/governance-validation.yml").is_file())
            result = subprocess.run(
                [sys.executable, str(target / "validate_governance.py")],
                cwd=target,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_conflict_aborts_before_writing_other_bundle_files(self):
        """Abort before touching any files when a managed path already exists."""
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            agents = target / "AGENTS.md"
            agents.write_text("Keep my project instructions.\n", encoding="utf-8")
            gitignore = target / ".gitignore"
            gitignore.write_text("node_modules/\n", encoding="utf-8")

            with self.assertRaises(BootstrapError):
                install_bundle(target)

            self.assertEqual(agents.read_text(encoding="utf-8"), "Keep my project instructions.\n")
            self.assertEqual(gitignore.read_text(encoding="utf-8"), "node_modules/\n")
            self.assertFalse((target / "governance").exists())

    def test_symlinked_managed_directory_is_rejected(self):
        """Reject symlinked destinations without writing outside the target."""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            target = root / "new-project"
            outside = root / "outside"
            target.mkdir()
            outside.mkdir()
            (target / "governance").symlink_to(outside, target_is_directory=True)

            with self.assertRaises(BootstrapError):
                install_bundle(target)

            self.assertEqual(list(outside.iterdir()), [])
            self.assertFalse((target / "AGENTS.md").exists())

    def test_install_rolls_back_files_after_io_failure(self):
        """Remove files and directories created before an installation error."""
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            failing_path = target / "governance/feature-brief-template.md"
            original_open = Path.open

            def fail_mid_install(path, *args, **kwargs):
                if path == failing_path:
                    raise OSError("simulated write failure")
                return original_open(path, *args, **kwargs)

            with patch.object(Path, "open", fail_mid_install):
                with self.assertRaises(BootstrapError):
                    install_bundle(target)

            self.assertEqual(list(target.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
