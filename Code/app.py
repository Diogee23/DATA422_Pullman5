from shiny import App, ui, render, reactive
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Load dataset
df = pd.read_csv("rent_crime_joined.csv")


# Convert variables to numeric
df['Year'] = pd.to_numeric(df['Year'], errors='coerce')

features = ['Year over Year Change in Rent per Square Foot', 'ALL OTHER', 'PROPERTY CRIME', 'VIOLENT CRIME']

# Remove observations with missing values
rent_crime = df.dropna(subset=features + ['Year', 'Community Reporting Area ID']).copy()

rent_crime = rent_crime.dropna(subset=features)
years = sorted(rent_crime['Year'].unique())

# Create K-means clusters if they are not already in the dataset
if 'Cluster' not in rent_crime.columns:
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(rent_crime[features])
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    rent_crime['Cluster'] = kmeans.fit_predict(X_scaled)

# Create choices for dropdown widgets
years = sorted(rent_crime['Year'].unique())
clusters = sorted(rent_crime['Cluster'].unique())

# Application UI
app_ui = ui.page_fluid(

    ui.h2("Crime and Rent Changes in Seattle"),

    ui.p("Exploring the relationship between crime and rent changes across community areas."),

    ui.navset_tab(

        # TAB 1: OVERVIEW
        ui.nav_panel("Overview",

            ui.h3("Project Overview"),

            ui.p("This project examines the relationship between crime rates and changes in rent in Seattle areas during 2008-2025."),

            ui.h4("Research Questions"),

            ui.p("1.Are areas with more crime associated with higher or lower apartment rent, and does this differ by type of crime?"),
            ui.p("2. Has the relationship between crime and rent changed over time?"),
            ui.p("3. when crime changes within the same area, does rent change with it, or is the link only a difference between places? "),

            ui.h4("Project Variables"),

            ui.p("...")
        ),

        # TAB 2: VISUALIZATIONS
        ui.nav_panel("Visualizations",
                     
            ui.h3("Visualize the Rent and Crime Dataset")
        ),

        # TAB 3: DATA EXPLORER
        ui.nav_panel("Tabulations",
            
            ui.h3("Data Explorer"),
            
            ui.p("Explore a sample of the crime and rent observations used in our analysis."),
            
            ui.input_select("table_year", "Select Year:", choices=["All"] + [str(y) for y in years]), 
            
            ui.input_select("table_cluster","Select Cluster:",choices=["All"] + [str(c) for c in clusters]),
            
            ui.input_select("rows","Number of Rows:",choices=["10", "25", "50", "100", "500"],selected="25"),
            
            ui.output_data_frame("data_table"),
        ),

        # TAB 4: Models
        ui.nav_panel("Models",

            ui.h3("K-means Clustering Results"),
        )
    )
)

def server(input, output, session):

    @output
    @render.data_frame
    def data_table():

        data_copy = rent_crime.copy()

        # Filter by year
        if input.table_year() != "All":
            data_copy = data_copy[data_copy['Year'] == float(input.table_year())]

        # Filter by cluster
        if input.table_cluster() != "All":
            data_copy = data_copy[data_copy['Cluster'] == int(input.table_cluster())]

        # Select columns
        data_copy = data_copy[['Year', 'Community Reporting Area ID', 'Year over Year Change in Rent per Square Foot', 'ALL OTHER', 'PROPERTY CRIME', 'VIOLENT CRIME', 'Cluster']]

        # Limit number of rows
        data_copy = data_copy.head(int(input.rows()))

        return render.DataGrid(data_copy, filters=True)

app = App(app_ui, server)
