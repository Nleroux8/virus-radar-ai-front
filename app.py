import streamlit as st
import requests

"""
# Virus Radar AI : Is this virus strand pathogenic ?
"""

api_url = st.secrets['API_URL']

params = {
    'param_1' : 1
}
response = requests.get(api_url, params=params).json()
