import pandas as pd
import streamlit as st

from database import (
    init_db, add_field, get_fields, add_crop_record, get_crop_records,
    get_confirmations, save_farmer_confirmation, dashboard_stats,
)
from detection import detect_missing_years, analyse_rotation
from confirmation import CONFIRMATION_REASONS
from analytics import build_crop_summary, recommend_next_crop
from ml_recommender import train_and_recommend

st.set_page_config(
    page_title="Crop Rotation Memory Loss Detector",
    page_icon="🌱",
    layout="wide",
)

st.markdown("""
<style>
    .main .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    .project-subtitle {color: #64748b; margin-top: -0.6rem;}
    div[data-testid="stMetric"] {
        background: #f4f8f2; border: 1px solid #e2eadf;
        padding: 14px 16px; border-radius: 12px;
    }
    .section-note {color: #64748b; font-size: 0.92rem;}
</style>
""", unsafe_allow_html=True)

init_db()

st.title("🌱 Crop Rotation Memory Loss Detector")
st.markdown(
    '<p class="project-subtitle">A smart application to maintain crop history '
    'and identify missing agricultural records.</p>',
    unsafe_allow_html=True,
)

fields = get_fields()
records = get_crop_records()
confirmations = get_confirmations()
gaps = detect_missing_years(fields, records, confirmations)

stats = dashboard_stats(fields, records, gaps)
m1, m2, m3 = st.columns(3)
m1.metric("Total Fields", stats["total_fields"])
m2.metric("Crop Records", stats["crop_records"])
m3.metric("Missing Records", stats["missing_records"])

st.divider()
st.subheader("🚨 Crop History Gap Detection")

if not gaps:
    st.success("No missing years detected in recorded intervals.")
else:
    unresolved = [g for g in gaps if not g["reason"]]
    explained = len(gaps) - len(unresolved)
    if unresolved:
        st.warning(
            f"{len(unresolved)} missing crop-history year(s) need an explanation. "
            f"{explained} gap(s) already have a saved farmer response."
        )
    else:
        st.info("All detected gaps have a saved farmer explanation.")

    for gap in gaps:
        label = (
            f'{gap["farmer_name"]} | {gap["field_name"]} | '
            f'Missing Year: {gap["missing_year"]}'
        )
        with st.expander(label, expanded=not bool(gap["reason"])):
            if gap["reason"]:
                st.info(f'Farmer response: {gap["reason"]}')
            else:
                st.write("Why is this crop history missing?")
            field_id = gap["field_id"]
            year = gap["missing_year"]
            existing_reason = gap["reason"]
            default_index = (
                CONFIRMATION_REASONS.index(existing_reason)
                if existing_reason in CONFIRMATION_REASONS else 0
            )
            with st.form(f"confirmation_{field_id}_{year}"):
                reason = st.selectbox(
                    "Farmer's response",
                    CONFIRMATION_REASONS,
                    index=default_index,
                    key=f"reason_{field_id}_{year}",
                )
                submitted = st.form_submit_button("Save Farmer Response")
                if submitted:
                    save_farmer_confirmation(field_id, year, reason)
                    st.success("Farmer response saved successfully!")
                    st.rerun()

tabs = st.tabs(["Register Field", "Add Crop History", "View Crop History", "Rotation Analysis"])

with tabs[0]:
    st.subheader("👨‍🌾 Farmer and Field Registration")
    with st.form("field_form", clear_on_submit=True):
        farmer_name = st.text_input("Farmer Name", placeholder="Enter farmer name")
        field_name = st.text_input("Field Name", placeholder="e.g. Field A")
        submitted = st.form_submit_button("Register Field")
        if submitted:
            if not farmer_name.strip() or not field_name.strip():
                st.error("Please enter both farmer and field names.")
            else:
                try:
                    add_field(farmer_name.strip(), field_name.strip())
                    st.success("Field registered successfully!")
                    st.rerun()
                except ValueError as exc:
                    st.warning(str(exc))

with tabs[1]:
    st.subheader("🌾 Enter Crop Cultivation Details")
    fields = get_fields()
    if not fields:
        st.info("Please register a farmer and field before adding crop history.")
    else:
        field_options = {
            f'{f["farmer_name"]} - {f["field_name"]} (ID: {f["field_id"]})': f["field_id"]
            for f in fields
        }
        with st.form("crop_form", clear_on_submit=True):
            selected_label = st.selectbox("Select Field", list(field_options.keys()))
            year = st.number_input("Year", min_value=1900, max_value=2100, value=2026, step=1)
            season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid", "Other"])
            crop_name = st.text_input("Crop Name", placeholder="e.g. rice, wheat, groundnut")
            save_crop = st.form_submit_button("Save Crop Record")
            if save_crop:
                if not crop_name.strip():
                    st.error("Please enter a crop name.")
                else:
                    try:
                        add_crop_record(
                            field_options[selected_label], int(year), season, crop_name.strip()
                        )
                        st.success("Crop record saved successfully!")
                        st.rerun()
                    except ValueError as exc:
                        st.warning(str(exc))

with tabs[2]:
    st.subheader("📚 Stored Crop History")
    records = get_crop_records()
    if records:
        df = pd.DataFrame(records)
        df = df[["farmer_name", "field_name", "year", "season", "crop_name"]]
        df.columns = ["Farmer", "Field", "Year", "Season", "Crop"]
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download Crop History (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="crop_history.csv",
            mime="text/csv",
        )
    else:
        st.info("No crop records yet. Add crop history to see it here.")

with tabs[3]:
    st.subheader("📊 Crop Rotation Analysis")
    records = get_crop_records()
    if not records:
        st.info("Add at least two crop records to view rotation analysis.")
    else:
        fields = get_fields()
        field_map = {
            f'{f["farmer_name"]} - {f["field_name"]} (ID: {f["field_id"]})': f["field_id"]
            for f in fields
        }
        selected = st.selectbox("Choose a field for analysis", list(field_map.keys()))
        field_id = field_map[selected]
        field_records = [r for r in records if r["field_id"] == field_id]
        ordered = sorted(field_records, key=lambda r: (r["year"], r["season"]))
        if ordered:
            analysis = analyse_rotation(ordered)
            if analysis["repeated_crops"]:
                st.warning("Repeated crop detected in consecutive recorded entries: " +
                           ", ".join(analysis["repeated_crops"]))
            else:
                st.success("No consecutive repeated crop detected in the available records.")

            suggestion = recommend_next_crop(ordered)
            st.markdown("**Simple rotation suggestion**")
            st.info(suggestion)
            st.caption(
                "Educational prototype only: suggestions are rule-based examples, "
                "not agronomic advice. Actual crop choices depend on soil, climate, "
                "water, local practice and expert guidance."
            )

            chart_df = build_crop_summary(ordered)
            if not chart_df.empty:
                st.markdown("**Number of recorded crop entries by year**")
                st.bar_chart(chart_df.set_index("Year"))
            st.markdown("**Records used in this analysis**")
            st.dataframe(
                pd.DataFrame(ordered)[["year", "season", "crop_name"]]
                .rename(columns={"year": "Year", "season": "Season", "crop_name": "Crop"}),
                use_container_width=True,
                hide_index=True,
            )
# MACHINE LEARNING CROP RECOMMENDATION
st.header("🤖 ML-Based Next Crop Recommendation")

st.write(
    "This experimental Decision Tree model learns crop sequences "
    "from the recorded field history."
)

if st.button("Train Model & Recommend Next Crop"):
    try:
        result = train_and_recommend(records)

        if result["trained"]:
            st.success(f"Recommended next crop: {result['prediction']}")
            st.info(f"Training samples: {result['training_samples']}")
            st.caption(result["note"])
        else:
            st.warning(result["message"])

    except Exception as e:
        st.error(f"Recommendation error: {e}")

st.divider()
st.caption("Crop Rotation Memory Loss Detector | RMIPR Project")
