from shiny import App, ui, render, reactive
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Load dataset
rent_crime = pd.read_csv("rent_crime_joined.csv")

# Application UI
app_ui = ui.page_fluid(

    ui.h2("Crime and Rent Explorer"),

    ui.p("Exploring the relationship between crime and rent changes across community areas."),

    ui.navset_tab(

        # TAB 1: OVERVIEW
        ui.nav_panel("Overview",

            ui.h3("Project Overview"),

            ui.p("This project examines the relationship between crime rates and changes in rent in Seattle areas over time."),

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

            ui.h3("Explore the Rent and Crime Dataset"),
        ),

        # TAB 4: Models
        ui.nav_panel("Models",

            ui.h3("K-means Clustering Results"),
        )
    )
)



# Create Shiny application
app = App(app_ui, server=None)
