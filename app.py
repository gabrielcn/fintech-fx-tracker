import streamlit as st
import requests
import time

# ==========================
# CONFIG
# ==========================
st.set_page_config(page_title="Fintech FX Tracker", page_icon="💱", layout="centered")

if "last_price" not in st.session_state:
    st.session_state.last_price = None
if "base_select" not in st.session_state:
    st.session_state.base_select = "🇺🇸 USD - United States Dollar"
if "target_select" not in st.session_state:
    st.session_state.target_select = "🇧🇷 BRL - Brazilian Real"



# ==========================
# LANG
# ==========================
LANG = {
    "pt": {
        "title": "Conversor Monetário",
        "from": "De",
        "to": "Para",
        "amount": "Valor",
        "alert": "🔔 Avisar quando atingir:",
        "auto": "Atualização automática",
        "interval": "Atualizar a cada (segundos)",
        "same": "Escolhe moedas diferentes 😅",
        "api_fail": "API deu piti 🥲 tenta de novo.",
        "converted": "💱 Conversão Atual",
        "hit": "🔔 Atingiu",
        "swap": "Inverter Moedas"
    },
    "en": {
        "title": "Currency Converter",
        "from": "From",
        "to": "To",
        "amount": "Amount",
        "alert": "🔔 Alert when reaches:",
        "auto": "Auto Refresh",
        "interval": "Refresh every (seconds)",
        "same": "Choose different currencies 😅",
        "api_fail": "API failed 🥲 try again.",
        "converted": "💱 Current Conversion",
        "hit": "🔔 Hit",
        "swap": "Swap Currencies"
    },
    "es": {
        "title": "Conversor de Divisas",
        "from": "De",
        "to": "A",
        "amount": "Cantidad",
        "alert": "🔔 Avisar cuando llegue a:",
        "auto": "Actualización automática",
        "interval": "Actualizar cada (segundos)",
        "same": "Elige monedas diferentes 😅",
        "api_fail": "La API falló 🥲 intenta otra vez.",
        "converted": "💱 Conversión Actual",
        "hit": "🔔 Alcanzó",
        "swap": "Invertir Monedas"
    }
}

lang_choice = st.sidebar.selectbox("🌎 Language / Idioma / Idioma", ["Português", "English", "Español"])
lang_key = "pt" if lang_choice == "Português" else "en" if lang_choice == "English" else "es"
T = LANG[lang_key]


# ==========================
# THEME MODE
# ==========================
theme = st.sidebar.radio("🎨 Theme", ["Dark", "Light"])

if theme == "Dark":
    st.markdown("""
    <style>
    html, body, [class*="css"] {background:#000 !important;color:white !important;}
    .title{font-size:28px;font-weight:800;}
    .card{
        background:linear-gradient(145deg,#0d0d0d,#060606);
        border-radius:20px;padding:18px;margin-top:10px;
        box-shadow:0px 10px 40px rgba(255,255,255,0.08);
        border:1px solid rgba(255,255,255,0.18);
    }
    [data-testid="stMetricValue"]{color:#FFD700;}
    </style>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    html, body, [class*="css"] {background:#fafafa !important;color:#000 !important;}
    .title{font-size:28px;font-weight:800;color:black;}
    .card{
        background:white;border-radius:20px;padding:18px;margin-top:10px;
        box-shadow:0px 10px 30px rgba(0,0,0,0.08);
        border:1px solid rgba(0,0,0,0.08);
    }
    [data-testid="stMetricValue"]{color:#000;}
    </style>""", unsafe_allow_html=True)


# ==========================
# HEADER
# ==========================
st.markdown(f'<div class="title">Fintech FX Tracker</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitle">{T["title"]}</div>', unsafe_allow_html=True)


# ==========================
# FLAGS + LABEL
# ==========================
currency_options = {
    "🇺🇸 USD - United States Dollar": "USD",
    "🇪🇺 EUR - Euro": "EUR",
    "🇧🇷 BRL - Brazilian Real": "BRL",
    "🇬🇧 GBP - British Pound": "GBP"
}

def clean_currency(text):
    return currency_options[text]


# ==========================
# API
# ==========================
def get_rate(base, target):
    try:
        res = requests.get(f"https://api.frankfurter.app/latest?from={base}&to={target}").json()
        return float(res["rates"][target])
    except:
        return None


# ==========================
# UI
# ==========================
st.markdown('<div class="card">', unsafe_allow_html=True)

col1, mid, col2 = st.columns([4,1,4])

with col1:
    st.session_state.base_select = st.selectbox(T["from"], list(currency_options.keys()), index=list(currency_options.keys()).index(st.session_state.base_select))
with col2:
    st.session_state.target_select = st.selectbox(T["to"], list(currency_options.keys()), index=list(currency_options.keys()).index(st.session_state.target_select))

with mid:
    if st.button(f"🔁 {T['swap']}"):
        temp = st.session_state.base_select
        st.session_state.base_select = st.session_state.target_select
        st.session_state.target_select = temp

base = clean_currency(st.session_state.base_select)
target = clean_currency(st.session_state.target_select)

amount = st.number_input(T["amount"], min_value=1.0, value=100.0)
alert_value = st.number_input(T["alert"], min_value=0.0, value=5.0)

auto_refresh = st.checkbox(T["auto"], value=True)
refresh_seconds = st.slider(T["interval"], 5, 60, 10)


# ==========================
# CONVERSION
# ==========================
if base == target:
    st.warning(T["same"])
else:
    rate = get_rate(base, target)

    if rate is None:
        st.error(T["api_fail"])
    else:
        result = rate * amount
        status = "➖"
        if st.session_state.last_price is not None:
            status = "📈" if rate > st.session_state.last_price else "📉" if rate < st.session_state.last_price else "➖"
        st.session_state.last_price = rate

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader(T["converted"])

        c1, c2, c3 = st.columns(3)
        c1.metric(f"1 {base}", f"{round(rate,4)} {target}")
        c2.metric(f"{amount} {base}", f"{round(result,2)} {target}")
        c3.write(f"### {status}")

        if rate >= alert_value:
            st.success(f"{T['hit']} {rate} {target}")

        st.markdown("</div>", unsafe_allow_html=True)


# ==========================
# AUTO REFRESH
# ==========================
if auto_refresh:
    time.sleep(refresh_seconds)
    st.rerun()
