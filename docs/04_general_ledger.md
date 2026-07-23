# General Ledger (GL)

## Introduction

The General Ledger (GL) is the central repository of an organization's financial data. It records all financial transactions and serves as the foundation for preparing financial statements such as the Trial Balance, Balance Sheet, and Profit & Loss Statement.

In Oracle Fusion Financials, every accounting transaction from different modules is ultimately posted to the General Ledger.

---

# Why is General Ledger Important?

The General Ledger helps organizations to:

- Record all financial transactions.
- Maintain accurate account balances.
- Generate financial reports.
- Support auditing and compliance.
- Provide a complete financial history.

Without a General Ledger, a company cannot accurately track its financial position.

---

# Components of General Ledger

### 1. Chart of Accounts (COA)

A list of all accounts used to classify financial transactions.

Example:

- Cash
- Bank
- Accounts Payable
- Salary Expense
- Sales Revenue

---

### 2. Journal Entries

Every business transaction is first recorded as a journal entry.

Example:

Salary Paid ₹50,000

Debit : Salary Expense ₹50,000

Credit : Bank ₹50,000

---

### 3. Posting

Posting transfers journal entries to the General Ledger after validation.

Before posting:
- Journal is in Draft.

After posting:
- Account balances are updated.

---

### 4. Trial Balance

A report generated from the General Ledger showing the closing balance of every account.

Total Debit = Total Credit

---

# General Ledger Workflow

```
Business Transaction
        │
        ▼
Journal Entry
        │
        ▼
Validation
        │
        ▼
Posting
        │
        ▼
General Ledger
        │
        ▼
Trial Balance
        │
        ▼
Financial Statements
```

---

# Oracle Fusion General Ledger

Oracle Fusion General Ledger provides:

- Multi-company accounting
- Multi-currency support
- Financial reporting
- Journal approval workflows
- Period management
- Budget control

---

# Our Project Implementation

In this project, the General Ledger module will:

- Create journal entries.
- Validate debit and credit amounts.
- Post transactions.
- Update account balances.
- Generate Trial Balance.
- Prepare financial reports.

---

# Summary

The General Ledger is the heart of an accounting system. Every financial transaction passes through it, making it the primary source of financial reporting and analysis.