from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.models import User
from .models import League, Team, Player, DraftOrder, Pick, LeagueRule
from .serializers import (
    LeagueSerializer, TeamSerializer, PlayerSerializer,
    DraftOrderSerializer, PickSerializer, LeagueRuleSerializer, UserSerializer
)
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView


class LeagueViewSet(viewsets.ModelViewSet):
    serializer_class = LeagueSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return League.objects.filter(commissioner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(commissioner=self.request.user)


class TeamViewSet(viewsets.ModelViewSet):
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Team.objects.filter(league__commissioner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(manager=self.request.user)

    @action(detail=True, methods=['post'])
    def confirm_payment(self, request, pk=None):
        team = self.get_object()
        team.payment_status = 'paid'
        team.save()
        return Response({'status': 'payment confirmed', 'team': team.name})

    @action(detail=True, methods=['post'])
    def revoke_payment(self, request, pk=None):
        team = self.get_object()
        team.payment_status = 'unpaid'
        team.save()
        return Response({'status': 'payment revoked', 'team': team.name})


class PlayerViewSet(viewsets.ModelViewSet):
    serializer_class = PlayerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Player.objects.all()
        available = self.request.query_params.get('available')
        position = self.request.query_params.get('position')
        if available is not None:
            queryset = queryset.filter(available=available.lower() == 'true')
        if position:
            queryset = queryset.filter(position=position.upper())
        return queryset


class DraftOrderViewSet(viewsets.ModelViewSet):
    serializer_class = DraftOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DraftOrder.objects.filter(league__commissioner=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        league_id = request.data.get('league_id')
        try:
            league = League.objects.get(id=league_id, commissioner=request.user)
        except League.DoesNotExist:
            return Response({'error': 'League not found'}, status=status.HTTP_404_NOT_FOUND)

        teams = list(league.teams.all())
        if len(teams) != league.num_teams:
            return Response(
                {'error': f'League needs {league.num_teams} teams, currently has {len(teams)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Clear any existing draft order
        DraftOrder.objects.filter(league=league).delete()

        overall_pick = 1
        draft_order_objects = []

        for round_num in range(1, league.num_rounds + 1):
            if round_num % 2 == 1:
                round_teams = teams  # odd rounds go forward
            else:
                round_teams = list(reversed(teams))  # even rounds snake back

            for pick_num, team in enumerate(round_teams, start=1):
                draft_order_objects.append(DraftOrder(
                    league=league,
                    team=team,
                    round_number=round_num,
                    pick_number=pick_num,
                    overall_pick=overall_pick
                ))
                overall_pick += 1

        DraftOrder.objects.bulk_create(draft_order_objects)
        return Response({'status': 'draft order generated', 'total_picks': overall_pick - 1})


class PickViewSet(viewsets.ModelViewSet):
    serializer_class = PickSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Pick.objects.filter(league__commissioner=self.request.user)

    @action(detail=False, methods=['post'])
    def make_pick(self, request):
        league_id = request.data.get('league_id')
        player_id = request.data.get('player_id')
        team_id = request.data.get('team_id')

        try:
            league = League.objects.get(id=league_id)
            player = Player.objects.get(id=player_id, available=True)
            team = Team.objects.get(id=team_id, league=league)
        except (League.DoesNotExist, Player.DoesNotExist, Team.DoesNotExist) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Get the next available draft slot
        next_slot = DraftOrder.objects.filter(
            league=league
        ).exclude(
            pick__isnull=False
        ).order_by('overall_pick').first()

        if not next_slot:
            return Response({'error': 'No picks remaining'}, status=status.HTTP_400_BAD_REQUEST)

        if next_slot.team != team:
            return Response({'error': 'It is not this team\'s turn'}, status=status.HTTP_400_BAD_REQUEST)

        # Record the pick and mark player unavailable
        pick = Pick.objects.create(
            league=league,
            draft_order=next_slot,
            team=team,
            player=player,
            round_number=next_slot.round_number,
            pick_number=next_slot.pick_number,
            overall_pick=next_slot.overall_pick
        )
        player.available = False
        player.save()

        serializer = PickSerializer(pick)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class LeagueRuleViewSet(viewsets.ModelViewSet):
    serializer_class = LeagueRuleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LeagueRule.objects.filter(league__commissioner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(proposed_by=self.request.user)

    @action(detail=True, methods=['post'])
    def vote(self, request, pk=None):
        rule = self.get_object()
        vote = request.data.get('vote')  # 'for' or 'against'

        if vote == 'for':
            rule.votes_for += 1
        elif vote == 'against':
            rule.votes_against += 1
        else:
            return Response({'error': 'Vote must be "for" or "against"'}, status=status.HTTP_400_BAD_REQUEST)

        rule.save()
        return Response({'status': 'vote recorded', 'votes_for': rule.votes_for, 'votes_against': rule.votes_against})
    
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': 'Username and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {'error': 'Username already taken'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create_user(username=username, email=email, password=password)
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)