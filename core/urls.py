from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    LeagueViewSet, TeamViewSet, PlayerViewSet,
    DraftOrderViewSet, PickViewSet, LeagueRuleViewSet, RegisterView
)

router = DefaultRouter()
router.register(r'leagues', LeagueViewSet, basename='league')
router.register(r'teams', TeamViewSet, basename='team')
router.register(r'players', PlayerViewSet, basename='player')
router.register(r'draft-order', DraftOrderViewSet, basename='draftorder')
router.register(r'picks', PickViewSet, basename='pick')
router.register(r'rules', LeagueRuleViewSet, basename='rule')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterView.as_view(), name='register'),
]