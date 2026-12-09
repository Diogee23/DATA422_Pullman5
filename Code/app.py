from shiny import App, ui, render, reactive
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Load dataset
rent_crime = pd.read_csv("rent_crime_joined.csv")

# Variables used in the clustering analysis
features = ['Year over Year Change in Rent per Square Foot','ALL OTHER','PROPERTY CRIME','VIOLENT CRIME']

# Cleaning
rent_crime = rent_crime.dropna(subset=features + ['Year', 'Community Reporting Area ID']).copy()
rent_crime['Year'] = pd.to_numeric(rent_crime['Year'], errors='coerce')
rent_crime = rent_crime.dropna(subset=['Year'])

# Standardize variables
scaler = StandardScaler()
X_scaled = scaler.fit_transform(rent_crime[features])

kmeans = KMeans(n_clusters=3,random_state=42,n_init=10)
rent_crime['Cluster'] = kmeans.fit_predict(X_scaled)

# Perform PCA for visualization
pca = PCA(n_components=2)
pc = pca.fit_transform(X_scaled)

rent_crime['PC1'] = pc[:, 0]
rent_crime['PC2'] = pc[:, 1]

# Choices for interactive widgets
years = sorted(rent_crime['Year'].unique())
areas = sorted(rent_crime['Community Reporting Area ID'].astype(str).unique())
clusters = sorted(rent_crime['Cluster'].unique())

# Rent slider range
rent_min = float(rent_crime[features[0]].min())
rent_max = float(rent_crime[features[0]].max())

# Application UI
app_ui = ui.page_fluid(

    ui.h2("Crime and Rent Explorer"),

    ui.p("Exploring the relationship between crime and rent changes across community areas."),

    ui.navset_tab(

        # TAB 1: OVERVIEW
        ui.nav_panel(
            "Overview",

            ui.h3("Project Overview"),

            ui.p(
                "This project examines the relationship between crime rates and changes in rent in Seattle areas over time."),

            ui.h4("Research Questions"),

            ui.p("1.Are areas with more crime associated with higher or lower apartment rent, and does this differ by type of crime?"),
            ui.p("2. Has the relationship between crime and rent changed over time?"),
            ui.p("3. when crime changes within the same area, does rent change with it, or is the link only a difference between places? "),

            ui.h4("Project Variables"),

            ui.p("...")
        ),

        # TAB 2: VISUALIZATIONS
        ui.nav_panel(
            "Visualizations",

        ),

        # TAB 3: DATA EXPLORER
        ui.nav_panel(
            "Tabulations",

            ui.h3("Explore the Rent and Crime Dataset"),
        ),

        # TAB 4: Models
        ui.nav_panel(
            "Models",

            ui.h3("K-means Clustering Results"),
        )
    )
)



# Create Shiny application
app = App(app_ui)
