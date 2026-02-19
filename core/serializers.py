from rest_framework import serializers
from django.contrib.auth.models import User
from .models import League, Team, Player, DraftOrder, Pick, LeagueRule


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class TeamSerializer(serializers.ModelSerializer):
    manager = UserSerializer(read_only=True)

    class Meta:
        model = Team
        fields = ['id', 'league', 'manager', 'name', 'draft_position', 'payment_status', 'created_at']


class LeagueSerializer(serializers.ModelSerializer):
    commissioner = UserSerializer(read_only=True)
    teams = TeamSerializer(many=True, read_only=True)

    class Meta:
        model = League
        fields = ['id', 'name', 'commissioner', 'buy_in_amount', 'num_teams', 'num_rounds', 
                  'draft_started', 'draft_completed', 'teams', 'created_at', 'updated_at']


class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ['id', 'name', 'position', 'nfl_team', 'college', 'highlight_url', 'stats', 'available']


class DraftOrderSerializer(serializers.ModelSerializer):
    team = TeamSerializer(read_only=True)

    class Meta:
        model = DraftOrder
        fields = ['id', 'league', 'team', 'round_number', 'pick_number', 'overall_pick']


class PickSerializer(serializers.ModelSerializer):
    team = TeamSerializer(read_only=True)
    player = PlayerSerializer(read_only=True)

    class Meta:
        model = Pick
        fields = ['id', 'league', 'draft_order', 'team', 'player', 'round_number', 
                  'pick_number', 'overall_pick', 'highlight_played', 'timestamp']


class LeagueRuleSerializer(serializers.ModelSerializer):
    proposed_by = UserSerializer(read_only=True)

    class Meta:
        model = LeagueRule
        fields = ['id', 'league', 'proposed_by', 'rule_name', 'rule_description', 
                  'votes_for', 'votes_against', 'status', 'voting_deadline', 'created_at']