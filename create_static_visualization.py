#!/usr/bin/env python3
"""
BC AI Survey - Static Extreme Voices Visualization
=================================================

Creates a static HTML file with the extreme voices visualization
that can be easily shared and viewed without running a server.

"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import json
import numpy as np

# Load the extreme responses data
print("🔥 Loading extreme responses data...")
with open('refined_extreme_responses.json', 'r') as f:
    extreme_data = json.load(f)
extreme_df = pd.DataFrame(extreme_data)

def create_comprehensive_dashboard():
    """Create a comprehensive static dashboard"""
    
    # Create subplots
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            "🎭 Emotional Intensity Bubble Chart",
            "🔥 Extreme Responses by Demographics", 
            "💬 Emotional Language by Question",
            "📍 Geographic Distribution",
            "🤖 AI Experience vs Emotion",
            "📊 Response Length Distribution"
        ),
        specs=[
            [{"type": "scatter"}, {"type": "heatmap"}],
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "histogram"}]
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )
    
    # 1. Bubble Chart - Emotional Intensity
    bubble_data = extreme_df.copy()
    bubble_data['x_pos'] = np.random.normal(0, 0.3, len(bubble_data))
    bubble_data['y_pos'] = bubble_data['emotion_intensity'] + np.random.normal(0, 0.05, len(bubble_data))
    
    colors = ['#00ff88' if x == 'Very Positive' else '#ff4757' for x in bubble_data['emotion_type']]
    
    fig.add_trace(
        go.Scatter(
            x=bubble_data['x_pos'],
            y=bubble_data['y_pos'],
            mode='markers',
            marker=dict(
                size=bubble_data['response_length']/10,
                color=colors,
                opacity=0.7,
                line=dict(width=2, color='white')
            ),
            text=bubble_data.apply(lambda row: 
                f"<b>{row['age_group']}</b><br>" +
                f"Location: {row['location']}<br>" +
                f"AI Experience: {row['ai_experience'][:40]}...<br>" +
                f"Emotion: {row['emotion_type']}<br>" +
                f"Intensity: {row['emotion_intensity']:.2f}<br>" +
                f"Response: {row['response'][:100]}...", axis=1),
            hovertemplate="%{text}<extra></extra>",
            name="Responses"
        ),
        row=1, col=1
    )
    
    # 2. Heatmap - Demographics
    heatmap_data = extreme_df.groupby(['age_group', 'emotion_type']).size().unstack(fill_value=0)
    
    fig.add_trace(
        go.Heatmap(
            z=heatmap_data.values,
            x=heatmap_data.columns,
            y=heatmap_data.index,
            colorscale=[[0, '#0d1117'], [0.5, '#21262d'], [1, '#ff6b6b']],
            text=heatmap_data.values,
            texttemplate="%{text}",
            textfont={"size": 12, "color": "white"},
            showscale=False
        ),
        row=1, col=2
    )
    
    # 3. Emotional Language by Question
    intensity_data = extreme_df.groupby('question').agg({
        'positive_keywords': 'mean',
        'negative_keywords': 'mean'
    }).reset_index()
    
    fig.add_trace(
        go.Bar(
            name='Positive Keywords',
            x=intensity_data['question'],
            y=intensity_data['positive_keywords'],
            marker_color='#00ff88',
            opacity=0.8
        ),
        row=2, col=1
    )
    
    fig.add_trace(
        go.Bar(
            name='Negative Keywords',
            x=intensity_data['question'],
            y=intensity_data['negative_keywords'],
            marker_color='#ff4757',
            opacity=0.8
        ),
        row=2, col=1
    )
    
    # 4. Geographic Distribution
    location_counts = extreme_df['location'].value_counts()
    
    fig.add_trace(
        go.Bar(
            x=location_counts.index,
            y=location_counts.values,
            marker_color='#4ecdc4',
            opacity=0.8,
            name='Location Count'
        ),
        row=2, col=2
    )
    
    # 5. AI Experience vs Emotion
    exp_emotion = extreme_df.groupby(['ai_experience', 'emotion_type']).size().unstack(fill_value=0)
    
    for i, emotion in enumerate(exp_emotion.columns):
        color = '#00ff88' if emotion == 'Very Positive' else '#ff4757'
        fig.add_trace(
            go.Scatter(
                x=exp_emotion.index,
                y=exp_emotion[emotion],
                mode='markers+lines',
                marker=dict(size=10, color=color),
                name=emotion,
                line=dict(color=color, width=3)
            ),
            row=3, col=1
        )
    
    # 6. Response Length Distribution
    fig.add_trace(
        go.Histogram(
            x=extreme_df['response_length'],
            nbinsx=20,
            marker_color='#45b7d1',
            opacity=0.7,
            name='Response Length'
        ),
        row=3, col=2
    )
    
    # Update layout
    fig.update_layout(
        height=1400,
        showlegend=False,
        title_text="🎭 BC AI Survey: Extreme Voices Dashboard",
        title_font_size=24,
        title_x=0.5,
        plot_bgcolor='rgba(0,0,0,0.9)',
        paper_bgcolor='rgba(0,0,0,0.95)',
        font=dict(color='white', size=10)
    )
    
    # Update axes
    fig.update_xaxes(showgrid=False, gridcolor='rgba(255,255,255,0.1)')
    fig.update_yaxes(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
    
    return fig

def create_response_showcase():
    """Create a showcase of the most extreme responses"""
    
    # Get top responses from each category
    top_positive = extreme_df[extreme_df['emotion_type'] == 'Very Positive'].nlargest(5, 'emotion_intensity')
    top_negative = extreme_df[extreme_df['emotion_type'] == 'Very Negative'].nlargest(5, 'emotion_intensity')
    
    showcase_html = """
    <div style="background: linear-gradient(135deg, #0c0c0c 0%, #1a1a1a 100%); color: white; padding: 30px; font-family: 'Segoe UI', sans-serif;">
        <h1 style="text-align: center; color: #4ecdc4; font-size: 2.5rem; margin-bottom: 30px;">
            🎭 EXTREME VOICES: Most Compelling Responses
        </h1>
        
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px; margin-top: 40px;">
            <div>
                <h2 style="color: #00ff88; border-bottom: 2px solid #00ff88; padding-bottom: 10px;">
                    ✨ MOST POSITIVE VOICES
                </h2>
    """
    
    for i, (_, row) in enumerate(top_positive.iterrows(), 1):
        response_text = row['response'][:400] + "..." if len(row['response']) > 400 else row['response']
        showcase_html += f"""
        <div style="margin: 20px 0; padding: 20px; background: linear-gradient(90deg, rgba(0, 255, 136, 0.1) 0%, transparent 100%); border-left: 5px solid #00ff88; border-radius: 10px;">
            <h4 style="color: #4ecdc4; margin-bottom: 10px;">#{i} - {row['question']}</h4>
            <p style="font-style: italic; margin: 10px 0; line-height: 1.6;">"{response_text}"</p>
            <div style="font-size: 0.9rem; color: #aaa; margin-top: 15px;">
                <span style="background: rgba(255,255,255,0.1); padding: 4px 8px; border-radius: 12px; margin-right: 8px;">{row['age_group']}</span>
                <span style="background: rgba(255,255,255,0.1); padding: 4px 8px; border-radius: 12px; margin-right: 8px;">{row['location']}</span>
                <span style="background: rgba(0,255,136,0.2); padding: 4px 8px; border-radius: 12px; color: #00ff88;">Intensity: {row['emotion_intensity']:.2f}</span>
            </div>
        </div>
        """
    
    showcase_html += """
            </div>
            <div>
                <h2 style="color: #ff4757; border-bottom: 2px solid #ff4757; padding-bottom: 10px;">
                    💥 MOST CRITICAL VOICES
                </h2>
    """
    
    for i, (_, row) in enumerate(top_negative.iterrows(), 1):
        response_text = row['response'][:400] + "..." if len(row['response']) > 400 else row['response']
        showcase_html += f"""
        <div style="margin: 20px 0; padding: 20px; background: linear-gradient(90deg, rgba(255, 71, 87, 0.1) 0%, transparent 100%); border-left: 5px solid #ff4757; border-radius: 10px;">
            <h4 style="color: #4ecdc4; margin-bottom: 10px;">#{i} - {row['question']}</h4>
            <p style="font-style: italic; margin: 10px 0; line-height: 1.6;">"{response_text}"</p>
            <div style="font-size: 0.9rem; color: #aaa; margin-top: 15px;">
                <span style="background: rgba(255,255,255,0.1); padding: 4px 8px; border-radius: 12px; margin-right: 8px;">{row['age_group']}</span>
                <span style="background: rgba(255,255,255,0.1); padding: 4px 8px; border-radius: 12px; margin-right: 8px;">{row['location']}</span>
                <span style="background: rgba(255,71,87,0.2); padding: 4px 8px; border-radius: 12px; color: #ff4757;">Intensity: {row['emotion_intensity']:.2f}</span>
            </div>
        </div>
        """
    
    showcase_html += """
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 50px; padding: 30px; background: rgba(255,255,255,0.05); border-radius: 15px;">
            <h3 style="color: #4ecdc4;">📊 Dataset Summary</h3>
            <p style="font-size: 1.1rem; line-height: 1.8;">
                <strong>{total_responses}</strong> extreme responses analyzed from <strong>1,001</strong> British Columbians<br>
                <span style="color: #00ff88;"><strong>{positive_count}</strong> Very Positive</span> • 
                <span style="color: #ff4757;"><strong>{negative_count}</strong> Very Negative</span><br>
                Average response length: <strong>{avg_length:.0f}</strong> characters<br>
                Most vocal age group: <strong>{top_age_group}</strong>
            </p>
        </div>
    </div>
    """.format(
        total_responses=len(extreme_df),
        positive_count=len(extreme_df[extreme_df['emotion_type'] == 'Very Positive']),
        negative_count=len(extreme_df[extreme_df['emotion_type'] == 'Very Negative']),
        avg_length=extreme_df['response_length'].mean(),
        top_age_group=extreme_df['age_group'].value_counts().index[0]
    )
    
    return showcase_html

def main():
    """Create and save the static visualizations"""
    
    print("📊 Creating comprehensive dashboard...")
    dashboard_fig = create_comprehensive_dashboard()
    
    print("🎭 Creating response showcase...")
    showcase_html = create_response_showcase()
    
    # Save the dashboard
    dashboard_fig.write_html("extreme_voices_dashboard.html", 
                           include_plotlyjs='cdn',
                           config={'displayModeBar': True, 'displaylogo': False})
    
    # Save the showcase
    with open("extreme_voices_showcase.html", "w", encoding='utf-8') as f:
        f.write(showcase_html)
    
    print("✅ Created static visualizations:")
    print("   📊 extreme_voices_dashboard.html - Interactive charts and analysis")
    print("   🎭 extreme_voices_showcase.html - Featured extreme responses")
    print("\n🌐 Open these HTML files in your browser to explore!")

if __name__ == "__main__":
    main()