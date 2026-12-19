"""Demo smartphone recommender with editable catalog upload support."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


DATA_PATH = Path(__file__).parent / "data" / "phones.csv"
REQUIRED_COLUMNS = {
    "model", "brand", "price", "os", "ram_gb", "storage_gb",
    "camera_mp", "battery_mah", "rating",
}


st.set_page_config(page_title="Smartphone Finder", page_icon="📱", layout="wide")


@st.cache_data
def load_demo_catalog() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def validate_catalog(frame: pd.DataFrame) -> tuple[pd.DataFrame | None, str | None]:
    """Validate and normalize the user supplied or bundled catalog."""
    frame = frame.copy()
    frame.columns = [str(column).strip().lower() for column in frame.columns]
    missing = sorted(REQUIRED_COLUMNS - set(frame.columns))
    if missing:
        return None, "Missing required columns: " + ", ".join(missing)

    numeric_columns = ["price", "ram_gb", "storage_gb", "camera_mp", "battery_mah", "rating"]
    for column in numeric_columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["model"] = frame["model"].fillna("").astype(str).str.strip()
    frame["brand"] = frame["brand"].fillna("").astype(str).str.strip()
    frame["os"] = frame["os"].fillna("").astype(str).str.strip()
    frame = frame.dropna(subset=numeric_columns)
    frame = frame[(frame["model"] != "") & (frame["price"] > 0)]
    frame = frame[frame["rating"].between(0, 5)]
    if frame.empty:
        return None, "The catalog has no valid phone rows. Check the values and try again."
    return frame, None


def recommend(
    catalog: pd.DataFrame,
    budget: float,
    usage: str,
    operating_system: str,
    minimum_ram: int,
    minimum_storage: int,
    limit: int = 5,
) -> tuple[pd.DataFrame, bool]:
    """Rank phones by fit for the selected budget and usage priorities."""
    candidates = catalog.copy()
    candidates = candidates[candidates["price"] <= budget]
    if operating_system != "Any":
        candidates = candidates[candidates["os"].str.casefold() == operating_system.casefold()]
    candidates = candidates[
        (candidates["ram_gb"] >= minimum_ram)
        & (candidates["storage_gb"] >= minimum_storage)
    ]
    if candidates.empty:
        return candidates, False

    # Values are normalized within the eligible catalog so scores remain comparable.
    def normalized(series: pd.Series) -> pd.Series:
        spread = series.max() - series.min()
        if spread == 0:
            return pd.Series(1.0, index=series.index)
        return (series - series.min()) / spread

    weights = {
        "Everyday": {"value": 0.36, "camera": 0.18, "battery": 0.22, "performance": 0.14, "rating": 0.10},
        "Photography": {"value": 0.16, "camera": 0.48, "battery": 0.10, "performance": 0.12, "rating": 0.14},
        "Gaming": {"value": 0.16, "camera": 0.06, "battery": 0.22, "performance": 0.44, "rating": 0.12},
        "Battery life": {"value": 0.16, "camera": 0.06, "battery": 0.48, "performance": 0.16, "rating": 0.14},
    }[usage]
    value = 1 - normalized(candidates["price"])
    camera = normalized(candidates["camera_mp"])
    battery = normalized(candidates["battery_mah"])
    performance = (normalized(candidates["ram_gb"]) + normalized(candidates["storage_gb"])) / 2
    rating = candidates["rating"] / 5
    candidates["match_score"] = 100 * sum(
        component * weights[name]
        for name, component in {
            "value": value,
            "camera": camera,
            "battery": battery,
            "performance": performance,
            "rating": rating,
        }.items()
    )
    return candidates.sort_values(["match_score", "rating"], ascending=False).head(limit), True


st.title("Smartphone Finder")
st.write("Compare phones by budget and the features you care about most.")
st.info(
    "The bundled catalog contains fictional sample entries for demonstrating the recommender. "
    "Upload a current, verified catalog to get recommendations for real devices."
)

with st.sidebar:
    st.header("Your preferences")
    uploaded_catalog = st.file_uploader("Optional: upload a phone catalog CSV", type=["csv"])
    st.caption("Required columns: model, brand, price, os, ram_gb, storage_gb, camera_mp, battery_mah, rating")

catalog_source = uploaded_catalog if uploaded_catalog is not None else None
try:
    raw_catalog = pd.read_csv(catalog_source) if catalog_source else load_demo_catalog()
except (OSError, pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"Could not read the phone catalog: {error}")
    st.stop()

catalog, catalog_error = validate_catalog(raw_catalog)
if catalog_error:
    st.error(catalog_error)
    st.stop()

min_price = int(catalog["price"].min())
max_price = int(catalog["price"].max())
default_budget = min(max_price, max(min_price, int(max_price * 0.65)))
available_os = sorted(catalog["os"].unique().tolist())

with st.sidebar:
    budget = st.slider("Maximum budget", min_value=min_price, max_value=max_price, value=default_budget, step=500)
    usage = st.selectbox("Main use", ["Everyday", "Photography", "Gaming", "Battery life"])
    operating_system = st.selectbox("Operating system", ["Any", *available_os])
    minimum_ram = st.selectbox("Minimum RAM", [4, 6, 8, 12], index=0)
    minimum_storage = st.selectbox("Minimum storage", [64, 128, 256, 512], index=0)
    result_count = st.slider("Number of recommendations", min_value=1, max_value=10, value=5)

results, has_results = recommend(
    catalog, budget, usage, operating_system, minimum_ram, minimum_storage, result_count
)

st.subheader("Recommended phones")
if not has_results:
    st.warning("No phones match every filter. Increase your budget or lower the minimum RAM or storage.")
else:
    for _, phone in results.iterrows():
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.markdown(f"### {phone['brand']} {phone['model']}")
                st.caption(f"{phone['os']} · Match score {phone['match_score']:.0f}/100")
                st.write(
                    f"RAM: {phone['ram_gb']:g} GB · Storage: {phone['storage_gb']:g} GB · "
                    f"Camera: {phone['camera_mp']:g} MP · Battery: {phone['battery_mah']:g} mAh"
                )
            with right:
                st.metric("Price", f"{phone['price']:,.0f}")
                st.metric("Catalog rating", f"{phone['rating']:.1f}/5")

with st.expander("How recommendations are ranked"):
    st.write(
        "Phones are first filtered by budget, operating system, RAM, and storage. "
        "Eligible phones are then scored using normalized price, camera resolution, battery capacity, "
        "memory, and catalog rating. The feature weights change with your selected main use. "
        "Scores are relative to the current catalog and are not benchmark results."
    )
