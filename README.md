# Country Explorer

Aplicación web que combina tres APIs para mostrar una ficha completa de cualquier país: datos generales, clima actual en su capital y descripción en español de Wikipedia.

---

## APIs utilizadas

### 1. RestCountries API
- **URL base:** `https://restcountries.com/v3.1`
- **Ruta usada:** `GET /name/{nombre_del_pais}`
- **Ejemplo:** `https://restcountries.com/v3.1/name/Spain`
- **API key:** No necesaria
- **Datos obtenidos:** nombre oficial, bandera, capital, región, población, área, zona horaria, código de país y traducción del nombre al español.

### 2. OpenWeatherMap API
- **URL base:** `https://api.openweathermap.org/data/2.5`
- **Ruta usada:** `GET /weather?q={ciudad}&appid={key}&units=metric&lang=es`
- **Ejemplo:** `https://api.openweathermap.org/data/2.5/weather?q=Madrid&appid=...`
- **API key:** **Sí necesaria** — ver sección de configuración más abajo.
- **Datos obtenidos:** temperatura, sensación térmica, mínima/máxima, humedad, viento y descripción del tiempo.

### 3. Wikipedia REST API (español)
- **URL base:** `https://es.wikipedia.org/api/rest_v1`
- **Ruta usada:** `GET /page/summary/{titulo}`
- **Ejemplo:** `https://es.wikipedia.org/api/rest_v1/page/summary/España`
- **API key:** No necesaria
- **Datos obtenidos:** resumen del artículo en español, imagen en miniatura y enlace a la página completa.

---

## Relación entre las APIs

Las tres APIs se complementan para mostrar una ficha completa de un país:

1. **RestCountries** devuelve los datos básicos del país, incluyendo el nombre de su **capital** y su **nombre en español**.
2. La capital se pasa a **OpenWeatherMap** para obtener el clima actual en esa ciudad.
3. El nombre en español del país se pasa a **Wikipedia en español** para obtener un resumen enciclopédico en español.

Con una sola búsqueda el usuario ve datos geopolíticos, condiciones meteorológicas en directo y contexto histórico, todo en una sola página.

---

## Configuración de la API key

1. Entra en [https://openweathermap.org/api](https://openweathermap.org/api) y crea una cuenta gratuita.
2. Ve a tu perfil → **API Keys** y copia tu clave.
3. Abre `explorerproyect/settings.py` y sustituye el valor:

```python
OPENWEATHER_API_KEY = 'PON_TU_API_KEY_AQUI'
```

> Las claves nuevas pueden tardar hasta 2 horas en activarse.

---

## Instalación y arranque

```bash
# 1. Activar el entorno virtual
.venv\Scripts\activate

# 2. Instalar dependencias (solo la primera vez)
pip install -r requirements.txt

# 3. Arrancar el servidor
python manage.py runserver
```

Abre el navegador en `http://127.0.0.1:8000`.

---

## Mecanismo de caché

La caché está implementada en `explorerapp/cache.py` con una clase `SimpleCache` propia, sin librerías externas.

Funciona con un diccionario Python que guarda cada respuesta junto con la hora en que se recibió:

- Si el dato tiene menos de **10 minutos**, se devuelve directamente sin llamar a la API.
- Si han pasado más de 10 minutos, se elimina y se vuelve a consultar la API.
- Cada una de las tres APIs tiene su propia clave en la caché (`country:spain`, `weather:madrid`, `wiki:españa`).

En la página de resultados cada sección muestra un badge que demuestra si el dato viene de caché o de la API:
- **✔ caché** (verde): el dato se sirvió desde la caché local, sin llamar a la API.
- **API en vivo** (gris): se hizo una nueva petición a la API externa.

---

## Interacción del usuario

- **Buscador:** campo de texto libre para buscar cualquier país.
- **Países sugeridos:** botones de acceso rápido a países populares.
- **Historial de búsquedas recientes:** aparece automáticamente en la página de inicio con los últimos 6 países buscados durante la sesión.

---

## Estructura de ficheros

```
consumoAPI/
├── manage.py
├── requirements.txt
├── README.md
├── explorerproyect/
│   ├── settings.py         <- aquí va la API key de OpenWeatherMap
│   └── urls.py
└── explorerapp/
    ├── views.py            <- lógica y llamadas a las 3 APIs
    ├── urls.py             <- rutas /  y /country/
    ├── cache.py            <- caché en memoria
    └── templates/
        └── explorerapp/
            ├── index.html  <- página de búsqueda + historial
            └── country.html <- página de resultados
```

---

## Capturas de pantalla

### Página de inicio — buscador e historial
![Página de inicio](screenshots/01_inicio.png)

Muestra el buscador con campo de texto, el historial de búsquedas recientes (en verde) y los botones de países sugeridos.

### Página de resultados — datos del país (RestCountries API)
![RestCountries](screenshots/02_pais.png)

Muestra la bandera, nombre oficial y tarjetas con capital, región, población, área, código y zona horaria. El badge indica si el dato viene de caché o de la API.

### Página de resultados — clima en la capital (OpenWeatherMap API)
![OpenWeatherMap](screenshots/03_clima.png)

Muestra temperatura actual, sensación térmica, mínima/máxima, humedad, velocidad del viento y descripción meteorológica.

### Página de resultados — descripción en español (Wikipedia API)
![Wikipedia](screenshots/04_wiki.png)

Muestra la imagen del artículo, un párrafo de descripción en español y un enlace para leer más en Wikipedia.
