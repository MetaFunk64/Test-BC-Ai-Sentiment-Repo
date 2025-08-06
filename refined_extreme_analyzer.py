#!/usr/bin/env python3
"""
BC AI Survey - Refined Extreme Response Analyzer
===============================================

Finds the most emotionally charged responses using better sentiment analysis
and content-based filtering for compelling visualization.

"""

import pandas as pd
import numpy as np
import json
import re
from pathlib import Path

def analyze_refined_extremes():
    """Find the most extreme responses using multiple criteria"""
    
    # Load the data
    data_file = "Hackathon round 3 with demos[48].csv"
    print("📊 Loading BC AI Survey data...")
    df = pd.read_csv(data_file)
    
    # Find all open-ended response columns and their sentiment scores
    oe_columns = [col for col in df.columns if '_OE' in col and 'sentiment' not in col]
    
    print(f"📝 Analyzing {len(oe_columns)} open-ended response columns")
    
    extreme_responses = []
    
    # Define emotional keywords for content-based filtering
    very_positive_keywords = ['amazing', 'incredible', 'revolutionary', 'fantastic', 'wonderful', 
                             'brilliant', 'excellent', 'outstanding', 'perfect', 'love', 'excited',
                             'thrilled', 'optimistic', 'hopeful', 'transformative', 'game-changer']
    
    very_negative_keywords = ['terrible', 'horrible', 'awful', 'disaster', 'catastrophe', 'nightmare',
                             'dangerous', 'scary', 'frightening', 'worried', 'concerned', 'afraid',
                             'hate', 'disgusted', 'appalled', 'outraged', 'furious', 'devastating',
                             'destroy', 'ruin', 'eliminate', 'replace', 'threat', 'harmful']
    
    for oe_col in oe_columns:
        # Find corresponding sentiment columns
        sentiment_col = None
        sentiment_class_col = None
        
        # Try different naming patterns
        possible_sentiment_cols = [
            oe_col.replace('_OE', '_OE_sentiment_percentage'),
            oe_col + '_sentiment_percentage',
            oe_col.replace('_OE_transcription', '_OE_sentiment_percentage')
        ]
        
        possible_class_cols = [
            oe_col.replace('_OE', '_OE_sentiment'),
            oe_col + '_sentiment',
            oe_col.replace('_OE_transcription', '_OE_sentiment')
        ]
        
        for col in possible_sentiment_cols:
            if col in df.columns:
                sentiment_col = col
                break
                
        for col in possible_class_cols:
            if col in df.columns:
                sentiment_class_col = col
                break
        
        if sentiment_col and sentiment_class_col:
            # Get responses with sentiment data
            response_data = df[[oe_col, sentiment_col, sentiment_class_col, 
                              'AgeRollup_Broad', 'Q1_Location_in_BC', 
                              'Q1_Experience_with_AI', 'Gender']].copy()
            response_data = response_data.dropna(subset=[oe_col])
            
            # Clean and analyze each response
            for idx, row in response_data.iterrows():
                response_text = str(row[oe_col]).strip()
                
                if len(response_text) < 10:  # Skip very short responses
                    continue
                
                # Get sentiment data
                sentiment_score = pd.to_numeric(row[sentiment_col], errors='coerce')
                sentiment_class = str(row[sentiment_class_col]) if pd.notna(row[sentiment_class_col]) else 'UNKNOWN'
                
                # Content-based emotion detection
                response_lower = response_text.lower()
                positive_matches = sum(1 for keyword in very_positive_keywords if keyword in response_lower)
                negative_matches = sum(1 for keyword in very_negative_keywords if keyword in response_lower)
                
                # Determine if this is an extreme response
                is_extreme = False
                emotion_type = 'Neutral'
                emotion_intensity = 0
                
                # Multiple criteria for extremeness
                if pd.notna(sentiment_score):
                    # High sentiment score extremes
                    if sentiment_score > 0.95 or sentiment_score < 0.05:
                        is_extreme = True
                        emotion_type = 'Very Positive' if sentiment_score > 0.5 else 'Very Negative'
                        emotion_intensity = sentiment_score if sentiment_score > 0.5 else (1 - sentiment_score)
                    
                    # Medium sentiment with strong emotional keywords
                    elif (sentiment_score > 0.8 and positive_matches >= 2) or (sentiment_score < 0.2 and negative_matches >= 2):
                        is_extreme = True
                        emotion_type = 'Very Positive' if sentiment_score > 0.5 else 'Very Negative'
                        emotion_intensity = 0.8
                
                # Content-based detection for strong emotional language
                if positive_matches >= 3:
                    is_extreme = True
                    emotion_type = 'Very Positive'
                    emotion_intensity = min(1.0, 0.7 + positive_matches * 0.1)
                elif negative_matches >= 3:
                    is_extreme = True
                    emotion_type = 'Very Negative'  
                    emotion_intensity = min(1.0, 0.7 + negative_matches * 0.1)
                
                # Look for strong sentiment classifications
                if sentiment_class in ['POSITIVE', 'NEGATIVE'] and pd.notna(sentiment_score):
                    if (sentiment_class == 'POSITIVE' and sentiment_score > 0.9) or \
                       (sentiment_class == 'NEGATIVE' and sentiment_score < 0.1):
                        is_extreme = True
                        emotion_type = f'Very {sentiment_class.title()}'
                        emotion_intensity = sentiment_score if sentiment_class == 'POSITIVE' else (1 - sentiment_score)
                
                # Look for length and passion indicators
                if len(response_text) > 200:  # Long passionate responses
                    exclamation_count = response_text.count('!')
                    caps_ratio = sum(1 for c in response_text if c.isupper()) / len(response_text)
                    
                    if exclamation_count >= 3 or caps_ratio > 0.3:
                        is_extreme = True
                        if not emotion_type or emotion_type == 'Neutral':
                            # Determine emotion from content
                            if positive_matches > negative_matches:
                                emotion_type = 'Very Positive'
                                emotion_intensity = 0.8
                            elif negative_matches > positive_matches:
                                emotion_type = 'Very Negative'
                                emotion_intensity = 0.8
                
                if is_extreme:
                    # Extract question name
                    question_name = oe_col.replace('_OE', '').replace('_text', '').replace('_video_transcription', '')
                    
                    extreme_responses.append({
                        'question': question_name,
                        'response': response_text[:800],  # Keep more text for visualization
                        'sentiment_score': float(sentiment_score) if pd.notna(sentiment_score) else None,
                        'sentiment_class': sentiment_class,
                        'emotion_type': emotion_type,
                        'emotion_intensity': emotion_intensity,
                        'positive_keywords': positive_matches,
                        'negative_keywords': negative_matches,
                        'age_group': str(row['AgeRollup_Broad']) if pd.notna(row['AgeRollup_Broad']) else 'Unknown',
                        'location': str(row['Q1_Location_in_BC']) if pd.notna(row['Q1_Location_in_BC']) else 'Unknown',
                        'ai_experience': str(row['Q1_Experience_with_AI']) if pd.notna(row['Q1_Experience_with_AI']) else 'Unknown',
                        'gender': str(row['Gender']) if pd.notna(row['Gender']) else 'Unknown',
                        'response_length': len(response_text),
                        'exclamation_count': response_text.count('!'),
                        'caps_ratio': sum(1 for c in response_text if c.isupper()) / len(response_text) if len(response_text) > 0 else 0
                    })
            
            print(f"  • {question_name}: Found extreme responses")
    
    print(f"\n🎯 Found {len(extreme_responses)} extreme responses")
    
    # Create DataFrame and analyze
    if len(extreme_responses) > 0:
        extreme_df = pd.DataFrame(extreme_responses)
        
        print("\n📊 Extreme Response Breakdown:")
        emotion_counts = extreme_df['emotion_type'].value_counts()
        for emotion, count in emotion_counts.items():
            print(f"  • {emotion}: {count}")
        
        print(f"\n📍 By Location:")
        location_counts = extreme_df['location'].value_counts()
        for loc, count in location_counts.head(5).items():
            print(f"  • {loc}: {count}")
        
        # Save the refined data
        extreme_df.to_json('refined_extreme_responses.json', orient='records', indent=2)
        print(f"\n💾 Saved refined extreme responses to 'refined_extreme_responses.json'")
        
        # Show compelling examples
        print(f"\n🔥 Most Compelling Extreme Responses:")
        print("=" * 80)
        
        # Most positive with high intensity
        top_positive = extreme_df[extreme_df['emotion_type'] == 'Very Positive'].nlargest(3, 'emotion_intensity')
        for i, (_, row) in enumerate(top_positive.iterrows(), 1):
            print(f"\n✨ #{i} VERY POSITIVE (Intensity: {row['emotion_intensity']:.2f})")
            print(f"   Question: {row['question']}")
            print(f"   Demographics: {row['age_group']}, {row['location']}, {row['ai_experience']}")
            print(f"   Response: \"{row['response'][:300]}...\"")
        
        # Most negative with high intensity
        top_negative = extreme_df[extreme_df['emotion_type'] == 'Very Negative'].nlargest(3, 'emotion_intensity')
        for i, (_, row) in enumerate(top_negative.iterrows(), 1):
            print(f"\n💥 #{i} VERY NEGATIVE (Intensity: {row['emotion_intensity']:.2f})")
            print(f"   Question: {row['question']}")
            print(f"   Demographics: {row['age_group']}, {row['location']}, {row['ai_experience']}")
            print(f"   Response: \"{row['response'][:300]}...\"")
        
        return extreme_df
    else:
        print("❌ No extreme responses found")
        return pd.DataFrame()

if __name__ == "__main__":
    refined_extremes = analyze_refined_extremes()