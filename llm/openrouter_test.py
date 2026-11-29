from pydantic import BaseModel, Field

from llm.openrouter import get_structured_completion

class TestMetrics(BaseModel):

    revenue: int | None = Field(
        None,
        alias="Revenue"
    )

    net_income: int | None = Field(
        None,
        alias="Net Income"
    )


def main():
    print("Before OpenRouter Call")
    
    prompt = """
Return only valid JSON.

{
    "Revenue": 100,
    "Net Income": 50
}
"""
    result = get_structured_completion(
        prompt=prompt,
        response_model=TestMetrics
    )
    print("After OpenRouter Call")

    print(result)
if __name__ == "__main__":
    main()