from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class LoginRequest(Input):
    purpose: Literal["sign_in_or_register", "recovery"]
    adult_eligible: bool | None = None


class ProfilePatch(Input):
    education_level: str | None = Field(default=None, min_length=1, max_length=120)
    field_of_study: str | None = Field(default=None, min_length=1, max_length=120)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set or any(
            isinstance(getattr(self, name), str)
            and (not getattr(self, name).strip() or "\x00" in getattr(self, name))
            for name in self.model_fields_set
        ):
            raise ValueError("Supply at least one valid profile field")
        return self


class PreferencesPatch(Input):
    interface_language: Literal["english", "hindi"] | None = None
    language: Literal["english", "hindi", "hinglish"] | None = None
    depth: Literal["concise", "detailed"] | None = None
    pacing: Literal["slow", "standard"] | None = None
    example_choice: Literal["more", "standard"] | None = None
    narration: bool | None = None
    text_size: Literal["standard", "large", "extra_large"] | None = None
    reduced_motion: bool | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Supply at least one preference")
        return self


class Result[T](BaseModel):
    data: T
    meta: dict[str, str]


class LoginStart(BaseModel):
    authorization_url: str
    expires_at: str


class CurrentSession(BaseModel):
    learner_id: str
    eligible: bool
    expires_at: str
    csrf_token: str


class ProfileView(BaseModel):
    education_level: str | None
    field_of_study: str | None
    updated_at: str


class PreferencesView(PreferencesPatch):
    revision: int
