# Seattle Crime and Apartment Rent (Pullman 5)

## Data and Sources

| Dataset | Source | Rows | Columns |
|---|---|---|---|
| [Apartment Market Rent Prices by Census Tract](https://data.seattle.gov/dataset/Apartment-Market-Rent-Prices-by-Census-Tract/h27p-5k3i/about_data) | City of Seattle Open Data | 4,500 | 18 |
| [SPD Crime Data: 2008-Present](https://data.seattle.gov/Public-Safety/SPD-Crime-Data-2008-Present/tazs-3rd5/data_preview) | Seattle Police Department, via City of Seattle Open Data | 1,559,528 | 20 |
| [King County 2020 Census Tracts](https://gis-kingcounty.opendata.arcgis.com/datasets/8c8d0357d93f413f8efdf3e05b08b1f0) | King County GIS Open Data | 495 | 16 |

Our response variable is the year-over-year change in median rent per square foot. The census tract file does not hold analysis variables; it supplies the boundaries that connect the crime and rent data.

## Special Properties / Issues

- **Different levels of detail:** Rent is summarized by tract and year, while crime is individual incidents with latitude and longitude. They share no common identifier until we add one.
- **Different time spans:** The crime data begins in 2008, while the rent data starts earlier, so we limit our analysis to 2008-2025.
- **Missing values in rent:** Level of Concern is missing 4,204 values, and Cost Category and Year over Year Change in Rent Category are each missing 569. The response variable has no missing values.
- **Missing values in crime:** Neighborhood is missing 745,672 values, Census Block 2020 is missing 645,804, and Block Address is missing 172,493. Shooting Type Group is missing 1,549,216, likely because it applies only to shootings. Latitude and Longitude are complete.

## Proposed Wrangling

1. **Clean crime data:** format dates, create a year column, and check missing values and coordinates.
2. **Clean rent data:** handle missing values, keep only the columns we need, and standardize the GEOID and year formats.
3. **Assign tracts to crimes:** match each offense's coordinates to the census tract polygons (a spatial join) so every offense gets a GEOID.
4. **Aggregate crime:** count offenses by GEOID and year, and by offense category.
5. **Join:** merge rent and crime counts on GEOID and year, giving one row per tract per year.

We join on GEOID and year because that is the level the rent data is recorded at, so crime has to be rolled up to match. The spatial step is needed because crime records have coordinates but no tract identifier.

## Storage

Raw CSV files from the data portals (or links to the data files for large files) are kept in our [team GitHub repository](https://github.com/Diogee23/DATA422_Pullman5). The data flow diagram, data dictionary, ER diagram and this README are in the `Documentation` folder.