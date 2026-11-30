# Cell Fraction Analysis Dashboard

A shareable interactive dashboard built with Python, Streamlit and Plotly.

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

5. Open the local address shown in the terminal (usually http://localhost:8501).

## Share with other people

The app runs locally on your computer by default. To give other people a public URL, deploy this folder to Streamlit Community Cloud:

1. Create a GitHub repository and upload `app.py` and `requirements.txt`.
2. Sign in to Streamlit Community Cloud.
3. Create a new app and select that repository and `app.py`.
4. After deployment, share the generated web URL.

For private/company data, use an organization-approved hosting service and access controls rather than a public deployment.

## Data notes

- Seven dates and eight fractions are included.
- Fraction volumes are 500, 500, 50, 50, 50, 50, 400 and 400 μL.
- Explicit `Not detected` values are coded as zero.
- Dashes in the 17 Nov PLA/Cluster cells remain missing values pending confirmation.
- Values were transcribed from supplied images and should be checked against original spreadsheets before formal publication or external use.
