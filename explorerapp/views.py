import requests
from django.shortcuts import render
from django.conf import settings

from .cache import SimpleCache

# Una sola instancia de caché compartida para toda la app
cache = SimpleCache(ttl_seconds=600)

# Lista de búsquedas recientes (máximo 6)
recent_searches = []


# --- API 1: RestCountries ---
# Ruta: GET https://restcountries.com/v3.1/name/{nombre}
# Sin API key necesaria
def get_country(name):
    key = f"country:{name.lower()}"
    cached = cache.get(key)
    if cached:
        return cached, True     # devolvemos (datos, desde_cache)

    response = requests.get(f"https://restcountries.com/v3.1/name/{name}", timeout=5)
    if response.status_code != 200:
        return None, False

    data = response.json()[0]   # primer resultado
    cache.set(key, data)
    return data, False


# --- API 2: OpenWeatherMap ---
# Ruta: GET https://api.openweathermap.org/data/2.5/weather?q={ciudad}
# Necesita API key gratuita (configurada en settings.py)
def get_weather(city):
    key = f"weather:{city.lower()}"
    cached = cache.get(key)
    if cached:
        return cached, True

    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={
            "q": city,
            "appid": settings.OPENWEATHER_API_KEY,
            "units": "metric",
            "lang": "es",
        },
        timeout=5,
    )
    if response.status_code != 200:
        return None, False

    data = response.json()
    cache.set(key, data)
    return data, False


# --- API 3: Wikipedia ---
# Ruta: GET https://en.wikipedia.org/api/rest_v1/page/summary/{titulo}
# Sin API key necesaria
def get_wiki(topic):
    key = f"wiki:{topic.lower()}"
    cached = cache.get(key)
    if cached:
        return cached, True

    response = requests.get(
        f"https://es.wikipedia.org/api/rest_v1/page/summary/{topic}",
        headers={"User-Agent": "CountryExplorer/1.0"},
        timeout=5,
    )
    if response.status_code != 200:
        return None, False

    data = response.json()
    cache.set(key, data)
    return data, False


# --- Vistas ---

def index(request):
    return render(request, "explorerapp/index.html", {"recent_searches": recent_searches})


def country(request):
    name = request.GET.get("name", "").strip()

    if not name:
        return render(request, "explorerapp/index.html", {"error": "Escribe el nombre de un país."})

    country_data, c_cached = get_country(name)
    if country_data is None:
        return render(request, "explorerapp/index.html", {
            "error": f"No se encontró el país '{name}'.",
            "recent_searches": recent_searches,
        })

    # Guardamos en el historial si no estaba ya
    common_name = country_data["name"]["common"]
    if common_name not in recent_searches:
        recent_searches.insert(0, common_name)
        if len(recent_searches) > 6:
            recent_searches.pop()

    capital = (country_data.get("capital") or [""])[0]
    weather_data, w_cached = get_weather(capital) if capital else (None, False)

    # Usamos el nombre en español del país para buscar en Wikipedia en español
    spa_name = country_data.get("translations", {}).get("spa", {}).get("common", common_name)
    wiki_data, wiki_cached = get_wiki(spa_name)

    return render(request, "explorerapp/country.html", {
        "country":     country_data,
        "weather":     weather_data,
        "wiki":        wiki_data,
        "c_cached":    c_cached,
        "w_cached":    w_cached,
        "wiki_cached": wiki_cached,
        "cache_size":  cache.size(),
    })
