import csv
import json
import datetime
import os
from django.core.management.base import BaseCommand
from fixtures.services import get_fixtures

class Command(BaseCommand):
    help = 'Fetches football data (yesterday, today, tomorrow) and saves to CSV and JSON formatted for EDA'

    def handle(self, *args, **options):
        # 1. Define dates to fetch (Yesterday, Today, Tomorrow) - due to free plan limits
        dates_to_fetch = []
        base_date = datetime.date.today()
        for i in range(-1, 2):
            dates_to_fetch.append((base_date + datetime.timedelta(days=i)).strftime("%Y-%m-%d"))

        all_matches = []
        
        # 2. Fetch data for each date
        self.stdout.write(f"Fetching data for dates: {dates_to_fetch}...")
        
        for date_str in dates_to_fetch:
            self.stdout.write(f"  Fetching {date_str}...")
            data = get_fixtures({'date': date_str})
            if data and 'response' in data:
                matches = data['response']
                self.stdout.write(f"    Found {len(matches)} matches.")
                if not matches and 'errors' in data and data['errors']:
                     self.stdout.write(self.style.WARNING(f"    API Error on {date_str}: {data['errors']}"))
                all_matches.extend(matches)
            else:
                self.stdout.write(self.style.WARNING(f"    Failed to fetch data for {date_str}"))

        if not all_matches:
            self.stdout.write(self.style.ERROR("No data collected. Check API limits or connection."))
            return

        # 3. Prepare data for export
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        data_dir = "data"
        os.makedirs(data_dir, exist_ok=True)
        
        # --- JSON Export ---
        json_filename = os.path.join(data_dir, f"fixtures_{timestamp}.json")
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(all_matches, f, indent=4)
        self.stdout.write(self.style.SUCCESS(f"Saved raw JSON to {json_filename}"))

        # --- CSV Export (Flattened for EDA) ---
        csv_filename = os.path.join(data_dir, f"fixtures_{timestamp}.csv")
        
        # Define CSV headers based on flattened structure
        headers = [
            'fixture_id', 'date', 'timestamp', 'status_short', 'status_long', 'elapsed',
            'league_id', 'league_name', 'league_country', 'league_season', 'league_round',
            'home_team_id', 'home_team_name', 'home_team_winner',
            'away_team_id', 'away_team_name', 'away_team_winner',
            'goals_home', 'goals_away',
            'score_halftime_home', 'score_halftime_away',
            'score_fulltime_home', 'score_fulltime_away',
            'score_extratime_home', 'score_extratime_away',
            'score_penalty_home', 'score_penalty_away'
        ]

        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            
            for match in all_matches:
                # Flatten the nested JSON structure safe accessor
                fixture = match.get('fixture', {})
                league = match.get('league', {})
                teams = match.get('teams', {})
                goals = match.get('goals', {})
                score = match.get('score', {})
                
                home_team = teams.get('home', {})
                away_team = teams.get('away', {})
                
                halftime = score.get('halftime', {})
                fulltime = score.get('fulltime', {})
                extratime = score.get('extratime', {})
                penalty = score.get('penalty', {})

                row = {
                    'fixture_id': fixture.get('id'),
                    'date': fixture.get('date'),
                    'timestamp': fixture.get('timestamp'),
                    'status_short': fixture.get('status', {}).get('short'),
                    'status_long': fixture.get('status', {}).get('long'),
                    'elapsed': fixture.get('status', {}).get('elapsed'),
                    
                    'league_id': league.get('id'),
                    'league_name': league.get('name'),
                    'league_country': league.get('country'),
                    'league_season': league.get('season'),
                    'league_round': league.get('round'),
                    
                    'home_team_id': home_team.get('id'),
                    'home_team_name': home_team.get('name'),
                    'home_team_winner': home_team.get('winner'),
                    
                    'away_team_id': away_team.get('id'),
                    'away_team_name': away_team.get('name'),
                    'away_team_winner': away_team.get('winner'),
                    
                    'goals_home': goals.get('home'),
                    'goals_away': goals.get('away'),
                    
                    'score_halftime_home': halftime.get('home'),
                    'score_halftime_away': halftime.get('away'),
                    'score_fulltime_home': fulltime.get('home'),
                    'score_fulltime_away': fulltime.get('away'),
                    'score_extratime_home': extratime.get('home'),
                    'score_extratime_away': extratime.get('away'),
                    'score_penalty_home': penalty.get('home'),
                    'score_penalty_away': penalty.get('away'),
                }
                writer.writerow(row)
                
        self.stdout.write(self.style.SUCCESS(f"Saved flattened CSV to {csv_filename}"))
