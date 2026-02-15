"""Transaction entity - Core business model."""
from dataclasses import dataclass
from datetime import date as Date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional


class TransactionType(Enum):
    """Type of transaction."""
    DEBIT = "debit"
    CREDIT = "credit"


class BankSource(Enum):
    """Bank source of transaction."""
    BOURSOBANK = "boursobank"
    BANXO = "banxo"


@dataclass
class Transaction:
    """Transaction entity representing a financial operation."""
    
    # Identifiers
    id: Optional[int] = None
    
    # Core fields
    date: Optional[Date] = None
    operation_date: Optional[Date] = None
    value_date: Optional[Date] = None
    
    # Description
    label: str = ""
    simplified_label: str = ""
    details: str = ""
    reference: Optional[str] = None
    
    # Financial
    amount: Decimal = Decimal("0")
    transaction_type: TransactionType = TransactionType.DEBIT
    
    # Categorization
    category: str = "Uncategorized"
    subcategory: Optional[str] = None
    operation_type: Optional[str] = None
    
    # Source
    bank_source: BankSource = BankSource.BANXO
    
    # Metadata
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @property
    def signed_amount(self) -> Decimal:
        """Return amount with sign based on transaction type."""
        return self.amount if self.transaction_type == TransactionType.CREDIT else -self.amount
    
    def __post_init__(self):
        """Validate transaction after initialization."""
        if self.amount < 0:
            raise ValueError("Amount must be positive. Use transaction_type to indicate debit/credit.")
        
        if not self.date:
            raise ValueError("Transaction date is required.")
