#!/usr/bin/env python3
"""
NFL Elo Rating Predictor - Improved Version
===========================================

Features:
- Automatic season detection
- Data caching to avoid repeated API calls
- Fetch historical data for training
- Fetch upcoming games for predictions
- Clean, maintainable code structure
"""

import urllib.request
import urllib.error
import json
import time
import os
from datetime import datetime
from collections import defaultdict


class NFLDataFetcher:
    """Handles all API calls to ESPN for NFL data."""
    
    def __init__(self):
        self.cache_dir = ".nfl_cache"
        self._ensure_cache_dir()
    
    def _ensure_cache_dir(self):
        """Create cache directory if it doesn't exist."""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def _fetch_json(self, url: str) -> dict:
        """Fetch JSON data from URL with error handling."""
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            })
            with urllib.request.urlopen(req, timeout=15) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"  Error fetching {url}: {e}")
            return {}
    
    def get_current_season(self) -> int:
        """Determine current NFL season based on date."""
        now = datetime.now()
        # NFL season starts in September and goes into next year
        # If we're in Jan-July, we're in the season that started last year
        if now.month < 3:
            return now.year - 1
        return now.year
    
    def get_teams(self, season: int = None) -> dict:
        """Fetch NFL teams by extracting from games (more reliable than teams API)."""
        if season is None:
            season = self.get_current_season()
        
        cache_file = os.path.join(self.cache_dir, f"teams_{season}.json")
        
        # Check cache first
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                cached = json.load(f)
                # Only use cache if it has all 32 teams
                if len(cached.get('id_to_name', {})) >= 32:
                    return cached
        
        print(f"Fetching NFL teams for {season}...")
        
        # Fetch games from the season to extract all teams
        url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={season}&limit=500"
        data = self._fetch_json(url)
        
        teams_dict = {
            'id_to_name': {},
            'name_to_id': {},
            'abbreviations': {}
        }
        
        if not data or 'events' not in data:
            print("  Failed to fetch games")
            return {}
        
        # Extract teams from games
        for event in data.get('events', []):
            for comp in event.get('competitions', []):
                for competitor in comp.get('competitors', []):
                    team = competitor.get('team', {})
                    team_id = team.get('id')
                    display_name = team.get('displayName')
                    abbreviation = team.get('abbreviation')
                    
                    # Skip Pro Bowl teams (AFC/NFC)
                    if display_name in ['AFC', 'NFC']:
                        continue
                    
                    if team_id and display_name:
                        teams_dict['id_to_name'][team_id] = display_name
                        teams_dict['name_to_id'][display_name] = team_id
                        if abbreviation:
                            teams_dict['abbreviations'][abbreviation] = team_id
        
        # Cache the results
        with open(cache_file, 'w') as f:
            json.dump(teams_dict, f)
        
        print(f"  Loaded {len(teams_dict['id_to_name'])} teams")
        return teams_dict
    
    def get_week_games(self, season: int, week: int, only_completed: bool = True) -> list:
        """Fetch games for a specific week."""
        cache_file = os.path.join(self.cache_dir, f"games_{season}_week{week}.json")
        
        # Check cache for completed games
        if only_completed and os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        # ESPN API changed - use dates parameter for historical, no params for current
        # Try multiple approaches
        urls_to_try = [
            f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={season}&limit=400",
            f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?limit=400"
        ]
        
        all_events = []
        for url in urls_to_try:
            data = self._fetch_json(url)
            if data and 'events' in data:
                all_events.extend(data.get('events', []))
                if len(all_events) > 0:
                    break
        
        if not all_events:
            return []
        
        # Filter by week
        games = []
        for event in all_events:
            week_num = event.get('week', {}).get('number')
            season_year = event.get('season', {}).get('year')
            
            # Match the requested week and season
            if week_num == week and season_year == season:
                game = self._parse_game(event, only_completed)
                if game:
                    games.append(game)
        
        # Cache completed games
        if only_completed and games:
            with open(cache_file, 'w') as f:
                json.dump(games, f)
        
        return games
    
    def _parse_game(self, event: dict, only_completed: bool = True) -> dict:
        """Parse a single game from ESPN API data."""
        try:
            # Check if game is completed
            status = event.get('status', {}).get('type', {})
            is_completed = status.get('completed', False)
            
            if only_completed and not is_completed:
                return None
            
            competitions = event.get('competitions', [])
            if not competitions:
                return None
            
            competition = competitions[0]
            competitors = competition.get('competitors', [])
            
            if len(competitors) != 2:
                return None
            
            # Extract team information
            home_team = None
            away_team = None
            
            for competitor in competitors:
                team = competitor.get('team', {})
                is_home = competitor.get('homeAway') == 'home'
                
                team_info = {
                    'id': team.get('id'),
                    'name': team.get('displayName'),
                    'abbreviation': team.get('abbreviation'),
                    'score': int(competitor.get('score', 0))
                }
                
                if is_home:
                    home_team = team_info
                else:
                    away_team = team_info
            
            if not home_team or not away_team:
                return None
            
            game = {
                'season': event.get('season', {}).get('year'),
                'week': event.get('week', {}).get('number'),
                'home_team': home_team,
                'away_team': away_team,
                'completed': is_completed
            }
            
            # Add game date/time for upcoming games
            if not is_completed:
                game['date'] = event.get('date')
                game['name'] = event.get('name', f"{away_team['name']} @ {home_team['name']}")
            
            return game
            
        except Exception as e:
            print(f"  Error parsing game: {e}")
            return None
    
    def get_historical_games(self, seasons: list, max_week: int = 18) -> list:
        """Fetch historical games across multiple seasons."""
        all_games = []
        
        for season in seasons:
            print(f"\nFetching games for {season} season...")
            season_games = []
            
            for week in range(1, max_week + 1):
                games = self.get_week_games(season, week, only_completed=True)
                season_games.extend(games)
                
                if games:
                    print(f"  Week {week:2d}: {len(games)} games")
                else:
                    # If no games found, we've probably reached the end of the season
                    if week > 5:  # Only break after week 5 to avoid early season issues
                        break
                
                time.sleep(0.1)  # Be nice to the API
            
            print(f"  Total for {season}: {len(season_games)} games")
            all_games.extend(season_games)
        
        return all_games
    
    def get_current_week(self, season: int = None) -> int:
        """Determine the current NFL week by fetching current scoreboard."""
        if season is None:
            season = self.get_current_season()
        
        # Get current games without week filter
        url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?limit=50"
        data = self._fetch_json(url)
        
        if data and data.get('events'):
            # Get week from the first event
            for event in data.get('events', []):
                event_season = event.get('season', {}).get('year')
                week_num = event.get('week', {}).get('number')
                
                if event_season == season and week_num:
                    return week_num
        
        # Fallback: return week 1
        return 1


class NFLEloPredictor:
    """NFL prediction engine using Elo ratings."""
    
    def __init__(self, k_factor: int = 32, home_advantage: int = 65):
        self.k_factor = k_factor
        self.home_advantage = home_advantage
        self.elo_ratings = defaultdict(lambda: 1500)
        self.fetcher = NFLDataFetcher()
        self.teams = {}
    
    def initialize(self, season: int = None):
        """Initialize teams data."""
        self.teams = self.fetcher.get_teams(season)
        return len(self.teams.get('id_to_name', {})) > 0
    
    def train_on_historical_data(self, seasons: list = None, up_to_week: int = None):
        """
        Train the model on historical game data.
        
        Args:
            seasons: List of seasons to train on. If None, uses last 4 seasons.
            up_to_week: If provided, only train on games up to (but not including) this week
                       in the current season. For past seasons, trains on all weeks.
        """
        if seasons is None:
            current_season = self.fetcher.get_current_season()
            # Train on last 3 seasons plus current
            seasons = [current_season - 3, current_season - 2, current_season - 1, current_season]
        
        print("\n" + "="*60)
        print("TRAINING MODEL ON HISTORICAL DATA")
        if up_to_week:
            print(f"(Training up to Week {up_to_week - 1} of current season)")
        print("="*60)
        
        all_games = []
        current_season = self.fetcher.get_current_season()
        
        for season in seasons:
            print(f"\nFetching games for {season} season...")
            season_games = []
            
            # Determine max week for this season
            if season == current_season and up_to_week:
                max_week = up_to_week - 1  # Don't include the target week
            else:
                max_week = 18
            
            for week in range(1, max_week + 1):
                games = self.fetcher.get_week_games(season, week, only_completed=True)
                season_games.extend(games)
                
                if games:
                    print(f"  Week {week:2d}: {len(games)} games")
                else:
                    # If no games found and we're past week 5, probably end of season
                    if week > 5:
                        break
                
                time.sleep(0.1)
            
            print(f"  Total for {season}: {len(season_games)} games")
            all_games.extend(season_games)
        
        if not all_games:
            print("\nNo games found for training!")
            return False
        
        print(f"\nTraining on {len(all_games)} games...")
        self._update_elo_ratings(all_games)
        
        return True
    
    def _update_elo_ratings(self, games: list):
        """Update Elo ratings based on game results."""
        for i, game in enumerate(games):
            home_id = game['home_team']['id']
            away_id = game['away_team']['id']
            home_score = game['home_team']['score']
            away_score = game['away_team']['score']
            
            # Get current ratings
            home_elo = self.elo_ratings[home_id]
            away_elo = self.elo_ratings[away_id]
            
            # Calculate expected win probability for away team
            expected_away = 1 / (1 + 10 ** ((home_elo + self.home_advantage - away_elo) / 400))
            
            # Determine actual result
            if away_score > home_score:
                actual_away = 1.0
            elif away_score == home_score:
                actual_away = 0.5
            else:
                actual_away = 0.0
            
            # Update ratings
            away_change = self.k_factor * (actual_away - expected_away)
            home_change = self.k_factor * ((1 - actual_away) - (1 - expected_away))
            
            self.elo_ratings[away_id] += away_change
            self.elo_ratings[home_id] += home_change
            
            if (i + 1) % 200 == 0:
                print(f"  Processed {i + 1}/{len(games)} games...")
        
        print(f"  Complete! Processed {len(games)} games.")
    
    def get_top_teams(self, n: int = 10) -> list:
        """Get top N teams by Elo rating."""
        id_to_name = self.teams.get('id_to_name', {})
        
        rated_teams = [
            (self.elo_ratings[team_id], id_to_name.get(team_id, 'Unknown'), team_id)
            for team_id in self.elo_ratings.keys()
            if team_id in id_to_name
        ]
        
        rated_teams.sort(reverse=True)
        return rated_teams[:n]
    
    def predict_game(self, away_team_name: str, home_team_name: str) -> dict:
        """Predict outcome of a game."""
        name_to_id = self.teams.get('name_to_id', {})
        
        away_id = name_to_id.get(away_team_name)
        home_id = name_to_id.get(home_team_name)
        
        if not away_id:
            return {'error': f"Away team '{away_team_name}' not found"}
        
        if not home_id:
            return {'error': f"Home team '{home_team_name}' not found"}
        
        away_elo = self.elo_ratings[away_id]
        home_elo = self.elo_ratings[home_id]
        
        # Calculate win probabilities
        prob_away = 1 / (1 + 10 ** ((home_elo + self.home_advantage - away_elo) / 400))
        prob_home = 1 - prob_away
        
        # Calculate fair odds
        odds_away = 1 / prob_away if prob_away > 0 else float('inf')
        odds_home = 1 / prob_home if prob_home > 0 else float('inf')
        
        return {
            'away_team': away_team_name,
            'home_team': home_team_name,
            'away_elo': round(away_elo, 1),
            'home_elo': round(home_elo, 1),
            'prob_away': round(prob_away * 100, 1),
            'prob_home': round(prob_home * 100, 1),
            'odds_away': round(odds_away, 2),
            'odds_home': round(odds_home, 2),
            'elo_advantage': round(home_elo + self.home_advantage - away_elo, 1)
        }
    
    def predict_week(self, week: int = None, season: int = None):
        """Get predictions for all games in a specific week."""
        if season is None:
            season = self.fetcher.get_current_season()
        
        if week is None:
            week = self.fetcher.get_current_week(season)
        
        print(f"\n{'='*60}")
        print(f"PREDICTIONS FOR WEEK {week} - {season} SEASON")
        print(f"{'='*60}\n")
        
        games = self.fetcher.get_week_games(season, week, only_completed=False)
        
        if not games:
            print(f"No games found for week {week}")
            return []
        
        predictions = []
        
        for game in games:
            away_name = game['away_team']['name']
            home_name = game['home_team']['name']
            
            pred = self.predict_game(away_name, home_name)
            
            if 'error' not in pred:
                predictions.append(pred)
                self._print_prediction(pred, game.get('date'))
        
        return predictions
    
    def _print_prediction(self, pred: dict, game_date: str = None):
        """Pretty print a single prediction."""
        print(f"{pred['away_team']} @ {pred['home_team']}")
        
        if game_date:
            try:
                dt = datetime.fromisoformat(game_date.replace('Z', '+00:00'))
                print(f"  Date: {dt.strftime('%A, %B %d, %Y at %I:%M %p')}")
            except:
                pass
        
        print(f"  Away: {pred['away_team']} (Elo: {pred['away_elo']})")
        print(f"  Home: {pred['home_team']} (Elo: {pred['home_elo']})")
        print(f"  Win Probability: {pred['away_team']}: {pred['prob_away']}% | {pred['home_team']}: {pred['prob_home']}%")
        print(f"  Fair Odds: {pred['away_team']}: {pred['odds_away']} | {pred['home_team']}: {pred['odds_home']}")
        
        # Show pick
        if pred['prob_away'] > pred['prob_home']:
            print(f"  Pick: {pred['away_team']} (confidence: {pred['prob_away']}%)")
        else:
            print(f"  Pick: {pred['home_team']} (confidence: {pred['prob_home']}%)")
        
        print()
    
    def display_rankings(self, n: int = 10):
        """Display current Elo rankings."""
        print(f"\n{'='*60}")
        print(f"CURRENT ELO RANKINGS (Top {n})")
        print(f"{'='*60}\n")
        
        top_teams = self.get_top_teams(n)
        
        for rank, (elo, name, team_id) in enumerate(top_teams, 1):
            print(f"{rank:2d}. {name:30s} {elo:6.1f}")


def main():
    """Main entry point."""
    print("\n" + "="*60)
    print("NFL ELO PREDICTOR - IMPROVED VERSION")
    print("="*60)
    
    # Initialize predictor
    predictor = NFLEloPredictor()
    
    print("\nInitializing...")
    if not predictor.initialize():
        print("Failed to initialize. Check your internet connection.")
        return
    
    # Train on historical data
    if not predictor.train_on_historical_data():
        print("Failed to train model.")
        return
    
    # Show rankings
    predictor.display_rankings(10)
    
    # Get current week predictions
    current_season = predictor.fetcher.get_current_season()
    current_week = predictor.fetcher.get_current_week(current_season)
    
    print(f"\nCurrent Season: {current_season}")
    print(f"Current Week: {current_week}")
    
    predictor.predict_week(current_week, current_season)
    
    # Interactive mode
    print("\n" + "="*60)
    print("INTERACTIVE PREDICTION MODE")
    print("="*60)
    print("\nEnter team names to get custom predictions")
    print("Type 'quit' to exit\n")
    
    while True:
        try:
            away = input("Away team: ").strip()
            if away.lower() in ['quit', 'exit', 'q']:
                break
            
            home = input("Home team: ").strip()
            if home.lower() in ['quit', 'exit', 'q']:
                break
            
            print()
            pred = predictor.predict_game(away, home)
            
            if 'error' in pred:
                print(f"Error: {pred['error']}")
                print("\nAvailable teams:")
                for name in sorted(predictor.teams.get('name_to_id', {}).keys())[:10]:
                    print(f"  - {name}")
                print("  ...")
            else:
                predictor._print_prediction(pred)
        
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nThanks for using NFL Elo Predictor!")


if __name__ == "__main__":
    main()

