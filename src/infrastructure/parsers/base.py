"""Base CSV parser interface."""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from src.domain.transaction import Transaction


class CSVParser(ABC):
    """Abstract base class for CSV parsers."""
    
    @abstractmethod
    def parse(self, file_path: Path) -> List[Transaction]:
        """Parse CSV file and return list of transactions."""
        pass
    
    @abstractmethod
    def get_bank_name(self) -> str:
        """Return the bank name this parser handles."""
        pass
