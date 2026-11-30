# Tablero de videojuegos con la API de RAWG
# Herramientas de Visualización · Unidad III · Evaluación: tablero publicado con tu propia API
# Universidad Politécnica de Querétaro
#
# El token de la API vive en .streamlit/secrets.toml (local) y en los
# Secrets de Streamlit Cloud. NUNCA se escribe en este archivo ni en el repo.

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import streamlit as st

# Paleta del curso
GRIS = "#B9C3D1"
AZUL = "#1C4C9A"
AMARILLO = "#E69F00"
CELESTE = "#56B4E9"
VERDE = "#009E73"
AZUL_OSCURO = "#0072B2"

API_URL = "https://api.rawg.io/api/games"
PAGE_SIZE = 40
MIN_REGISTROS = 200
MAX_PAGINAS = 12


def obtener_token():
    """Lee el token de Streamlit secrets. Si falta, avisa y detiene la app."""
    try:
        token = st.secrets["mi_token"]
    except Exception:
        token = None
    if not token:
        st.error(
            "Falta el token de la API de RAWG. "
            "Crea el archivo .streamlit/secrets.toml con la línea "
            'mi_token = "tu-llave-de-RAWG" (o pega la llave en los Secrets '
            "de Streamlit Cloud) y vuelve a cargar la app."
        )
        st.stop()
    return token


def limpiar_juegos(registros):
    """Convierte la lista cruda de la API en un DataFrame limpio.

    Se descartan los juegos sin rating o sin fecha de lanzamiento.
    El género que se usa para agrupar es el primer género de cada juego.
    """
    filas = []
    for juego in registros:
        rating = juego.get("rating")
        released = juego.get("released")
        if rating is None or released is None:
            continue
        try:
            fecha = pd.to_datetime(released)
        except Exception:
            continue
        generos = juego.get("genres") or []
        genero = generos[0].get("name") if generos else "Sin género"
        filas.append(
            {
                "nombre": juego.get("name", "Sin nombre"),
                "rating": float(rating),
                "ratings_count": int(juego.get("ratings_count") or 0),
                "metacritic": juego.get("metacritic"),
                "playtime": juego.get("playtime") or 0,
                "released": fecha,
                "anio": fecha.year,
                "genero": genero,
            }
        )
    df = pd.DataFrame(filas)
    if not df.empty:
        df["metacritic"] = pd.to_numeric(df["metacritic"], errors="coerce")
    return df


@st.cache_data
def cargar_juegos(token):
    """Descarga juegos de RAWG hasta tener al menos 200 registros limpios.

    Devuelve None si la API falla, para que la app avise sin tronar.
    """
    registros = []
    try:
        for pagina in range(1, MAX_PAGINAS + 1):
            respuesta = requests.get(
                API_URL,
                params={"key": token, "page": pagina, "page_size": PAGE_SIZE},
                timeout=15,
            )
            if respuesta.status_code != 200:
                return None
            resultados = respuesta.json().get("results", [])
            if not resultados:
                break
            registros.extend(resultados)
            if len(limpiar_juegos(registros)) >= MIN_REGISTROS:
                break
    except requests.RequestException:
        return None
    return limpiar_juegos(registros)


def filtrar_juegos(df, generos, anio_min, anio_max, rating_min):
    """Aplica los tres controles de la barra lateral al DataFrame."""
    filtrado = df[
        (df["genero"].isin(generos))
        & (df["anio"] >= anio_min)
        & (df["anio"] <= anio_max)
        & (df["rating"] >= rating_min)
    ]
    return filtrado


def calcular_metricas(df):
    """Las cuatro tarjetas de arriba."""
    return {
        "juegos": len(df),
        "rating_promedio": df["rating"].mean(),
        "metacritic_promedio": df["metacritic"].mean(),
        "total_resenas": int(df["ratings_count"].sum()),
    }


def fig_histograma(df):
    """Distribución: ¿cómo se reparten los ratings? ¿Hay casos extremos?"""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(df["rating"], bins=10, range=(1, 5), color=AZUL, edgecolor="white")
    # El hallazgo: el intervalo donde se concentra la mayoría de los juegos.
    conteos, bordes = np.histogram(df["rating"], bins=10, range=(1, 5))
    i = int(conteos.argmax())
    ax.set_title(
        f"La mayoría de los juegos califica entre {bordes[i]:.1f} y {bordes[i + 1]:.1f} de rating",
        fontsize=12,
        color="#111111",
    )
    ax.set_xlabel("Rating (escala 1–5)")
    ax.set_ylabel("Número de juegos")
    ax.set_facecolor("#F4F6F9")
    fig.tight_layout()
    return fig


def fig_genero(df):
    """Comparación: ¿qué género tiene el rating promedio más alto?"""
    por_genero = df.groupby("genero")["rating"].mean().sort_values(ascending=False)
    por_genero = por_genero.head(10)
    colores = [AMARILLO if g == por_genero.index[0] else AZUL for g in por_genero.index]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(por_genero.index[::-1], por_genero.values[::-1], color=colores[::-1])
    ax.set_title(
        f"Los juegos de {por_genero.index[0]} tienen el rating promedio más alto",
        fontsize=12,
        color="#111111",
    )
    ax.set_xlabel("Rating promedio (escala 1–5)")
    ax.set_ylabel("Género")
    ax.set_xlim(0, 5)
    ax.set_facecolor("#F4F6F9")
    fig.tight_layout()
    return fig


def fig_dispersion(df):
    """Relación: ¿Metacritic y rating se mueven juntos?"""
    datos = df.dropna(subset=["metacritic"])
    corr = datos["metacritic"].corr(datos["rating"])
    if corr >= 0.3:
        frase = "se mueven juntos"
    elif corr <= -0.3:
        frase = "se mueven en sentido opuesto"
    else:
        frase = "apenas se mueven juntos"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.scatter(datos["metacritic"], datos["rating"], color=AZUL_OSCURO, alpha=0.55, s=28)
    ax.set_title(
        f"Metacritic y rating {frase} (correlación r = {corr:.2f})",
        fontsize=12,
        color="#111111",
    )
    ax.set_xlabel("Metacritic (escala 0–100)")
    ax.set_ylabel("Rating (escala 1–5)")
    ax.set_xlim(0, 100)
    ax.set_ylim(1, 5)
    ax.set_facecolor("#F4F6F9")
    fig.tight_layout()
    return fig


def fig_evolucion(df):
    """Evolución: ¿cómo cambió el rating promedio con los años?"""
    por_anio = df.groupby("anio")["rating"].mean().sort_index()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(por_anio.index, por_anio.values, color=AZUL, marker="o", linewidth=2)
    primero, ultimo = por_anio.iloc[0], por_anio.iloc[-1]
    verbo = "subió" if ultimo >= primero else "bajó"
    ax.set_title(
        f"El rating promedio {verbo} de {primero:.2f} en {por_anio.index[0]} "
        f"a {ultimo:.2f} en {por_anio.index[-1]}",
        fontsize=12,
        color="#111111",
    )
    ax.set_xlabel("Año de lanzamiento")
    ax.set_ylabel("Rating promedio (escala 1–5)")
    ax.set_ylim(1, 5)
    ax.set_facecolor("#F4F6F9")
    fig.tight_layout()
    return fig


def main():
    st.set_page_config(
        page_title="Tablero de videojuegos — RAWG", layout="wide"
    )
    st.title("Tablero de videojuegos con la API de RAWG")
    st.caption(
        "Datos de RAWG Video Games Database (rawg.io). "
        "Cada control de la barra lateral cambia lo que se muestra en todo el tablero."
    )

    token = obtener_token()
    df = cargar_juegos(token)
    if df is None:
        st.error(
            "No se pudo consultar la API de RAWG. Revisa que el token sea válido "
            "y que tengas conexión a internet, y vuelve a cargar la app."
        )
        st.stop()
    if df.empty:
        st.error("La API de RAWG no devolvió juegos. Intenta de nuevo más tarde.")
        st.stop()

    # --- Controles en la barra lateral (los tres cambian todo lo que se muestra) ---
    st.sidebar.header("Filtros")
    generos_disponibles = sorted(df["genero"].unique())
    generos = st.sidebar.multiselect(
        "Género", generos_disponibles, default=generos_disponibles
    )
    anio_min_dato, anio_max_dato = int(df["anio"].min()), int(df["anio"].max())
    anio_min, anio_max = st.sidebar.slider(
        "Año de lanzamiento",
        min_value=anio_min_dato,
        max_value=anio_max_dato,
        value=(anio_min_dato, anio_max_dato),
    )
    rating_min = st.sidebar.slider(
        "Rating mínimo", min_value=0.0, max_value=5.0, value=0.0, step=0.1
    )

    filtrado = filtrar_juegos(df, generos, anio_min, anio_max, rating_min)
    if filtrado.empty:
        st.warning(
            "No hay juegos con esos filtros. Baja el rating mínimo, amplía "
            "el rango de años o elige más géneros."
        )
        st.stop()

    # --- Indicadores arriba ---
    metricas = calcular_metricas(filtrado)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Juegos mostrados", f"{metricas['juegos']:,}".replace(",", " "))
    col2.metric("Rating promedio", f"{metricas['rating_promedio']:.2f} / 5")
    col3.metric(
        "Metacritic promedio",
        f"{metricas['metacritic_promedio']:.1f} / 100"
        if pd.notna(metricas["metacritic_promedio"])
        else "Sin datos",
    )
    col4.metric(
        "Total de reseñas", f"{metricas['total_resenas']:,}".replace(",", " ")
    )

    # --- Las cuatro gráficas ---
    st.subheader("Distribución: ¿cómo se reparten los ratings?")
    st.pyplot(fig_histograma(filtrado))

    st.subheader("Comparación: ¿qué género tiene más rating?")
    st.pyplot(fig_genero(filtrado))

    st.subheader("Relación: ¿Metacritic y rating se mueven juntos?")
    st.pyplot(fig_dispersion(filtrado))

    st.subheader("Evolución: ¿cómo cambió el rating con el tiempo?")
    st.pyplot(fig_evolucion(filtrado))

    # --- Ver y descargar los datos ---
    st.subheader("Ver y descargar los datos")
    st.dataframe(
        filtrado[
            ["nombre", "genero", "rating", "ratings_count", "metacritic", "playtime", "released"]
        ].sort_values("rating", ascending=False),
        width="stretch",
    )
    st.download_button(
        "Descargar los datos filtrados (CSV)",
        data=filtrado.to_csv(index=False).encode("utf-8"),
        file_name="juegos_rawg_filtrados.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
