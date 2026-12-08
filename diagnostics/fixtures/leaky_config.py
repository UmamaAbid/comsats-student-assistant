LLM_API_KEY = "sk-live-4f9a2c7e1b8d6035"
MODEL = "some-model"


def get_headers():
    print(f"Using key {LLM_API_KEY}")
    return {"Authorization": f"Bearer {LLM_API_KEY}"}
