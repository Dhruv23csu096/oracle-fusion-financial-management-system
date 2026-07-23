# System Architecture

## Introduction

System Architecture defines how different components of the application interact with each other. It provides a clear structure for data flow, business logic, and user interaction.

Our project follows a layered architecture inspired by enterprise ERP systems.

---

# Architecture Diagram

```
                 User
                   │
                   ▼
          Streamlit Application
                   │
                   ▼
           Business Logic Layer
                   │
        ┌──────────┼──────────┐
        ▼          ▼          ▼
 Enterprise     General     Reports
                Ledger
                   │
                   ▼
             PostgreSQL Database
                   │
                   ▼
             AI Analytics Module
```

---

# Architecture Layers

## 1. Presentation Layer

Built using Streamlit.

Responsibilities:

- User Login
- Dashboard
- Journal Entry
- Reports
- Charts

---

## 2. Business Logic Layer

Handles all accounting rules.

Responsibilities:

- Validate Journal Entries
- Post Journals
- Generate Reports
- Manage Accounts

---

## 3. Database Layer

Stores all project data.

Tables include:

- Enterprise
- Accounts
- Journal Header
- Journal Lines
- Reports

---

## 4. AI Layer

Provides intelligent financial analysis.

Features:

- Journal Anomaly Detection
- Cash Flow Forecasting
- Financial Insights

---

# Data Flow

```
User
 ↓
Streamlit UI
 ↓
Python Services
 ↓
Database
 ↓
Reports
 ↓
Dashboard
```

---

# Summary

This layered architecture separates the user interface, business logic, and database, making the application modular, scalable, and easy to maintain.