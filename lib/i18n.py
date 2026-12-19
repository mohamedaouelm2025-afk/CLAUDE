"""Tiny language helper."""
import streamlit as st


def lang() -> str:
    return st.session_state.get("lang", "en")
