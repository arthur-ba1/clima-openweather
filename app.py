"""Web App de consulta de condições meteorológicas.

Consome a API da OpenWeather para exibir o clima atual de uma cidade
(temperatura, descrição, indicadores e ícone) e a previsão para os
próximos 5 dias, com gráficos da variação de temperatura.
"""

import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

API_BASE = "https://api.openweathermap.org/data/2.5"
URL_ICONE = "https://openweathermap.org/img/wn/{icone}@2x.png"
TIMEOUT = 15
DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


class ErroAPI(Exception):
    """Falha de comunicação com a API ou resposta inválida."""


class CidadeNaoEncontrada(Exception):
    """A OpenWeather não reconheceu a cidade pesquisada."""


# ---------------------------------------------------------------------------
# Configuração e comunicação com a API
# ---------------------------------------------------------------------------


def obter_api_key():
    """Lê a chave da API dos Secrets do Streamlit ou de uma variável de ambiente.

    A chave nunca fica no código-fonte: localmente vai em .streamlit/secrets.toml
    (ignorado pelo git) e, na nuvem, no painel de Secrets da Streamlit Community Cloud.
    """
    try:
        chave = st.secrets["OPENWEATHER_API_KEY"]
    except (KeyError, FileNotFoundError):
        chave = os.environ.get("OPENWEATHER_API_KEY")
    return chave


def requisitar_json(endpoint, params):
    """Faz um GET em um endpoint da OpenWeather e devolve o JSON da resposta.

    Traduz os códigos de erro da API (401, 404, 429) e as falhas de rede em
    exceções específicas, para que a interface mostre mensagens claras.
    """
    try:
        resposta = requests.get(f"{API_BASE}/{endpoint}", params=params, timeout=TIMEOUT)
    except requests.exceptions.ConnectionError as erro:
        raise ErroAPI("Não foi possível conectar à OpenWeather. Verifique sua conexão.") from erro
    except requests.exceptions.Timeout as erro:
        raise ErroAPI("A OpenWeather demorou demais para responder. Tente novamente.") from erro

    if resposta.status_code == 404:
        raise CidadeNaoEncontrada()
    if resposta.status_code == 401:
        raise ErroAPI("Chave da API inválida ou ainda não ativada (chaves novas levam até 2 horas).")
    if resposta.status_code == 429:
        raise ErroAPI("Limite de requisições da API atingido. Aguarde um pouco e tente novamente.")
    if resposta.status_code != 200:
        raise ErroAPI(f"A OpenWeather retornou erro HTTP {resposta.status_code}.")

    try:
        return resposta.json()
    except ValueError as erro:
        raise ErroAPI("A OpenWeather retornou uma resposta em formato inválido.") from erro


@st.cache_data(ttl=600, show_spinner=False)
def buscar_clima_atual(cidade, api_key):
    """Endpoint: GET /data/2.5/weather?q={cidade}&units=metric&lang=pt_br"""
    params = {"q": cidade, "appid": api_key, "units": "metric", "lang": "pt_br"}
    return requisitar_json("weather", params)


@st.cache_data(ttl=600, show_spinner=False)
def buscar_previsao(cidade, api_key):
    """Endpoint: GET /data/2.5/forecast?q={cidade}&units=metric&lang=pt_br

    Retorna a previsão para 5 dias em intervalos de 3 horas (40 registros).
    """
    params = {"q": cidade, "appid": api_key, "units": "metric", "lang": "pt_br"}
    return requisitar_json("forecast", params)


# ---------------------------------------------------------------------------
# Tratamento dos dados
# ---------------------------------------------------------------------------


def extrair_clima_atual(dados):
    """Seleciona do JSON de /weather apenas os campos exibidos na tela."""
    try:
        return {
            "cidade": dados["name"],
            "pais": dados["sys"]["country"],
            "temperatura": dados["main"]["temp"],
            "sensacao": dados["main"]["feels_like"],
            "minima": dados["main"]["temp_min"],
            "maxima": dados["main"]["temp_max"],
            "umidade": dados["main"]["humidity"],
            "pressao": dados["main"]["pressure"],
            # A API devolve o vento em m/s; convertemos para km/h
            "vento": dados["wind"]["speed"] * 3.6,
            "descricao": dados["weather"][0]["description"].capitalize(),
            "icone": dados["weather"][0]["icon"],
            "fuso": dados["timezone"],
            "nascer": dados["sys"]["sunrise"],
            "por": dados["sys"]["sunset"],
        }
    except (KeyError, IndexError, TypeError) as erro:
        raise ErroAPI("A resposta da OpenWeather veio incompleta.") from erro


def montar_df_previsao(dados):
    """Converte a lista de previsões de 3 em 3 horas em DataFrame no horário local da cidade."""
    try:
        fuso = timezone(timedelta(seconds=dados["city"]["timezone"]))
        linhas = [
            {
                "horario": datetime.fromtimestamp(item["dt"], tz=fuso).replace(tzinfo=None),
                "temperatura": item["main"]["temp"],
                "sensacao": item["main"]["feels_like"],
                "umidade": item["main"]["humidity"],
                # "pop" é a probabilidade de precipitação, de 0 a 1
                "chuva": item.get("pop", 0) * 100,
                "descricao": item["weather"][0]["description"],
                "icone": item["weather"][0]["icon"],
            }
            for item in dados["list"]
        ]
    except (KeyError, IndexError, TypeError) as erro:
        raise ErroAPI("A previsão retornada pela OpenWeather veio incompleta.") from erro
    return pd.DataFrame(linhas)


def resumir_por_dia(df):
    """Agrupa a previsão por dia: mínima, máxima, chance de chuva e o ícone do meio-dia."""
    df = df.copy()
    df["dia"] = df["horario"].dt.date
    resumo = df.groupby("dia").agg(
        minima=("temperatura", "min"),
        maxima=("temperatura", "max"),
        chuva=("chuva", "max"),
    )
    # Para representar o dia, usa o registro mais próximo do meio-dia
    df["dist_meio_dia"] = (df["horario"].dt.hour - 12).abs()
    representativo = df.sort_values("dist_meio_dia").groupby("dia").first()
    resumo["icone"] = representativo["icone"].str.replace("n", "d")
    resumo["descricao"] = representativo["descricao"]
    return resumo.reset_index()


def hora_local(timestamp, fuso_segundos):
    """Converte um timestamp UNIX para HH:MM no fuso da cidade."""
    return datetime.fromtimestamp(timestamp, tz=timezone(timedelta(seconds=fuso_segundos))).strftime("%H:%M")


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------


def exibir_clima_atual(clima):
    """Card com o clima atual: ícone, temperatura, descrição e indicadores."""
    st.subheader(f"📍 {clima['cidade']}, {clima['pais']}")

    col_icone, col_temp = st.columns([1, 3])
    with col_icone:
        st.image(URL_ICONE.format(icone=clima["icone"]), width=120)
    with col_temp:
        st.markdown(f"<h1 style='margin-bottom:0'>{clima['temperatura']:.0f} °C</h1>", unsafe_allow_html=True)
        st.markdown(f"**{clima['descricao']}** · mín. {clima['minima']:.0f}° / máx. {clima['maxima']:.0f}°")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("🌡️ Sensação térmica", f"{clima['sensacao']:.1f} °C")
    col2.metric("💧 Umidade", f"{clima['umidade']}%")
    col3.metric("🌬️ Vento", f"{clima['vento']:.1f} km/h")
    col4.metric("⏲️ Pressão", f"{clima['pressao']} hPa")

    st.caption(
        f"🌅 Nascer do sol {hora_local(clima['nascer'], clima['fuso'])} · "
        f"🌇 Pôr do sol {hora_local(clima['por'], clima['fuso'])} (horário local)"
    )


def exibir_previsao_diaria(resumo):
    """Uma coluna por dia com ícone, mínima/máxima e chance de chuva."""
    st.subheader("Próximos dias")
    colunas = st.columns(len(resumo))
    for coluna, (_, dia) in zip(colunas, resumo.iterrows()):
        with coluna:
            st.markdown(f"**{DIAS_SEMANA[dia['dia'].weekday()]} {dia['dia'].strftime('%d/%m')}**")
            st.image(URL_ICONE.format(icone=dia["icone"]), width=60)
            st.markdown(f"{dia['maxima']:.0f}° / {dia['minima']:.0f}°")
            st.caption(f"{dia['descricao']} · ☔ {dia['chuva']:.0f}%")


def exibir_graficos(df, resumo):
    """Gráficos da variação prevista de temperatura (3 em 3 horas e por dia)."""
    st.subheader("Variação prevista de temperatura")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["horario"], y=df["temperatura"], name="Temperatura",
                             mode="lines+markers", line={"width": 3}))
    fig.add_trace(go.Scatter(x=df["horario"], y=df["sensacao"], name="Sensação térmica",
                             mode="lines", line={"dash": "dot"}))
    fig.update_layout(yaxis_title="°C", xaxis_title="Data e hora (local)", hovermode="x unified",
                      legend={"orientation": "h", "y": -0.25})
    st.plotly_chart(fig, width="stretch")

    rotulos = [d.strftime("%d/%m") for d in resumo["dia"]]
    fig_dias = go.Figure()
    fig_dias.add_trace(go.Bar(x=rotulos, y=resumo["maxima"], name="Máxima", text=resumo["maxima"].round(0)))
    fig_dias.add_trace(go.Bar(x=rotulos, y=resumo["minima"], name="Mínima", text=resumo["minima"].round(0)))
    fig_dias.update_layout(barmode="group", yaxis_title="°C", title="Mínima e máxima por dia",
                           legend={"orientation": "h", "y": -0.2})
    st.plotly_chart(fig_dias, width="stretch")


def main():
    st.set_page_config(page_title="Clima Agora", page_icon="🌤️", layout="wide")
    st.title("🌤️ Consulta de condições meteorológicas")
    st.caption("Dados em tempo real da API OpenWeather.")

    api_key = obter_api_key()
    if not api_key:
        st.error("Chave da API não configurada. Defina OPENWEATHER_API_KEY nos Secrets do Streamlit.")
        st.stop()

    with st.form("form_cidade"):
        cidade = st.text_input("Cidade", placeholder="Ex.: Belo Horizonte ou Paris,FR")
        enviado = st.form_submit_button("Consultar")

    cidade = cidade.strip()
    if enviado and not cidade:
        st.error("Digite o nome de uma cidade.")
        return
    if not cidade:
        return

    try:
        with st.spinner(f"Consultando o clima de {cidade}..."):
            clima = extrair_clima_atual(buscar_clima_atual(cidade, api_key))
            df_previsao = montar_df_previsao(buscar_previsao(cidade, api_key))
    except CidadeNaoEncontrada:
        st.warning(f"A cidade **{cidade}** não foi encontrada. Confira a grafia ou informe o país (ex.: Paris,FR).")
        return
    except ErroAPI as erro:
        st.error(f"⚠️ {erro}")
        return

    exibir_clima_atual(clima)
    st.divider()
    resumo = resumir_por_dia(df_previsao)
    exibir_previsao_diaria(resumo)
    st.divider()
    exibir_graficos(df_previsao, resumo)


if __name__ == "__main__":
    main()
