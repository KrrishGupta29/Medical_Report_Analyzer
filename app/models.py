from pydantic import BaseModel
from typing import List

class TestExplanation(BaseModel):
    test_name: str
    explanation: str

class ReportResponse(BaseModel):
    tests: List[TestExplanation]
    summary: str