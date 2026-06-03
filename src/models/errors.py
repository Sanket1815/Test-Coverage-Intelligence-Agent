"""Pydantic models for production error data."""

from datetime import datetime
from pydantic import BaseModel


class ProductionError(BaseModel):
    file_path: str
    function_name: str
    error_type: str
    error_message: str
    stack_trace: str = ""
    frequency_30d: int
    last_occurrence: datetime
    line_number: int | None = None
