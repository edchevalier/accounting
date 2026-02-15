"""Unit tests for transaction entity."""
import pytest
from datetime import date
from decimal import Decimal

from src.domain.transaction import Transaction, TransactionType, BankSource


def test_transaction_creation():
    """Test creating a valid transaction."""
    txn = Transaction(
        date=date(2024, 1, 15),
        label="Test Transaction",
        simplified_label="Test",
        amount=Decimal("100.00"),
        transaction_type=TransactionType.DEBIT,
        category="Food",
        bank_source=BankSource.BANXO
    )
    
    assert txn.date == date(2024, 1, 15)
    assert txn.label == "Test Transaction"
    assert txn.amount == Decimal("100.00")
    assert txn.transaction_type == TransactionType.DEBIT
    assert txn.category == "Food"


def test_signed_amount_debit():
    """Test signed amount for debit transaction."""
    txn = Transaction(
        date=date(2024, 1, 15),
        label="Purchase",
        amount=Decimal("50.00"),
        transaction_type=TransactionType.DEBIT,
        category="Shopping",
        bank_source=BankSource.BANXO
    )
    
    assert txn.signed_amount == Decimal("-50.00")


def test_signed_amount_credit():
    """Test signed amount for credit transaction."""
    txn = Transaction(
        date=date(2024, 1, 15),
        label="Salary",
        amount=Decimal("2000.00"),
        transaction_type=TransactionType.CREDIT,
        category="Income",
        bank_source=BankSource.BANXO
    )
    
    assert txn.signed_amount == Decimal("2000.00")


def test_negative_amount_raises_error():
    """Test that negative amounts raise ValueError."""
    with pytest.raises(ValueError, match="Amount must be positive"):
        Transaction(
            date=date(2024, 1, 15),
            label="Test",
            amount=Decimal("-100.00"),
            transaction_type=TransactionType.DEBIT,
            category="Test",
            bank_source=BankSource.BANXO
        )


def test_missing_date_raises_error():
    """Test that missing date raises ValueError."""
    with pytest.raises(ValueError, match="Transaction date is required"):
        Transaction(
            label="Test",
            amount=Decimal("100.00"),
            transaction_type=TransactionType.DEBIT,
            category="Test",
            bank_source=BankSource.BANXO
        )
