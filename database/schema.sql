-- ============================================
-- Oracle Fusion Financial Management System
-- Database Schema (PostgreSQL)
-- ============================================

DROP TABLE IF EXISTS gl_journal_lines CASCADE;
DROP TABLE IF EXISTS gl_journals CASCADE;
DROP TABLE IF EXISTS gl_periods CASCADE;
DROP TABLE IF EXISTS chart_of_accounts CASCADE;
DROP TABLE IF EXISTS business_units CASCADE;
DROP TABLE IF EXISTS legal_entities CASCADE;
DROP TABLE IF EXISTS ledgers CASCADE;
DROP TABLE IF EXISTS enterprise CASCADE;

-- 1. ENTERPRISE (top level)
CREATE TABLE enterprise (
    enterprise_id SERIAL PRIMARY KEY,
    enterprise_name VARCHAR(150) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,       -- HQ country
    base_currency VARCHAR(10) NOT NULL,  -- consolidation currency (USD)
    financial_year VARCHAR(20) NOT NULL, -- e.g. 'Jan-Dec'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. LEDGERS (the "4 Cs" live here)
CREATE TABLE ledgers (
    ledger_id SERIAL PRIMARY KEY,
    enterprise_id INT REFERENCES enterprise(enterprise_id),
    ledger_name VARCHAR(50) NOT NULL UNIQUE,      -- e.g. MGH_US_PRIMARY
    functional_currency VARCHAR(10) NOT NULL,     -- USD, GBP, INR, SGD, AED
    reporting_currency VARCHAR(10),                -- USD for non-US ledgers
    calendar_type VARCHAR(50) NOT NULL,            -- 'Jan-Dec' or 'Apr-Mar'
    accounting_method VARCHAR(100) NOT NULL,       -- e.g. 'Standard Accrual'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. LEGAL ENTITIES
CREATE TABLE legal_entities (
    legal_entity_id SERIAL PRIMARY KEY,
    ledger_id INT REFERENCES ledgers(ledger_id),
    entity_name VARCHAR(150) NOT NULL,
    country VARCHAR(100) NOT NULL,
    balancing_segment VARCHAR(5) NOT NULL UNIQUE,  -- '01', '02', '03', '04', '05'
    tax_registration VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. BUSINESS UNITS
CREATE TABLE business_units (
    business_unit_id SERIAL PRIMARY KEY,
    legal_entity_id INT REFERENCES legal_entities(legal_entity_id),
    ledger_id INT REFERENCES ledgers(ledger_id),
    bu_name VARCHAR(150) NOT NULL,
    bu_function VARCHAR(100),  -- e.g. 'Operations', 'Shared Services', 'Regional HQ'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. CHART OF ACCOUNTS (Natural Account segment values)
CREATE TABLE chart_of_accounts (
    account_id SERIAL PRIMARY KEY,
    account_code VARCHAR(10) NOT NULL UNIQUE,  -- e.g. '5100'
    account_name VARCHAR(150) NOT NULL,
    account_type VARCHAR(20) NOT NULL CHECK (account_type IN
        ('Asset','Liability','Equity','Revenue','Expense')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. GL PERIODS (Calendar)
CREATE TABLE gl_periods (
    period_id SERIAL PRIMARY KEY,
    ledger_id INT REFERENCES ledgers(ledger_id),
    period_name VARCHAR(20) NOT NULL,   -- e.g. 'Jan-26'
    period_number INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Never Opened'
        CHECK (status IN ('Never Opened','Open','Closed','Permanently Closed')),
    UNIQUE(ledger_id, period_name)
);

-- 7. GL JOURNALS (header)
CREATE TABLE gl_journals (
    journal_id SERIAL PRIMARY KEY,
    ledger_id INT REFERENCES ledgers(ledger_id),
    business_unit_id INT REFERENCES business_units(business_unit_id),
    period_id INT REFERENCES gl_periods(period_id),
    journal_source VARCHAR(50) NOT NULL,    -- 'Payables','Receivables','Manual', etc.
    journal_category VARCHAR(50) NOT NULL,  -- 'Invoices','Payments','Accruals', etc.
    journal_date DATE NOT NULL,
    description VARCHAR(255),
    status VARCHAR(20) NOT NULL DEFAULT 'Draft'
        CHECK (status IN ('Draft','Validated','Posted','Reversed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. GL JOURNAL LINES (the actual debit/credit lines)
CREATE TABLE gl_journal_lines (
    line_id SERIAL PRIMARY KEY,
    journal_id INT REFERENCES gl_journals(journal_id) ON DELETE CASCADE,
    legal_entity_id INT REFERENCES legal_entities(legal_entity_id),
    account_id INT REFERENCES chart_of_accounts(account_id),
    cost_center VARCHAR(10) NOT NULL,
    sub_account VARCHAR(10) DEFAULT '000',
    intercompany_segment VARCHAR(10) DEFAULT '00',
    debit_amount NUMERIC(15,2) DEFAULT 0,
    credit_amount NUMERIC(15,2) DEFAULT 0,
    line_description VARCHAR(255)
);