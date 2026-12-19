import pandas as pd
import dash
from dash import html
from dash import dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the SpaceX launch data into a pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),

    # TASK 1: Dropdown for Launch Site selection
    dcc.Dropdown(id='site-dropdown',
                 options=[{'label': 'All Sites', 'value': 'ALL'}] +
                         [{'label': site, 'value': site}
                          for site in sorted(spacex_df['Launch Site'].unique())],
                 value='ALL',
                 placeholder="Select a Launch Site here",
                 searchable=True),
    html.Br(),

    # TASK 2: Pie chart of launch successes
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),

    # TASK 3: Slider to select payload range
    dcc.RangeSlider(id='payload-slider',
                    min=0,
                    max=10000,
                    step=1000,
                    marks={i: str(i) for i in range(0, 10001, 2500)},
                    value=[min_payload, max_payload]),

    # TASK 4: Scatter chart of payload vs. launch success
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])


# TASK 2: Callback for the pie chart
@app.callback(
    Output(component_id='success-pie-chart', component_property='figure'),
    Input(component_id='site-dropdown', component_property='value')
)
def get_pie_chart(entered_site):
    # Clearing the dropdown gives None, so treat it as ALL
    if entered_site in (None, 'ALL'):
        return px.pie(spacex_df,
                      values='class',
                      names='Launch Site',
                      title='Total Successful Launches by Site')

    filtered_df = spacex_df[spacex_df['Launch Site'] == entered_site]
    outcome_counts = filtered_df['class'].value_counts().reset_index()
    outcome_counts.columns = ['class', 'count']
    outcome_counts['outcome'] = outcome_counts['class'].map({1: 'Success', 0: 'Failure'})
    return px.pie(outcome_counts,
                  values='count',
                  names='outcome',
                  title=f'Success vs. Failure for site {entered_site}')


# TASK 4: Callback for the scatter chart
@app.callback(
    Output(component_id='success-payload-scatter-chart', component_property='figure'),
    [Input(component_id='site-dropdown', component_property='value'),
     Input(component_id='payload-slider', component_property='value')]
)
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range
    filtered_df = spacex_df[spacex_df['Payload Mass (kg)'].between(low, high)]
    title = 'Payload vs. Outcome for All Sites'

    if entered_site not in (None, 'ALL'):
        filtered_df = filtered_df[filtered_df['Launch Site'] == entered_site]
        title = f'Payload vs. Outcome for site {entered_site}'

    return px.scatter(filtered_df,
                      x='Payload Mass (kg)',
                      y='class',
                      color='Booster Version Category',
                      title=title)


# Run the app
if __name__ == '__main__':
    app.run(debug=True)