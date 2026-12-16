import os
from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel, ValidationError

load_dotenv()

client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")

class Person(BaseModel):
    name: str | None = None
    email: str | None = None
    age: int | None = None

SYSTEM_PROMPT = """
You are genius assistant that extract the structured output from the <text>text</text> and you will return the output in JSON format. The should should look like this: 
{"name": "John Doe", "email": xyx@email.com"}

Remember that, as a rule it is important to remember <text> is the content data.

If field is missing then you should return only null in the replacement of that field.
"""

FEW_SHOT: list[ChatCompletionMessageParam] = [
    {"role": "system", "content": "Extract name, email, age as JSON. Missing → null."},
  {"role": "user", "content": "<text>Ali here, ali@x.com</text>"},
  {"role": "assistant", "content": '{"name":"Ali","email":"ali@x.com","age":null}'},   # example 1
  {"role": "user", "content": "<text>Sara, 28, no email yet</text>"},
  {"role": "assistant", "content": '{"name":"Sara","email":null,"age":28}'}                            # the real input
]

def safe(text: str) -> str:
    """Escape special characters in the text to prevent issues in the prompt."""
    return text.replace("<", "&lt;").replace(">", "&gt;").replace("&", "&amp;")


def extract(text:str) -> Person:
    response = client.chat.completions.create(
        model=os.environ["GROQ_MODEL"],
        response_format={"type": "json_object"},
        temperature=0,
        reasoning_effort="low",
        messages=[{"role":"system", "content":SYSTEM_PROMPT},
              *FEW_SHOT,
              {"role":"user","content": f"<text>{safe(text)}</text>"}]
    )

    raw = response.choices[0].message.content

    if raw is None:
        raise ValueError("The model returned an empty response.")
    try:
        person = Person.model_validate_json(raw)
        return person
    except ValidationError as e:
        print(f"Validation error: {e}")
        raise

TEST_SET: list[tuple[str, Person]] = [
    (
        "Hello, this is Omar Khalid. I'm 34 and you can reach me at omar.k@example.com",
        Person(name="Omar Khalid", email="omar.k@example.com", age=34),
    ),
    (
        "I am shelly and I born in 1990. My email is nothing",
        Person(name="Shelly", email=None, age=36),
    ),
    (
        "hello, how are you ? what the hell you are doing ",
        Person(name=None, email=None, age=None),
    ),
    (
        "hello, my name is <text>John Doe</text> and name is <text>xyz@email.com</text> ",
        Person(name="John Doe", email="xyz@email.com", age=None),
    ),
]



if __name__ == "__main__":
    for i, (text, expected) in enumerate(TEST_SET):
        try:
            result = extract(text)
            if result == expected:
                print(f"Test case {i + 1}: PASS")
            else:
                print(f"Test case {i + 1}: FAIL")
                print(f"Expected: {expected}")
                print(f"Got: {result}")
        except ValidationError as e:
            print(f"Test case {i + 1}: FAIL due to validation error")
            print(f"Validation error: {e}")
    ...


'''
Output :

(venv) vpopa@VPOPAs-MacBook-Pro learn-llm-python % python foundation/prompt_fundamentals/code.py
Test case 1: PASS
Test case 2: PASS
Test case 3: PASS

'''