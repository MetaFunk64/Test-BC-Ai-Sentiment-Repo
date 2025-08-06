#!/usr/bin/env python3
"""
BC AI Survey - Extreme Voices: Animated Visualization
===================================================

An interactive, animated visualization of the most emotionally charged 
responses from the BC AI Survey. Shows the spectrum of human feelings 
about AI through compelling data storytelling.

Usage: python3 extreme_voices_visualization.py

"""

import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import json
import textwrap
from datetime import datetime
import random

# Load the extreme responses data
print("🔥 Loading extreme responses data...")
try:
    with open('refined_extreme_responses.json', 'r') as f:
        extreme_data = json.load(f)
    extreme_df = pd.DataFrame(extreme_data)
    print(f"📊 Loaded {len(extreme_df)} extreme responses")
except FileNotFoundError:
    print("❌ Please run refined_extreme_analyzer.py first to generate the data")
    exit(1)

# Initialize Dash app with Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
app.title = "BC AI Survey: Extreme Voices"

# Custom CSS for dramatic styling
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 100%);
                color: #ffffff;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            }
            .main-title {
                background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 3rem;
                font-weight: bold;
                text-align: center;
                margin: 20px 0;
                animation: pulse 2s ease-in-out infinite;
            }
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.8; }
            }
            .extreme-positive {
                border-left: 5px solid #00ff88;
                background: linear-gradient(90deg, rgba(0, 255, 136, 0.1) 0%, transparent 100%);
            }
            .extreme-negative {
                border-left: 5px solid #ff4757;
                background: linear-gradient(90deg, rgba(255, 71, 87, 0.1) 0%, transparent 100%);
            }
            .response-card {
                margin: 10px 0;
                padding: 15px;
                border-radius: 10px;
                backdrop-filter: blur(10px);
                transition: all 0.3s ease;
            }
            .response-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.3);
            }
            .demographic-tag {
                display: inline-block;
                padding: 4px 8px;
                margin: 2px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                font-size: 0.8rem;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

def create_sentiment_bubble_chart():
    """Create an animated bubble chart showing extreme responses"""
    
    # Prepare data for bubble chart
    bubble_data = extreme_df.copy()
    
    # Add jitter for better visualization
    bubble_data['x_pos'] = np.random.normal(0, 0.3, len(bubble_data))
    bubble_data['y_pos'] = bubble_data['emotion_intensity'] + np.random.normal(0, 0.05, len(bubble_data))
    
    # Create color mapping
    color_map = {
        'Very Positive': '#00ff88',
        'Very Negative': '#ff4757'
    }
    
    fig = px.scatter(
        bubble_data,
        x='x_pos',
        y='y_pos',
        size='response_length',
        color='emotion_type',
        color_discrete_map=color_map,
        hover_data=['age_group', 'location', 'ai_experience'],
        animation_frame='question',
        title="🎭 Emotional Intensity of AI Responses Across Questions"
    )
    
    fig.update_traces(
        marker=dict(
            opacity=0.7,
            line=dict(width=2, color='white'),
        ),
        hovertemplate=
        "<b>%{customdata[0]}</b><br>" +
        "Location: %{customdata[1]}<br>" +
        "AI Experience: %{customdata[2]}<br>" +
        "Emotion Intensity: %{y:.2f}<br>" +
        "<extra></extra>"
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, title=""),
        yaxis=dict(title="Emotional Intensity", gridcolor='rgba(255,255,255,0.1)'),
        height=600,
        title_font_size=20,
        title_x=0.5
    )
    
    return fig

def create_demographic_heatmap():
    """Create a heatmap showing extreme responses by demographics"""
    
    # Create pivot table for heatmap
    heatmap_data = extreme_df.groupby(['age_group', 'emotion_type']).size().unstack(fill_value=0)
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale=[[0, '#0d1117'], [0.5, '#21262d'], [1, '#ff6b6b']],
        text=heatmap_data.values,
        texttemplate="%{text}",
        textfont={"size": 16, "color": "white"},
        hoverongaps=False
    ))
    
    fig.update_layout(
        title="🔥 Extreme Responses by Age Group & Sentiment",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400,
        title_font_size=18,
        title_x=0.5
    )
    
    return fig

def create_word_intensity_chart():
    """Create a chart showing emotional word usage"""
    
    # Calculate emotional intensity metrics
    intensity_data = extreme_df.groupby('question').agg({
        'positive_keywords': 'mean',
        'negative_keywords': 'mean',
        'emotion_intensity': 'mean',
        'response_length': 'mean'
    }).reset_index()
    
    fig = go.Figure()
    
    # Add positive keywords bar
    fig.add_trace(go.Bar(
        name='Positive Keywords',
        x=intensity_data['question'],
        y=intensity_data['positive_keywords'],
        marker_color='#00ff88',
        opacity=0.8
    ))
    
    # Add negative keywords bar
    fig.add_trace(go.Bar(
        name='Negative Keywords',
        x=intensity_data['question'],
        y=intensity_data['negative_keywords'],
        marker_color='#ff4757',
        opacity=0.8
    ))
    
    fig.update_layout(
        title="💬 Emotional Language Intensity by Question",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        xaxis=dict(title="Survey Questions", tickangle=45),
        yaxis=dict(title="Average Emotional Keywords per Response"),
        barmode='group',
        height=500,
        title_font_size=18,
        title_x=0.5
    )
    
    return fig

def get_featured_responses(emotion_type='Very Positive', n=3):
    """Get featured extreme responses for display"""
    
    filtered_df = extreme_df[extreme_df['emotion_type'] == emotion_type]
    featured = filtered_df.nlargest(n, 'emotion_intensity')
    
    cards = []
    for _, row in featured.iterrows():
        # Truncate response for display
        response_text = row['response']
        if len(response_text) > 300:
            response_text = response_text[:300] + "..."
        
        # Create demographic tags
        demo_tags = [
            row['age_group'],
            row['location'],
            row['ai_experience'][:30] + "..." if len(row['ai_experience']) > 30 else row['ai_experience']
        ]
        
        card_class = 'extreme-positive' if emotion_type == 'Very Positive' else 'extreme-negative'
        
        card = dbc.Card([
            dbc.CardBody([
                html.H6(f"Q: {row['question']}", className="card-subtitle mb-2 text-muted"),
                html.P(f'"{response_text}"', className="card-text", style={'font-style': 'italic'}),
                html.Div([
                    html.Span(tag, className="demographic-tag") for tag in demo_tags
                ], className="mt-2"),
                html.Small(f"Intensity: {row['emotion_intensity']:.2f}", 
                         className="text-muted float-end")
            ])
        ], className=f"response-card {card_class}")
        
        cards.append(card)
    
    return cards

# Define the app layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("🎭 EXTREME VOICES", className="main-title"),
            html.H4("The Most Emotionally Charged Responses from BC's AI Survey", 
                   className="text-center text-muted mb-4"),
            html.Hr(style={'border-color': '#333'})
        ])
    ]),
    
    # Control Panel
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🎛️ Exploration Controls", className="card-title"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Emotion Type:", className="form-label"),
                            dcc.Dropdown(
                                id='emotion-filter',
                                options=[
                                    {'label': '🌟 Very Positive', 'value': 'Very Positive'},
                                    {'label': '💥 Very Negative', 'value': 'Very Negative'},
                                    {'label': '🎭 All Emotions', 'value': 'All'}
                                ],
                                value='All',
                                style={'color': 'black'}
                            )
                        ], width=6),
                        dbc.Col([
                            html.Label("Age Group:", className="form-label"),
                            dcc.Dropdown(
                                id='age-filter',
                                options=[
                                    {'label': '👥 All Ages', 'value': 'All'}
                                ] + [{'label': age, 'value': age} for age in extreme_df['age_group'].unique()],
                                value='All',
                                style={'color': 'black'}
                            )
                        ], width=6)
                    ])
                ])
            ], style={'background': 'rgba(255,255,255,0.05)', 'border': '1px solid #333'})
        ])
    ], className="mb-4"),
    
    # Main Visualizations
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='bubble-chart', figure=create_sentiment_bubble_chart())
        ], width=12)
    ], className="mb-4"),
    
    dbc.Row([
        dbc.Col([
            dcc.Graph(figure=create_demographic_heatmap())
        ], width=6),
        dbc.Col([
            dcc.Graph(figure=create_word_intensity_chart())
        ], width=6)
    ], className="mb-4"),
    
    # Featured Responses Section
    dbc.Row([
        dbc.Col([
            html.H3("🌟 Featured Positive Voices", className="text-success mb-3"),
            html.Div(id='positive-responses', children=get_featured_responses('Very Positive'))
        ], width=6),
        dbc.Col([
            html.H3("💥 Featured Critical Voices", className="text-danger mb-3"),
            html.Div(id='negative-responses', children=get_featured_responses('Very Negative'))
        ], width=6)
    ], className="mb-4"),
    
    # Statistics Footer
    dbc.Row([
        dbc.Col([
            dbc.Alert([
                html.H5("📊 Dataset Statistics", className="alert-heading"),
                html.P([
                    f"Total Extreme Responses: {len(extreme_df)} | ",
                    f"Very Positive: {len(extreme_df[extreme_df['emotion_type'] == 'Very Positive'])} | ",
                    f"Very Negative: {len(extreme_df[extreme_df['emotion_type'] == 'Very Negative'])} | ",
                    f"Average Response Length: {extreme_df['response_length'].mean():.0f} characters"
                ])
            ], color="info", className="mt-4")
        ])
    ])
    
], fluid=True, style={'padding': '20px'})

# Callback for updating featured responses based on filters
@app.callback(
    [Output('positive-responses', 'children'),
     Output('negative-responses', 'children')],
    [Input('emotion-filter', 'value'),
     Input('age-filter', 'value')]
)
def update_featured_responses(emotion_filter, age_filter):
    # Filter data based on selections
    filtered_df = extreme_df.copy()
    
    if age_filter != 'All':
        filtered_df = filtered_df[filtered_df['age_group'] == age_filter]
    
    # Get positive responses
    positive_responses = []
    if emotion_filter in ['Very Positive', 'All']:
        pos_df = filtered_df[filtered_df['emotion_type'] == 'Very Positive']
        if len(pos_df) > 0:
            positive_responses = get_featured_responses('Very Positive')
    
    # Get negative responses  
    negative_responses = []
    if emotion_filter in ['Very Negative', 'All']:
        neg_df = filtered_df[filtered_df['emotion_type'] == 'Very Negative']
        if len(neg_df) > 0:
            negative_responses = get_featured_responses('Very Negative')
    
    return positive_responses, negative_responses

if __name__ == '__main__':
    print("🚀 Starting Extreme Voices Visualization...")
    print("📱 Open your browser to http://127.0.0.1:8050")
    print("🎭 Explore the most emotionally charged responses about AI in BC!")
    
    app.run_server(debug=True, host='127.0.0.1', port=8050)