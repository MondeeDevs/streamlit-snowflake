# Integrasi API Eksternal - Streamlit in Snowflake

Aplikasi demo Streamlit in Snowflake untuk integrasi API publik:

- Open-Meteo Geocoding API untuk mencari koordinat kota.
- Open-Meteo Forecast API untuk mengambil cuaca real-time.
- TheMealDB API untuk mencari resep makanan.

## Struktur Folder

```text
.
+-- app/
|   +-- streamlit_app.py
+-- docs/
|   +-- architecture.md
+-- sql/
|   +-- deploy_streamlit.sql
+-- .gitignore
+-- README.md
+-- requirements.txt
```

## Cara Deploy ke Snowflake

1. Ganti placeholder di `sql/deploy_streamlit.sql`:
   - `<DATABASE_NAME>`
   - `<SCHEMA_NAME>`
   - `<WAREHOUSE_NAME>`
   - `<APP_OWNER_ROLE>`

2. Jalankan SQL sampai tahap pembuatan stage.

3. Upload file aplikasi ke stage:

```sql
PUT file://app/streamlit_app.py @streamlit_external_api_stage/app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

4. Jalankan bagian `CREATE OR REPLACE STREAMLIT external_api_app`.

5. Buka app `external_api_app` dari Snowsight.

## Domain External Access

Network rule mengizinkan domain berikut:

```text
geocoding-api.open-meteo.com:443
api.open-meteo.com:443
www.themealdb.com:443
```

## Menjalankan Lokal

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```
