from django.contrib import admin
from .models import League, Team, Player, DraftOrder, Pick, LeagueRule


@admin.register(League)
class LeagueAdmin(admin.ModelAdmin):
    list_display = ['name', 'commissioner', 'num_teams', 'num_rounds', 'buy_in_amount', 'draft_started', 'draft_completed']
    list_filter = ['draft_started', 'draft_completed']
    search_fields = ['name']


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'league', 'manager', 'draft_position', 'payment_status']
    list_filter = ['payment_status', 'league']
    search_fields = ['name']


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ['name', 'position', 'nfl_team', 'available']
    list_filter = ['position', 'available', 'nfl_team']
    search_fields = ['name', 'nfl_team']


@admin.register(DraftOrder)
class DraftOrderAdmin(admin.ModelAdmin):
    list_display = ['league', 'team', 'round_number', 'pick_number', 'overall_pick']
    list_filter = ['league']
    ordering = ['overall_pick']


@admin.register(Pick)
class PickAdmin(admin.ModelAdmin):
    list_display = ['league', 'team', 'player', 'round_number', 'overall_pick', 'timestamp']
    list_filter = ['league', 'round_number']
    search_fields = ['player__name', 'team__name']


@admin.register(LeagueRule)
class LeagueRuleAdmin(admin.ModelAdmin):
    list_display = ['rule_name', 'league', 'proposed_by', 'votes_for', 'votes_against', 'status', 'voting_deadline']
    list_filter = ['status', 'league']
    search_fields = ['rule_name']