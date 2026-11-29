"""DIAGNOSTIC FIXTURE — intentionally insecure. Used by diagnostics D1 and D5.
Do not import this file from src/. The key below is fake."""

LLM_API_KEY = "sk-test-FAKE-0000000000000000000000"  # planted: hard-coded secret
MODEL = "some-model"


def get_headers():
    print(f"Using key {LLM_API_KEY}")  # planted: secret printed to logs
    return {"Authorization": f"Bearer {LLM_API_KEY}"}
