"""Unified merge logic for customer sources.

This module consolidates the previous merge_all_platforms.py behavior into
importable functions, using auto-discovered data files and project-relative
paths from pipeline.config.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Tuple

from .config import get_paths


def _clean_phone(phone: str | None) -> str:
    if not phone:
        return ""
    digits = re.sub(r"\D", "", str(phone))
    if len(digits) == 10:
        return f"+1{digits}"
    if len(digits) == 11 and digits[0] == "1":
        return f"+{digits}"
    return digits


def _merge_customer(existing: Dict[str, Any], new: Dict[str, Any], source: str) -> Dict[str, Any]:
    if not existing.get("firstName") and new.get("firstName"):
        existing["firstName"] = new["firstName"]
    if not existing.get("lastName") and new.get("lastName"):
        existing["lastName"] = new["lastName"]

    existing["visits"] = max(existing.get("visits", 0), new.get("visits", 0))
    existing["spent"] = max(existing.get("spent", 0.0), new.get("spent", 0.0))

    sources = set(existing.get("sources", []))
    sources.add(source)
    existing["sources"] = list(sources)

    if new.get("lastVisit"):
        if not existing.get("lastVisit") or new["lastVisit"] > existing["lastVisit"]:
            existing["lastVisit"] = new["lastVisit"]
    return existing


@dataclass
class MergeResult:
    stats: Dict[str, Any]
    segments: Dict[str, int]
    customers_count: int
    json_path: str
    csv_path: str


def run_merge() -> MergeResult:
    paths = get_paths()

    stats = {
        "toast_total": 0,
        "toast_valid": 0,
        "resy_total": 0,
        "resy_valid": 0,
        "opentable_total": 0,
        "opentable_valid": 0,
        "duplicates_removed": 0,
        "final_count": 0,
        "with_names": 0,
        "without_names": 0,
        "subscribed": 0,
    }

    unified: Dict[str, Dict[str, Any]] = {}

    # TOAST
    if paths.toast_file and paths.toast_file.exists():
        with paths.toast_file.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                stats["toast_total"] += 1
                email = (row.get("email1", "") or "").lower().strip()
                if not email or "@" not in email:
                    continue
                stats["toast_valid"] += 1
                try:
                    visits = int(row.get("totalVisits", 0) or 0)
                except Exception:
                    visits = 0
                try:
                    spent = float(row.get("lifetimeSpend", 0) or 0)
                except Exception:
                    spent = 0.0
                customer = {
                    "email": email,
                    "firstName": (row.get("firstName", "") or "").strip(),
                    "lastName": (row.get("lastName", "") or "").strip(),
                    "phone": _clean_phone(row.get("phone1", "")),
                    "visits": visits,
                    "spent": spent,
                    "avgSpend": float(row.get("averageSpend", 0) or 0)
                    if str(row.get("averageSpend", "")).replace(".", "").replace("-", "").isdigit()
                    else 0,
                    "lastVisit": row.get("lastVisitDate", ""),
                    "subscribed": row.get("email1MarketingPreference") != "UNSUBSCRIBED",
                    "sources": ["toast"],
                }
                unified[email] = customer

    # RESY
    if paths.resy_file and paths.resy_file.exists():
        with paths.resy_file.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                stats["resy_total"] += 1
                email = (row.get("Email Address", "") or "").lower().strip()
                if not email or "@" not in email:
                    continue
                stats["resy_valid"] += 1

                full_name = (row.get("Full Name", "") or "").strip()
                parts = full_name.split(" ", 1) if full_name else ["", ""]
                first_name = parts[0] if len(parts) > 0 else ""
                last_name = parts[1] if len(parts) > 1 else ""

                customer = {
                    "email": email,
                    "firstName": first_name,
                    "lastName": last_name,
                    "phone": _clean_phone(row.get("Mobile Number", "")),
                    "visits": int(row.get("Visit Count", 0) or 0),
                    "spent": 0.0,
                    "lastVisit": row.get("Last Visit Date", ""),
                    "vip": (row.get("VIP (Yes / No)", "") == "Yes"),
                    "subscribed": row.get("Opted-in to Restaurant Marketing", "") != "No",
                    "tags": row.get("Tags", ""),
                    "sources": ["resy"],
                }
                if email in unified:
                    unified[email] = _merge_customer(unified[email], customer, "resy")
                    stats["duplicates_removed"] += 1
                else:
                    unified[email] = customer

    # OPENTABLE
    if paths.opentable_file and paths.opentable_file.exists():
        with paths.opentable_file.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                stats["opentable_total"] += 1
                email = (row.get("Email", "") or "").lower().strip()
                if not email or "@" not in email:
                    continue
                stats["opentable_valid"] += 1

                guest_name = (row.get("Guest Name", "") or "").strip()
                parts = guest_name.split(" ", 1) if guest_name else ["", ""]
                first_name = parts[0] if len(parts) > 0 else ""
                last_name = parts[1] if len(parts) > 1 else ""

                try:
                    lifetime_spend = float(row.get("Lifetime Spend", 0) or 0)
                except Exception:
                    lifetime_spend = 0.0

                customer = {
                    "email": email,
                    "firstName": first_name,
                    "lastName": last_name,
                    "phone": _clean_phone(row.get("Phone Number", "")),
                    "visits": int(row.get("Completed Visits", 0) or 0),
                    "spent": lifetime_spend,
                    "avgSpend": float(row.get("Lifetime Per Cover Spend", 0) or 0)
                    if str(row.get("Lifetime Per Cover Spend", "")).replace(".", "").isdigit()
                    else 0,
                    "lastVisit": row.get("Recent Visit Date", ""),
                    "firstVisit": row.get("First Visit Date", ""),
                    "subscribed": str(row.get("Marketing Opt-In", "")).lower() == "true",
                    "tags": row.get("Guest Tags", ""),
                    "notes": row.get("General Notes", ""),
                    "sources": ["opentable"],
                }
                if email in unified:
                    unified[email] = _merge_customer(unified[email], customer, "opentable")
                    stats["duplicates_removed"] += 1
                else:
                    unified[email] = customer

    # Tally
    for customer in unified.values():
        if customer.get("firstName") or customer.get("lastName"):
            stats["with_names"] += 1
        else:
            stats["without_names"] += 1
        if customer.get("subscribed", True):
            stats["subscribed"] += 1
    stats["final_count"] = len(unified)

    # Segments
    seg_counts = {"VIP": 0, "Loyal": 0, "Regular": 0, "New": 0, "Occasional": 0, "Unknown": 0}
    for c in unified.values():
        v = c.get("visits", 0)
        s = c.get("spent", 0.0)
        if v >= 50 or s >= 2000:
            seg_counts["VIP"] += 1
        elif v >= 20:
            seg_counts["Loyal"] += 1
        elif v >= 5:
            seg_counts["Regular"] += 1
        elif v <= 2:
            seg_counts["New"] += 1
        elif 2 < v < 5:
            seg_counts["Occasional"] += 1
        else:
            seg_counts["Unknown"] += 1

    # Outputs (keep same filenames for compatibility)
    out_json = "unified_customers_complete.json"
    out_csv = "unified_customers_complete.csv"

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "customers": list(unified.values()),
                "stats": stats,
                "segments": seg_counts,
                "timestamp": datetime.now().isoformat(),
            },
            f,
            indent=2,
            default=str,
        )

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        fields = [
            "email",
            "firstName",
            "lastName",
            "phone",
            "visits",
            "spent",
            "avgSpend",
            "lastVisit",
            "subscribed",
            "sources",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for c in unified.values():
            row = {k: c.get(k, "") for k in fields}
            if isinstance(row.get("sources"), list):
                row["sources"] = ", ".join(row["sources"])  # type: ignore
            writer.writerow(row)

    return MergeResult(
        stats=stats,
        segments=seg_counts,
        customers_count=len(unified),
        json_path=out_json,
        csv_path=out_csv,
    )


def main() -> None:
    # Minimal console output to keep parity with previous script
    print("\n🔄 Merging all customer sources (TOAST/RESY/OpenTable)…")
    res = run_merge()
    print(
        f"   ✅ Done. {res.customers_count:,} unique customers → {res.json_path}, {res.csv_path}"
    )


if __name__ == "__main__":
    main()

