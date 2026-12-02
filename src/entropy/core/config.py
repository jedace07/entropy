"""Validated settings shared by the desktop UI and inference process."""

from __future__ import annotations

from pathlib import Path
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class UpscaleRequest(BaseModel):
    """Immutable batch request crossing the subprocess boundary."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    images: tuple[Path, ...] = Field(min_length=1)
    output_dir: Path
    output_scale: float = Field(default=4.0, ge=0.1, le=4.0, allow_inf_nan=False)
    tile_size: int = Field(default=128, ge=16, le=1024)
    padding: int = Field(default=16, ge=0, le=128)
    job_id: UUID = Field(default_factory=uuid4)
    sandbox_bookmarks: tuple[str, ...] = ()

    @property
    def staging_path(self) -> Path:
        """Return the single scratch output owned by this batch."""
        return self.output_dir / f'.entropy-{self.job_id}.tmp'
