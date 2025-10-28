#!/usr/bin/env python3
"""
NFL Week Predictor
==================

Interactive script that asks for a week number and predicts that week's games.
Trains only on data available before the requested week.
"""

from nfl_predictor import NFLEloPredictor
import sys


def main():
    print("\n" + "="*60)
    print("NFL WEEK PREDICTOR")
    print("="*60)
    print("\nThis tool trains on all historical data up to your chosen week,")
    print("then predicts the games for that week.")
    print("\nTraining includes:")
    print("  - Full seasons: 2022, 2023, 2024")
    print("  - Current season (2025): Only weeks before your chosen week")
    
    # Get week from user
    while True:
        try:
            week_input = input("\nEnter the week number to predict (1-18): ").strip()
            
            if week_input.lower() in ['quit', 'exit', 'q']:
                print("Exiting...")
                return 0
            
            week = int(week_input)
            
            if week < 1 or week > 18:
                print("❌ Week must be between 1 and 18")
                continue
            
            break
            
        except ValueError:
            print("❌ Please enter a valid number")
    
    print(f"\n{'='*60}")
    print(f"PREDICTING WEEK {week}")
    print(f"{'='*60}")
    
    # Initialize predictor
    predictor = NFLEloPredictor()
    
    print("\n📊 Loading teams...")
    if not predictor.initialize():
        print("❌ Failed to load teams. Check internet connection.")
        return 1
    
    print(f"✅ Loaded {len(predictor.teams.get('id_to_name', {}))} teams")
    
    # Train model up to the week before
    print(f"\n🧮 Training on historical data...")
    print(f"   Seasons 2022, 2023, 2024: All weeks")
    print(f"   Season 2025: Weeks 1-{week - 1}")
    
    if not predictor.train_on_historical_data(up_to_week=week):
        print("❌ Failed to train model.")
        return 1
    
    # Show current rankings
    print(f"\n{'='*60}")
    print(f"TEAM RANKINGS (Based on data up to Week {week - 1})")
    print(f"{'='*60}")
    predictor.display_rankings(10)
    
    # Get predictions for the requested week
    current_season = predictor.fetcher.get_current_season()
    
    print(f"\n{'='*60}")
    print(f"PREDICTIONS FOR WEEK {week} - {current_season} SEASON")
    print(f"{'='*60}\n")
    
    predictions = predictor.predict_week(week, current_season)
    
    if not predictions:
        print(f"\n❌ No games found for week {week}")
        print("This could mean:")
        print("  • The week hasn't been scheduled yet")
        print("  • Games are not available in the API")
        print("  • Try a different week")
    else:
        print(f"\n✅ Generated {len(predictions)} predictions!")
    
    # Ask if user wants to predict another week
    print("\n" + "="*60)
    while True:
        again = input("\nPredict another week? (yes/no): ").strip().lower()
        if again in ['yes', 'y']:
            print("\n")
            return main()  # Recursive call
        elif again in ['no', 'n', 'quit', 'exit', 'q']:
            print("\nThanks for using NFL Week Predictor! 🏈")
            return 0
        else:
            print("Please enter 'yes' or 'no'")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)


