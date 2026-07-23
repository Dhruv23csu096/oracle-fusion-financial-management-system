-- ============================================
-- Oracle Fusion Financial Management System
-- Seed Data
-- ============================================

-- 1. ENTERPRISE (always just one row)
INSERT INTO enterprise (enterprise_name, industry, country, base_currency, financial_year)
VALUES ('Meridian Global Holdings', 'Diversified Holding Company', 'USA', 'USD', 'Jan-Dec');

-- 2. LEDGERS (5 rows — one per country)
INSERT INTO ledgers (enterprise_id, ledger_name, functional_currency, reporting_currency, calendar_type, accounting_method)
VALUES
(1, 'MGH_US_PRIMARY', 'USD', NULL,  'Jan-Dec', 'US Standard Accrual'),
(1, 'MGH_UK_PRIMARY', 'GBP', 'USD', 'Jan-Dec', 'UK Standard Accrual'),
(1, 'MGH_IN_PRIMARY', 'INR', 'USD', 'Apr-Mar', 'India Standard Accrual'),
(1, 'MGH_SG_PRIMARY', 'SGD', 'USD', 'Jan-Dec', 'Singapore Standard Accrual'),
(1, 'MGH_AE_PRIMARY', 'AED', 'USD', 'Jan-Dec', 'UAE Standard Accrual');

-- 3. LEGAL ENTITIES (5 rows — matches ledger_id order above: 1=US, 2=UK, 3=IN, 4=SG, 5=AE)
INSERT INTO legal_entities (ledger_id, entity_name, country, balancing_segment, tax_registration)
VALUES
(1, 'Meridian Global Holdings Inc.', 'USA',       '01', 'US-EIN-0001'),
(2, 'Meridian UK Ltd.',              'UK',        '02', 'UK-VAT-0002'),
(3, 'Meridian India Pvt. Ltd.',      'India',     '03', 'IN-GST-0003'),
(4, 'Meridian Singapore Pte. Ltd.',  'Singapore', '04', 'SG-UEN-0004'),
(5, 'Meridian Trading FZE',          'UAE',       '05', 'AE-TRN-0005');

-- 4. BUSINESS UNITS (7 rows)
INSERT INTO business_units (legal_entity_id, ledger_id, bu_name, bu_function)
VALUES
(1, 1, 'US Corporate BU',            'Corporate/Consolidation'),
(1, 1, 'US Shared Services BU',      'Shared Services'),
(2, 2, 'UK Operations BU',           'Operations'),
(3, 3, 'India Operations BU',        'Operations'),
(3, 3, 'India Shared Services BU',   'Shared Services'),
(4, 4, 'APAC Regional HQ BU',        'Regional HQ'),
(5, 5, 'Middle East Operations BU',  'Operations');

-- 5. CHART OF ACCOUNTS (Natural Account values)
INSERT INTO chart_of_accounts (account_code, account_name, account_type)
VALUES
-- Assets
('1000', 'Cash and Cash Equivalents',        'Asset'),
('1100', 'Accounts Receivable',              'Asset'),
('1200', 'Prepaid Expenses',                 'Asset'),
('1500', 'Fixed Assets - Equipment',         'Asset'),
('1510', 'Accumulated Depreciation - Equipment', 'Asset'),
-- Liabilities
('2000', 'Accounts Payable',                 'Liability'),
('2100', 'Accrued Liabilities',              'Liability'),
('2200', 'Intercompany Payable',             'Liability'),
('2500', 'Taxes Payable',                    'Liability'),
-- Equity
('3000', 'Common Stock',                     'Equity'),
('3900', 'Retained Earnings',                'Equity'),
-- Revenue
('4000', 'Service Revenue',                  'Revenue'),
('4100', 'Intercompany Revenue',             'Revenue'),
-- Expenses
('5000', 'Salaries & Wages Expense',         'Expense'),
('5100', 'Rent Expense',                     'Expense'),
('5200', 'Depreciation Expense',             'Expense'),
('5300', 'Travel Expense',                   'Expense'),
('5400', 'Professional Fees',                'Expense'),
('5500', 'Intercompany Expense',             'Expense'),
('5900', 'Bank Charges',                     'Expense');

-- 6. GL PERIODS — Gregorian ledgers (US, UK, SG, AE), FY2026, all OPEN for now
INSERT INTO gl_periods (ledger_id, period_name, period_number, start_date, end_date, status)
SELECT ledger_id, period_name, period_number, start_date, end_date, 'Open'
FROM (VALUES
  ('Jan-26', 1, '2026-01-01'::date, '2026-01-31'::date),
  ('Feb-26', 2, '2026-02-01'::date, '2026-02-28'::date),
  ('Mar-26', 3, '2026-03-01'::date, '2026-03-31'::date),
  ('Apr-26', 4, '2026-04-01'::date, '2026-04-30'::date),
  ('May-26', 5, '2026-05-01'::date, '2026-05-31'::date),
  ('Jun-26', 6, '2026-06-01'::date, '2026-06-30'::date),
  ('Jul-26', 7, '2026-07-01'::date, '2026-07-31'::date),
  ('Aug-26', 8, '2026-08-01'::date, '2026-08-31'::date),
  ('Sep-26', 9, '2026-09-01'::date, '2026-09-30'::date),
  ('Oct-26', 10, '2026-10-01'::date, '2026-10-31'::date),
  ('Nov-26', 11, '2026-11-01'::date, '2026-11-30'::date),
  ('Dec-26', 12, '2026-12-01'::date, '2026-12-31'::date)
) AS periods(period_name, period_number, start_date, end_date)
CROSS JOIN (SELECT ledger_id FROM ledgers WHERE ledger_name IN
  ('MGH_US_PRIMARY','MGH_UK_PRIMARY','MGH_SG_PRIMARY','MGH_AE_PRIMARY')) AS gregorian_ledgers;

-- 7. GL PERIODS — India ledger only (Apr-Mar fiscal year)
INSERT INTO gl_periods (ledger_id, period_name, period_number, start_date, end_date, status)
SELECT ledger_id, period_name, period_number, start_date, end_date, 'Open'
FROM (VALUES
  ('Apr-26', 1, '2026-04-01'::date, '2026-04-30'::date),
  ('May-26', 2, '2026-05-01'::date, '2026-05-31'::date),
  ('Jun-26', 3, '2026-06-01'::date, '2026-06-30'::date),
  ('Jul-26', 4, '2026-07-01'::date, '2026-07-31'::date),
  ('Aug-26', 5, '2026-08-01'::date, '2026-08-31'::date),
  ('Sep-26', 6, '2026-09-01'::date, '2026-09-30'::date),
  ('Oct-26', 7, '2026-10-01'::date, '2026-10-31'::date),
  ('Nov-26', 8, '2026-11-01'::date, '2026-11-30'::date),
  ('Dec-26', 9, '2026-12-01'::date, '2026-12-31'::date),
  ('Jan-27', 10, '2027-01-01'::date, '2027-01-31'::date),
  ('Feb-27', 11, '2027-02-01'::date, '2027-02-28'::date),
  ('Mar-27', 12, '2027-03-01'::date, '2027-03-31'::date)
) AS periods(period_name, period_number, start_date, end_date)
CROSS JOIN (SELECT ledger_id FROM ledgers WHERE ledger_name = 'MGH_IN_PRIMARY') AS india_ledger;