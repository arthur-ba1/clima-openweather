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

## Orientações da tarefa

> Trabalho Final de **Sistemas Distribuídos e Mobile**, atividade individual, 100 pontos.

### Orientações gerais

- As duas atividades deverão ser desenvolvidas em Python, utilizando o framework Streamlit.
- As informações exibidas deverão ser obtidas efetivamente por meio das APIs indicadas. Não será suficiente utilizar dados estáticos ou simulados.
- A interface deverá apresentar boa organização visual, navegação intuitiva e adaptação adequada a diferentes tamanhos de tela.
- O código deverá ser organizado em funções, com nomes significativos e comentários nos trechos em que houver lógica relevante.
- O aluno deverá demonstrar a aplicação e explicar o funcionamento da integração com a API durante a avaliação.
- Cada atividade deverá ser publicada na Streamlit Community Cloud e acompanhada de um repositório GitHub.

### Atividade 02 — Consulta de condições meteorológicas

**Contextualização:** Aplicações meteorológicas são utilizadas para fornecer informações sobre as condições climáticas de diferentes localidades. Essas soluções dependem da integração com serviços externos capazes de disponibilizar dados sobre temperatura, umidade, velocidade do vento e previsão do tempo.

**Desafio técnico:** Desenvolva um Web App interativo que consuma a API da OpenWeather, permitindo consultar as condições meteorológicas de uma cidade e apresentar informações climáticas de maneira organizada, intuitiva e visualmente atrativa.

**Requisitos funcionais obrigatórios**

- **Pesquisa por localização:** disponibilizar um campo para que o usuário informe o nome de uma cidade.
- **Temperatura atual:** apresentar a temperatura atual da localidade consultada, em graus Celsius.
- **Condições climáticas:** apresentar a descrição do clima, como céu limpo, chuva, nuvens ou tempestade.
- **Indicadores meteorológicos:** apresentar sensação térmica, umidade relativa do ar, velocidade do vento e pressão atmosférica.
- **Representação visual:** apresentar ícones ou imagens correspondentes às condições meteorológicas.
- **Previsão do tempo:** implementar uma funcionalidade de previsão meteorológica para os próximos dias, utilizando o endpoint apropriado da API.
- **Visualização gráfica:** desenvolver pelo menos um gráfico que apresente a variação prevista de temperatura.
- **Tratamento de erros:** informar quando uma cidade não for encontrada, quando houver problemas de conexão ou quando a API retornar uma resposta inválida.

**Requisitos técnicos**

- Linguagem de programação: Python.
- Framework de desenvolvimento: Streamlit.
- Fonte de dados: API OpenWeather.
- Comunicação com a API por meio de requisições HTTP.
- Tratamento das respostas no formato JSON.
- Utilização de bibliotecas de visualização de dados, como Plotly ou Matplotlib.
- Organização do código em funções.
- Gerenciamento seguro da chave de autenticação (API Key), utilizando variáveis de ambiente ou o sistema Secrets do Streamlit.
- Publicação obrigatória da aplicação na Streamlit Community Cloud.

### Entregáveis obrigatórios

- Link público da aplicação publicada na Streamlit Community Cloud.
- Link do repositório do projeto no GitHub.
- Código-fonte completo e organizado.
- Arquivo de dependências do projeto (`requirements.txt`).
- Breve documentação explicando o funcionamento da aplicação e os endpoints utilizados.
- Demonstração prática da aplicação e explicação técnica de seu funcionamento.
- Link do vídeo único demonstrativo, publicado no YouTube com visibilidade “Não listado” e duração entre 6 e 12 minutos.

### Vídeo demonstrativo obrigatório

Um **único vídeo** contemplando os dois projetos (Nomes/IBGE e Clima/OpenWeather), com **no mínimo 6 e no máximo 12 minutos**, apresentando:

- Apresentação breve da proposta e das funcionalidades de cada aplicação.
- Demonstração do processo construtivo dos dois Web Apps, destacando a estrutura dos projetos, os principais trechos de código e a lógica implementada.
- Explicação do consumo das respectivas APIs, incluindo as requisições HTTP, o recebimento e o tratamento das respostas JSON.
- Demonstração das funcionalidades em execução, com consultas reais e apresentação dos resultados obtidos.
- Apresentação do processo de publicação na Streamlit Community Cloud e demonstração do acesso aos dois projetos publicados.

**Publicação no YouTube:** visibilidade “Não listado”. Antes da entrega, testar o link em uma janela anônima ou em outro navegador, sem estar conectado à própria conta.

**Entrega:** incluir o link do vídeo não listado junto aos links dos dois Web Apps publicados e dos respectivos repositórios GitHub. A gravação pode ser feita por captura de tela com narração explicativa.
