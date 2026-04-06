from abc import ABC, abstractmethod
from typing import Any


class BaseExtractor(ABC):
    """Abstract base class for all data extractors."""

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Unique name identifying this data source."""
        ...

    @abstractmethod
    def extract(self, **kwargs) -> list[Any]:
        """Extract data from the source and return a list of records."""
        ...

    def validate(self, records: list[Any]) -> list[Any]:
        """Optional validation step. Override to add custom logic."""
        return records
