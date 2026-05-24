"""Tests for the SDK client module."""

import os
import pytest
from src.sdk.client import OrchestratorClient


class TestOrchestratorClient:
    def test_init_with_api_key(self):
        """Client accepts an explicit api_key argument."""
        client = OrchestratorClient(api_key="sk-test-123")
        assert client.api_key == "sk-test-123"

    def test_init_with_env_var(self, monkeypatch):
        """Client reads AO_API_KEY from the environment when no argument is passed."""
        monkeypatch.setenv("AO_API_KEY", "sk-env-key")
        client = OrchestratorClient()
        assert client.api_key == "sk-env-key"

    def test_init_missing_api_key_raises(self):
        """Client raises ValueError when no API key is provided."""
        with pytest.raises(ValueError, match="API key is required"):
            OrchestratorClient()

    def test_init_explicit_overrides_env(self, monkeypatch):
        """Explicit api_key argument takes precedence over the environment variable."""
        monkeypatch.setenv("AO_API_KEY", "sk-should-not-be-used")
        client = OrchestratorClient(api_key="sk-explicit")
        assert client.api_key == "sk-explicit"

    def test_init_empty_env_var_raises(self, monkeypatch):
        """Client raises ValueError when AO_API_KEY is set to empty string."""
        monkeypatch.setenv("AO_API_KEY", "")
        with pytest.raises(ValueError, match="API key is required"):
            OrchestratorClient()

    def test_default_base_url(self):
        """Client uses the default base URL when none is provided."""
        client = OrchestratorClient(api_key="sk-test")
        assert client.base_url == "https://api.agent-orchestrator.io"

    def test_custom_base_url(self):
        """Client accepts a custom base_url argument."""
        client = OrchestratorClient(base_url="https://custom.example.com", api_key="sk-test")
        assert client.base_url == "https://custom.example.com"

    def test_empty_api_key_string_raises(self):
        """Passing empty string as api_key raises ValueError."""
        with pytest.raises(ValueError, match="API key is required"):
            OrchestratorClient(api_key="")
