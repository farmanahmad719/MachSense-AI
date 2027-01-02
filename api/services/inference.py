from api.core.exceptions import Problem
from api.repositories.memory import LocalStreams
from api.schemas import ModelInfo, Result


class Inference:
    def __init__(self, settings, db=None):
        self.settings = settings
        if not settings.enabled:
            raise Problem(503, "models_not_configured")
        from src import integrated_inference as core

        self.core = core
        engine = core.Pipeline(settings.enabled)
        if db is None:
            self.streams = LocalStreams(engine, settings)
        else:
            from api.repositories.sql import SQLStreams

            self.streams = SQLStreams(engine, settings, db)
        self.catalog = {
            k: ModelInfo(
                **{n: r[n] for n in ModelInfo.model_fields if n in r},
                diagnostic_threshold=r.get("budget_threshold"),
                artifact_hashes=list(r["artifacts"].values())
            )
            for k, r in engine.rows.items()
        }

    def run(self, observations, explain):
        if len(observations) > self.settings.max_batch:
            raise Problem(413, "batch_limit")
        rows = [x.model_dump(exclude_unset=True) for x in observations]
        with self.streams.transaction({x.asset for x in observations}) as pipeline:
            pipeline.explain = explain
            try:
                results = pipeline.batch(rows)
            except ValueError as e:
                if str(e) == "duplicate or out of order":
                    raise Problem(409, "observation_order") from e
                if str(e) == "history capacity":
                    raise Problem(429, "history_limit") from e
                raise
            for row in results:
                for score in (row["anomaly"] | row["ranking"]).values():
                    detail = score["explanation"]
                    if not detail["explanation_available"]:
                        detail["unavailable_reason"] = score["reason"] or (
                            "explanation_failed" if explain else "disabled"
                        )
            validated = [Result.model_validate(r) for r in results]
            self.core.encode(results)
            if self.settings.sql_enabled:
                pipeline.persist(rows, results)
            return validated
