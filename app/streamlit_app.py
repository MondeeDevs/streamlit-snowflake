from datetime import datetime

import pandas as pd
import requests
import streamlit as st


OPEN_METEO_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
THEMEALDB_FILTER_URL = "https://www.themealdb.com/api/json/v1/1/filter.php"
THEMEALDB_SEARCH_URL = "https://www.themealdb.com/api/json/v1/1/search.php"
THEMEALDB_LOOKUP_URL = "https://www.themealdb.com/api/json/v1/1/lookup.php"
REQUEST_TIMEOUT = 15


st.set_page_config(
    page_title="Integrasi API Eksternal",
    page_icon=":satellite:",
    layout="wide",
)


def request_json(url, params):
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=900, show_spinner=False)
def search_city(city_name):
    payload = request_json(
        OPEN_METEO_GEOCODING_URL,
        {
            "name": city_name,
            "count": 5,
            "language": "id",
            "format": "json",
        },
    )
    return payload.get("results", [])


@st.cache_data(ttl=600, show_spinner=False)
def get_weather(latitude, longitude):
    return request_json(
        OPEN_METEO_FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(
                [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "weather_code",
                    "wind_speed_10m",
                ]
            ),
            "timezone": "auto",
        },
    )


@st.cache_data(ttl=1800, show_spinner=False)
def search_meals_by_ingredient(ingredient):
    payload = request_json(
        THEMEALDB_FILTER_URL,
        {"i": ingredient},
    )
    return payload.get("meals") or []


@st.cache_data(ttl=1800, show_spinner=False)
def search_meals_by_name(keyword):
    payload = request_json(
        THEMEALDB_SEARCH_URL,
        {"s": keyword},
    )
    return payload.get("meals") or []


@st.cache_data(ttl=1800, show_spinner=False)
def get_meal_detail(meal_id):
    payload = request_json(
        THEMEALDB_LOOKUP_URL,
        {"i": meal_id},
    )
    meals = payload.get("meals") or []
    return meals[0] if meals else None


def weather_label(code):
    labels = {
        0: "Cerah",
        1: "Sebagian cerah",
        2: "Berawan sebagian",
        3: "Berawan",
        45: "Berkabut",
        48: "Kabut beku",
        51: "Gerimis ringan",
        53: "Gerimis sedang",
        55: "Gerimis lebat",
        61: "Hujan ringan",
        63: "Hujan sedang",
        65: "Hujan lebat",
        71: "Salju ringan",
        73: "Salju sedang",
        75: "Salju lebat",
        80: "Hujan lokal ringan",
        81: "Hujan lokal sedang",
        82: "Hujan lokal lebat",
        95: "Badai petir",
        96: "Badai petir dengan hujan es",
        99: "Badai petir berat",
    }

    try:
        return labels.get(int(code), "Tidak diketahui")
    except (TypeError, ValueError):
        return "Tidak diketahui"


def city_option_label(city):
    country = city.get("country", "-")
    admin = city.get("admin1")
    suffix = f"{admin}, {country}" if admin else country
    return f"{city.get('name', '-')}, {suffix}"


def parse_meal_ingredients(meal):
    rows = []
    for index in range(1, 21):
        ingredient = (meal.get(f"strIngredient{index}") or "").strip()
        measure = (meal.get(f"strMeasure{index}") or "").strip()
        if ingredient:
            rows.append({"Bahan": ingredient, "Takaran": measure or "-"})
    return pd.DataFrame(rows)


def render_weather_app():
    city_name = st.text_input(
        "Nama kota",
        value="Jakarta",
        placeholder="Contoh: Jakarta, Bandung, Bangkok",
    )

    if not city_name.strip():
        st.info("Masukkan nama kota untuk mengambil data geocoding dan cuaca.")
        return

    try:
        cities = search_city(city_name.strip())
    except requests.RequestException as error:
        st.error("Gagal menghubungi API geocoding Open-Meteo.")
        st.exception(error)
        return

    if not cities:
        st.warning("Kota tidak ditemukan.")
        return

    selected_city = st.selectbox(
        "Pilih lokasi",
        cities,
        format_func=city_option_label,
    )

    latitude = selected_city["latitude"]
    longitude = selected_city["longitude"]

    st.json(
        {
            "name": selected_city.get("name"),
            "country": selected_city.get("country"),
            "admin1": selected_city.get("admin1"),
            "latitude": latitude,
            "longitude": longitude,
        }
    )

    try:
        weather = get_weather(latitude, longitude)
    except requests.RequestException as error:
        st.error("Gagal menghubungi API cuaca Open-Meteo.")
        st.exception(error)
        return

    current = weather.get("current", {})
    units = weather.get("current_units", {})
    condition = weather_label(current.get("weather_code"))

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric(
        "Suhu",
        f"{current.get('temperature_2m')} {units.get('temperature_2m', 'C')}",
    )
    metric_2.metric(
        "Terasa",
        f"{current.get('apparent_temperature')} {units.get('apparent_temperature', 'C')}",
    )
    metric_3.metric(
        "Kelembaban",
        f"{current.get('relative_humidity_2m')} {units.get('relative_humidity_2m', '%')}",
    )
    metric_4.metric(
        "Angin",
        f"{current.get('wind_speed_10m')} {units.get('wind_speed_10m', 'km/h')}",
    )

    st.subheader(condition)
    if current.get("time"):
        parsed_time = datetime.fromisoformat(current["time"])
        st.caption(f"Pembaruan data: {parsed_time:%Y-%m-%d %H:%M}")

    map_df = pd.DataFrame([{"lat": latitude, "lon": longitude}])
    st.map(map_df, latitude="lat", longitude="lon", zoom=9)


def render_recipe_app():
    search_type = st.radio(
        "Jenis pencarian",
        ["Berdasarkan bahan", "Berdasarkan nama resep"],
        horizontal=True,
    )
    keyword = st.text_input(
        "Kata kunci",
        value="chicken_breast" if search_type == "Berdasarkan bahan" else "Arrabiata",
        placeholder="Contoh bahan: chicken_breast, beef, rice",
    )

    if not keyword.strip():
        st.info("Masukkan bahan atau nama resep untuk mulai mencari.")
        return

    try:
        if search_type == "Berdasarkan bahan":
            meals = search_meals_by_ingredient(keyword.strip())
        else:
            meals = search_meals_by_name(keyword.strip())
    except requests.RequestException as error:
        st.error("Gagal menghubungi API resep TheMealDB.")
        st.exception(error)
        return

    if not meals:
        st.warning("Resep tidak ditemukan.")
        return

    st.metric("Jumlah resep ditemukan", len(meals))

    meal_options = {
        meal["strMeal"]: meal["idMeal"]
        for meal in meals
        if meal.get("strMeal") and meal.get("idMeal")
    }
    selected_name = st.selectbox("Pilih resep", list(meal_options.keys()))

    try:
        detail = get_meal_detail(meal_options[selected_name])
    except requests.RequestException as error:
        st.error("Gagal mengambil detail resep.")
        st.exception(error)
        return

    if not detail:
        st.warning("Detail resep tidak tersedia.")
        return

    image_col, detail_col = st.columns([1, 2])
    with image_col:
        if detail.get("strMealThumb"):
            st.image(detail["strMealThumb"], use_container_width=True)

    with detail_col:
        st.subheader(detail.get("strMeal", selected_name))
        meta = [
            detail.get("strCategory"),
            detail.get("strArea"),
        ]
        st.caption(" | ".join([item for item in meta if item]))

        source_url = detail.get("strSource")
        youtube_url = detail.get("strYoutube")
        links = []
        if source_url:
            links.append(f"[Sumber resep]({source_url})")
        if youtube_url:
            links.append(f"[Video]({youtube_url})")
        if links:
            st.markdown(" | ".join(links))

    ingredients = parse_meal_ingredients(detail)
    instruction = (detail.get("strInstructions") or "").strip()

    tab_ingredients, tab_instruction, tab_raw = st.tabs(
        ["Bahan", "Instruksi", "JSON Ringkas"]
    )

    with tab_ingredients:
        st.dataframe(ingredients, use_container_width=True, hide_index=True)

    with tab_instruction:
        st.write(instruction or "Instruksi tidak tersedia.")

    with tab_raw:
        st.json(
            {
                "idMeal": detail.get("idMeal"),
                "strMeal": detail.get("strMeal"),
                "strCategory": detail.get("strCategory"),
                "strArea": detail.get("strArea"),
                "strMealThumb": detail.get("strMealThumb"),
            }
        )


st.title("Integrasi API Eksternal")
st.caption("Demo Streamlit in Snowflake untuk geocoding, cuaca, dan resep publik.")

with st.sidebar:
    st.header("Mode API")
    app_mode = st.radio(
        "Pilih demo",
        ["Geo + cuaca", "Pencari resep"],
    )

    st.header("Domain yang perlu diizinkan")
    st.code(
        "\n".join(
            [
                "geocoding-api.open-meteo.com",
                "api.open-meteo.com",
                "www.themealdb.com",
            ]
        )
    )

    st.header("Endpoint valid")
    st.code(
        "\n".join(
            [
                OPEN_METEO_GEOCODING_URL + "?name=Jakarta&count=5",
                OPEN_METEO_FORECAST_URL + "?latitude=-6.2088&longitude=106.8456&current=temperature_2m",
                THEMEALDB_FILTER_URL + "?i=chicken_breast",
                THEMEALDB_SEARCH_URL + "?s=Arrabiata",
                THEMEALDB_LOOKUP_URL + "?i=52772",
            ]
        )
    )

if app_mode == "Geo + cuaca":
    render_weather_app()
else:
    render_recipe_app()
