import re
import requests
import streamlit as st
from st_files_connection import FilesConnection
from streamlit_extras.let_it_rain import rain

st.markdown('# Virus Radar AI : Is this virus strand pathogenic ?', text_alignment='center')
st.space(size="small")

model_path = ""
api_url = st.secrets['API_URL']
bucket_name = st.secrets['BUCKET_NAME']
conn = st.connection('gcs', type=FilesConnection)

def get_available_models(bucket_name: str, prefix: str = "models"):
    paths = conn.fs.ls(f"{bucket_name}/{prefix}")

    return {
        path.rsplit("/", 1)[-1].removesuffix("_.joblib").removesuffix("_.keras"): path.removeprefix(f"{bucket_name}/")
        for path in paths
    }

available_models = get_available_models(bucket_name)

# selected_model = st.selectbox(
#     "Which model would you like to use for your predictions?",
#     options=list(available_models.keys()),
#     index=None,
#     placeholder="Select model...",
# )

# if selected_model:
#     model_path = available_models[selected_model]
#     st.write(f"Selected model: `{selected_model}`")
#     st.write(f"Model path: `{model_path}`")

st.session_state['sequence'] = st.session_state.get('sequence', '')

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Pathogenic sequence", use_container_width=True, type="secondary"):
            response = requests.get(f"{api_url}/random_sequence", params={'pathogenicity': 1}).json()
            st.session_state['sequence'] = response['sequence']
with col2:
    if st.button("Random sequence", use_container_width=True, type="secondary"):
            response = requests.get(f"{api_url}/random_sequence").json()
            st.session_state['sequence'] = response['sequence']
with col3:
    if st.button("Non-pathogenic sequence", use_container_width=True, type="secondary"):
        response = requests.get(f"{api_url}/random_sequence", params={'pathogenicity': 0}).json()
        st.session_state['sequence'] = response['sequence']

sequence = st.text_input("Enter a nucleotide sequence (A, T, C, G):", value="", key="sequence")


params = {
    # 'model_path': model_path,
    'sequence' : sequence
}

st.write("")

col4, col5, col6 = st.columns(3)
with col5:
    if st.button('Predict', use_container_width=True, type="primary"):
        if not re.fullmatch(r'[ATCG]+', sequence.upper()):
            st.error("Invalid nucleotide sequence. Please enter a sequence containing only A, T, C & G")
        else:
            response_prediction = requests.get(f"{api_url}/prediction", params=params).json()
            st.session_state['response_prediction'] = response_prediction

result = st.empty()
if 'response_prediction' in locals():
    is_pathogenic = response_prediction['pathogenicity'] != 0
    verdict = "Pathogenic" if is_pathogenic else "Not Pathogenic"
    sentence = f"The model predicted that the sequence is {'' if is_pathogenic else 'not '}pathogenic."

    result.markdown(f"# {verdict}", text_alignment='center')
    if verdict == 'Pathogenic':
        rain(emoji="💀", font_size=64, falling_speed=5, animation_length="infinite")
    else:
        st.balloons()

st.space(size="small")
_, col, _ = st.columns([1, 6, 1])
col.image("https://64.media.tumblr.com/0c2cb4673821da4a44c4e35cbc31119c/95a527a37cf8f982-83/s540x810/a04978f3437ec91e41861398926edb797fc1c9be.gif")
