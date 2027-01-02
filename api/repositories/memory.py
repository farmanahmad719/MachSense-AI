"""Transactional single-process access to Notebook 09 stream state."""

from threading import Lock
from contextlib import contextmanager
from copy import copy
from api.core.exceptions import Problem


class LocalStreams:
    def __init__(self, pipeline, settings):
        self.pipeline = pipeline
        self.settings = settings
        self.lock = Lock()

    @contextmanager
    def transaction(self, assets):
        if not self.lock.acquire(timeout=self.settings.queue_seconds):
            raise Problem(503, "queue_timeout")
        try:
            if len(self.pipeline.state.keys() | assets) > self.settings.max_assets:
                raise Problem(429, "asset_limit")
            # Pipeline.batch deep-copies history internally. Publish only after response validation.
            staged = copy(self.pipeline)
            yield staged
            self.pipeline.state = staged.state
            self.pipeline.generation = staged.generation
        finally:
            self.lock.release()
