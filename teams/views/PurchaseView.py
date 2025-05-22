from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.conf import settings
import logging

from ..models import Component, Team, PurchasedComponent
from ..serializers import (
    PurchaseComponentSerializer,
    PurchasedComponentSerializer,
    AddTeamCreditSerializer
)
from ..services.sheets_service import GoogleSheetsService
from users.permissions import IsVerified, IsAdmin

logger = logging.getLogger(__name__)


class PurchaseComponentView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.sheets_service = GoogleSheetsService()
    
    @transaction.atomic
    def post(self, request):
        """Purchase a component for the team"""
        user = request.user
        
        # Check if user is in a team
        if not user.teams.exists():
            return Response(
                {"detail": "You are not a member of any team"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        team = user.teams.first()
        serializer = PurchaseComponentSerializer(data=request.data, context={'team': team})
        
        if serializer.is_valid():
            component = serializer.validated_data['component_id']
            quantity = serializer.validated_data['quantity']
            
            # Calculate total cost
            total_cost = component.credit_cost * quantity
            
            # Deduct credit from team
            team.credit -= total_cost
            team.save()
            
            # Reduce component count
            component.count -= quantity
            component.save()
            
            # Create purchased component record
            purchased = PurchasedComponent.objects.create(
                team=team,
                component=component,
                quantity=quantity
            )
            
            # Notify Google Sheets
            self._send_purchase_notification(team, component, quantity)
            
            return Response(
                PurchasedComponentSerializer(purchased).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _send_purchase_notification(self, team, component, quantity):
        """Send notification to Google Sheets"""
        try:
            # Use Google Sheets service to add purchase notification
            success = self.sheets_service.add_purchase_notification(
                team_name=team.name,
                component_name=component.name,
                quantity=quantity
            )
            
            if not success:
                logger.warning(f"Failed to add purchase notification to Google Sheet. Team: {team.name}, Component: {component.name}")
                
        except Exception as e:
            logger.error(f"Error sending purchase notification: {str(e)}")


class TeamPurchasedComponentsView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]
    
    def get(self, request):
        """Get all purchased components for the user's team"""
        user = request.user
        
        # Check if user is in a team
        if not user.teams.exists():
            return Response(
                {"detail": "You are not a member of any team"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        team = user.teams.first()
        purchased_components = PurchasedComponent.objects.filter(team=team)
        serializer = PurchasedComponentSerializer(purchased_components, many=True)
        
        return Response(serializer.data)


class AddTeamCreditView(APIView):
    permission_classes = [IsAuthenticated, IsVerified, IsAdmin]
    
    @transaction.atomic
    def post(self, request):
        
        """Add credit to all teams or a specific team"""
        serializer = AddTeamCreditSerializer(data=request.data)
        
        if serializer.is_valid():
            amount = serializer.validated_data['amount']
            all_teams = serializer.validated_data['all_teams']
            
            if all_teams:
                # Add credit to all teams
                teams = Team.objects.all()
                for team in teams:
                    team.credit += amount
                    team.save()
                return Response({"detail": f"Added {amount} credit to all teams"})
            else:
                # Add credit to a specific team
                team = serializer.validated_data['team_id']
                team.credit += amount
                team.save()
                return Response({"detail": f"Added {amount} credit to team {team.name}"})
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST) 