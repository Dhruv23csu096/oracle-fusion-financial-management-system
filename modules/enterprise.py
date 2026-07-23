"""
enterprise.py
Handles all database interaction for the Enterprise Structure layer:
Enterprise, Ledgers, Legal Entities, Business Units.
"""

import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

# Load the secret credentials from .env
load_dotenv()

def get_connection():
    """
    Opens a connection to the PostgreSQL database.
    Returns the connection object so other functions can use it.
    """
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    return conn


def get_enterprise():
    """
    Fetches the single Enterprise record.
    Returns it as a dictionary, e.g. {'enterprise_name': 'Meridian Global Holdings', ...}
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM enterprise;")
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result


def get_ledgers():
    """
    Fetches all Ledgers.
    Returns a list of dictionaries, one per ledger.
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM ledgers ORDER BY ledger_id;")
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


def get_legal_entities():
    """
    Fetches all Legal Entities, along with which Ledger each belongs to.
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT le.legal_entity_id, le.entity_name, le.country,
               le.balancing_segment, l.ledger_name, l.functional_currency
        FROM legal_entities le
        JOIN ledgers l ON le.ledger_id = l.ledger_id
        ORDER BY le.legal_entity_id;
    """)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


def get_business_units():
    """
    Fetches all Business Units, along with their Legal Entity name.
    """
    conn = get_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("""
        SELECT bu.business_unit_id, bu.bu_name, bu.bu_function,
               le.entity_name
        FROM business_units bu
        JOIN legal_entities le ON bu.legal_entity_id = le.legal_entity_id
        ORDER BY bu.business_unit_id;
    """)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results


# This block only runs if you run THIS file directly (for quick testing)
if __name__ == "__main__":
    print("=== Enterprise ===")
    print(get_enterprise())

    print("\n=== Ledgers ===")
    for ledger in get_ledgers():
        print(ledger)

    print("\n=== Legal Entities ===")
    for entity in get_legal_entities():
        print(entity)

    print("\n=== Business Units ===")
    for bu in get_business_units():
        print(bu)