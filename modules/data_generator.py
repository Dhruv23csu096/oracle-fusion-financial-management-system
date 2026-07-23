"""
data_generator.py
Automatically generates realistic GL transactions across all 5 ledgers,
simulating what real subledgers (AP/AR/Payroll) would normally feed
into GL automatically.
"""

import random
from psycopg2.extras import RealDictCursor

import enterprise
import general_ledger as gl


def get_accounts_lookup():
    """Returns a dict: {account_code: account_id} for quick lookup."""
    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT account_id, account_code FROM chart_of_accounts;")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return {row['account_code']: row['account_id'] for row in rows}


def get_periods_for_ledger(ledger_id, limit=6):
    """Returns the first N Open periods for a ledger, ordered by period_number."""
    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT period_id, period_number, start_date
        FROM gl_periods
        WHERE ledger_id = %s AND status = 'Open'
        ORDER BY period_number
        LIMIT %s;
    """, (ledger_id, limit))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_business_units_for_ledger(ledger_id):
    """Returns a list of business_unit_ids that belong to this ledger."""
    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT business_unit_id FROM business_units WHERE ledger_id = %s;", (ledger_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [row['business_unit_id'] for row in rows]


def get_legal_entity_for_ledger(ledger_id):
    """Returns the single legal_entity_id that belongs to this ledger."""
    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT legal_entity_id FROM legal_entities WHERE ledger_id = %s;", (ledger_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row['legal_entity_id']


# Transaction templates: (description, debit_account_code, credit_account_code,
#                          min_amount, max_amount, journal_source, journal_category)
TRANSACTION_TEMPLATES = [
    ("Monthly rent payment",         '5100', '1000', 300, 800,   'Payables', 'Payments'),
    ("Monthly salaries",             '5000', '1000', 2000, 8000, 'Payables', 'Payments'),
    ("Service revenue received",     '1000', '4000', 1000, 5000, 'Receivables', 'Receipts'),
    ("Professional fees invoice",    '5400', '2000', 200, 1500,  'Payables', 'Invoices'),
    ("Monthly depreciation run",     '5200', '1510', 100, 400,   'Fixed Assets', 'Depreciation'),
    ("Travel expense",               '5300', '1000', 100, 600,   'Payables', 'Payments'),
    ("Bank charges",                 '5900', '1000', 10, 50,     'Cash Management', 'Adjustments'),
]

# Special case: non-US entities pay HQ a management fee each month
INTERCOMPANY_TEMPLATE = ("Intercompany management fee", '5500', '2200', 500, 2000, 'Manual', 'Accruals')


def generate_transactions_for_ledger(ledger_id, ledger_name, accounts, is_hq=False):
    """Generates and posts transactions for one ledger across its first 6 open periods."""
    periods = get_periods_for_ledger(ledger_id, limit=6)
    business_units = get_business_units_for_ledger(ledger_id)
    legal_entity_id = get_legal_entity_for_ledger(ledger_id)

    created_count = 0
    posted_count = 0
    failed_count = 0

    for period in periods:
        # Pick 2-4 random regular transactions per period
        num_transactions = random.randint(2, 4)
        chosen_templates = random.sample(TRANSACTION_TEMPLATES, num_transactions)

        for template in chosen_templates:
            desc, debit_code, credit_code, min_amt, max_amt, source, category = template
            amount = round(random.uniform(min_amt, max_amt), 2)
            bu_id = random.choice(business_units)

            journal_id = gl.create_journal(
                ledger_id=ledger_id,
                business_unit_id=bu_id,
                period_id=period['period_id'],
                journal_source=source,
                journal_category=category,
                journal_date=period['start_date'],
                description=f"{desc} - {ledger_name}",
                lines=[
                    {'legal_entity_id': legal_entity_id, 'account_id': accounts[debit_code],
                     'cost_center': '300', 'debit_amount': amount, 'credit_amount': 0,
                     'line_description': desc},
                    {'legal_entity_id': legal_entity_id, 'account_id': accounts[credit_code],
                     'cost_center': '300', 'debit_amount': 0, 'credit_amount': amount,
                     'line_description': desc},
                ]
            )
            created_count += 1

            success, message = gl.post_journal(journal_id)
            if success:
                posted_count += 1
            else:
                failed_count += 1
                print(f"  FAILED to post journal {journal_id}: {message}")

        # Non-US entities pay an intercompany management fee to HQ each period
        if not is_hq:
            desc, debit_code, credit_code, min_amt, max_amt, source, category = INTERCOMPANY_TEMPLATE
            amount = round(random.uniform(min_amt, max_amt), 2)
            bu_id = random.choice(business_units)

            journal_id = gl.create_journal(
                ledger_id=ledger_id,
                business_unit_id=bu_id,
                period_id=period['period_id'],
                journal_source=source,
                journal_category=category,
                journal_date=period['start_date'],
                description=f"{desc} - {ledger_name}",
                lines=[
                    {'legal_entity_id': legal_entity_id, 'account_id': accounts[debit_code],
                     'cost_center': '900', 'intercompany_segment': '01',
                     'debit_amount': amount, 'credit_amount': 0, 'line_description': desc},
                    {'legal_entity_id': legal_entity_id, 'account_id': accounts[credit_code],
                     'cost_center': '900', 'intercompany_segment': '01',
                     'debit_amount': 0, 'credit_amount': amount, 'line_description': desc},
                ]
            )
            created_count += 1
            success, message = gl.post_journal(journal_id)
            if success:
                posted_count += 1
            else:
                failed_count += 1

    return created_count, posted_count, failed_count


def run_full_generation():
    print("=== Starting Data Generation ===\n")

    accounts = get_accounts_lookup()
    ledgers = enterprise.get_ledgers()

    grand_total_created = 0
    grand_total_posted = 0

    for ledger in ledgers:
        is_hq = (ledger['ledger_name'] == 'MGH_US_PRIMARY')
        print(f"Generating transactions for {ledger['ledger_name']}...")

        created, posted, failed = generate_transactions_for_ledger(
            ledger['ledger_id'], ledger['ledger_name'], accounts, is_hq=is_hq
        )

        print(f"  -> Created: {created}, Posted: {posted}, Failed: {failed}\n")
        grand_total_created += created
        grand_total_posted += posted

    print("=== Data Generation Complete ===")
    print(f"Total journals created: {grand_total_created}")
    print(f"Total journals posted:  {grand_total_posted}")


if __name__ == "__main__":
    run_full_generation()