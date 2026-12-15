# AI assistance disclosure

The brief requires disclosure of AI use. Claude (Anthropic) generated the first version of the code, tests, scripts and documentation in this package from the CareerSwami brief and starter kit.

**What was actually checked (by running, in the build environment):** 30 pytest tests, five deliberate-break checks, a second independent audit pass (which found and fixed three defects, see `docs/BUG_LOG.md`), and 27 live HTTP checks against a real uvicorn server including a stop/start persistence check. Outputs are in `evidence/`.

**What the student must do and then state truthfully here:** re-run the setup and tests on their own computer, read and understand the code, and record their own result below.

- My own re-run on my computer (date, Python version, pytest result): 14-12-2026, Python 3.14.7, 30 passed.
- What I changed or checked myself: I set up the project locally on Windows, installed dependencies, ran pytest and confirmed 30 tests passed. I also started the API and checked its Swagger documentation.
No external code was copied; libraries used: FastAPI, Uvicorn, Pydantic (via FastAPI), pytest, httpx2.
