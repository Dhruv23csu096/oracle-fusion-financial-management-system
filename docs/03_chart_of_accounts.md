# Chart of Accounts (COA)

## Introduction

A Chart of Accounts (COA) is a structured list of all financial accounts used by an organization to record business transactions. It is the backbone of the General Ledger (GL) and forms the basis of all financial reporting.

Every transaction recorded in the ERP system is posted to an account in the Chart of Accounts.

---

# Why is the Chart of Accounts Important?

The Chart of Accounts helps organizations:

- Record financial transactions accurately.
- Classify income, expenses, assets, and liabilities.
- Generate financial reports.
- Maintain accounting consistency.
- Support auditing and financial analysis.

Without a Chart of Accounts, journal entries cannot be recorded.

---

# Main Account Types

## 1. Assets

Assets are resources owned by the company that provide future economic benefits.

Examples:

- Cash
- Bank Account
- Accounts Receivable
- Inventory
- Computers
- Furniture
- Buildings

**Normal Balance:** Debit

---

## 2. Liabilities

Liabilities are obligations or debts that the company must pay.

Examples:

- Accounts Payable
- Bank Loan
- Salary Payable
- GST Payable
- Taxes Payable

**Normal Balance:** Credit

---

## 3. Equity

Equity represents the owner's share in the business after deducting liabilities from assets.

Formula:

Assets = Liabilities + Equity

Examples:

- Owner's Capital
- Retained Earnings
- Share Capital

**Normal Balance:** Credit

---

## 4. Revenue

Revenue is the income earned from normal business activities.

Examples:

- Software Sales
- Subscription Revenue
- Consulting Income
- Service Income

**Normal Balance:** Credit

---

## 5. Expenses

Expenses are costs incurred to operate the business.

Examples:

- Salary Expense
- Rent Expense
- Electricity Expense
- Internet Expense
- Marketing Expense

**Normal Balance:** Debit

---

# Standard Chart of Accounts

| Account Code | Account Name | Account Type |
|--------------|--------------|--------------|
|1000|Assets|Header|
|1100|Cash|Asset|
|1200|Bank|Asset|
|1300|Accounts Receivable|Asset|
|1400|Inventory|Asset|
|2000|Liabilities|Header|
|2100|Accounts Payable|Liability|
|2200|Bank Loan|Liability|
|3000|Equity|Header|
|3100|Owner's Capital|Equity|
|3200|Retained Earnings|Equity|
|4000|Revenue|Header|
|4100|Software Sales|Revenue|
|4200|Consulting Income|Revenue|
|5000|Expenses|Header|
|5100|Salary Expense|Expense|
|5200|Rent Expense|Expense|
|5300|Electricity Expense|Expense|
|5400|Internet Expense|Expense|

---

# Account Hierarchy

```
1000 Assets
│
├──1100 Cash
├──1200 Bank
├──1300 Accounts Receivable
└──1400 Inventory

2000 Liabilities
│
├──2100 Accounts Payable
└──2200 Bank Loan

3000 Equity
│
├──3100 Owner's Capital
└──3200 Retained Earnings

4000 Revenue
│
├──4100 Software Sales
└──4200 Consulting Income

5000 Expenses
│
├──5100 Salary Expense
├──5200 Rent Expense
├──5300 Electricity Expense
└──5400 Internet Expense
```

---

# Oracle Fusion Chart of Accounts

In Oracle Fusion, the Chart of Accounts is created using **segments**. A segment represents one part of an account number.

Example:

```
Company - Department - Account - Cost Center
```

Example Account:

```
01-100-5100-001
```

Where:

- Company = 01
- Department = 100
- Account = 5100 (Salary Expense)
- Cost Center = 001

This structure allows large organizations to track financial data by company, department, and business unit.

---

# Business Example

Suppose FinFusion Technologies pays ₹50,000 as employee salary.

Journal Entry:

| Account | Debit | Credit |
|---------|------:|-------:|
|Salary Expense|50,000| |
|Bank| |50,000|

The transaction increases Salary Expense and decreases the Bank balance.

---

# Best Practices

- Use a logical numbering system.
- Keep account names clear and consistent.
- Avoid duplicate accounts.
- Group accounts by category.
- Review and update the COA periodically.

---

# Summary

The Chart of Accounts is the foundation of the General Ledger. It organizes financial data into meaningful categories, enabling accurate transaction recording and reliable financial reporting. A well-designed COA makes accounting simpler, improves reporting, and supports business decision-making.
S