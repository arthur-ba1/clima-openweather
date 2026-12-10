# Consulta de condições meteorológicas

Web App em **Python + Streamlit** que consulta a **API da OpenWeather** e mostra o clima atual e a previsão para os próximos dias de qualquer cidade.

## Funcionalidades

- **Pesquisa por cidade** (aceita país, ex.: `Paris,FR`).
- **Clima atual**: temperatura em °C, descrição do tempo, mínima/máxima e ícone oficial da condição.
- **Indicadores**: sensação térmica, umidade relativa, velocidade do vento (km/h) e pressão atmosférica (hPa), além do nascer e pôr do sol.
- **Previsão de 5 dias**: resumo diário com ícone, mínima/máxima e chance de chuva.
- **Gráficos**: linha com a temperatura e a sensação térmica de 3 em 3 horas, e barras com a mínima e a máxima por dia.
- **Tratamento de erros**: cidade não encontrada (404), chave inválida (401), limite de requisições (429), falha de conexão, timeout e resposta incompleta ou inválida.

## Endpoints utilizados

| Endpoint | Uso |
|---|---|
| `GET https://api.openweathermap.org/data/2.5/weather?q={cidade}&units=metric&lang=pt_br&appid={key}` | Clima atual |
| `GET https://api.openweathermap.org/data/2.5/forecast?q={cidade}&units=metric&lang=pt_br&appid={key}` | Previsão de 5 dias em intervalos de 3 horas |
| `https://openweathermap.org/img/wn/{icone}@2x.png` | Ícones das condições meteorológicas |

O parâmetro `units=metric` faz a API devolver graus Celsius, e `lang=pt_br` traz as descrições em português. O JSON da previsão é convertido em `pandas.DataFrame`, ajustado ao fuso horário da cidade e agrupado por dia.

## Chave da API

A chave **não fica no código**. O app lê `OPENWEATHER_API_KEY` dos Secrets do Streamlit e, se não houver, de uma variável de ambiente.

- **Local**: copie `.streamlit/secrets.toml.example` para `.streamlit/secrets.toml` e preencha a chave. Esse arquivo está no `.gitignore`.
- **Streamlit Community Cloud**: *App settings → Secrets* → `OPENWEATHER_API_KEY = "sua-chave"`.

A chave gratuita pode ser criada em <https://home.openweathermap.org/api_keys> e leva até 2 horas para ser ativada.

## Estrutura do código (`app.py`)

- `obter_api_key`: lê a chave de forma segura.
- `requisitar_json`: faz as requisições HTTP e trata os códigos de erro.
- `buscar_clima_atual` / `buscar_previsao`: uma função por endpoint.
- `extrair_clima_atual`, `montar_df_previsao`, `resumir_por_dia`: tratam o JSON.
- `exibir_*`: montam cada parte da interface.

## Executar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Publicação

Publicado na Streamlit Community Cloud: <!-- link do app -->
