"""Unit tests for Banxo CSV parser."""
import pytest
from datetime import date
from decimal import Decimal
from pathlib import Path
import tempfile

from src.infrastructure.parsers.banxo_parser import BanxoParser
from src.domain.transaction import TransactionType, BankSource


def test_banxo_parser_debit_transaction():
    """Test parsing a debit transaction from Banxo CSV."""
    csv_content = """Date de comptabilisation;Libelle simplifie;Libelle operation;Reference;Informations complementaires;Type operation;Categorie;Sous categorie;Debit;Credit;Date operation;Date de valeur;Pointage operation
01/10/2024;RESTAURANT;CB RESTAURANT FACT 290924;;;Carte bancaire;Alimentation;Restaurant;-15.00;;29/09/2024;01/10/2024;0"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        f.write(csv_content)
        temp_path = Path(f.name)
    
    try:
        parser = BanxoParser()
        transactions = parser.parse(temp_path)
        
        assert len(transactions) == 1
        
        txn = transactions[0]
        assert txn.date == date(2024, 10, 1)
        assert txn.operation_date == date(2024, 9, 29)
        assert txn.simplified_label == "RESTAURANT"
        assert txn.label == "CB RESTAURANT FACT 290924"
        assert txn.amount == Decimal("15.00")
        assert txn.transaction_type == TransactionType.DEBIT
        assert txn.category == "Alimentation"
        assert txn.subcategory == "Restaurant"
        assert txn.bank_source == BankSource.BANXO
    
    finally:
        temp_path.unlink()


def test_banxo_parser_credit_transaction():
    """Test parsing a credit transaction from Banxo CSV."""
    csv_content = """Date de comptabilisation;Libelle simplifie;Libelle operation;Reference;Informations complementaires;Type operation;Categorie;Sous categorie;Debit;Credit;Date operation;Date de valeur;Pointage operation
15/01/2024;SALARY;VIREMENT SALAIRE;;;Virement;Revenus;Salaire;;2500.00;15/01/2024;15/01/2024;0"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        f.write(csv_content)
        temp_path = Path(f.name)
    
    try:
        parser = BanxoParser()
        transactions = parser.parse(temp_path)
        
        assert len(transactions) == 1
        
        txn = transactions[0]
        assert txn.amount == Decimal("2500.00")
        assert txn.transaction_type == TransactionType.CREDIT
        assert txn.category == "Revenus"
    
    finally:
        temp_path.unlink()


def test_banxo_parser_multiple_transactions():
    """Test parsing multiple transactions."""
    csv_content = """Date de comptabilisation;Libelle simplifie;Libelle operation;Reference;Informations complementaires;Type operation;Categorie;Sous categorie;Debit;Credit;Date operation;Date de valeur;Pointage operation
01/10/2024;SHOP1;CB SHOP1;;;Carte bancaire;Shopping;Shop;-10.00;;01/10/2024;01/10/2024;0
02/10/2024;SHOP2;CB SHOP2;;;Carte bancaire;Shopping;Shop;-20.00;;02/10/2024;02/10/2024;0
03/10/2024;INCOME;VIREMENT;;;Virement;Revenus;Autre;;100.00;03/10/2024;03/10/2024;0"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        f.write(csv_content)
        temp_path = Path(f.name)
    
    try:
        parser = BanxoParser()
        transactions = parser.parse(temp_path)
        
        assert len(transactions) == 3
        assert transactions[0].amount == Decimal("10.00")
        assert transactions[1].amount == Decimal("20.00")
        assert transactions[2].amount == Decimal("100.00")
    
    finally:
        temp_path.unlink()


def test_banxo_parser_empty_category():
    """Test handling of empty category."""
    csv_content = """Date de comptabilisation;Libelle simplifie;Libelle operation;Reference;Informations complementaires;Type operation;Categorie;Sous categorie;Debit;Credit;Date operation;Date de valeur;Pointage operation
01/10/2024;TEST;CB TEST;;;Carte bancaire;;;-10.00;;01/10/2024;01/10/2024;0"""
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
        f.write(csv_content)
        temp_path = Path(f.name)
    
    try:
        parser = BanxoParser()
        transactions = parser.parse(temp_path)
        
        assert len(transactions) == 1
        assert transactions[0].category == "Uncategorized"
    
    finally:
        temp_path.unlink()
