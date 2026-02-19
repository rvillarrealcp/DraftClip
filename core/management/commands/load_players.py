import requests
from django.core.management.base import BaseCommand
from core.models import Player


class Command(BaseCommand):
    help = 'Load NFL players from Sleeper API'

    def handle(self, *args, **kwargs):
        self.stdout.write('Fetching players from Sleeper API...')

        response = requests.get('https://api.sleeper.app/v1/players/nfl')

        if response.status_code != 200:
            self.stdout.write(self.style.ERROR('Failed to fetch players'))
            return

        players_data = response.json()
        self.stdout.write(f'Found {len(players_data)} total players, filtering...')

        relevant_positions = {'QB', 'RB', 'WR', 'TE', 'K', 'DEF'}
        created = 0
        updated = 0

        for player_id, player in players_data.items():
            position = player.get('position')
            if position not in relevant_positions:
                continue

            # Skip players without a name or NFL team
            first = player.get('first_name', '')
            last = player.get('last_name', '')
            name = f"{first} {last}".strip()
            nfl_team = player.get('team', '')

            if not name or not nfl_team:
                continue

            obj, created_flag = Player.objects.update_or_create(
                name=name,
                nfl_team=nfl_team,
                defaults={
                    'position': position,
                    'college': player.get('college') or '',
                    'available': True,
                }
            )

            if created_flag:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'Done! {created} players created, {updated} players updated.'
        ))