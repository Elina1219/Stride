from pathlib import Path
import base64
import streamlit as st


def show_navbar():

    logo = Path("assets/logo1.png")

    encoded = base64.b64encode(
        logo.read_bytes()
    ).decode()

    st.markdown(
        f"""
<div class="navbar">

<div class="logo">

<img src="data:image/png;base64,{encoded}">

</div>

<div class="menu">

<a href="#home">Home</a>

<a href="#features">Features</a>

<a href="#goals">Goals</a>

<a href="#analytics">Analytics</a>

<a href="#">Dashboard</a>

<a href="#">Login</a>


</div>

</div>
""",
        unsafe_allow_html=True,
    )