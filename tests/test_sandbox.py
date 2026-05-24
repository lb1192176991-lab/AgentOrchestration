"""Tests for the AgentSandbox safe_child_path method."""

import tempfile
from pathlib import Path
from src.agent.sandbox import AgentSandbox


class TestSandboxSafeChildPath:
    def setup_method(self):
        self.sandbox = AgentSandbox(base_path=tempfile.mkdtemp(prefix="test_sandbox_"))
        self.agent_id = "test-agent-1"
        self.sandbox_path = self.sandbox.create(self.agent_id)

    def teardown_method(self):
        self.sandbox.destroy(self.agent_id)

    def test_safe_child_path_normal(self):
        """A normal child path returns correctly."""
        child = self.sandbox.safe_child_path(self.agent_id, "output.txt")
        assert child is not None
        assert child.name == "output.txt"
        assert str(child.resolve()).startswith(str(self.sandbox_path.resolve()))

    def test_safe_child_path_nested(self):
        """Nested child paths work correctly."""
        child = self.sandbox.safe_child_path(self.agent_id, "subdir", "file.txt")
        assert child is not None
        assert child.parent.name == "subdir"

    def test_safe_child_path_rejects_traversal(self):
        """Path traversal (../../etc/passwd) is rejected."""
        child = self.sandbox.safe_child_path(self.agent_id, "..", "..", "etc", "passwd")
        assert child is None, f"Path traversal should be rejected, got {child}"

    def test_safe_child_path_rejects_single_dotdot(self):
        """A bare '..' component is rejected."""
        child = self.sandbox.safe_child_path(self.agent_id, "..")
        assert child is None

    def test_safe_child_path_unknown_agent(self):
        """Unknown agent_id returns None."""
        child = self.sandbox.safe_child_path("nonexistent-agent", "file.txt")
        assert child is None

    def test_safe_child_path_empty_segments(self):
        """No child segments returns the sandbox root."""
        child = self.sandbox.safe_child_path(self.agent_id)
        assert child is not None
        assert child.resolve() == self.sandbox_path.resolve()

    def test_safe_child_path_symlink_traversal(self, tmp_path):
        """A symlink pointing outside the sandbox is rejected.

        Note: This test requires the ability to create symlinks.
        """
        import os
        import sys

        # Skip on platforms that don't support symlinks well
        if sys.platform == "win32":
            return

        # Create a symlink inside the sandbox that points outside
        outside_target = tmp_path / "outside_secret.txt"
        outside_target.write_text("secret")
        link_path = self.sandbox_path / "evil_link"
        try:
            os.symlink(str(outside_target), str(link_path))
            child = self.sandbox.safe_child_path(self.agent_id, "evil_link")
            assert child is None, f"Symlink traversal should be rejected, got {child}"
        except OSError:
            pass  # Symlink creation may fail in restricted environments
