# Tablero de videojuegos con la API de RAWG

Evaluación de la Unidad III — Herramientas de Visualización (UPQ).
Tablero publicado en Streamlit que consume la API de RAWG Video Games Database
(https://rawg.io/apidocs) con llave gratuita.

## Qué muestra

- **4 tarjetas:** juegos mostrados, rating promedio, Metacritic promedio y total de reseñas.
- **4 gráficas** (3 tipos de pregunta):
  1. Distribución — histograma del rating.
  2. Comparación — rating promedio por género.
  3. Relación — dispersión Metacritic vs. rating.
  4. Evolución — rating promedio por año de lanzamiento.
- **3 controles** en la barra lateral que cambian todo lo que se muestra:
  género, rango de años de lanzamiento y rating mínimo.
- Tabla con los datos filtrados y botón para descargarlos en CSV.

## Cómo correrlo en local

1. Consigue tu llave gratis en https://rawg.io/apidocs (plan Free, al momento).
2. Crea el archivo `.streamlit/secrets.toml` con:
   `mi_token = "tu-llave-de-RAWG"`
   (hay un ejemplo en `secrets.toml.ejemplo`).
3. Instala las dependencias: `pip install -r requirements.txt`
4. Corre: `streamlit run dashboard_rawg.py`

El token **nunca** va en el código ni en el repositorio: en Streamlit Cloud
se pega en la sección Secrets de la app.

## Checklist de la rúbrica

- [x] App publicada y abre desde cualquier red (Streamlit Cloud, repo público).
- [x] 4 gráficas de al menos 3 tipos de pregunta.
- [x] Token fuera del repositorio y la app funciona igual (solo en Secrets).
- [x] Los controles modifican de verdad lo que se muestra.
- [x] La app no truena: avisa si falta el token, si falla la API o si no hay datos.
- [x] La consulta a la API va en una función con `@st.cache_data`.
- [x] Títulos con el hallazgo, ejes con nombre y unidad, paleta del curso.
- [x] Reporte (reporte.pdf) aparte, con la interpretación de las gráficas.
