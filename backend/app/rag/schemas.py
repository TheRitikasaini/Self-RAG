from pydantic import BaseModel, Field


class BinaryScore(BaseModel):
    """
    Binary score for graders.
    """

    binary_score: str = Field(
        description="Answer 'yes' or 'no'."
    )