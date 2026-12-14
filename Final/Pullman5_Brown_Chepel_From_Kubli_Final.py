from shiny import App, ui, render, reactive, req
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf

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
    kmeans = KMeans(n_clusters=3, random_state=123, n_init=10)

    global_clusters = kmeans.fit_predict(X_scaled)
    rent_crime['Cluster'] = global_clusters

    # Calculate average crime score for each cluster
    crime_score = (rent_crime.groupby('Cluster')[['ALL OTHER', 'PROPERTY CRIME', 'VIOLENT CRIME']].mean().mean(axis=1) )

    # Order clusters from lowest to highest crime
    cluster_order = crime_score.sort_values().index.tolist()

    # Map original labels to consistent labels
    cluster_mapping = {old_label: new_label
        for new_label, old_label in enumerate(cluster_order)}

    rent_crime['Cluster'] = rent_crime['Cluster'].map(cluster_mapping)

# Create choices for dropdown widgets
years = sorted(rent_crime['Year'].unique())
clusters = sorted(rent_crime['Cluster'].unique())

# Data prep for the regression model (Models tab)
reg_data = rent_crime.copy()
reg_data['Year'] = reg_data['Year'].astype(int)

# Rent on a log scale
reg_data['log_rent'] = np.log(reg_data['Tract Median Apartment Contract Rent per Unit'])

# Crime per unit area on a log scale (+1 because a few tracts have 0 crimes)
for old, new in {'VIOLENT CRIME': 'log_violent',
                 'PROPERTY CRIME': 'log_property',
                 'ALL OTHER': 'log_other'}.items():
    reg_data[new] = np.log((reg_data[old] + 1) / reg_data['Shape__Area'] * 1e6)

# One combined measure: total crime per unit area (log scale)
total_crime = reg_data[['VIOLENT CRIME', 'PROPERTY CRIME', 'ALL OTHER']].sum(axis=1)
reg_data['log_total'] = np.log((total_crime + 1) / reg_data['Shape__Area'] * 1e6)

# Model choices shown in the Models tab
MODEL_OPTIONS = {
    "baseline": ("Baseline: 3 crime types, pooled", ['log_violent', 'log_property', 'log_other'], False),
    "fe3":      ("3 crime types + tract fixed effects", ['log_violent', 'log_property', 'log_other'], True),
    "total":    ("Total crime, pooled", ['log_total'], False),
    "fetotal":  ("Total crime + tract fixed effects", ['log_total'], True),}
TERM_LABELS = {'log_violent': 'Violent crime (log, per area)',
               'log_property': 'Property crime (log, per area)',
               'log_other': 'All other crime (log, per area)',
               'log_total': 'Total crime (log, per area)'}

# Application UI
app_ui = ui.page_fluid(

    ui.h2("Crime and Rent Changes in Seattle"),

    ui.p("Exploring the relationship between crime and rent changes across community areas."),

    ui.navset_tab(

        # TAB 1: OVERVIEW
        ui.nav_panel("Overview",

            ui.h3("Project Overview"),

            ui.p("This project examines the relationship between crime rates and changes in rent in Seattle areas during 2008-2025."),
            ui.p("We used K-Means Clustering, Multiple Linear Regression, and PCA to analyze the data and identify patterns in the relationship between crime and rent changes."),

            ui.h4("Research Questions"),

            ui.p("1. Are areas with more crime associated with higher or lower apartment rent, and does this differ by type of crime?"),
            ui.p("2. Has the relationship between crime and rent changed over time?"),
            ui.p("3. When crime changes within the same area, does rent change with it, or is the link only a difference between places? "),

            ui.h4("Project Variables:"),

            ui.p("Area ID, Year, ALL OTHER, PROPERTY CRIME, VIOLENT CRIME, Year over Year Change in Rent per Square Foot")
        ),

        # TAB 2: VISUALIZATIONS
        ui.nav_panel("Visualizations",

            ui.h3("Visualize the Rent and Crime Dataset"),

            ui.p("Use the controls on the left to explore how rent and crime differ across clusters and years. "
                 "Cluster 0 has the lowest crime and Cluster 2 has the highest."),

            ui.layout_sidebar(
                ui.sidebar(
                    ui.input_radio_buttons(
                        "viz_rent", "Rent measure:",
                        choices={"Tract Median Apartment Contract Rent per Unit": "Rent per unit ($)",
                                 "Tract Median Apartment Contract Rent per Square Foot": "Rent per sq ft ($)"},
                        selected="Tract Median Apartment Contract Rent per Unit"),
                    ui.input_select(
                        "viz_crime", "Crime type:",
                        choices={"VIOLENT CRIME": "Violent crime",
                                 "PROPERTY CRIME": "Property crime",
                                 "ALL OTHER": "All other crime"},
                        selected="VIOLENT CRIME"),
                    ui.input_slider(
                        "viz_year", "Year (scatter plot):",
                        min=int(min(years)), max=int(max(years)),
                        value=int(max(years)), step=1, sep=""),
                    ui.input_checkbox_group(
                        "viz_clusters", "Clusters to show:",
                        choices={str(c): f"Cluster {c}" for c in clusters},
                        selected=[str(c) for c in clusters]),
                    ui.input_checkbox("viz_log", "Log scale for crime counts", value=True),
                    width=300
                ),

                ui.layout_columns(
                    ui.card(ui.card_header("1. Median rent over time by cluster"), ui.output_plot("rent_trend_plot")),
                    ui.card(ui.card_header("2. Crime vs. rent for one year"), ui.output_plot("crime_rent_scatter")),
                ),
                ui.layout_columns(
                    ui.card(ui.card_header("3. Reported crime over time"), ui.output_plot("crime_trend_plot")),
                    ui.card(ui.card_header("4. Average crime by cluster"), ui.output_plot("cluster_profile_plot")),
                ),
            ),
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

            ui.h3("Multiple Linear Regression: Crime and Apartment Rent"),

            ui.p("The model predicts a tract's median apartment rent per unit (log scale) from crime per unit area (log scale), "
                 "controlling for year. Standard errors are clustered by tract because each tract appears in the data many times. "
                 "Choose a model version and a range of years to see how the results change."),

            ui.layout_sidebar(
                ui.sidebar(
                    ui.input_radio_buttons(
                        "model_choice", "Model version:",
                        choices={k: v[0] for k, v in MODEL_OPTIONS.items()},
                        selected="baseline"),
                    ui.input_slider(
                        "model_years", "Years included (pick at least 3):",
                        min=int(min(years)), max=int(max(years)),
                        value=[int(min(years)), int(max(years))], step=1, sep=""),
                    ui.input_checkbox("show_ci", "Show 95% confidence intervals", value=True),
                    ui.help_text("Pooled models compare different tracts with each other. "
                                 "Fixed-effects models compare each tract only with itself over time."),
                    width=320
                ),

                ui.output_ui("model_fit_stats"),

                ui.h4("Model Summary (crime coefficients)"),
                ui.output_data_frame("model_table"),

                ui.h4("Interpretation"),
                ui.output_ui("model_interpretation"),

                ui.layout_columns(
                    ui.card(ui.card_header("Coefficient plot"), ui.output_plot("coef_plot")),
                    ui.card(ui.card_header("Predicted vs. actual rent"), ui.output_plot("fit_plot")),
                ),
            ),

            ui.h4("Key Takeaways"),
            ui.tags.ul(
                ui.tags.li("Pooled across tracts, crime is weakly and positively linked to rent: busy, central areas tend to have both more reported crime and higher rent."),
                ui.tags.li("Once each tract is compared only with itself over time (tract fixed effects), the crime coefficients are no longer statistically significant."),
                ui.tags.li("The link between crime and rent is small in every year, so it has not changed meaningfully over time."),
                ui.tags.li("These are associations, not causal effects. Income, distance to downtown, and schools are not in the model."),
            ),
        )
    )
)

def server(input, output, session):
# TAB 2: Visualizations
    CLUSTER_COLORS = {0: '#1b9e77', 1: '#d95f02', 2: '#7570b3'}
    CRIME_LABELS = {'VIOLENT CRIME': 'Violent crime',
                    'PROPERTY CRIME': 'Property crime',
                    'ALL OTHER': 'All other crime'}
    RENT_LABELS = {'Tract Median Apartment Contract Rent per Unit': 'Median rent per unit ($)',
                   'Tract Median Apartment Contract Rent per Square Foot': 'Median rent per sq ft ($)'}

    @reactive.calc
    def viz_data():
        selected = [int(c) for c in input.viz_clusters()]
        req(len(selected) > 0)  # need at least one cluster checked
        return rent_crime[rent_crime['Cluster'].isin(selected)]

    # Graphic 1: rent over time, one line per cluster
    @output
    @render.plot(height=380)
    def rent_trend_plot():
        data = viz_data()
        rent_col = input.viz_rent()
        trend = data.groupby(['Year', 'Cluster'])[rent_col].median().reset_index()
        fig, ax = plt.subplots(dpi=96)
        for c, grp in trend.groupby('Cluster'):
            ax.plot(grp['Year'], grp[rent_col], marker='o', markersize=3,
                    color=CLUSTER_COLORS.get(c), label=f'Cluster {c}')
        ax.set_xlabel('Year', fontsize=9)
        ax.set_ylabel(RENT_LABELS[rent_col], fontsize=9)
        ax.set_title('Median Rent Over Time', fontsize=11)
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        return fig

    # Graphic 2: crime vs. rent scatter for the selected year
    @output
    @render.plot(height=380)
    def crime_rent_scatter():
        data = viz_data()
        data = data[data['Year'] == input.viz_year()]
        req(len(data) > 0)
        crime_col, rent_col = input.viz_crime(), input.viz_rent()
        fig, ax = plt.subplots(dpi=96)
        for c, grp in data.groupby('Cluster'):
            ax.scatter(grp[crime_col], grp[rent_col], alpha=0.6, s=18,
                       color=CLUSTER_COLORS.get(c), label=f'Cluster {c}')
        if input.viz_log():
            ax.set_xscale('symlog', linthresh=1)  # symlog handles tracts with 0 crimes
        r = data[crime_col].corr(data[rent_col])
        ax.set_xlabel(f'{CRIME_LABELS[crime_col]} (count)', fontsize=9)
        ax.set_ylabel(RENT_LABELS[rent_col], fontsize=9)
        ax.set_title(f'Year {input.viz_year()}  (correlation r = {r:.2f})', fontsize=11)
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        return fig

    # Graphic 3: total reported crime per year, by crime type
    @output
    @render.plot(height=380)
    def crime_trend_plot():
        data = viz_data()
        totals = data.groupby('Year')[list(CRIME_LABELS)].sum()
        fig, ax = plt.subplots(dpi=96)
        for col, label in CRIME_LABELS.items():
            chosen = (col == input.viz_crime())
            ax.plot(totals.index, totals[col], marker='o', markersize=3, label=label,
                    linewidth=2.5 if chosen else 1.2, alpha=1 if chosen else 0.6)
        if input.viz_log():
            ax.set_yscale('log')
            ax.yaxis.set_minor_formatter(plt.NullFormatter())  # keep axis labels readable
        ax.set_xlabel('Year', fontsize=9)
        ax.set_ylabel('Reported crimes (selected clusters)', fontsize=9)
        ax.set_title('Reported Crime by Type', fontsize=11)
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        return fig

    # Graphic 4: average crime per tract-year in each cluster
    @output
    @render.plot(height=380)
    def cluster_profile_plot():
        data = viz_data()
        means = data.groupby('Cluster')[list(CRIME_LABELS)].mean()
        fig, ax = plt.subplots(dpi=96)
        xpos = np.arange(len(means))
        width = 0.25
        for i, (col, label) in enumerate(CRIME_LABELS.items()):
            ax.bar(xpos + (i - 1) * width, means[col], width, label=label)
        if input.viz_log():
            ax.set_yscale('log')
        ax.set_xticks(xpos)
        ax.set_xticklabels([f'Cluster {c}' for c in means.index], fontsize=9)
        ax.set_ylabel('Average crimes per tract per year', fontsize=9)
        ax.set_title('Crime Profile of Each Cluster', fontsize=11)
        ax.legend(fontsize=8)
        ax.grid(axis='y', alpha=0.3)
        fig.tight_layout()
        return fig    

    @output
    @render.data_frame
    
    # TAB 3: Tabulations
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

    # TAB 4: Models
    @reactive.calc
    def fit_model():
        lo, hi = input.model_years()
        req(hi - lo >= 2)  # need at least 3 years of data

        _, terms, fixed_effects = MODEL_OPTIONS[input.model_choice()]
        data = reg_data[(reg_data['Year'] >= lo) & (reg_data['Year'] <= hi)].copy()

        formula = 'log_rent ~ ' + ' + '.join(terms) + ' + C(Year)'
        if fixed_effects:
            formula += ' + C(GEOID)'

        model = smf.ols(formula, data=data).fit(
            cov_type='cluster', cov_kwds={'groups': data['GEOID']})
        return model, data, terms

    def coef_table():
        model, _, terms = fit_model()
        ci = model.conf_int().loc[terms]
        return pd.DataFrame({
            'Term': [TERM_LABELS[t] for t in terms],
            'Coefficient': model.params[terms].values,
            'Std. Error': model.bse[terms].values,
            'p-value': model.pvalues[terms].values,
            'CI Lower': ci[0].values,
            'CI Upper': ci[1].values,
        })

    @output
    @render.ui
    def model_fit_stats():
        model, data, _ = fit_model()
        return ui.layout_columns(
            ui.value_box("R-squared", f"{model.rsquared:.3f}"),
            ui.value_box("Observations", f"{int(model.nobs):,}"),
            ui.value_box("Tracts", f"{data['GEOID'].nunique():,}"),
            ui.value_box("Years", f"{data['Year'].min()}\u2013{data['Year'].max()}"),
        )

    @output
    @render.data_frame
    def model_table():
        tbl = coef_table()
        # Round the numeric columns, then format p-values separately
        num_cols = ['Coefficient', 'Std. Error', 'CI Lower', 'CI Upper']
        for col in num_cols:
            tbl[col] = tbl[col].apply(lambda x: f"{x:.4f}")
        tbl['p-value'] = tbl['p-value'].apply(
            lambda p: "< 0.001" if p < 0.001 else f"{p:.4f}")
        return render.DataGrid(
            tbl,
            styles=[{"cols": [0], "style": {"white-space": "nowrap", "min-width": "250px"}}])

    @output
    @render.ui
    def model_interpretation():
        model, _, terms = fit_model()
        _, _, fixed_effects = MODEL_OPTIONS[input.model_choice()]
        tbl = coef_table()

        items = []
        for _, r in tbl.iterrows():
            direction = "higher" if r['Coefficient'] > 0 else "lower"
            sig = ("statistically significant at the 5% level"
                   if r['p-value'] < 0.05 else "not statistically significant at the 5% level")
            p_text = "p < 0.001" if r['p-value'] < 0.001 else f"p = {r['p-value']:.4f}"
            items.append(ui.tags.li(
                f"{r['Term']}: a 1% increase is associated with about "
                f"{abs(r['Coefficient']):.3f}% {direction} rent ({p_text}, {sig})."))

        if fixed_effects:
            note = ("Tract fixed effects remove stable differences between tracts. The high R-squared mostly reflects "
                    "those tract effects absorbing location differences, so it is not evidence of a better model.")
        else:
            note = ("This pooled model compares different tracts with each other, so it cannot separate crime "
                    "from other place-level differences such as location or income.")
        if len(terms) > 1:
            note += " Violent, property, and other crime are highly correlated (0.91 to 0.95), so the separate coefficients are hard to tell apart."

        return ui.div(ui.tags.ul(*items), ui.p(note))

    @output
    @render.plot(height=380)
    def coef_plot():
        tbl = coef_table()
        fig, ax = plt.subplots(dpi=96)
        ypos = np.arange(len(tbl))
        xerr = None
        if input.show_ci():
            xerr = [tbl['Coefficient'] - tbl['CI Lower'], tbl['CI Upper'] - tbl['Coefficient']]
        ax.errorbar(tbl['Coefficient'], ypos, xerr=xerr, fmt='o', capsize=5)
        ax.axvline(0, color='red', linestyle='--', linewidth=1)
        ax.set_yticks(ypos)
        short_labels = {'Violent crime (log, per area)': 'Violent crime',
                        'Property crime (log, per area)': 'Property crime',
                        'All other crime (log, per area)': 'Other crime',
                        'Total crime (log, per area)': 'Total crime'}
        ax.set_yticklabels([short_labels[t] for t in tbl['Term']], fontsize=9)
        ax.invert_yaxis()   # first row (violent crime) at the top
        ax.set_xlabel('Association with log rent', fontsize=9)
        ax.set_title('Crime coefficients' + (' (95% CI)' if input.show_ci() else ''), fontsize=11)
        ax.grid(axis='x', alpha=0.3)
        fig.subplots_adjust(left=0.30, right=0.95)
        return fig

    @output
    @render.plot(height=380)
    def fit_plot():
        model, data, _ = fit_model()
        fig, ax = plt.subplots(dpi=96)
        ax.scatter(model.fittedvalues, data['log_rent'], alpha=0.2, s=10)
        lims = [data['log_rent'].min(), data['log_rent'].max()]
        ax.plot(lims, lims, color='red')
        ax.set_xlabel('Predicted rent (log)', fontsize=9)
        ax.set_ylabel('Actual rent (log)', fontsize=9)
        ax.set_title('Predicted vs. Actual Rent', fontsize=11)
        fig.tight_layout()
        return fig

app = App(app_ui, server)
