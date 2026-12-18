#!/usr/bin/env python3
"""Import supported Fitdays data into PULSE using the Supabase service role.

The script imports dated measurements and any explicitly returned composition
fields. Fitdays aggregate statistics are stored as separate snapshots; missing
composition fields remain NULL and are never inferred from aggregate statistics.
"""
from __future__ import annotations
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

BASE = os.environ.get("SUPABASE_URL", "").rstrip("/")
KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
USER_ID = os.environ.get("PULSE_USER_ID", "")
SOURCE = "fitdays"


def rest(path: str, payload=None, method="GET", prefer=None):
    url = BASE + "/rest/v1/" + path
    data = None if payload is None else json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
    headers = {
        "apikey": KEY,
        "Authorization": "Bearer " + KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:3000]
        raise RuntimeError(f"Supabase REST {exc.code} for {path}: {detail}") from exc


def unwrap_mcp(value):
    """Decode MCP content[0].text JSON; return the first decoded JSON value."""
    if isinstance(value, dict):
        for block in value.get("content", []) if isinstance(value.get("content"), list) else []:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                txt = block["text"].strip()
                if txt.startswith(("{", "[")):
                    try:
                        return json.loads(txt)
                    except json.JSONDecodeError:
                        pass
    return value


def num(value, integer=False):
    if value is None or value == "":
        return None
    try:
        d = Decimal(str(value))
        if not d.is_finite():
            return None
        return int(d) if integer else float(d)
    except (InvalidOperation, ValueError, TypeError):
        return None


def iso_timestamp(record):
    value = record.get("measured_at")
    if isinstance(value, str) and value.strip():
        # Preserve the source instant; normalize naive ISO values to UTC.
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    unix = record.get("measured_at_unix")
    if unix not in (None, ""):
        return datetime.fromtimestamp(float(unix), timezone.utc).isoformat()
    raise ValueError("A weight record had no recognized measured_at timestamp")


def parse_result(results, name):
    if name not in results:
        return None
    val = unwrap_mcp(results[name])
    if isinstance(val, dict) and val.get("diagnostic_error"):
        raise RuntimeError(f"Fitdays {name} failed: {val['diagnostic_error']}")
    return val


def records_from_history(history, latest):
    records = []
    if isinstance(history, dict):
        arr = history.get("measurements")
        if isinstance(arr, list):
            records.extend(x for x in arr if isinstance(x, dict))
    if not records and isinstance(latest, dict) and latest.get("data_id"):
        records.append(latest)
    # Deduplicate within the response by Fitdays data ID.
    unique = {}
    for r in records:
        key = r.get("data_id") or r.get("dataId") or r.get("app_data_id") or r.get("appDataId")
        if key not in (None, ""):
            unique[str(key)] = r
    return list(unique.values())


def summary_row(summary, captured_at, raw):
    stats = summary.get("stats") if isinstance(summary, dict) else None
    if not isinstance(stats, dict):
        raise ValueError("Fitdays summary did not contain the expected stats object; refusing to guess its shape")
    mapping = {
        "bmi": "bmi",
        "body_fat_pct": "body_fat_pct",
        "body_water_pct": "body_water_pct",
        "muscle_pct": "muscle_pct",
        "weight_kg": "weight_kg",
    }
    row = {"user_id": USER_ID, "source": SOURCE, "captured_at": captured_at, "raw_payload": raw}
    found = 0
    for source_key, dest in mapping.items():
        stat = stats.get(source_key)
        if not isinstance(stat, dict):
            continue
        for metric in ("avg", "count", "min", "max"):
            val = num(stat.get(metric), integer=(metric == "count"))
            row[f"{dest}_{metric}"] = val
            if val is not None:
                found += 1
    if not found:
        raise ValueError("Fitdays summary stats contained no numeric avg/count/min/max values; refusing to write an empty snapshot")
    return row


def main():
    for name, value in (("SUPABASE_URL", BASE), ("SUPABASE_SERVICE_ROLE_KEY", KEY), ("PULSE_USER_ID", USER_ID)):
        if not value.strip():
            raise RuntimeError(f"Missing required environment variable {name}")

    with open(os.environ["FITDAYS_IMPORT_JSON"], "r", encoding="utf-8") as f:
        payload = json.load(f)
    results = payload.get("results")
    if not isinstance(results, dict):
        raise ValueError("Diagnostic payload is missing results object")

    captured_at = datetime.now(timezone.utc).isoformat()
    # Keep the original response in the private staging table for traceability.
    staged = rest("fitdays_sync_staging", {"payload": payload}, "POST", "return=representation")
    staging_id = staged[0]["id"] if isinstance(staged, list) and staged else None

    history = parse_result(results, "get_weight_history")
    latest = parse_result(results, "get_latest_weight")
    records = records_from_history(history, latest)
    detail = parse_result(results, "get_body_composition_detail")
    detail_measurement = detail.get("measurement") if isinstance(detail, dict) else None
    detail_composition = detail.get("composition") if isinstance(detail, dict) else None
    detail_key = None
    if isinstance(detail_measurement, dict):
        detail_key = detail_measurement.get("data_id") or detail_measurement.get("dataId")
    if not records:
        raise ValueError("No dated Fitdays weight records with stable data IDs were returned")

    weight_rows = []
    for record in records:
        record_key = record.get("data_id") or record.get("dataId") or record.get("app_data_id") or record.get("appDataId")
        weight = num(record.get("weight_kg"))
        if record_key in (None, "") or weight is None:
            raise ValueError("A returned weight record lacked a stable ID or numeric weight_kg; no partial import performed")
        row = {
            "user_id": USER_ID,
            "source": SOURCE,
            "source_record_key": str(record_key),
            "measured_at": iso_timestamp(record),
            "weight_kg": weight,
            "raw_payload": record,
        }
        # Import only explicitly named values returned on the dated record.
        # The detail endpoint may be absent or may return composition=null.
        optional_columns = (
            "bmi", "body_fat_pct", "muscle_mass_kg", "skeletal_muscle_pct",
            "body_water_pct", "protein_pct", "bone_mass_kg", "bmr_kcal",
            "body_age_years", "heart_rate_bpm", "impedance_ohms",
        )
        composition_for_record = {}
        if detail_key is not None and str(detail_key) == str(record_key) and isinstance(detail_composition, dict):
            composition_for_record = detail_composition
        for column in optional_columns:
            value = record.get(column)
            if value is None:
                value = composition_for_record.get(column)
            if value is not None:
                row[column] = num(value)
        if composition_for_record:
            row["raw_payload"] = {"measurement": record, "composition_detail": detail}
        weight_rows.append(row)

    # Upsert on the migration's declared unique key: safe to rerun.
    weight_result = rest(
        "body_composition_measurements?on_conflict=user_id,source,source_record_key",
        weight_rows, "POST", "resolution=merge-duplicates,return=representation"
    )

    summary = parse_result(results, "get_body_composition_summary")
    summary_result = None
    if isinstance(summary, dict) and isinstance(summary.get("stats"), dict):
        row = summary_row(summary, captured_at, summary)
        summary_result = rest(
            "fitdays_body_composition_summaries?on_conflict=user_id,source,captured_at",
            row, "POST", "resolution=merge-duplicates,return=representation"
        )
    else:
        print("WARNING: no usable composition summary returned; dated weights were imported without a summary snapshot.")

    if staging_id:
        patch = urllib.parse.urlencode({"id": f"eq.{staging_id}"})
        rest("fitdays_sync_staging?" + patch,
             {"processed_at": captured_at,
              "processing_notes": f"Imported {len(weight_rows)} weight record(s); summary snapshot: {'yes' if summary_result else 'no'}."},
             "PATCH", "return=minimal")

    inserted_count = len(weight_result) if isinstance(weight_result, list) else len(weight_rows)
    summary_count = len(summary_result) if isinstance(summary_result, list) else (1 if summary_result else 0)
    print(f"Fitdays import successful. Weight records upserted: {inserted_count}. Aggregate summary snapshots created: {summary_count}. Staging row: {staging_id or 'stored'}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
