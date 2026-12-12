# Crime and Apartment Rent in Seattle
**Team:** Pullman 5 | **Authors:** Brown, Chepel, From, Kubli

An interactive Shiny app that explores the relationship between reported crime and apartment rent across Seattle census tracts from 2008 to 2025.

## Research Questions
1. Are areas with more crime associated with higher or lower apartment rent, and does this differ by type of crime?
2. Has the relationship between crime and rent changed over time?
3. When crime changes within the same area, does rent change with it, or is the link only a difference between places?

## How to Run the App
The app lives in the `Final/` folder.

1. Clone the repo and open a terminal in the `Final/` folder:
   ```
   git clone https://github.com/Diogee23/DATA422_Pullman5.git
   cd DATA422_Pullman5/Final
   ```
2. (Recommended) Create and activate a virtual environment:
   ```
   python -m venv venv
   ```
   Then activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```
4. Start the app:
   ```
   shiny run Pullman5_Brown_Chepel_From_Kubli_Final.py
   ```
5. Open the address printed in the terminal (usually http://127.0.0.1:8000) in your browser.

## Contents of `Final/`
| File | Description |
|---|---|
| `Pullman5_Brown_Chepel_From_Kubli_Final.py` | The Shiny app |
| `rent_crime_joined.csv` | Joined rent and crime data used by the app |
| `requirements.txt` | Python packages needed to run the app |

The `rent_crime_joined.csv` file must stay in the same folder as the app file.

## App Tabs
- **Overview:** project summary, research questions, and variables.
- **Visualizations:** graphics describing the project results.
- **Tabulations:** interactive data table with filters for year and cluster.
- **Models:** multiple linear regression of log rent per unit on log crime per unit area.
