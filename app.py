import requests
import streamlit as st
from google.cloud import storage
from st_files_connection import FilesConnection

"""
# Virus Radar AI : Is this virus strand pathogenic ?
"""

model_path = ""
api_url = st.secrets['API_URL']
bucket_name = st.secrets['BUCKET_NAME']
conn = st.connection('gcs', type=FilesConnection)


def get_available_models(bucket_name: str, prefix: str = "models/"):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blobs = bucket.list_blobs(prefix=prefix)

    return {
        blob.name.rsplit("/", 1)[-1].removesuffix("_.joblib").removesuffix("_.keras"): blob.name
        for blob in blobs
    }

available_models = get_available_models(bucket_name)

selected_model = st.selectbox(
    "Which model would you like to use for your predictions?",
    options=list(available_models.keys()),
    index=None,
    placeholder="Select model...",
)

if selected_model:
    model_path = available_models[selected_model]
    st.write(f"Selected model: `{selected_model}`")
    st.write(f"Model path: `{model_path}`")

sequence = st.text_input('Input the nucleotide sequence', '')
params = {
    'model_path': model_path,
    'sequence' : sequence
}
if st.button('Predict'):
    response = requests.get(f"{api_url}/predict", params=params).json()
    st.write(f"The model predicted that the sequence is {'not' if response['pathogenicity'] == 0 else ''} pathogenic.")
