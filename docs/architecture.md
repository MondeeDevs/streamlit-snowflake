# Arsitektur

## External Layer

Aplikasi menggunakan API publik:

- Open-Meteo Geocoding untuk mengubah nama kota menjadi koordinat.
- Open-Meteo Forecast untuk mengambil cuaca real-time berdasarkan koordinat.
- TheMealDB untuk pencarian resep dan detail makanan.

## Security & Network Layer

Snowflake membutuhkan `NETWORK RULE` dan `EXTERNAL ACCESS INTEGRATION` agar Streamlit in Snowflake bisa melakukan request keluar.

Konfigurasi ada di:

```text
sql/deploy_streamlit.sql
```

## Logic Layer

File utama:

```text
app/streamlit_app.py
```

Fungsi penting:

- `request_json()` untuk HTTP request.
- `search_city()` untuk geocoding kota.
- `get_weather()` untuk cuaca real-time.
- `search_meals_by_ingredient()` untuk resep berdasarkan bahan.
- `search_meals_by_name()` untuk resep berdasarkan nama.
- `get_meal_detail()` untuk detail resep.

## UI Layer

Streamlit menyediakan dua mode:

- `Geo + cuaca`
- `Pencari resep`
