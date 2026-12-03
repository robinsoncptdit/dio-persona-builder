"""Tests for TechnologyFilter and the configurable OpenAI model."""

from unittest.mock import Mock, patch

from diocesan_persona_builder.core.config import DEFAULT_OPENAI_MODEL, Settings
from diocesan_persona_builder.core.technology_filter import TechnologyFilter


def _settings(monkeypatch, **extra):
    """Settings isolated from the real .env and the shell environment."""
    for var in ("ONET_USERNAME", "ONET_PASSWORD", "OPENAI_API_KEY", "OPENAI_MODEL"):
        monkeypatch.delenv(var, raising=False)
    return Settings(onet_username="testuser", onet_password="testpass", _env_file=None, **extra)


class TestOpenAIModelSetting:
    def test_default_model_is_not_the_retired_one(self, monkeypatch):
        settings = _settings(monkeypatch)
        assert settings.openai_model == DEFAULT_OPENAI_MODEL
        assert "gpt-3.5" not in settings.openai_model

    def test_model_overridable_by_argument(self, monkeypatch):
        assert _settings(monkeypatch, openai_model="gpt-4o-mini").openai_model == "gpt-4o-mini"

    def test_model_overridable_by_env(self, monkeypatch):
        monkeypatch.setenv("OPENAI_MODEL", "gpt-4o-mini")
        settings = Settings(onet_username="testuser", onet_password="testpass", _env_file=None)
        assert settings.openai_model == "gpt-4o-mini"


class TestTechnologyFilter:
    def test_without_key_returns_first_n_and_makes_no_call(self):
        tf = TechnologyFilter(api_key=None)
        assert tf.client is None
        assert tf.filter_technologies("Parish Secretary", "Parish", ["a", "b", "c"], max_items=2) == ["a", "b"]

    @patch("diocesan_persona_builder.core.technology_filter.OpenAI")
    def test_configured_model_reaches_the_api_call(self, mock_openai):
        client = mock_openai.return_value
        client.chat.completions.create.return_value = Mock(
            choices=[Mock(message=Mock(content="Microsoft Word\nMicrosoft Excel"))]
        )

        tf = TechnologyFilter(api_key="sk-test", model="gpt-4o-mini")
        result = tf.filter_technologies(
            "Parish Secretary", "Parish", ["Microsoft Word", "Microsoft Excel", "Oracle ERP"], max_items=2
        )

        assert result == ["Microsoft Word", "Microsoft Excel"]
        assert client.chat.completions.create.call_args.kwargs["model"] == "gpt-4o-mini"

    @patch("diocesan_persona_builder.core.technology_filter.OpenAI")
    def test_default_model_used_when_none_given(self, mock_openai):
        client = mock_openai.return_value
        client.chat.completions.create.return_value = Mock(
            choices=[Mock(message=Mock(content="Microsoft Word"))]
        )

        TechnologyFilter(api_key="sk-test").filter_technologies("Role", "Parish", ["Microsoft Word"], max_items=1)

        assert client.chat.completions.create.call_args.kwargs["model"] == DEFAULT_OPENAI_MODEL
