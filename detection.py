def detect_missing_years(fields, crop_records, confirmations):
    """
    Detect calendar years with no crop record between a field's earliest
    and latest recorded year. A farmer confirmation explains a gap but
    does not erase the historical gap from the report.
    """
    records_by_field = {}
    for record in crop_records:
        records_by_field.setdefault(record["field_id"], set()).add(int(record["year"]))

    reasons = {
        (item["field_id"], int(item["missing_year"])): item["reason"]
        for item in confirmations
    }

    gaps = []
    for field in fields:
        field_id = field["field_id"]
        years = sorted(records_by_field.get(field_id, set()))
        if len(years) < 2:
            continue
        for missing_year in range(years[0] + 1, years[-1]):
            if missing_year not in years:
                gaps.append({
                    "field_id": field_id,
                    "farmer_name": field["farmer_name"],
                    "field_name": field["field_name"],
                    "missing_year": missing_year,
                    "reason": reasons.get((field_id, missing_year)),
                })
    return gaps


def analyse_rotation(records):
    ordered = sorted(records, key=lambda r: (r["year"], r["season"]))
    repeated = []
    for previous, current in zip(ordered, ordered[1:]):
        if previous["crop_name"].strip().casefold() == current["crop_name"].strip().casefold():
            crop = current["crop_name"].strip()
            if crop not in repeated:
                repeated.append(crop)
    return {"repeated_crops": repeated}
