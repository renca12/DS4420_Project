import streamlit as st

st.title('DS4420 Project App Deployment Test')
st.write('Heyyyyyy!')

name = st.text_input('What\'s your name?')
if name:
    st.write(f'whaddup, {name}!')

age = st.slider('How old are you:', 0, 100, 25)
if age < 18:
    st.write(f'ur small.')
if age >= 18 and age <= 30:
    st.write(f"wowwwww")
if age > 30:
    st.write(f"you're maybe slightly older than I expected...")

# app name: https://ds4420-project.streamlit.app/
