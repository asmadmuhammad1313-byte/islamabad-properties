from __future__ import annotations

import pandas as pd
import streamlit as st
from sklearn.metrics import accuracy_score, precision_score, recall_score


st.set_page_config(
    page_title="Islamabad Property Portal",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .stApp { background: #f5f7fb; }
      .block-container { padding-top: 2rem; padding-bottom: 3rem; }
      .hero {
        padding: 1.6rem 1.8rem; border-radius: 18px; margin-bottom: 1.25rem;
        color: white; background: linear-gradient(115deg, #123a66, #1c78a5 68%, #38a6a0);
      }
      .hero h1 { margin: 0 0 .35rem 0; font-size: 2.15rem; }
      .hero p { margin: 0; opacity: .92; font-size: 1rem; }
      div[data-testid="stMetric"] {
        background: white; border: 1px solid #e6ebf2; padding: 1rem 1.15rem;
        border-radius: 14px; box-shadow: 0 2px 8px rgba(27, 47, 75, .04);
      }
    </style>
    <div class="hero">
      <h1>🏠 Islamabad Property Portal</h1>
      <p>Browse local listings, manage asking prices, and review example sales-model metrics.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


LISTING_COLUMNS = ["Property ID", "Location", "Area (Marla)", "Demand Price (PKR)"]
INITIAL_LISTINGS = pd.DataFrame(
    [
        ["P101", "F-8, Islamabad", 10.0, 45_000_000.0],
        ["P102", "E-11, Islamabad", 20.0, 85_000_000.0],
        ["P103", "G-11, Islamabad", 8.0, 32_000_000.0],
        ["P104", "DHA Phase 2, Islamabad", 40.0, 150_000_000.0],
    ],
    columns=LISTING_COLUMNS,
)

if "properties" not in st.session_state:
    st.session_state.properties = INITIAL_LISTINGS.copy()


def property_frame() -> pd.DataFrame:
    return st.session_state.properties.copy()


def set_property_frame(frame: pd.DataFrame) -> None:
    st.session_state.properties = frame.reset_index(drop=True)


def price_text(value: float) -> str:
    return f"PKR {value:,.0f}"


properties = property_frame()
total_listings = len(properties)
average_price = properties["Demand Price (PKR)"].mean() if total_listings else 0
average_per_marla = (
    (properties["Demand Price (PKR)"] / properties["Area (Marla)"]).mean()
    if total_listings
    else 0
)

overview_tab, listings_tab, manage_tab, model_tab = st.tabs(
    ["Overview", "Listings", "Manage listings", "Sales metrics"]
)

with overview_tab:
    st.subheader("Market snapshot")
    metric_cols = st.columns(3)
    metric_cols[0].metric("Active listings", f"{total_listings:,}")
    metric_cols[1].metric("Average demand", price_text(average_price))
    metric_cols[2].metric("Average per Marla", price_text(average_per_marla))

    st.markdown("#### Featured properties")
    if properties.empty:
        st.info("There are no active listings yet. Add one from the Manage listings tab.")
    else:
        featured = properties.sort_values("Demand Price (PKR)", ascending=False)
        st.dataframe(
            featured,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Property ID": st.column_config.TextColumn("Property ID"),
                "Location": st.column_config.TextColumn("Location"),
                "Area (Marla)": st.column_config.NumberColumn("Area (Marla)", format="%.1f"),
                "Demand Price (PKR)": st.column_config.NumberColumn(
                    "Demand Price (PKR)", format="PKR %.0f"
                ),
            },
        )
    st.caption("The four starting listings are sample data and can be changed in this session.")

with listings_tab:
    st.subheader("Find a property")
    query = st.text_input("Search by ID or location", placeholder="For example: P102 or F-8")
    visible = properties
    if query.strip():
        search_term = query.strip().casefold()
        mask = (
            properties["Property ID"].str.casefold().str.contains(search_term, na=False)
            | properties["Location"].str.casefold().str.contains(search_term, na=False)
        )
        visible = properties[mask]
    if visible.empty:
        st.info("No listings match that search.")
    else:
        st.dataframe(
            visible,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Area (Marla)": st.column_config.NumberColumn(format="%.1f"),
                "Demand Price (PKR)": st.column_config.NumberColumn(format="PKR %.0f"),
            },
        )

with manage_tab:
    st.subheader("Manage your listings")
    add_tab, search_tab, update_tab, delete_tab = st.tabs(
        ["Add", "Search by ID", "Update price", "Mark sold / delete"]
    )

    with add_tab:
        with st.form("add_listing_form", clear_on_submit=True):
            new_id = st.text_input("Property ID", placeholder="P105").strip().upper()
            new_location = st.text_input("Location", placeholder="Sector, city")
            col_area, col_price = st.columns(2)
            new_area = col_area.number_input("Area (Marla)", min_value=0.1, value=10.0, step=1.0)
            new_price = col_price.number_input(
                "Demand price (PKR)", min_value=1_000.0, value=45_000_000.0, step=100_000.0
            )
            add_submitted = st.form_submit_button("Add property", type="primary")

        if add_submitted:
            current = property_frame()
            if not new_id:
                st.error("Enter a property ID.")
            elif new_id in current["Property ID"].tolist():
                st.error("That property ID already exists.")
            elif not new_location.strip():
                st.error("Enter a location.")
            else:
                new_row = pd.DataFrame(
                    [[new_id, new_location.strip(), new_area, new_price]],
                    columns=LISTING_COLUMNS,
                )
                set_property_frame(pd.concat([current, new_row], ignore_index=True))
                st.success(f"Property {new_id} was added.")

    with search_tab:
        current = property_frame()
        if current.empty:
            st.info("There are no active listings to search.")
        else:
            chosen_id = st.selectbox("Choose a property ID", current["Property ID"].tolist())
            row = current.loc[current["Property ID"] == chosen_id].iloc[0]
            details = st.columns(4)
            details[0].metric("Property ID", row["Property ID"])
            details[1].metric("Location", row["Location"])
            details[2].metric("Area", f"{row['Area (Marla)']:,.1f} Marla")
            details[3].metric("Demand price", price_text(row["Demand Price (PKR)"]))

    with update_tab:
        current = property_frame()
        if current.empty:
            st.info("There are no active listings to update.")
        else:
            with st.form("update_price_form"):
                chosen_id = st.selectbox("Property ID", current["Property ID"].tolist(), key="update_id")
                current_price = float(
                    current.loc[current["Property ID"] == chosen_id, "Demand Price (PKR)"].iloc[0]
                )
                st.caption(f"Current demand: {price_text(current_price)}")
                updated_price = st.number_input(
                    "New demand price (PKR)", min_value=1_000.0, value=current_price, step=100_000.0
                )
                update_submitted = st.form_submit_button("Save new price", type="primary")
            if update_submitted:
                current.loc[current["Property ID"] == chosen_id, "Demand Price (PKR)"] = updated_price
                set_property_frame(current)
                st.success(f"Demand price updated for {chosen_id}.")

    with delete_tab:
        current = property_frame()
        if current.empty:
            st.info("There are no active listings to remove.")
        else:
            with st.form("delete_listing_form"):
                chosen_id = st.selectbox("Property ID to remove", current["Property ID"].tolist(), key="delete_id")
                confirm_delete = st.checkbox("I confirm this property has been sold or should be removed.")
                delete_submitted = st.form_submit_button("Remove listing")
            if delete_submitted:
                if not confirm_delete:
                    st.warning("Check the confirmation box before removing a listing.")
                else:
                    set_property_frame(current.loc[current["Property ID"] != chosen_id])
                    st.success(f"Property {chosen_id} was removed from the active listings.")

with model_tab:
    st.subheader("Example sales-model evaluation")
    st.caption(
        "Illustrative example only: these six outcomes are fixed sample values, not predictions trained on the listings above."
    )
    y_actual = [1, 0, 1, 1, 0, 1]
    y_predicted = [1, 0, 0, 1, 0, 1]
    accuracy = accuracy_score(y_actual, y_predicted)
    precision = precision_score(y_actual, y_predicted, average="binary", zero_division=0)
    recall = recall_score(y_actual, y_predicted, average="binary", zero_division=0)
    score_cols = st.columns(3)
    score_cols[0].metric("Accuracy", f"{accuracy:.1%}")
    score_cols[1].metric("Precision", f"{precision:.1%}")
    score_cols[2].metric("Recall", f"{recall:.1%}")
    st.info(
        "Accuracy is the share of correct predictions. Precision measures how often predicted sales were correct. "
        "Recall measures how many actual sales the model found."
    )
