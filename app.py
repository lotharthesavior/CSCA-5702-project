
import pandas as pd
import altair as alt
import streamlit as st

# --- Page Configuration ---

st.set_page_config(layout="wide")

# --- Data Loading ---

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    df['Model Year'] = df['Model Year'].astype(int)
    return df

try:
    df_raw = load_data('data/Electric_Vehicle_Population_Data.csv')
except FileNotFoundError:
    st.error("Error: Dataset not found.")
    st.stop()

# --- Header and Controls ---

# Use columns to place title on the left and controls on the right
col1, col2 = st.columns([2, 1])

with col1:
    st.title("EV Dashboard Project")

with col2:
    vehicle_types = st.multiselect(
        'Select Vehicle Types',
        options=df_raw['Electric Vehicle Type'].unique(),
        default=df_raw['Electric Vehicle Type'].unique()
    )
    min_year, max_year = int(df_raw['Model Year'].min()), int(df_raw['Model Year'].max())
    year_range = st.slider(
        'Select Model Year Range',
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

# --- Server-Side Filtering ---
df_filtered = df_raw[
    (df_raw['Electric Vehicle Type'].isin(vehicle_types)) &
    (df_raw['Model Year'] >= year_range[0]) &
    (df_raw['Model Year'] <= year_range[1])
]

# --- Server-Side Aggregation ---
df_area = df_filtered.groupby(['Model Year', 'Electric Vehicle Type']).size().reset_index(name='count')
df_bar = df_filtered.groupby('Make').size().reset_index(name='count').sort_values('count', ascending=False).head(20)

# --- Build and Display Visualizations ---

st.write("---_---")

# Chart 1: Stacked Area Chart
area_chart = alt.Chart(df_area).mark_area().encode(
    x=alt.X('Model Year:O', title='Model Year'),
    y=alt.Y('count:Q', title='Number of Vehicles'),
    color=alt.Color('Electric Vehicle Type:N', title='EV Type')
).properties(
    title='EV Population Growth by Type'
)
st.altair_chart(area_chart, use_container_width=True)


# Chart 2: Horizontal Bar Chart
bar_chart = alt.Chart(df_bar).mark_bar().encode(
    y=alt.Y('Make:N', sort='-x', title='Manufacturer'),
    x=alt.X('count:Q', title='Number of Vehicles (Top 20)'),
    color=alt.Color('Make:N', legend=None)
).properties(
    title='Most Popular Vehicle Brand (Maker) (Top 20)'
)
st.altair_chart(bar_chart, use_container_width=True)

