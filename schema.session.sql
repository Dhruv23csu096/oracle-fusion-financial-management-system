CREATE TABLE enterprise (

    enterprise_id SERIAL PRIMARY KEY,

    company_name VARCHAR(150) NOT NULL,

    industry VARCHAR(100) NOT NULL,

    country VARCHAR(100) NOT NULL,

    base_currency VARCHAR(10) NOT NULL,

    financial_year VARCHAR(20) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);
