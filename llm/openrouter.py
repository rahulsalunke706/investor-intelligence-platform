import os

from dotenv import load_dotenv
from openai import OpenAI
import re
import json
from pydantic import BaseModel

load_dotenv()

def get_openrouter_client() -> OpenAI:

    return OpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1"
    )

def get_structured_completion(
    prompt: str,
    response_model: type[BaseModel],
    model: str | None = None
):
    model = model or os.getenv("OPENROUTER_MODEL")
    print("Model:", model)

    client = get_openrouter_client()
    

    messages = [
        {
            "role": "system",
            "content": "You are an expert financial analyst."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages
    )
    
    text = response.choices[0].message.content

    print("[debug] Raw Response:\n")
    print(text)


    match = re.search(
     r"\{.*\}",
        text,
        re.S
    )
    json_text = (
     match.group(0)
        if match
        else text
    )

    data = json.loads(json_text)

    

    if hasattr(response_model, "model_validate"):
        return response_model.model_validate(data)

    return response_model.parse_obj(data)

