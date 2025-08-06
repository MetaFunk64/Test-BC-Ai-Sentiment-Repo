#!/usr/bin/env python3
"""
BC AI Survey - Extreme Response Analyzer
========================================

Identifies and analyzes the most extreme sentiment responses from the survey
for use in compelling visualizations.

"""

import pandas as pd
import numpy as np
import json
from pathlib import Path

def analyze_extreme_responses():
    """Extract and analyze extreme sentiment responses from the BC AI Survey"""
    
    # Load the data
    data_file = "Hackathon round 3 with demos[48].csv"
    print("📊 Loading BC AI Survey data...")
    df = pd.read_csv(data_file)
    
    # Find all open-ended response columns and their sentiment scores
    oe_columns = [col for col in df.columns if '_OE' in col and 'sentiment' not in col]
    sentiment_columns = [col for col in df.columns if 'sentiment_percentage' in col]
    
    print(f"📝 Found {len(oe_columns)} open-ended response columns")
    print(f"📈 Found {len(sentiment_columns)} sentiment score columns")
    
    # Extract extreme responses
    extreme_responses = []
    
    for oe_col in oe_columns:
        # Find corresponding sentiment column
        sentiment_col = oe_col.replace('_OE', '_OE_sentiment_percentage')
        if sentiment_col not in sentiment_columns:
            # Try alternative naming patterns
            sentiment_col = oe_col + '_sentiment_percentage'
        
        if sentiment_col in df.columns:
            # Get responses with sentiment scores
            responses_df = df[[oe_col, sentiment_col, 'AgeRollup_Broad', 'Q1_Location_in_BC', 
                             'Q1_Experience_with_AI', 'Gender']].copy()
            responses_df = responses_df.dropna(subset=[oe_col, sentiment_col])
            
            if len(responses_df) > 0:
                # Convert sentiment to numeric
                responses_df[sentiment_col] = pd.to_numeric(responses_df[sentiment_col], errors='coerce')
                responses_df = responses_df.dropna(subset=[sentiment_col])
                
                # Find extreme responses (very positive >0.85 or very negative <0.15)
                very_positive = responses_df[responses_df[sentiment_col] > 0.85]
                very_negative = responses_df[responses_df[sentiment_col] < 0.15]
                
                # Add question context
                question_name = oe_col.replace('_OE', '').replace('_text', '').replace('_video_transcription', '')
                
                # Process very positive responses
                for _, row in very_positive.iterrows():
                    extreme_responses.append({
                        'question': question_name,
                        'response': str(row[oe_col])[:500],  # Limit length
                        'sentiment_score': float(row[sentiment_col]),
                        'sentiment_type': 'Very Positive',
                        'age_group': str(row['AgeRollup_Broad']) if pd.notna(row['AgeRollup_Broad']) else 'Unknown',
                        'location': str(row['Q1_Location_in_BC']) if pd.notna(row['Q1_Location_in_BC']) else 'Unknown',
                        'ai_experience': str(row['Q1_Experience_with_AI']) if pd.notna(row['Q1_Experience_with_AI']) else 'Unknown',
                        'gender': str(row['Gender']) if pd.notna(row['Gender']) else 'Unknown',
                        'response_length': len(str(row[oe_col]))
                    })
                
                # Process very negative responses
                for _, row in very_negative.iterrows():
                    extreme_responses.append({
                        'question': question_name,
                        'response': str(row[oe_col])[:500],  # Limit length
                        'sentiment_score': float(row[sentiment_col]),
                        'sentiment_type': 'Very Negative',
                        'age_group': str(row['AgeRollup_Broad']) if pd.notna(row['AgeRollup_Broad']) else 'Unknown',
                        'location': str(row['Q1_Location_in_BC']) if pd.notna(row['Q1_Location_in_BC']) else 'Unknown',
                        'ai_experience': str(row['Q1_Experience_with_AI']) if pd.notna(row['Q1_Experience_with_AI']) else 'Unknown',
                        'gender': str(row['Gender']) if pd.notna(row['Gender']) else 'Unknown',
                        'response_length': len(str(row[oe_col]))
                    })
                
                print(f"  • {question_name}: {len(very_positive)} very positive, {len(very_negative)} very negative")
    
    print(f"\n🎯 Found {len(extreme_responses)} extreme responses total")
    
    # Create summary statistics
    extreme_df = pd.DataFrame(extreme_responses)
    
    if len(extreme_df) > 0:
        print("\n📊 Extreme Response Summary:")
        print(f"  • Very Positive: {len(extreme_df[extreme_df['sentiment_type'] == 'Very Positive'])}")
        print(f"  • Very Negative: {len(extreme_df[extreme_df['sentiment_type'] == 'Very Negative'])}")
        
        print(f"\n📍 By Location:")
        location_counts = extreme_df['location'].value_counts()
        for loc, count in location_counts.head(5).items():
            print(f"  • {loc}: {count}")
        
        print(f"\n👥 By Age Group:")
        age_counts = extreme_df['age_group'].value_counts()
        for age, count in age_counts.items():
            print(f"  • {age}: {count}")
        
        print(f"\n🤖 By AI Experience:")
        ai_exp_counts = extreme_df['ai_experience'].value_counts()
        for exp, count in ai_exp_counts.head(3).items():
            print(f"  • {exp}: {count}")
        
        # Save processed data
        extreme_df.to_json('extreme_responses.json', orient='records', indent=2)
        print(f"\n💾 Saved extreme responses to 'extreme_responses.json'")
        
        # Show some sample extreme responses
        print(f"\n🔥 Sample Extreme Responses:")
        print("=" * 60)
        
        # Show most positive
        most_positive = extreme_df[extreme_df['sentiment_type'] == 'Very Positive'].nlargest(2, 'sentiment_score')
        for _, row in most_positive.iterrows():
            print(f"\n✨ VERY POSITIVE (Score: {row['sentiment_score']:.3f})")
            print(f"   Question: {row['question']}")
            print(f"   Response: \"{row['response'][:200]}...\"")
            print(f"   Demographics: {row['age_group']}, {row['location']}")
        
        # Show most negative
        most_negative = extreme_df[extreme_df['sentiment_type'] == 'Very Negative'].nsmallest(2, 'sentiment_score')
        for _, row in most_negative.iterrows():
            print(f"\n💥 VERY NEGATIVE (Score: {row['sentiment_score']:.3f})")
            print(f"   Question: {row['question']}")
            print(f"   Response: \"{row['response'][:200]}...\"")
            print(f"   Demographics: {row['age_group']}, {row['location']}")
        
        return extreme_df
    else:
        print("❌ No extreme responses found with current thresholds")
        return pd.DataFrame()

if __name__ == "__main__":
    extreme_responses_df = analyze_extreme_responses()