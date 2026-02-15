"""Transaction service - Business logic for transaction operations."""
from datetime import date as Date
from typing import List, Optional

from src.domain.repositories import TransactionRepository
from src.domain.transaction import Transaction


class TransactionService:
    """Service for transaction business operations."""
    
    def __init__(self, repository: TransactionRepository):
        self.repository = repository
    
    def get_all_transactions(
        self,
        start_date: Optional[Date] = None,
        end_date: Optional[Date] = None,
        category: Optional[str] = None,
        bank_source: Optional[str] = None
    ) -> List[Transaction]:
        """Get all transactions with optional filters."""
        return self.repository.find_all(
            start_date=start_date,
            end_date=end_date,
            category=category,
            bank_source=bank_source
        )
    
    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        """Get a specific transaction by ID."""
        return self.repository.find_by_id(transaction_id)
    
    def create_transaction(self, transaction: Transaction) -> Transaction:
        """Create a new transaction."""
        return self.repository.save(transaction)
    
    def update_transaction(self, transaction: Transaction) -> Transaction:
        """Update an existing transaction."""
        if not transaction.id:
            raise ValueError("Transaction ID is required for update")
        
        existing = self.repository.find_by_id(transaction.id)
        if not existing:
            raise ValueError(f"Transaction {transaction.id} not found")
        
        return self.repository.update(transaction)
    
    def delete_transaction(self, transaction_id: int) -> bool:
        """Delete a transaction."""
        return self.repository.delete(transaction_id)
    
    def recategorize_transaction(self, transaction_id: int, new_category: str, new_subcategory: Optional[str] = None) -> Transaction:
        """Recategorize a transaction."""
        transaction = self.repository.find_by_id(transaction_id)
        if not transaction:
            raise ValueError(f"Transaction {transaction_id} not found")
        
        transaction.category = new_category
        if new_subcategory:
            transaction.subcategory = new_subcategory
        
        return self.repository.update(transaction)
    
    def get_total_count(self) -> int:
        """Get total number of transactions."""
        return self.repository.count()
    
    def get_all_categories(self) -> List[str]:
        """Get all unique categories."""
        return self.repository.get_categories()
