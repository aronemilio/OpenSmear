"""Interfaz web ligera (MVP) para inferencia visual en OpenSmear."""

import streamlit as st

st.set_page_config(page_title="OpenSmear", layout="wide")
st.title("OpenSmear — Prototipo de inferencia visual")
st.warning(
    "Prototipo de investigación y aprendizaje. No constituye una herramienta de diagnóstico médico."
)

uploaded = st.file_uploader("Sube una imagen de frotis sanguíneo", type=["png", "jpg", "jpeg", "tif"])
if uploaded is not None:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Original")
        st.image(uploaded, use_container_width=True)
    with col2:
        st.subheader("Anotada (pendiente de modelo)")
        st.info("Conecta el módulo de inferencia en src/models/ para mostrar detecciones y conteos.")
