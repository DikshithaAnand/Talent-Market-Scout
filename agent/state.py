"""Graph state and structured-output schemas."""
import operator
from typing import Annotated, Literal, Optional, TypedDict
from pydantic import BaseModel, Field

Country = Literal["in", "us", "gb", "ca", "au", "de", "fr", "nl", "sg", "za", "nz", "br", "pl", "it", "es", "at", "be", "ch", "mx"]


class Assessment(BaseModel):
    is_clear: bool = Field(description="True only if role and location are unambiguous")
    questions: list[str] = Field(description="1-3 targeted questions; empty if clear")
    role: str
    title_variants: list[str] = Field(description="Up to 3 job titles, best first")
    country: Country
    where: str = Field(description="City or region; empty string for the whole country")
    assumptions: list[str]


class PostingFacts(BaseModel):
    id: str
    relevant: bool = Field(description="Is this posting really for the requested role?")
    skills: list[str] = Field(description="Skills explicitly named in the text")


class BatchFacts(BaseModel):
    postings: list[PostingFacts]


class Narrative(BaseModel):
    summary: str = Field(description="2-3 sentences")
    suggested_title: str = Field(description="A job title to put on the job ad, e.g. 'Junior Data Analyst'. Not a report heading.")
    outlook: Literal["Favourable", "Competitive", "Hard to fill"]
    outlook_reason: str = Field(description="One line")


class Insight(BaseModel):
    finding: str
    confidence: Literal["High", "Medium", "Low"]
    postings: int


class Brief(BaseModel):
    summary: str
    demand: dict
    compensation: dict
    skills: list[dict]
    insights: list[Insight]
    recommendations: dict
    hiring_outlook: str
    outlook_reason: str
    run_notes: dict


class State(TypedDict, total=False):
    request: dict                 # role, location, details, seniority, work_mode, currency
    approve_plan: bool            # turn on the second pause
    assessment: dict              # latest Assessment from the LLM
    qa: list[dict]                # questions asked and answers given
    plan: dict                    # titles, country, where, max_days_old, target
    postings: list[dict]          # deduplicated postings
    total_matches: int            # Adzuna's match count (demand signal)
    retries: int                  # broadenings used (max 2)
    errors: Annotated[list[str], operator.add]     # API/LLM problems, reported in the brief
    facts: Annotated[list[dict], operator.add]     # merged from parallel batches
    brief: dict
