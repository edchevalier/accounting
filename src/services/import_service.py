"""Import service - Handle CSV imports and normalization."""
from enum import Enum
from pathlib import Path
from typing import List

from src.domain.repositories import TransactionRepository
from src.domain.transaction import Transaction
from src.infrastructure.parsers.banxo_parser import BanxoParser
from src.infrastructure.parsers.base import CSVParser
from src.infrastructure.parsers.boursobank_parser import BoursobankParser


class BankType(Enum):
    """Supported bank types."""
    BANXO = "banxo"
    BOURSOBANK = "boursobank"


class ImportService:
    """Service for importing CSV files from different banks."""
    
    def __init__(self, repository: TransactionRepository):
        self.repository = repository
        self.parsers = {
            BankType.BANXO: BanxoParser(),
            BankType.BOURSOBANK: BoursobankParser()
        }
    
    def import_csv(self, file_path: Path, bank_type: BankType) -> List[Transaction]:
        """
        Import CSV file from specified bank.
        
        Args:
            file_path: Path to CSV file
            bank_type: Type of bank (Banxo or Boursobank)
        
        Returns:
            List of imported transactions with IDs
        """
        parser = self.parsers.get(bank_type)
        if not parser:
            raise ValueError(f"Unsupported bank type: {bank_type}")
        
        # Parse CSV
        transactions = parser.parse(file_path)
        
        # Save to database
        saved_transactions = self.repository.save_many(transactions)
        
        return saved_transactions
    
    def get_parser(self, bank_type: BankType) -> CSVParser:
        """Get parser for specific bank type."""
        parser = self.parsers.get(bank_type)
        if not parser:
            raise ValueError(f"No parser available for bank type: {bank_type}")
        return parser
    
    def detect_bank_type(self, file_path: Path) -> BankType:
        """
        Detect bank type from file path or content.
        
        Simple heuristic: check if 'banxo' or 'bourso' in path.
        """
        path_str = str(file_path).lower()
        
        if 'banxo' in path_str:
            return BankType.BANXO
        elif 'bourso' in path_str:
            return BankType.BOURSOBANK
        
        # Default to Banxo if unclear
        return BankType.BANXO
