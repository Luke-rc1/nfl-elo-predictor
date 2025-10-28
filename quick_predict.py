#!/usr/bin/env python3
"""
Quick NFL Predictions Script
============================

Quick script to get predictions for current week's games.
Uses cached data when available for faster execution.
"""

from nfl_predictor import NFLEloPredictor
import sys


def main():
    print("🏈 NFL Quick Predictions")
    print("="*50)
    
    # Initialize predictor
    predictor = NFLEloPredictor()
    
    print("\n📊 Loading teams and historical data...")
    if not predictor.initialize():
        print("❌ Failed to load teams. Check internet connection.")
        return 1
    
    # Train model
    print("\n🧮 Training model on historical data...")
    print("(This may take a few minutes on first run, then uses cached data)")
    
    if not predictor.train_on_historical_data():
        print("❌ Failed to train model.")
        return 1
    
    # Show current rankings
    predictor.display_rankings(10)
    
    # Get predictions for current week
    current_season = predictor.fetcher.get_current_season()
    current_week = predictor.fetcher.get_current_week(current_season)
    
    print(f"\n📅 Current Season: {current_season}")
    print(f"📅 Current Week: {current_week}")
    
    predictor.predict_week(current_week, current_season)
    
    print("\n✅ Predictions complete!")
    print("\n💡 Tip: Run this script anytime to get updated predictions")
    print("💡 Tip: Historical data is cached in .nfl_cache/ directory")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

