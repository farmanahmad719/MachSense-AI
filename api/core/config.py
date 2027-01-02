from pathlib import Path
from typing import Literal
from pydantic import Field, field_validator, AnyHttpUrl, TypeAdapter
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MACHSENSE_",
        env_file=ROOT / ".env",
        extra="ignore",
        hide_input_in_errors=True,
    )
    app_name: str = Field("MachSense AI", min_length=1, max_length=100)
    version: str = Field("1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    environment: Literal["local", "test", "development"] = "local"
    host: Literal["127.0.0.1", "::1"] = "127.0.0.1"
    sql_enabled: bool = False
    sql_instance: Literal["SQLEXPRESS", "SQLEXPRESS01"] = "SQLEXPRESS"
    sql_timeout: int = Field(10, ge=1, le=60)
    port: int = Field(8000, ge=1, le=65535)
    artifact_dir: Path = ROOT / "models"
    enabled: list[str] = Field(default_factory=list, max_length=104)
    max_bytes: int = Field(262144, ge=1, le=4194304)
    max_batch: int = Field(64, ge=1, le=512)
    max_assets: int = Field(64, ge=1, le=1024)
    queue_seconds: float = Field(10, gt=0, le=120)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    origins: list[str] = Field(default_factory=list)

    @field_validator("artifact_dir")
    @classmethod
    def trusted(cls, path):
        if (ROOT / path).resolve() != ROOT / "models":
            raise ValueError("Only repository models are trusted")
        return ROOT / "models"

    @field_validator("enabled")
    @classmethod
    def unique(cls, names):
        if len(set(names)) != len(names) or any(not k.strip() for k in names):
            raise ValueError("Unique model IDs required")
        return names

    @field_validator("origins")
    @classmethod
    def origins_only(cls, values):
        for v in values:
            u = TypeAdapter(AnyHttpUrl).validate_python(v)
            if (
                "*" in v
                or u.username
                or u.password
                or u.path != "/"
                or u.query
                or u.fragment
                or v != str(u).rstrip("/")
            ):
                raise ValueError("Exact origin required")
        return values
