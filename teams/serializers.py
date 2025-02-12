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
        # Add user to team members
        team.members.add(self.context['request'].user)
        # Create membership record
        MemberShip.objects.create(user=self.context['request'].user, team=team)
        return team
    
    
class JoinTeamSerializer(serializers.ModelSerializer):
    team_code = serializers.CharField(write_only=True)
    
    class Meta:
        model = MemberShip
        fields = ["team_code"]

    def validate(self, attrs):
        team_code = attrs.get("team_code")
        if not Team.objects.filter(code=team_code).exists():
            raise serializers.ValidationError("Team not found")
        team = Team.objects.get(code=team_code)
        if not team.check_member_limit():
            raise serializers.ValidationError("Team is full")
        if MemberShip.objects.filter(user=self.context['request'].user, team=team).exists():
            raise serializers.ValidationError("You are already a member of this team")
        attrs['team'] = team
        return attrs

    def create(self, validated_data):
        team = validated_data.pop('team')
        team.members.add(self.context['request'].user)
        membership = MemberShip.objects.create(
            user=self.context['request'].user,
            team=team
        )
        return membership
    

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