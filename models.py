from typing import Literal, Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict

class LeadInput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    source: Literal["instagram", "website"]
    external_id: str = Field(min_length=1)
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    message: str = Field(min_length=1, max_length=5000)

class Qualification(BaseModel):
    need: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    decision_maker: Optional[bool] = None
    company: Optional[str] = None
    location: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    missing_fields: list[str] = []
    clarifying_questions: list[str] = []
    sensitive: bool = False
    opt_out: bool = False

class ScoreResult(BaseModel):
    score: Literal["Hot", "Warm", "Cold"]
    reason: str
    confidence: float = Field(ge=0, le=1)
    signals: list[str] = []

class LeadRecord(BaseModel):
    id: int
    source: str
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    message: str
    qualification: dict
    score: Optional[str]
    reason: Optional[str]
    confidence: Optional[float]
    status: str
    owner: Optional[str]
    created_at: str
    updated_at: str
