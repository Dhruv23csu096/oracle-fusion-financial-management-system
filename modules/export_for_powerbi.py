"""
export_for_powerbi.py
Exports clean CSV files from the database for Power BI to consume.
Run this any time you want to refresh the Power BI dashboard's data.
"""

import pandas as pd
import os

import enterprise
import general_ledger as gl
import ai_analytics

OUTPUT_DIR = "../data/powerbi_export"


def export_all():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Trial Balance for ALL ledgers combined (with ledger name added)
    print("Exporting Trial Balance...")
    all_ledgers = enterprise.get_ledgers()
    tb_frames = []
    for ledger in all_ledgers:
        tb = gl.generate_trial_balance(ledger['ledger_id'])
        df = pd.DataFrame(tb)
        if not df.empty:
            df['ledger_name'] = ledger['ledger_name']
            df['functional_currency'] = ledger['functional_currency']
            tb_frames.append(df)
    trial_balance_all = pd.concat(tb_frames, ignore_index=True)
    trial_balance_all.to_csv(f"{OUTPUT_DIR}/trial_balance.csv", index=False)
    print(f"  -> {len(trial_balance_all)} rows")

    # 2. Anomaly Detection results
    print("Exporting Anomaly Detection results...")
    anomalies = ai_analytics.detect_anomalies()
    anomalies.to_csv(f"{OUTPUT_DIR}/anomaly_detection.csv", index=False)
    print(f"  -> {len(anomalies)} rows")

    # 3. Cash Flow Forecast
    print("Exporting Cash Flow Forecast...")
    forecast, trend_slope = ai_analytics.forecast_cash_flow(months_ahead=2)
    forecast.to_csv(f"{OUTPUT_DIR}/cash_flow_forecast.csv", index=False)
    print(f"  -> {len(forecast)} rows")

    # 4. Enterprise Structure reference tables
    print("Exporting Enterprise Structure...")
    pd.DataFrame(enterprise.get_ledgers()).to_csv(f"{OUTPUT_DIR}/ledgers.csv", index=False)
    pd.DataFrame(enterprise.get_legal_entities()).to_csv(f"{OUTPUT_DIR}/legal_entities.csv", index=False)
    pd.DataFrame(enterprise.get_business_units()).to_csv(f"{OUTPUT_DIR}/business_units.csv", index=False)

    print(f"\n✅ All files exported to: {OUTPUT_DIR}/")


if __name__ == "__main__":
    export_all()