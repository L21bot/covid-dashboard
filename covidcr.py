import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

# Here we make the configuration of the dashboard and set the title and logo
st.set_page_config(layout="wide")

col1, col2, col3 = st.columns([1,3,1])

with col1:
    st.image("cr.png", width=80)

with col2:
    st.markdown(
        "<h1 style='text-align: center;'>COVID Dashboard – Humanitarian Risk Analysis</h1>",
        unsafe_allow_html=True
    )

st.divider()

# Here we import the covid data and a gdp dataset that we will use in the future
df = pd.read_csv("coviddd.csv")
df = df[df["Name"].str.lower() != "global"]
gdp = pd.read_csv("gdp.csv")

# Here we make data cleaning 
gdp = gdp.rename(columns={"Country Name": "Name"})
gdp["GDP_pc"] = gdp["2023"]
df = df.merge(gdp[["Name", "GDP_pc"]], on="Name", how="left")

# Here we make our severity index to calculate the danger and get key insights
df["Severity_Index"] = (df["Deaths - cumulative total"] / df["Cases - cumulative total"])

# Now we set the value in Normalized to visualize in a range of 0 and 1
df["Severity_Normalized"] = ((df["Severity_Index"] - df["Severity_Index"].min()) / (df["Severity_Index"].max() - df["Severity_Index"].min()))

# Here we scale the gdp in order to visualize the economic capacity of a country range of 0 and 1
df["GDP_Scaled"] = 1 - (df["GDP_pc"] / df["GDP_pc"].max())

# Here we combined the last metrics to show the results in danger
df["Humanitarian_Index"] = (0.6 * df["Severity_Normalized"] + 0.4 * df["GDP_Scaled"])

top_n = st.sidebar.selectbox("Select Top Countries:", [5, 10, 15], index=0)

# Here we create the the functions for the indicators
st.header("Global Indicators")

total_cases = df["Cases - cumulative total"].sum()
total_deaths = df["Deaths - cumulative total"].sum()
mhumanitarian = df["Humanitarian_Index"].mean()
mvulnerable = df.sort_values("Humanitarian_Index", ascending=False).iloc[0]["Name"]

# Here we create the visualization
row = st.container(horizontal=True)
with row:
    st.metric("Global Cases", f"{total_cases:,.0f}", border=True)
    st.metric("Global Deaths", f"{total_deaths:,.0f}", border=True)
    st.metric("Mean Humanitarian Risk", f"{mhumanitarian*100:,.2f}%", border=True)
    st.metric("Highest Risk Country", mvulnerable, border=True)

st.divider()

left, right = st.columns([1.2, 1])

with left:

    # Here we create the map with Plotly
    st.header("Humanitarian Severity Map")
    fig_map = px.choropleth(
        df,
        locations="Name",
        locationmode="country names",
        color="Humanitarian_Index",
        color_continuous_scale="OrRd",
        title="Humanitarian Risk Index considering deaths per cases and economic capacity (0 to 1)."
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # Here we create our graph that analyzes the Deaths per region
    df_region = df.copy()
    tabla_muertes = df_region.groupby("WHO Region")["Deaths - cumulative total per 100000 population"].sum().reset_index()
    tabla_muertes = tabla_muertes[tabla_muertes["WHO Region"] != "Other"]

    st.header("Deaths by Region (per 100,000 Population)")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(
        tabla_muertes["WHO Region"],
        tabla_muertes["Deaths - cumulative total per 100000 population"],
        color="#4F8BF9"
    )

    ax.set_ylabel("Deaths per 100,000")
    plt.xticks(rotation=30, ha='right')
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)

    st.pyplot(fig)

with right:

    # Here we analyze Countries with Humanitarian Risk
    st.header(f"Top {top_n} Countries – Humanitarian Risk")
    top_risk = df.nlargest(top_n, "Humanitarian_Index")

    fig_risk = px.bar(
        top_risk.sort_values("Humanitarian_Index"),
        x="Humanitarian_Index",
        y="Name",
        orientation="h",
        color="Humanitarian_Index",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig_risk, use_container_width=True)

    # Here we alanyze Countries with Cases
    st.header(f"Top {top_n} Countries – Cases")
    top_cases = df.nlargest(top_n, "Cases - cumulative total")

    fig_cases = px.bar(
        top_cases.sort_values("Cases - cumulative total"),
        x="Cases - cumulative total",
        y="Name",
        orientation="h",
        color="Cases - cumulative total",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_cases, use_container_width=True)

st.divider()
