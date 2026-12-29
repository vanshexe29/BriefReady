## Setup (Module 0)

Requires Python 3.12 or 3.13. Deploy on 3.12. Run all commands from the project root.

1. Activate your virtual environment, then install:

       python -m pip install -r requirements-dev.txt

2. Add your key. Get one from Google AI Studio.

       # macOS / Linux
       cp .streamlit/secrets.toml.example .streamlit/secrets.toml
       # Windows PowerShell
       Copy-Item .streamlit/secrets.toml.example .streamlit/secrets.toml

   Edit `.streamlit/secrets.toml`. An environment variable `GEMINI_API_KEY` overrides it.

3. Run the offline tests (no key, no network):

       python -m pytest

4. Check the real API with both candidate models (uses your quota):

       python -m scripts.check_gemini

Never commit `secrets.toml`. On the free tier, do not send personal or confidential text.

| Problem | Fix |
| --- | --- |
| `SETUP ERROR: GEMINI_API_KEY is not set` | Do step 2. |
| `[auth]` | The key is wrong, blocked or not allowed for this project. |
| `[model_not_found]` | Check the model ID, or try `--model gemini-3.5-flash-lite`. |
| `[rate_limit]` | Check your limits in AI Studio and wait. |
| `No module named src` | Run from the project root with `python -m ...`. |
