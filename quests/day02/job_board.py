"""Day 2 · The job board bouncer

Job postings arrive from scrapers and forms, and they're messy. Your job: let the good ones in
as clean Pydantic models, and turn the bad ones away with a clear reason.

Run `python quest.py 2` after each TODO.
"""
from pydantic import BaseModel, HttpUrl, Field, ValidationError, field_validator, model_validator  # noqa: F401


class JobPosting(BaseModel):
    # TODO 2.1 · Add these fields:
    title: str
    company: str
    url: HttpUrl
    salary_lpa: float | None = Field(default=None, ge = 0)
    remote: bool = False
    location: str | None = None
    pass

    # TODO 2.2 · Clean up the title with a @field_validator("title"):
    @field_validator("title")
    @classmethod
    def clean_title(cls, v: str) -> str:
        cleaned = " ".join(v.strip().split())
        if not cleaned:
            raise ValueError("title can't be empty")
        return cleaned

    # TODO 2.3 · Add a @model_validator(mode="after"):
    #   an on-site job (remote is False) must have a location.
    #   If it's missing, raise ValueError("location is required for on-site jobs"). Return self otherwise.
    @model_validator(mode="after")
    def require_location_if_onsite(self) -> "JobPosting":
        if not self.remote and not self.location:
            raise ValueError("location is required for on-site jobs")
        return self

def parse_postings(raw: list[dict]) -> tuple[list[JobPosting], list[str]]:
    """TODO 2.4 · Validate every record."""
    valid_postings: list[JobPosting] = []
    errors: list[str] = []

    for index, item in enumerate(raw):
        try:
            valid_postings.append(JobPosting.model_validate(item))
        except ValidationError as exc:
            first_err = exc.errors()[0]
            loc = first_err.get("loc") or ()
            field = str(loc[0]) if loc else "posting"
            message = first_err["msg"]
            errors.append(f"record {index}: {field}: {message}")

    return valid_postings, errors
