-- Transactions table schema

CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    
    -- Dates
    date DATE NOT NULL,
    operation_date DATE,
    value_date DATE,
    
    -- Description
    label TEXT NOT NULL,
    simplified_label TEXT NOT NULL,
    details TEXT,
    reference TEXT,
    
    -- Financial
    amount NUMERIC(12, 2) NOT NULL CHECK (amount >= 0),
    transaction_type VARCHAR(10) NOT NULL CHECK (transaction_type IN ('debit', 'credit')),
    
    -- Categorization
    category VARCHAR(100) NOT NULL DEFAULT 'Uncategorized',
    subcategory VARCHAR(100),
    operation_type VARCHAR(100),
    
    -- Source
    bank_source VARCHAR(20) NOT NULL CHECK (bank_source IN ('banxo', 'boursobank')),
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date DESC);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);
CREATE INDEX IF NOT EXISTS idx_transactions_bank_source ON transactions(bank_source);
CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at DESC);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

DROP TRIGGER IF EXISTS update_transactions_updated_at ON transactions;
CREATE TRIGGER update_transactions_updated_at BEFORE UPDATE ON transactions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
