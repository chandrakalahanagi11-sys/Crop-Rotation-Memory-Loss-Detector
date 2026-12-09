import pandas as pd


LEGUMES = {"groundnut", "soybean", "gram", "chickpea", "pulses", "pea", "lentil", "beans"}
CEREALS = {"rice", "wheat", "maize", "corn", "millet", "sorghum", "barley"}


def build_crop_summary(records):
    if not records:
        return pd.DataFrame(columns=["Year", "Crop Records"])
    df = pd.DataFrame(records)
    return (
        df.groupby("year").size().reset_index(name="Crop Records")
        .rename(columns={"year": "Year"})
        .sort_values("Year")
    )


def recommend_next_crop(records):
    if not records:
        return "Add crop records to receive a basic rotation suggestion."
    ordered = sorted(records, key=lambda r: (r["year"], r["season"]))
    last_crop = ordered[-1]["crop_name"].strip()
    last_normalized = last_crop.casefold()

    if last_normalized in CEREALS:
        return (
            f"After {last_crop}, consider reviewing a suitable legume such as "
            "groundnut, chickpea or soybean with local agricultural guidance."
        )
    if last_normalized in LEGUMES:
        return (
            f"After {last_crop}, a suitable cereal such as wheat, rice or maize "
            "may be worth evaluating for the next rotation."
        )
    if len(ordered) >= 2 and ordered[-2]["crop_name"].strip().casefold() == last_normalized:
        return (
            f"{last_crop} appears in consecutive recorded entries. Review whether "
            "a different crop family would be suitable for the next season."
        )
    return (
        f"Review the crop family used after {last_crop}; consider alternating "
        "crop families and consult local soil and climate recommendations."
    )
