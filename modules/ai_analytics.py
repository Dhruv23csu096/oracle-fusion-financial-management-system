"""
ai_analytics.py
Applies machine learning to posted GL transactions:
1. Anomaly Detection - flags unusual journal entries
2. Cash Flow Forecasting - predicts future cash position (added in Day 8)
"""

import pandas as pd
from psycopg2.extras import RealDictCursor
from sklearn.ensemble import IsolationForest

import general_ledger as gl


def get_all_posted_lines():
    """
    Pulls every posted journal line across all ledgers into one clean
    pandas DataFrame, with account and ledger details joined in.
    """
    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT
            jl.line_id,
            j.journal_id,
            j.journal_date,
            j.journal_source,
            j.journal_category,
            j.description,
            jl.line_description,
            l.ledger_name,
            coa.account_code,
            coa.account_name,
            coa.account_type,
            jl.debit_amount,
            jl.credit_amount
        FROM gl_journal_lines jl
        JOIN gl_journals j ON jl.journal_id = j.journal_id
        JOIN ledgers l ON j.ledger_id = l.ledger_id
        JOIN chart_of_accounts coa ON jl.account_id = coa.account_id
        WHERE j.status = 'Posted'
        ORDER BY j.journal_date;
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    df = pd.DataFrame(rows)
    df['debit_amount'] = df['debit_amount'].astype(float)
    df['credit_amount'] = df['credit_amount'].astype(float)
    return df


def inject_test_anomalies():
    """
    Creates a few deliberately unusual transactions so we have known
    anomalies to verify the detection model actually catches.
    Only run this ONCE - running it again creates duplicates.
    """
    import enterprise
    from datetime import date

    ledgers = enterprise.get_ledgers()
    us_ledger = next(l for l in ledgers if l['ledger_name'] == 'MGH_US_PRIMARY')
    ledger_id = us_ledger['ledger_id']

    conn = gl.get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    cursor.execute("SELECT period_id FROM gl_periods WHERE ledger_id=%s AND status='Open' ORDER BY period_number LIMIT 1;", (ledger_id,))
    period_id = cursor.fetchone()['period_id']

    cursor.execute("SELECT business_unit_id FROM business_units WHERE ledger_id=%s LIMIT 1;", (ledger_id,))
    bu_id = cursor.fetchone()['business_unit_id']

    cursor.execute("SELECT legal_entity_id FROM legal_entities WHERE ledger_id=%s;", (ledger_id,))
    le_id = cursor.fetchone()['legal_entity_id']

    cursor.execute("SELECT account_id FROM chart_of_accounts WHERE account_code='5300';")
    travel_account_id = cursor.fetchone()['account_id']

    cursor.execute("SELECT account_id FROM chart_of_accounts WHERE account_code='1000';")
    cash_account_id = cursor.fetchone()['account_id']
    cursor.close()
    conn.close()

    journal_id_1 = gl.create_journal(
        ledger_id=ledger_id, business_unit_id=bu_id, period_id=period_id,
        journal_source='Payables', journal_category='Payments',
        journal_date=date(2026, 2, 15),
        description='SUSPICIOUS - Unusually large travel expense - MGH_US_PRIMARY',
        lines=[
            {'legal_entity_id': le_id, 'account_id': travel_account_id,
             'cost_center': '300', 'debit_amount': 25000, 'credit_amount': 0,
             'line_description': 'Unusually large travel expense'},
            {'legal_entity_id': le_id, 'account_id': cash_account_id,
             'cost_center': '300', 'debit_amount': 0, 'credit_amount': 25000,
             'line_description': 'Cash payment'},
        ]
    )
    gl.post_journal(journal_id_1)

    journal_id_2 = gl.create_journal(
        ledger_id=ledger_id, business_unit_id=bu_id, period_id=period_id,
        journal_source='Payables', journal_category='Payments',
        journal_date=date(2026, 3, 10),
        description='SUSPICIOUS - Unusually tiny travel expense - MGH_US_PRIMARY',
        lines=[
            {'legal_entity_id': le_id, 'account_id': travel_account_id,
             'cost_center': '300', 'debit_amount': 1.11, 'credit_amount': 0,
             'line_description': 'Unusually tiny travel expense'},
            {'legal_entity_id': le_id, 'account_id': cash_account_id,
             'cost_center': '300', 'debit_amount': 0, 'credit_amount': 1.11,
             'line_description': 'Cash payment'},
        ]
    )
    gl.post_journal(journal_id_2)

    print(f"Injected 2 test anomalies: journal_id {journal_id_1} ($25,000) and journal_id {journal_id_2} ($1.11)")


def detect_anomalies():
    """
    Flags transactions using Median Absolute Deviation (MAD), grouped by
    BOTH account AND journal_category - since one account (like Cash) can
    be used by many different transaction types with very different
    natural amounts, and mixing them together produces false positives.
    """
    df = get_all_posted_lines()
    df['amount'] = df['debit_amount'] - df['credit_amount']

    df['is_anomaly'] = 'Normal'
    df['robust_z_score'] = 0.0

    # Group by account_code AND journal_category together
    grouped = df.groupby(['account_code', 'journal_category'])

    for (account_code, category), subset in grouped:
        if len(subset) < 5:
            continue

        median_amt = subset['amount'].median()
        mad = (subset['amount'] - median_amt).abs().median()

        if mad == 0:
            continue

        robust_z = 0.6745 * (subset['amount'] - median_amt) / mad
        df.loc[subset.index, 'robust_z_score'] = robust_z
        df.loc[subset.index, 'is_anomaly'] = robust_z.apply(
            lambda z: 'Flagged' if abs(z) > 2.5 else 'Normal'
        )

    return df

if __name__ == "__main__":
    print("=== Running Anomaly Detection ===")
    results = detect_anomalies()

    flagged = results[results['is_anomaly'] == 'Flagged']
    print(f"\nTotal transactions analyzed: {len(results)}")
    print(f"Flagged as anomalies: {len(flagged)}")
    print("\n=== Flagged Transactions ===")
    print(flagged[['journal_date', 'description', 'account_name', 'amount', 'ledger_name']].to_string(index=False))