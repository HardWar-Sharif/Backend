from rest_framework import serializers
from .models import Team, MemberShip


class CreateTeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["name"]
        read_only_fields = ["code"]

    def validate(self, attrs):
        if self.context['request'].user.teams.exists():
            raise serializers.ValidationError("You are already a member of a team")
            
        name = attrs.get('name')
        if Team.objects.filter(name=name).exists():
            raise serializers.ValidationError("A team with this name already exists")
            
        return attrs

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
        if self.context['request'].user.teams.exists():
            raise serializers.ValidationError("You are already a member of a team")
            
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
        user = self.context["request"].user
        if not user.teams.exists():
            raise serializers.ValidationError("You are not a member of any team")
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        team = user.teams.first()
        membership = MemberShip.objects.filter(user=user, team=team).first()
        if membership:
            membership.delete()
        team.members.remove(user)
        return membership

class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name', 'code', 'members', 'created_at', 'updated_at']