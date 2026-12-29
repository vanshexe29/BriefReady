import pytest

from src.utils.config import CANDIDATE_MODELS, ConfigError, load_settings


@pytest.fixture
def no_file(tmp_path):
    return tmp_path / "secrets.toml"


def test_environment_variable(no_file):
    settings = load_settings({"GEMINI_API_KEY": " abc "}, no_file)
    assert settings.api_key == "abc"
    assert settings.model == CANDIDATE_MODELS[0]


def test_secrets_file_and_environment_priority(no_file):
    no_file.write_text('GEMINI_API_KEY = "from-file"\nGEMINI_MODEL = "m2"\n')
    assert load_settings({}, no_file).api_key == "from-file"
    assert load_settings({}, no_file).model == "m2"
    assert load_settings({"GEMINI_API_KEY": "from-env"}, no_file).api_key == "from-env"


@pytest.mark.parametrize("value", ["", "   ", "your-api-key-here"])
def test_missing_or_placeholder_key(value, no_file):
    with pytest.raises(ConfigError, match="not set"):
        load_settings({"GEMINI_API_KEY": value}, no_file)


def test_broken_secrets_file_does_not_leak_contents(no_file):
    no_file.write_text("GEMINI_API_KEY = sekret-value")
    with pytest.raises(ConfigError) as caught:
        load_settings({}, no_file)
    assert "sekret-value" not in str(caught.value)
    assert caught.value.__suppress_context__


def test_key_is_not_in_repr(no_file):
    assert "sekret" not in repr(load_settings({"GEMINI_API_KEY": "sekret"}, no_file))
