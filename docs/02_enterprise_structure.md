# Enterprise Structure

## Introduction

Enterprise Structure is the foundation of Oracle Fusion Financials. Before recording any financial transactions, an organization must define how its business is structured within the ERP system. It determines where transactions are recorded, who owns them, and how financial reports are generated.

---

# Why is Enterprise Structure Important?

Enterprise Structure helps to:

- Organize business operations.
- Separate legal and financial responsibilities.
- Generate accurate financial reports.
- Support multiple business units and currencies.
- Ensure compliance with accounting standards.

Without an Enterprise Structure, Oracle Fusion cannot process financial transactions.

---

# Components of Enterprise Structure

## 1. Enterprise

An Enterprise is the highest-level organization in Oracle Fusion. It represents the complete company or organization.

### Example

**Enterprise:** FinFusion Technologies Pvt. Ltd.

---

## 2. Legal Entity

A Legal Entity is a company recognized by the government for legal and tax purposes. It owns assets, incurs liabilities, and files taxes.

### Example

**Legal Entity:** FinFusion India Pvt. Ltd.

---

## 3. Business Unit

A Business Unit manages day-to-day business operations. Different business units can represent different departments, regions, or divisions.

### Example

- Sales
- Finance
- Human Resources
- IT

---

## 4. Ledger

A Ledger stores all accounting transactions for a business. Every journal entry is posted to a ledger.

A Ledger is defined by:

- Chart of Accounts
- Accounting Calendar
- Currency
- Accounting Method

### Example

Ledger Name: India Primary Ledger

Currency: INR

Calendar: April – March

---

## 5. Currency

Currency is the monetary unit used for financial transactions.

### Example

Primary Currency: INR

Other Supported Currencies:

- USD
- EUR
- GBP

---

## 6. Accounting Calendar

The Accounting Calendar defines the financial year and accounting periods.

Example:

Financial Year:

April 2026 – March 2027

Monthly Accounting Periods:

- April
- May
- June
- ...
- March

---

# Enterprise Structure Relationship

```
Enterprise
      │
      ▼
Legal Entity
      │
      ▼
Business Unit
      │
      ▼
Ledger
      │
 ┌────┴────┐
 ▼         ▼
Currency  Calendar
```

---

# Business Example

Suppose FinFusion Technologies sells ERP software.

- The company is the Enterprise.
- The registered company is the Legal Entity.
- Finance, Sales, and HR are Business Units.
- All accounting entries are stored in the India Primary Ledger.
- Transactions are recorded in INR using the April–March financial year.

---

# Oracle Fusion Implementation

In Oracle Fusion, Enterprise Structure is configured before implementing the General Ledger. Once the Enterprise, Legal Entity, Business Unit, Ledger, Currency, and Calendar are created, the organization can configure the Chart of Accounts and start recording financial transactions.

---

# Summary

Enterprise Structure is the backbone of Oracle Fusion Financials. It defines how an organization is represented inside the ERP system and provides the foundation for all accounting and financial processes.