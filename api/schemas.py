from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", allow_inf_nan=False, populate_by_name=True
    )


Reading = float | None
Bit = Annotated[float, Field(ge=0, le=1, multiple_of=1)] | None


class Observation(Contract):
    version: Literal[1]
    asset: str = Field(min_length=1, max_length=128)
    timestamp: str = Field(max_length=40)
    arrival: str | None = Field(None, max_length=40)
    segment_id: int = Field(ge=-(2**63), lt=2**63)
    TP2: Reading
    H1: Reading
    DV_pressure: Reading
    Reservoirs: Reading
    Oil_temperature: Reading
    Motor_current: Reading
    COMP: Bit
    DV_eletric: Bit
    Towers: Bit
    MPG: Bit
    LPS: Bit
    Pressure_switch: Bit

    @field_validator("version", mode="before")
    @classmethod
    def integer(cls, v):
        if type(v) != int:
            raise ValueError("Integer required")
        return v

    @model_validator(mode="after")
    def validate_clock(self):
        from src import integrated_inference as core

        try:
            self.asset.encode("utf8")
            core.validate(self.model_dump(exclude_unset=True)).value
            if self.arrival:
                core.stamp(self.arrival).value
        except (ValueError, OverflowError, TypeError) as e:
            raise ValueError("Invalid observation metadata") from e
        return self


class Alert(Contract):
    raw: bool | None
    active: bool | None
    status: Literal["unavailable", "below_or_equal", "pending", "active"]
    elapsed: Reading
    activation: str | None
    episode_id: int | None
    ended_episode: int | None
    reset: str | None


class Explanation(Contract):
    explanation_available: bool
    unavailable_reason: str | None
    alert_active: bool | None
    schema_version: str | None = None
    model_id: str | None = None
    model_version: str | None = None
    timestamp: str | None = None
    asset: str | None = None
    segment_id: int | None = None
    explanation_method: str | None = None
    feature_schema_hash: str | None = None
    model_artifact_hash: str | None = None
    reference_id: str | None = None
    background_digest: str | None = None
    score: Reading = None
    threshold: Reading = None
    score_type: str | None = None
    score_space: str | None = None
    threshold_margin: Reading = None
    base_value: Reading = None
    feature_contributions: dict[str, float] | None = None
    sensor_group_contributions: dict[str, float] | None = None
    dominant_sensors: list[str] | None = None
    additivity_error: Reading = None
    numerical_tolerance: Reading = None
    runtime_ms: Reading = None
    reference_assumptions: str | None = None
    quality_flags: list[str] | None = None
    warning: str | None = None


class Fallback(Contract):
    fallback_used: bool
    fallback_sensor_count: int
    fallback_reason: str


class Score(Contract):
    model_id: str
    version: str
    schema_hash: str = Field(alias="schema")
    timestamp: str
    horizon_hours: int | None
    score_type: str
    score: Reading
    threshold: float
    margin: Reading
    available: bool
    reason: str | None
    fallback: Fallback | None
    alert: Alert
    explanation: Explanation
    quality_flags: list[str]


class Result(Contract):
    version: Literal[1]
    identity: str
    asset: str
    timestamp: str
    segment_id: int
    reset: str | None
    missing: list[str]
    quality: Literal["partial", "complete"]
    anomaly: dict[str, Score]
    ranking: dict[str, Score]
    limitations: str
    batch_ms: float


class ModelInfo(Contract):
    model_id: str
    model_version: str
    role: str
    kind: str
    features: list[str]
    schema_digest: str
    method: str
    score_space: str
    threshold: float
    threshold_role: str
    history: str
    horizon_hours: int | None = None
    diagnostic_threshold: Reading = None
    artifact_hashes: list[str]


class Status(Contract):
    status: Literal["alive", "ready", "unavailable"]
    reason: str | None = None
    enabled_count: int = 0


class Error(Contract):
    code: str
    request_id: str
    fields: list[str] = Field(default_factory=list)
