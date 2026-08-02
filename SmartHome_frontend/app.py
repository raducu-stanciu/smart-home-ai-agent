import streamlit as st
import requests

#Setting the title of the Streamlit app
st.set_page_config(
    page_title="Smart Home Agent",
    page_icon="🏠",
    layout="wide"
)

# Adress of the Api FastAPI
API_URL = "http://localhost:8000"

st.title("Smart Home Agent")
st.write("Sensors monitoring in real-time and assistant for your smart home")

##------------------------------
## 1. Dasboard
##------------------------------
@st.fragment(run_every="3s")
def render_dashboard():
    st.header("Dashboard")


    def get_latest_data():
        try:
            response = requests.get(f"{API_URL}/latest", timeout=2)
            if response.status_code == 200:
                return response.json()
        except Exception:
            return None
        return None
    latest_info = get_latest_data()

    if latest_info and "data" in latest_info:
        data = latest_info["data"]
        timestamp = latest_info.get("received_at", "N/A")

        # create a column for each sensor

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Temperature (°C)", value=f'{data.get("Temperature", 0):.2f} °C')
        col2.metric("LightLevel", value=f'{data.get("LightLevel", 0):}%')
        col3.metric("Motion Detected", value="Yes" if data.get("Motion", False) else "No")
        col4.metric("Sound", value= "Yes" if data.get("Sound" ) else "No")

        st.caption(f"Last updated: {timestamp}")

    else:
        st.warning("No data available. Please check the API connection.")
render_dashboard()        

st.divider()

#------------------------------
## 2. Agent
#------------------------------

st.header("Agent chat")

#Initialize history in session state

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your smart home assistant. How can I help you today?"}  # Salut! Sunt asistentul tău Smart Home. Cu ce te pot ajuta legat de datele senzorilor?  # Hello! I am your smart home assistant. How can I help you today?
    ]

# display messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input area for user to type message
if user_prompt := st.chat_input("Type your message here..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(user_prompt)

    # Send user message to FastAPI and get response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):  # Agentul analizează baza de date...
            try:
                payload = {"question": user_prompt}
                response = requests.post(f"{API_URL}/api/ask", json=payload, timeout=45)
                if response.status_code == 200:
                    answer = response.json().get("answer", "Sorry, I couldn't find an answer.") # Nu am primit niciun răspuns.
                else:
                    answer = f"Error: {response.status_code} " # Nu am primit niciun răspuns.
            except Exception as e:
                answer = f"I couldn't reach the API. Please check your connection. Error: {str(e)}" # Nu am putut ajunge la API. Vă rugăm să verificați conexiunea.

            st.markdown(answer)

#----------------
## 3. Save the answer in the chat history
    st.session_state.messages.append({"role": "assistant", "content": answer})


 
