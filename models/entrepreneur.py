from pydantic import BaseModel


class Entrepreneur(BaseModel):
    name: str
    age: int
    gender: str
    state: str
    district: str
    category: str
    annual_income: float
    business_type: str
    business_stage: str
    investment_required: float