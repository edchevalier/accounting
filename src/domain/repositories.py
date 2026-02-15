"""Repository interfaces - Abstractions for data access."""
from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional

from src.domain.transaction import Transaction


class TransactionRepository(ABC):
    """Abstract repository for transaction persistence."""
    
    @abstractmethod
    def save(self, transaction: Transaction) -> Transaction:
        """Save a transaction and return it with generated ID."""
        pass
    
    @abstractmethod
    def save_many(self, transactions: List[Transaction]) -> List[Transaction]:
        """Save multiple transactions in batch."""
        pass
    
    @abstractmethod
    def find_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """Find transaction by ID."""
        pass
    
    @abstractmethod
    def find_all(
        self, 
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        category: Optional[str] = None,
        bank_source: Optional[str] = None
    ) -> List[Transaction]:
        """Find all transactions with optional filters."""
        pass
    
    @abstractmethod
    def update(self, transaction: Transaction) -> Transaction:
        """Update an existing transaction."""
        pass
    
    @abstractmethod
    def delete(self, transaction_id: int) -> bool:
        """Delete a transaction by ID."""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """Count total transactions."""
        pass
    
    @abstractmethod
    def get_categories(self) -> List[str]:
        """Get all unique categories."""
        pass
