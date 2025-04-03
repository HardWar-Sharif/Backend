from django.urls import path
from .views import *

urlpatterns = [
    path("create/", CreateTeamView.as_view(), name="create_team"),
    path("join/<str:team_code>/", JoinTeamView.as_view(), name="join_team"),
    path("leave/", LeaveTeamView.as_view(), name="leave_team"),
    
    # Component management
    path("components/", ComponentListCreateView.as_view(), name="components"),
    
    # Purchase management
    path("purchases/", PurchaseComponentView.as_view(), name="purchase_component"),
    path("purchases/team/", TeamPurchasedComponentsView.as_view(), name="team_purchases"),
    
    # Credit management
    path("credit/add/", AddTeamCreditView.as_view(), name="add_team_credit"),
]
