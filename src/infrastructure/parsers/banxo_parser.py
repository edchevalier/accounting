"""Banxo CSV parser."""
import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import List

from src.domain.transaction import BankSource, Transaction, TransactionType
from src.infrastructure.parsers.base import CSVParser


class BanxoParser(CSVParser):
    """Parser for Banxo bank CSV exports."""
    
    def get_bank_name(self) -> str:
        return "Banxo"
    
    def parse(self, file_path: Path) -> List[Transaction]:
        """
        Parse Banxo CSV file.
        
        Expected format:
        Date de comptabilisation;Libelle simplifie;Libelle operation;Reference;
        Informations complementaires;Type operation;Categorie;Sous categorie;
        Debit;Credit;Date operation;Date de valeur;Pointage operation
        """
        transactions = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            
            for row in reader:
                # Parse dates
                date = self._parse_date(row['Date de comptabilisation'])
                operation_date = self._parse_date(row['Date operation'])
                value_date = self._parse_date(row['Date de valeur'])
                
                # Parse amount and type
                debit = self._parse_amount(row['Debit'])
                credit = self._parse_amount(row['Credit'])
                
                if debit:
                    amount = debit
                    transaction_type = TransactionType.DEBIT
                elif credit:
                    amount = credit
                    transaction_type = TransactionType.CREDIT
                else:
                    continue  # Skip if no amount
                
                # Build transaction
                transaction = Transaction(
                    date=date,
                    operation_date=operation_date,
                    value_date=value_date,
                    label=row['Libelle operation'],
                    simplified_label=row['Libelle simplifie'],
                    details=row['Informations complementaires'],
                    reference=row['Reference'] if row['Reference'] else None,
                    amount=amount,
                    transaction_type=transaction_type,
                    category=row['Categorie'] or 'Uncategorized',
                    subcategory=row['Sous categorie'] if row['Sous categorie'] else None,
                    operation_type=row['Type operation'] if row['Type operation'] else None,
                    bank_source=BankSource.BANXO
                )
                
                transactions.append(transaction)
        
        return transactions
    
    def _parse_date(self, date_str: str):
        """Parse date string in DD/MM/YYYY format."""
        if not date_str or date_str.strip() == '':
            return None
        try:
            return datetime.strptime(date_str, '%d/%m/%Y').date()
        except ValueError:
            return None
    
    def _parse_amount(self, amount_str: str):
        """Parse amount string, handling empty values."""
        if not amount_str or amount_str.strip() == '':
            return None
        try:
            # Remove negative sign if present (we use transaction_type instead)
            cleaned = amount_str.replace(',', '.').replace('-', '')
            return Decimal(cleaned)
        except (ValueError, Exception):
            return None
