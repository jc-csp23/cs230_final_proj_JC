
"""
CS 230 Final Project
Name: Joseph Chacon
Section: 6
Dataset: NASA Fireballs
App URL:https://cs230finalprojectchacon.streamlit.app/ 
Description: Interactive exploration of fireball frequency, impact energy, and geographic distribution. This app's 
intended audience is astronomy students what are curious about fireball occurrences, power, and trend in occurrence over time. 
One of my questions focus on where have the fireballs occurred, the second focuses on how fireball frequency changed over time, 
and the third focuses on the relationship between velocity and impact energy
AI Coding Partner: ChatGPT
"""
import streamlit as st
import pandas as pd
import pydeck as pdk
import matplotlib.pyplot as plt

# Read the dataset
df = pd.read_csv("nasa_fireballs.csv")

# Original AI code
#df = df.drop_duplicates()

# Convert dates and extract the year
df["date"] = pd.to_datetime(df["date"],
                           format="%m/%d/%Y %H:%M")
df["year"] = df["date"].dt.year

# Convert latitude and longitude into signed coordinates
df["latitude"] = df["lat"]
df["longitude"] = df["lon"]

df.loc[df["lat-dir"] == "S", "latitude"] *= -1
df.loc[df["lon-dir"] == "W", "longitude"] *= -1

# Create a separate dataset for velocity analysis
velocity_df = df.dropna(subset=["vel", "impact-e"])

# Display cleaned data
st.title("NASA Fireball Data Explorer")

with st.expander("Explore the Dataset"):
    st.write("Total fireball records:", len(df))
    st.write("Records with velocity:", len(velocity_df))
#--------ChatGPT's version----------
    #st.write("Earliest year:", df["year"].min())
    #st.write("Latest year:", df["year"].max())
#---------My version-----------------
    st.write("Data ranges from year",df["year"].min(),"to ", df["year"].max())
#------------------------------------
    df.index = range(1, len(df) + 1)
    st.dataframe(df)

#Question 1: sliding bar
st.header("How does fireball frequency change over time?")
st.write("Explore how the number of recorded fireball events changes over the selected years.")
# creating the year slider
year_range = st.slider("Select the year range",1988,2026,(1988,2026))
filtered_df = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]

if filtered_df.empty:
    st.warning("No fireballs found in the selected year range.")
else:
    #dictionary
    yearly_counts = {}
#-----------Original AI code----------------------
#    for year in filtered_df["year"]:
#        if year in yearly_counts:
#            yearly_counts[year] += 1
#        else:
#            yearly_counts[year] = 1
#--------My version----------------------------------------
#[LOOP VS PANDAS] IDENTIFY AND EXPLAIN
    for year in range(year_range[0],year_range[1]+1):
        yearly_counts[year]=0
    for year in filtered_df["year"]:
        yearly_counts[year] += 1
#--------PANDA APPROACH--------------------------------------
    pandas_counts = filtered_df["year"].value_counts()
    pandas_counts = pandas_counts.reindex(range(year_range[0],year_range[1]+1),fill_value=0)
    pandas_counts = pandas_counts.to_dict()
    # compare the two methods
    if yearly_counts == pandas_counts:
        st.write("Both counting methods produce the same results")
    else:
        st.write("The counting methods produce different results")
    # retrieves the years from dictionary and arranges them in ascending order
    years = sorted(yearly_counts.keys())

    counts = []
    for year in years:
        counts.append(yearly_counts[year])

    #creating the line chart
    plt.figure()
    plt.plot(years, counts, color="orange", marker="o")
    plt.title("Fireball Frequency Over Time")
    plt.xlabel("Year")
    plt.ylabel("Number of Fireballs")
#------My code, adds gridlines----------
    plt.grid(True)
    ## Display every other year on the x-axis and rotate the labels 45 degrees to make them easier to read when user selects a wide range
    plt.xticks(range(year_range[0], year_range[1] + 1, 2), rotation=45)
    st.pyplot(plt)


#Question 2: scatter plot. My code
st.header("What is the relationship between fireball velocity and impact energy?")
st.write("Explore how fireball's velocity relates to its estimated impact energy.")
# defining necessary variables for velocity slider
min_velocity = velocity_df["vel"].min()
max_velocity = velocity_df["vel"].max()
# setting the velocity slider boundaries
#---AI's code---------------
#velocity_range = st.slider(
#    "Select velocity range (km/s)",
#    float(min_velocity),
#    float(max_velocity),
#    (float(min_velocity), float(max_velocity))
#)
#-------My code-------
velocity_range = st.slider("Select the velocity range (km/s)",float(min_velocity),float(max_velocity),(float(min_velocity),float(max_velocity)),step=0.1)
#--------------------
filtered_velocity_df = velocity_df[(velocity_df["vel"]>=velocity_range[0])&(velocity_df["vel"]<=velocity_range[1])]
# checks whether the filtered data frame contains any records and proceeds as necessary
if filtered_velocity_df.empty:
    st.write("No fireballs found in the selected velocity range.")
else:
    st.write("Number of fireballs:", len(filtered_velocity_df))
    plt.figure()
#-----My code----
#    plt.scatter(filtered_velocity_df["vel"],filtered_velocity_df["impact-e"],color="orange")
#----AI code
    plt.scatter(filtered_velocity_df["vel"],filtered_velocity_df["impact-e"],color="darkorange",s=20,alpha=0.5) #i changed the color from blue to dark orange for the theme
    plt.title("Velocity vs. Impact Energy of Recorded Fireballs")
    plt.xlabel("Velocity(Km/s)")
#---My code-----------
#    plt.ylabel("Impact Energy")
#---AI code
    plt.ylabel("Impact Energy (kilotons of TNT)")
    st.pyplot(plt)
#Question 3: Map. My code
st.header("Where do fireballs occur?")
st.write("Explore the geographic distribution of recorded fireballs.")

# Remove records with missing coordinates or impact energy
map_df = df.dropna(subset=["lat", "lon", "impact-e"])

# Create a slider for minimum impact energy
max_energy = float(map_df["impact-e"].max())

min_energy = st.slider(
    "Minimum impact energy (kilotons of TNT)",
    0.0,
    max_energy,
    0.0
)

# Filter the data based on the selected energy
filtered_map_df = map_df[map_df["impact-e"] >= min_energy]

st.write("Number of fireballs displayed:", len(filtered_map_df))

# Set the starting position of the map
view_state = pdk.ViewState(
    latitude=0,
    longitude=0,
    zoom=1,
    pitch=0
)

# Create the markers
layer = pdk.Layer(
    "ScatterplotLayer",
    data=filtered_map_df,
    get_position="[lon, lat]",
    get_radius=50000,
    get_color=[255, 100, 0, 180],
    pickable=True
)

# Display information when hovering over a marker
tooltip = {
    "html": "Date: {date}<br>Impact Energy: {impact-e} kt",
    "style": {
        "backgroundColor": "black",
        "color": "white"
    }
}

# Create the map
fireball_map = pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    tooltip=tooltip
)

# Display the map
st.pydeck_chart(fireball_map)