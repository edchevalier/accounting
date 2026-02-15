"""Boursobank CSV parser."""
import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import List

from src.domain.transaction import BankSource, Transaction, TransactionType
from src.infrastructure.parsers.base import CSVParser


class BoursobankParser(CSVParser):
    """Parser for Boursobank CSV exports."""
    
    def get_bank_name(self) -> str:
        return "Boursobank"
    
    def parse(self, file_path: Path) -> List[Transaction]:
        """
        Parse Boursobank CSV file.
        
        Expected format (adapt based on actual Boursobank format):
        dateOp;dateVal;label;category;categoryParent;amount
        """
        transactions = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            
            for row in reader:
                # Parse dates - adapt field names to actual Boursobank format
                date = self._parse_date(row.get('dateOp', ''))
                value_date = self._parse_date(row.get('dateVal', ''))
                
                # Parse amount
                amount_str = row.get('amount', '')
                if not amount_str:
                    continue
                
                amount_decimal = self._parse_amount(amount_str)
                if amount_decimal is None:
                    continue
                
                # Determine transaction type
                if amount_decimal < 0:
                    amount = abs(amount_decimal)
                    transaction_type = TransactionType.DEBIT
                else:
                    amount = amount_decimal
                    transaction_type = TransactionType.CREDIT
                
                # Build transaction
                transaction = Transaction(
                    date=date,
                    operation_date=date,
                    value_date=value_date,
                    label=row.get('label', ''),
                    simplified_label=row.get('label', ''),
                    details='',
                    reference=None,
                    amount=amount,
                    transaction_type=transaction_type,
                    category=row.get('category', 'Uncategorized'),
                    subcategory=None,
                    operation_type=row.get('categoryParent', ''),
                    bank_source=BankSource.BOURSOBANK
                )
                
                transactions.append(transaction)
        
        return transactions
    
    def _parse_date(self, date_str: str):
        """Parse date string - adapt format based on Boursobank export."""
        if not date_str or date_str.strip() == '':
            return None
        try:
            # Try DD/MM/YYYY format
            return datetime.strptime(date_str, '%d/%m/%Y').date()
        except ValueError:
            try:
                # Try YYYY-MM-DD format
                return datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                return None
    
    def _parse_amount(self, amount_str: str):
        """Parse amount string."""
        if not amount_str or amount_str.strip() == '':
            return None
        try:
            cleaned = amount_str.replace(',', '.').replace(' ', '')
            return Decimal(cleaned)
        except (ValueError, Exception):
            return None
