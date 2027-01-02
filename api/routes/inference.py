from typing import Annotated
from fastapi import APIRouter, Request, Body
from api.schemas import Error, ModelInfo, Observation, Result, Status
from api.core.exceptions import Problem

router = APIRouter(
    responses={n: {"model": Error} for n in (404, 409, 413, 415, 422, 429, 500, 503)}
)


def service(request):
    if request.app.state.service is None:
        raise Problem(503, request.app.state.reason)
    return request.app.state.service


@router.get("/health", tags=["Process"])
async def health() -> Status:
    return Status(status="alive")


@router.get("/ready", tags=["Process"])
def ready(request: Request) -> Status:
    """Ready only after explicit model initialization and integrity checks."""
    backend = service(request)
    if request.app.state.db is not None:
        request.app.state.db.ready()
    return Status(status="ready", enabled_count=len(backend.catalog))


@router.get("/api/v1/models", tags=["Registry"])
async def models(request: Request) -> list[ModelInfo]:
    """List enabled research models only. Diagnostic thresholds never drive alerts."""
    return list(service(request).catalog.values())


@router.get("/api/v1/models/{model_id}", tags=["Registry"])
async def model(request: Request, model_id: str) -> ModelInfo:
    item = service(request).catalog.get(model_id)
    if item is None:
        raise Problem(404, "unknown_model")
    return item


def score(request, observations, explain):
    request.state.assets = sorted({r.asset for r in observations})
    backend = service(request)
    results = backend.run(observations, explain)
    request.state.versions = {k: v.model_version for k, v in backend.catalog.items()}
    request.state.available = sum(
        d.available for o in results for d in (o.anomaly | o.ranking).values()
    )
    return results


@router.post("/api/v1/inference", response_model_exclude_unset=True, tags=["Inference"])
def single(request: Request, observation: Observation, explain: bool = False) -> Result:
    """Advance one asset. Repeated or older timestamps return 409. Use explain=true for attribution."""
    return score(request, [observation], explain)[0]


@router.post(
    "/api/v1/inference/batch", response_model_exclude_unset=True, tags=["Inference"]
)
def batch(
    request: Request,
    observations: Annotated[list[Observation], Body(min_length=1)],
    explain: bool = False,
) -> list[Result]:
    """Atomic ordered array. Any asset order conflict rejects the whole batch."""
    return score(request, observations, explain)
