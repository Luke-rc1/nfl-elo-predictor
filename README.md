# 🏈 NFL Elo Predictor

A Python-based NFL game predictor using Elo ratings to calculate win probabilities and fair odds. Fetches real-time data from ESPN API with intelligent caching.

## ✨ Features

- 🎯 **Elo Rating System** - Proven rating algorithm for sports predictions
- 📊 **All 32 NFL Teams** - Complete team data from ESPN API
- 🗓️ **Week-Based Predictions** - Train on past data, predict future games
- 💾 **Smart Caching** - Fast subsequent runs (3 min → 20 sec)
- 📈 **Win Probabilities** - Statistical predictions for every matchup
- 💰 **Fair Odds** - Decimal odds based on calculated probabilities
- 🏆 **Team Rankings** - Live Elo rankings updated with each game
- 🔄 **Historical Training** - Trains on multiple seasons (2022-2025)
- 🚫 **No Dependencies** - Uses only Python built-in libraries

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/nfl_prediction.git
cd nfl_prediction

# No dependencies to install! Just Python 3.7+
python3 --version  # Verify Python 3.7 or higher
```

### Usage

#### Interactive Week Predictor (Recommended)

```bash
python3 predict_week.py
```

**What it does:**
1. Asks you to enter a week number (1-18)
2. Trains on historical data up to that week
3. Shows current team rankings
4. Predicts all games for the selected week

**Example:**
```
Enter the week number to predict (1-18): 5

✅ Loaded 32 teams

Training on historical data...
   Seasons 2022, 2023, 2024: All weeks
   Season 2025: Weeks 1-4

TEAM RANKINGS (Based on data up to Week 4)
 1. Buffalo Bills                  1666.3
 2. Detroit Lions                  1642.3
 3. Baltimore Ravens               1641.2

PREDICTIONS FOR WEEK 5 - 2025 SEASON

Minnesota Vikings @ Cleveland Browns
  Win Probability: Vikings 60.3% | Browns 39.7%
  Pick: Minnesota Vikings

[... more predictions ...]
```

#### Quick Current Week Predictions

```bash
python3 quick_predict.py
```

Automatically predicts the current NFL week without prompts.

## 📊 How It Works

### Elo Rating System

The predictor uses a modified Elo rating system:

- **Initial Rating**: 1500 for all teams
- **K-Factor**: 32 (controls rating volatility)
- **Home Advantage**: +65 Elo points for home teams

### Training Process

For predicting a specific week (e.g., Week 5):

1. **Historical Seasons** (2022, 2023, 2024): All 18 weeks
2. **Current Season** (2025): Only weeks before target (1-4)
3. **Elo Updates**: Ratings adjusted after each game
4. **Predictions**: Generated using final Elo ratings

This ensures predictions only use data available before the target week.

### Win Probability Formula

```
P(away wins) = 1 / (1 + 10^((Home_Elo + 65 - Away_Elo) / 400))
Fair Odds = 1 / Win_Probability
```

## 📁 Project Structure

```
nfl_prediction/
├── nfl_predictor.py      # Core prediction engine
├── predict_week.py       # Interactive week predictor
├── quick_predict.py      # Quick current week predictions
├── README.md            # This file
├── requirements.txt     # Dependencies (none required!)
├── .gitignore          # Git ignore rules
└── .nfl_cache/         # Cached data (auto-created)
```

## 🎯 Use Cases

### 1. Weekly Predictions
Predict upcoming games every week:
```bash
python3 predict_week.py
# Enter current week number
```

### 2. Historical Analysis
Evaluate past predictions:
```bash
python3 predict_week.py
# Enter past week (e.g., 3)
# Compare predictions vs actual results
```

### 3. Season Planning
Predict multiple weeks ahead:
```bash
python3 predict_week.py
# Enter 6, then say "yes" to predict another
# Enter 7, 8, 9, etc.
```

### 4. Custom Matchups
Use as a Python module:
```python
from nfl_predictor import NFLEloPredictor

predictor = NFLEloPredictor()
predictor.initialize()
predictor.train_on_historical_data(up_to_week=5)

# Predict specific matchup
result = predictor.predict_game(
    away_team="Kansas City Chiefs",
    home_team="Buffalo Bills"
)

print(f"Win probability: {result['prob_home']}%")
print(f"Fair odds: {result['odds_home']}")
```

## 🔧 Configuration

### Adjust Elo Parameters

```python
from nfl_predictor import NFLEloPredictor

# More volatile ratings
predictor = NFLEloPredictor(k_factor=40, home_advantage=70)

# More conservative ratings
predictor = NFLEloPredictor(k_factor=24, home_advantage=60)
```

### Clear Cache

```bash
rm -rf .nfl_cache/
python3 predict_week.py
```

## 📈 Performance

| Metric | Value |
|--------|-------|
| **Teams** | 32 (all NFL teams) |
| **First Run** | 3-5 minutes (fetches data) |
| **Cached Runs** | 20 seconds (uses cache) |
| **Training Games** | 900-1,100 games |
| **Seasons** | 2022, 2023, 2024, 2025 |
| **Cache Size** | ~2-3 MB |

## 🛠️ Troubleshooting

### "Failed to load teams"
Clear cache and try again:
```bash
rm -rf .nfl_cache/
python3 predict_week.py
```

### "No games found"
The requested week may not be scheduled yet. Try a different week.

### API Errors
- Check internet connection
- Wait 10 seconds (rate limiting)
- ESPN API might be temporarily down

### Verify Team Count
```bash
python3 -c "from nfl_predictor import NFLEloPredictor; p = NFLEloPredictor(); p.initialize(); print(f'Teams: {len(p.teams[\"id_to_name\"])}')"
```
Should output: `Teams: 32`

## 📝 Example Output

```
============================================================
PREDICTIONS FOR WEEK 5 - 2025 SEASON
============================================================

Buffalo Bills vs New England Patriots
  Date: Monday, October 06, 2025 at 12:20 AM
  Away: New England Patriots (Elo: 1371.2)
  Home: Buffalo Bills (Elo: 1666.3)
  Win Probability: Patriots 11.2% | Bills 88.8%
  Fair Odds: Patriots 8.95 | Bills 1.13
  Pick: Buffalo Bills (confidence: 88.8%)

Kansas City Chiefs @ Jacksonville Jaguars
  Date: Tuesday, October 07, 2025 at 12:15 AM
  Away: Kansas City Chiefs (Elo: 1595.7)
  Home: Jacksonville Jaguars (Elo: 1462.5)
  Win Probability: Chiefs 59.7% | Jaguars 40.3%
  Fair Odds: Chiefs 1.68 | Jaguars 2.48
  Pick: Kansas City Chiefs (confidence: 59.7%)
```

## ⚠️ Limitations

- Predictions based solely on historical performance (Elo ratings)
- Does not account for:
  - Player injuries
  - Weather conditions
  - Coaching changes
  - Team momentum
  - Other external factors
- Requires internet connection for initial data fetch
- ESPN API rate limits may apply

## 🤝 Contributing

This is an educational project. Feel free to:
- Fork the repository
- Submit pull requests
- Report issues
- Suggest improvements

## 📜 License

This project is for educational purposes only. Please respect ESPN's API terms of service.

## 🙏 Acknowledgments

- **ESPN API** - For providing NFL game data
- **Elo Rating System** - For the proven rating algorithm
- **NFL** - For the exciting games to predict!

## 📧 Support

Having issues? Check:
1. Python version: `python3 --version` (need 3.7+)
2. Internet connection: `ping espn.com`
3. Cache status: `ls -la .nfl_cache/`

## 🎉 Quick Commands Reference

```bash
# Interactive week predictor (recommended)
python3 predict_week.py

# Quick current week predictions
python3 quick_predict.py

# Clear cache
rm -rf .nfl_cache/

# Verify teams loaded
python3 -c "from nfl_predictor import NFLEloPredictor; p=NFLEloPredictor(); p.initialize(); print(f'Teams: {len(p.teams[\"id_to_name\"])}')"
```

---

**Made with 🏈 for NFL fans and data enthusiasts**

*Predict responsibly. This is for entertainment and educational purposes only.*
