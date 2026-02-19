from django.db import models
from django.contrib.auth.models import User


class League(models.Model):
    commissioner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leagues')
    name = models.CharField(max_length=100)
    buy_in_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    num_teams = models.IntegerField(default=12)
    num_rounds = models.IntegerField(default=16)
    draft_started = models.BooleanField(default=False)
    draft_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Team(models.Model):
    PAYMENT_STATUS = [
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
    ]

    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='teams')
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='teams')
    name = models.CharField(max_length=100)
    draft_position = models.IntegerField(null=True, blank=True)
    payment_status = models.CharField(max_length=10, choices=PAYMENT_STATUS, default='unpaid')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.league.name})"


class Player(models.Model):
    POSITIONS = [
        ('QB', 'Quarterback'),
        ('RB', 'Running Back'),
        ('WR', 'Wide Receiver'),
        ('TE', 'Tight End'),
        ('K', 'Kicker'),
        ('DEF', 'Defense'),
    ]

    name = models.CharField(max_length=100)
    position = models.CharField(max_length=5, choices=POSITIONS)
    nfl_team = models.CharField(max_length=50)
    college = models.CharField(max_length=100, blank=True)
    highlight_url = models.URLField(blank=True)
    stats = models.JSONField(default=dict, blank=True)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.position} ({self.nfl_team})"


class DraftOrder(models.Model):
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='draft_order')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='draft_slots')
    round_number = models.IntegerField()
    pick_number = models.IntegerField()
    overall_pick = models.IntegerField()

    class Meta:
        ordering = ['overall_pick']

    def __str__(self):
        return f"Round {self.round_number}, Pick {self.pick_number} - {self.team.name}"


class Pick(models.Model):
    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='picks')
    draft_order = models.OneToOneField(DraftOrder, on_delete=models.CASCADE, related_name='pick')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='picks')
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='picked_by')
    round_number = models.IntegerField()
    pick_number = models.IntegerField()
    overall_pick = models.IntegerField()
    highlight_played = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.team.name} picked {self.player.name} at #{self.overall_pick}"


class LeagueRule(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='rules')
    proposed_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='proposed_rules')
    rule_name = models.CharField(max_length=100)
    rule_description = models.TextField()
    votes_for = models.IntegerField(default=0)
    votes_against = models.IntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    voting_deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rule_name} ({self.league.name})"