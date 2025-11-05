import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

app = Dash(__name__)

df = px.data.gapminder()
COLUMN_NAMES = {
    'pop': 'Население',
    'lifeExp': 'Продолжительность жизни',
    'gdpPercap': 'ВВП на душу (USD)'
}
df.rename(columns=COLUMN_NAMES, inplace=True)

# Опции
numerical_cols = list(COLUMN_NAMES.values())
countries = sorted(df['country'].unique())
years = sorted(df['year'].unique())

app.layout = html.Div([
    html.H1("Дашборд демографии", style={'textAlign': 'center'}),

    # СЛАЙДЕР ГОДА
    html.Div([
        html.Label("Год для пузырьковой, топ-15 и пирога:"),
        dcc.Slider(id='year-slider', min=years[0], max=years[-1], value=2007,
                   marks={str(y): str(y) for y in years}, step=None)
    ], style={'margin': '20px'}),

    html.Div([
        # ЛИНЕЙНЫЙ ГРАФИК
        html.Div([
            html.Label("Страны:"),
            dcc.Dropdown(id='country-dropdown', options=[{'label': c, 'value': c} for c in countries],
                         multi=True, value=['Russia', 'China', 'United States']),
            html.Label("Ось Y:"),
            dcc.Dropdown(id='line-y-dropdown', options=[{'label': c, 'value': c} for c in numerical_cols], value='Население'),
            dcc.Graph(id='line-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),

        # ПУЗЫРЬКОВАЯ ДИАГРАММА
        html.Div([
            html.Label("Ось X:"),
            dcc.Dropdown(id='bubble-x-dropdown', options=[{'label': c, 'value': c} for c in numerical_cols], value='ВВП на душу (USD)'),
            html.Label("Ось Y:"),
            dcc.Dropdown(id='bubble-y-dropdown', options=[{'label': c, 'value': c} for c in numerical_cols], value='Продолжительность жизни'),
            html.Label("Размер пузырьков:"),
            dcc.Dropdown(id='bubble-size-dropdown', options=[{'label': c, 'value': c} for c in numerical_cols], value='Население'),
            dcc.Graph(id='bubble-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '4%'})
    ], style={'margin': '20px'}),

    html.Div([
    # Топ-15
        html.Div([
            dcc.Graph(id='top15-bar')
        ], style={'width': '48%', 'display': 'inline-block'}),
    # Круговая диаграмма
        html.Div([
            dcc.Graph(id='continent-pie')
        ], style={'width': '48%', 'display': 'inline-block', 'marginLeft': '4%'})
    ], style={'margin': '20px'})
])


@app.callback(
    Output('line-chart', 'figure'),
    [Input('country-dropdown', 'value'), Input('line-y-dropdown', 'value')]
)
def update_line(countries_chosen, y_col):
    if not countries_chosen:
        return px.line(title="Выберите страны")
    filtered = df[df['country'].isin(countries_chosen)]
    fig = px.line(filtered, x='year', y=y_col, color='country',
                  title=f"{y_col} по годам")
    return fig

@app.callback(
    Output('bubble-chart', 'figure'),
    [Input('bubble-x-dropdown', 'value'),
     Input('bubble-y-dropdown', 'value'),
     Input('bubble-size-dropdown', 'value'),
     Input('year-slider', 'value')]
)
def update_bubble(x, y, size, year):
    data = df[df['year'] == year]
    fig = px.scatter(data, x=x, y=y, size=size, color='continent',
                     hover_name='country', log_x=(x=='ВВП на душу (USD)'),
                     size_max=60, title=f"{y} vs {x} ({year})")
    return fig

@app.callback(
    Output('top15-bar', 'figure'),
    Input('year-slider', 'value')
)
def update_top15(year):
    data = df[df['year'] == year].nlargest(15, 'Население')
    fig = px.bar(data, x='country', y='Население', color='continent',
                 title=f"Топ-15 стран по населению ({year})")
    fig.update_xaxes(tickangle=45)
    return fig

@app.callback(
    Output('continent-pie', 'figure'),
    Input('year-slider', 'value')
)
def update_pie(year):
    data = df[df['year'] == year].groupby('continent')['Население'].sum().reset_index()
    fig = px.pie(data, values='Население', names='continent',
                 title=f"Население по континентам ({year})")
    return fig
  
server = app.server
if __name__ == '__main__':
    app.run_server(debug=True)
