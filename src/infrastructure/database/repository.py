"""PostgreSQL repository implementation for transactions."""
from datetime import date as Date
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from src.domain.repositories import TransactionRepository
from src.domain.transaction import BankSource, Transaction, TransactionType
from src.infrastructure.database.connection import Database


class PostgresTransactionRepository(TransactionRepository):
    """PostgreSQL implementation of transaction repository."""
    
    def __init__(self, database: Database):
        self.db = database
    
    def save(self, transaction: Transaction) -> Transaction:
        """Save a transaction and return it with generated ID."""
        with self.db.get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO transactions (
                    date, operation_date, value_date,
                    label, simplified_label, details, reference,
                    amount, transaction_type,
                    category, subcategory, operation_type,
                    bank_source
                ) VALUES (
                    %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s,
                    %s, %s, %s,
                    %s
                ) RETURNING id, created_at, updated_at
                """,
                (
                    transaction.date, transaction.operation_date, transaction.value_date,
                    transaction.label, transaction.simplified_label, transaction.details, transaction.reference,
                    transaction.amount, transaction.transaction_type.value,
                    transaction.category, transaction.subcategory, transaction.operation_type,
                    transaction.bank_source.value
                )
            )
            result = cursor.fetchone()
            transaction.id = result['id']
            transaction.created_at = result['created_at']
            transaction.updated_at = result['updated_at']
            return transaction
    
    def save_many(self, transactions: List[Transaction]) -> List[Transaction]:
        """Save multiple transactions in batch."""
        saved = []
        for transaction in transactions:
            saved.append(self.save(transaction))
        return saved
    
    def find_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """Find transaction by ID."""
        with self.db.get_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            row = cursor.fetchone()
            return self._row_to_transaction(row) if row else None
    
    def find_all(
        self, 
        start_date: Optional[Date] = None,
        end_date: Optional[Date] = None,
        category: Optional[str] = None,
        bank_source: Optional[str] = None
    ) -> List[Transaction]:
        """Find all transactions with optional filters."""
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND date >= %s"
            params.append(start_date)
        
        if end_date:
            query += " AND date <= %s"
            params.append(end_date)
        
        if category:
            query += " AND category = %s"
            params.append(category)
        
        if bank_source:
            query += " AND bank_source = %s"
            params.append(bank_source)
        
        query += " ORDER BY date DESC, id DESC"
        
        with self.db.get_cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_transaction(row) for row in rows]
    
    def update(self, transaction: Transaction) -> Transaction:
        """Update an existing transaction."""
        with self.db.get_cursor() as cursor:
            cursor.execute(
                """
                UPDATE transactions SET
                    date = %s, operation_date = %s, value_date = %s,
                    label = %s, simplified_label = %s, details = %s, reference = %s,
                    amount = %s, transaction_type = %s,
                    category = %s, subcategory = %s, operation_type = %s,
                    bank_source = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING updated_at
                """,
                (
                    transaction.date, transaction.operation_date, transaction.value_date,
                    transaction.label, transaction.simplified_label, transaction.details, transaction.reference,
                    transaction.amount, transaction.transaction_type.value,
                    transaction.category, transaction.subcategory, transaction.operation_type,
                    transaction.bank_source.value,
                    transaction.id
                )
            )
            result = cursor.fetchone()
            if result:
                transaction.updated_at = result['updated_at']
            return transaction
    
    def delete(self, transaction_id: int) -> bool:
        """Delete a transaction by ID."""
        with self.db.get_cursor() as cursor:
            cursor.execute(
                "DELETE FROM transactions WHERE id = %s",
                (transaction_id,)
            )
            return cursor.rowcount > 0
    
    def count(self) -> int:
        """Count total transactions."""
        with self.db.get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as count FROM transactions")
            return cursor.fetchone()['count']
    
    def get_categories(self) -> List[str]:
        """Get all unique categories."""
        with self.db.get_cursor() as cursor:
            cursor.execute(
                "SELECT DISTINCT category FROM transactions ORDER BY category"
            )
            return [row['category'] for row in cursor.fetchall()]
    
    def _row_to_transaction(self, row: dict) -> Transaction:
        """Convert database row to Transaction entity."""
        return Transaction(
            id=row['id'],
            date=row['date'],
            operation_date=row['operation_date'],
            value_date=row['value_date'],
            label=row['label'],
            simplified_label=row['simplified_label'],
            details=row['details'],
            reference=row['reference'],
            amount=Decimal(str(row['amount'])),
            transaction_type=TransactionType(row['transaction_type']),
            category=row['category'],
            subcategory=row['subcategory'],
            operation_type=row['operation_type'],
            bank_source=BankSource(row['bank_source']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )
