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

# Server functions
def server(input, output, session):

    # Filter data for visualizations
    @reactive.calc
    def filtered_data():

        df = rent_crime.copy()

        # Filter by year
        if input.year() != "All":
            df = df[df['Year'] == float(input.year())]

        # Filter by community area
        if input.area() != "All":
            df = df[
                df['Community Reporting Area ID'].astype(str)
                == input.area()
            ]

        # Filter by rent change
        low, high = input.rent_range()

        df = df[
            df[features[0]].between(low, high)
        ]

        return df

    # ----------------------------------
    # GRAPH 1: CRIME VS. RENT CHANGES
    # ----------------------------------

    @output
    @render.plot
    def scatter_plot():

        df = filtered_data()

        crime = input.crime()

        fig, ax = plt.subplots(figsize=(9, 5))

        for cluster in sorted(df['Cluster'].unique()):

            subset = df[df['Cluster'] == cluster]

            ax.scatter(
                subset[crime],
                subset[features[0]],
                label=f"Cluster {cluster}",
                alpha=0.6
            )

        ax.set_xlabel(crime + " Crime Count")
        ax.set_ylabel("Year-over-Year Rent Change")
        ax.set_title("Crime vs. Rent Changes")
        ax.legend()

        return fig

    # ----------------------------------
    # GRAPH 2: CRIME TRENDS OVER TIME
    # ----------------------------------

    @output
    @render.plot
    def crime_trends():

        df = filtered_data()

        crime = input.crime()

        trends = (
            df.groupby('Year')[crime]
            .mean()
            .sort_index()
        )

        fig, ax = plt.subplots(figsize=(9, 5))

        ax.plot(
            trends.index,
            trends.values,
            marker='o'
        )

        ax.set_xlabel("Year")
        ax.set_ylabel("Average Crime Count")
        ax.set_title(f"{crime} Crime Trends Over Time")

        return fig

    # ----------------------------------
    # GRAPH 3: RENT TRENDS BY CLUSTER
    # ----------------------------------

    @output
    @render.plot
    def rent_trends():

        df = filtered_data()

        trends = (
            df.groupby(['Year', 'Cluster'])[features[0]]
            .mean()
            .unstack()
            .sort_index()
        )

        fig, ax = plt.subplots(figsize=(9, 5))

        trends.plot(
            ax=ax,
            marker='o'
        )

        ax.set_xlabel("Year")
        ax.set_ylabel("Average Rent Change")
        ax.set_title("Rent Changes Over Time by Cluster")
        ax.legend(title="Cluster")

        return fig

    # ----------------------------------
    # GRAPH 4: PCA CLUSTERING
    # ----------------------------------

    @output
    @render.plot
    def pca_plot():

        df = filtered_data()

        fig, ax = plt.subplots(figsize=(9, 5))

        for cluster in sorted(df['Cluster'].unique()):

            subset = df[df['Cluster'] == cluster]

            ax.scatter(
                subset['PC1'],
                subset['PC2'],
                label=f"Cluster {cluster}",
                alpha=0.6
            )

        ax.set_xlabel("Principal Component 1")
        ax.set_ylabel("Principal Component 2")
        ax.set_title("PCA Visualization of K-means Clusters")
        ax.legend()

        return fig

    # ----------------------------------
    # INTERACTIVE DATA TABLE
    # ----------------------------------

    @output
    @render.data_frame
    def data_table():

        df = rent_crime.copy()

        # Filter by cluster
        if input.table_cluster() != "All":

            df = df[
                df['Cluster'] == int(input.table_cluster())
            ]

        # Search community area
        search = input.search().strip()

        if search:
            df = df[
                df['Community Reporting Area ID']
                .astype(str)
                .str.contains(search, case=False, na=False)
            ]

        # Display selected number of rows
        df = df[
            [
                'Year',
                'Community Reporting Area ID',
                features[0],
                'ALL OTHER',
                'PROPERTY CRIME',
                'VIOLENT CRIME',
                'Cluster'
            ]
        ]

        df = df.head(int(input.rows()))

        return render.DataGrid(
            df,
            filters=True
        )

    # ----------------------------------
    # CLUSTER SUMMARY TABLE
    # ----------------------------------

    @output
    @render.table
    def cluster_summary():

        summary = (
            rent_crime.groupby('Cluster')[features]
            .agg(['mean', 'count'])
            .round(3)
        )

        return summary

    # ----------------------------------
    # PCA MODEL GRAPH
    # ----------------------------------

    @output
    @render.plot
    def model_pca():

        fig, ax = plt.subplots(figsize=(9, 5))

        for cluster in sorted(rent_crime['Cluster'].unique()):

            subset = rent_crime[
                rent_crime['Cluster'] == cluster
            ]

            ax.scatter(
                subset['PC1'],
                subset['PC2'],
                label=f"Cluster {cluster}",
                alpha=0.6
            )

        ax.set_xlabel("Principal Component 1")
        ax.set_ylabel("Principal Component 2")
        ax.set_title("K-means Clustering (K=3)")
        ax.legend()

        return fig

# Create Shiny application
app = App(app_ui, server)