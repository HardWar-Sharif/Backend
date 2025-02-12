from rest_framework import serializers
from .models import Team, MemberShip


class CreateTeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["name"]
        read_only_fields = ["code"]

    def create(self, validated_data):
        team = Team.objects.create(name=validated_data["name"])
        team.generate_code()
        return team
    
    
class JoinTeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemberShip
        fields = ["team_code"]

    def validate(self, attrs):
        team_code = attrs.get("team_code")
        if not Team.objects.filter(code=team_code).exists():
            raise serializers.ValidationError("Team not found")
        return attrs

    def create(self, validated_data):
        team_code = validated_data.get("team_code")
        team = Team.objects.get(code=team_code)
        if team.check_member_limit():
            raise serializers.ValidationError("Team is full")
        return team
    

class LeaveTeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = MemberShip
        fields = []

    def validate(self, attrs):
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        memberships = MemberShip.objects.filter(user=user)
        if not memberships.exists():
            raise serializers.ValidationError("You are not a member of any team")
        membership = memberships.first()
        membership.delete()
        return membership

class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name', 'code', 'members', 'created_at', 'updated_at']