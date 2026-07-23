"""
general_ledger.py
The core GL Engine: creates journals, validates them (debit=credit,
open period), posts them, and generates a Trial Balance.
"""
import os
from datetime import datetime
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def create_journal(ledger_id, business_unit_id, period_id, journal_source,
                    journal_category, journal_date, description, lines):
    """
    Creates a journal (header + lines) in 'Draft' status.
    'lines' is a list of dicts, each with:
        legal_entity_id, account_id, cost_center, sub_account,
        intercompany_segment, debit_amount, credit_amount, line_description
    Returns the new journal_id.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO gl_journals
            (ledger_id, business_unit_id, period_id, journal_source,
             journal_category, journal_date, description, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'Draft')
        RETURNING journal_id;
    """, (ledger_id, business_unit_id, period_id, journal_source,
          journal_category, journal_date, description))

    journal_id = cursor.fetchone()[0]

    for line in lines:
        cursor.execute("""
            INSERT INTO gl_journal_lines
                (journal_id, legal_entity_id, account_id, cost_center,
                 sub_account, intercompany_segment, debit_amount,
                 credit_amount, line_description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s);
        """, (journal_id, line['legal_entity_id'], line['account_id'],
              line['cost_center'], line.get('sub_account', '000'),
              line.get('intercompany_segment', '00'),
              line.get('debit_amount', 0), line.get('credit_amount', 0),
              line.get('line_description', '')))

    conn.commit()
    cursor.close()
    conn.close()
    return journal_id


def validate_journal(journal_id):
    """
    Checks a journal against real accounting rules:
    1. Total debits must equal total credits
    2. The period must be 'Open'
    Returns (is_valid: bool, message: str)
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # Rule 1: Debits = Credits
    cursor.execute("""
        SELECT COALESCE(SUM(debit_amount), 0) AS total_debit,
               COALESCE(SUM(credit_amount), 0) AS total_credit
        FROM gl_journal_lines
        WHERE journal_id = %s;
    """, (journal_id,))
    totals = cursor.fetchone()

    if totals['total_debit'] != totals['total_credit']:
        cursor.close()
        conn.close()
        return False, f"Out of balance: Debit {totals['total_debit']} != Credit {totals['total_credit']}"

    # Rule 2: Period must be Open
    cursor.execute("""
        SELECT p.status
        FROM gl_journals j
        JOIN gl_periods p ON j.period_id = p.period_id
        WHERE j.journal_id = %s;
    """, (journal_id,))
    period = cursor.fetchone()

    cursor.close()
    conn.close()

    if period['status'] != 'Open':
        return False, f"Period is '{period['status']}', not Open. Cannot post."

    return True, "Journal is valid and ready to post."


def post_journal(journal_id):
    """
    Validates a journal, and if valid, changes its status to 'Posted'.
    Returns (success: bool, message: str)
    """
    is_valid, message = validate_journal(journal_id)

    if not is_valid:
        return False, message

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE gl_journals
        SET status = 'Posted'
        WHERE journal_id = %s;
    """, (journal_id,))
    conn.commit()
    cursor.close()
    conn.close()

    return True, f"Journal {journal_id} posted successfully."


def generate_trial_balance(ledger_id):
    """
    Generates a Trial Balance for a given ledger: sums all POSTED
    journal lines, grouped by account.
    Returns a list of dicts: account_code, account_name, account_type,
    total_debit, total_credit, balance
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    cursor.execute("""
        SELECT
            coa.account_code,
            coa.account_name,
            coa.account_type,
            COALESCE(SUM(jl.debit_amount), 0) AS total_debit,
            COALESCE(SUM(jl.credit_amount), 0) AS total_credit,
            COALESCE(SUM(jl.debit_amount) - SUM(jl.credit_amount), 0) AS balance
        FROM gl_journal_lines jl
        JOIN gl_journals j ON jl.journal_id = j.journal_id
        JOIN chart_of_accounts coa ON jl.account_id = coa.account_id
        WHERE j.ledger_id = %s AND j.status = 'Posted'
        GROUP BY coa.account_code, coa.account_name, coa.account_type
        ORDER BY coa.account_code;
    """, (ledger_id,))

    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


# Quick manual test
if __name__ == "__main__":
    import enterprise

    ledgers = enterprise.get_ledgers()
    india_ledger = next(l for l in ledgers if l['ledger_name'] == 'MGH_IN_PRIMARY')
    ledger_id = india_ledger['ledger_id']

    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT period_id FROM gl_periods WHERE ledger_id=%s AND status='Open' ORDER BY period_number LIMIT 1;", (ledger_id,))
    period_id = cur.fetchone()['period_id']

    cur.execute("SELECT business_unit_id FROM business_units WHERE ledger_id=%s LIMIT 1;", (ledger_id,))
    bu_id = cur.fetchone()['business_unit_id']

    cur.execute("SELECT legal_entity_id FROM legal_entities WHERE ledger_id=%s;", (ledger_id,))
    le_id = cur.fetchone()['legal_entity_id']

    cur.execute("SELECT account_id FROM chart_of_accounts WHERE account_code='5100';")
    rent_account_id = cur.fetchone()['account_id']

    cur.execute("SELECT account_id FROM chart_of_accounts WHERE account_code='1000';")
    cash_account_id = cur.fetchone()['account_id']
    cur.close()
    conn.close()

    print("=== Creating a test journal: India pays rent ===")
    journal_id = create_journal(
        ledger_id=ledger_id,
        business_unit_id=bu_id,
        period_id=period_id,
        journal_source='Manual',
        journal_category='Accruals',
        journal_date=datetime(2026, 4, 15),
        description='April rent payment - India',
        lines=[
            {'legal_entity_id': le_id, 'account_id': rent_account_id,
             'cost_center': '300', 'debit_amount': 500, 'credit_amount': 0,
             'line_description': 'Rent expense'},
            {'legal_entity_id': le_id, 'account_id': cash_account_id,
             'cost_center': '300', 'debit_amount': 0, 'credit_amount': 500,
             'line_description': 'Cash payment'},
        ]
    )
    print(f"Created journal_id: {journal_id}")

    print("\n=== Validating ===")
    print(validate_journal(journal_id))

    print("\n=== Posting ===")
    print(post_journal(journal_id))

    print("\n=== Trial Balance (India) ===")
    for row in generate_trial_balance(ledger_id):
        print(row)