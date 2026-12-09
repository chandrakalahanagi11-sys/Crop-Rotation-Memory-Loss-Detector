"""
Experimental Decision Tree recommender using existing project fields only:
previous crop + previous season -> next recorded crop.
Not validated agronomic advice; no soil/weather data is stored by the current app.
"""
from collections import Counter
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline


def _ordered(records):
    return sorted(records, key=lambda r: (int(r["year"]), str(r.get("season", ""))))


def build_training_rows(records):
    by_field = {}
    for row in records:
        by_field.setdefault(row["field_id"], []).append(row)
    rows = []
    for field_records in by_field.values():
        sequence = _ordered(field_records)
        for previous, following in zip(sequence, sequence[1:]):
            rows.append({
                "previous_crop": str(previous["crop_name"]).strip().casefold(),
                "previous_season": str(previous.get("season", "Unknown")).strip(),
                "next_crop": str(following["crop_name"]).strip(),
            })
    return rows


def train_and_recommend(records):
    rows = build_training_rows(records)
    labels = [r["next_crop"].casefold() for r in rows]
    if len(rows) < 6:
        return {"trained": False, "training_samples": len(rows),
                "message": f"Only {len(rows)} crop-history transitions found. At least 6 are needed for this experimental demo. Add more real crop records."}
    if len(set(labels)) < 2:
        return {"trained": False, "training_samples": len(rows),
                "message": "The recorded history has only one next-crop class. More varied real crop sequences are needed."}

    X = pd.DataFrame([{"previous_crop": r["previous_crop"],
                       "previous_season": r["previous_season"]} for r in rows])
    y = labels
    model = Pipeline([
        ("encode", ColumnTransformer([(
            "categorical", OneHotEncoder(handle_unknown="ignore"),
            ["previous_crop", "previous_season"]
        )])),
        ("tree", DecisionTreeClassifier(max_depth=3, min_samples_leaf=2, random_state=42))
    ])
    model.fit(X, y)

    latest = _ordered(records)
    if not latest:
        return {"trained": False, "training_samples": len(rows), "message": "No crop records available."}
    last = latest[-1]
    prediction = model.predict(pd.DataFrame([{
        "previous_crop": str(last["crop_name"]).strip().casefold(),
        "previous_season": str(last.get("season", "Unknown")).strip()
    }]))[0]
    return {
        "trained": True,
        "prediction": prediction.title(),
        "training_samples": len(rows),
        "classes": len(set(labels)),
        "note": "Experimental prediction learned from recorded crop sequences; not validated agronomic advice."
    }
