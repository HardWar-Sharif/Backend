from rest_framework import serializers
from .models import Team, MemberShip, Component, PurchasedComponent
from users.serializers import UserSerializer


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

class ComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Component
        fields = ['id', 'name', 'image_url', 'count', 'credit_cost', 'created_at', 'updated_at']


class PurchasedComponentSerializer(serializers.ModelSerializer):
    component = ComponentSerializer(read_only=True)
    component_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        queryset=Component.objects.all(),
        source='component'
    )

    class Meta:
        model = PurchasedComponent
        fields = ['id', 'component', 'component_id', 'quantity', 'delivered', 'purchased_at']
        read_only_fields = ['delivered']


class TeamSerializer(serializers.ModelSerializer):
    members_details = UserSerializer(source='members', many=True, read_only=True)
    purchased_components = PurchasedComponentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Team
        fields = ['id', 'name', 'code', 'members', 'members_details', 'credit', 'purchased_components', 'created_at', 'updated_at']
        extra_kwargs = {
            'members': {'write_only': True}
        }


class PurchaseComponentSerializer(serializers.Serializer):
    component_id = serializers.PrimaryKeyRelatedField(queryset=Component.objects.all())
    quantity = serializers.IntegerField(min_value=1, default=1)

    def validate(self, attrs):
        component = attrs['component_id']
        quantity = attrs['quantity']
        
        # Check if component is available in requested quantity
        if component.count < quantity:
            raise serializers.ValidationError(f"Only {component.count} units available for {component.name}")
        
        # Check if team has enough credit
        team = self.context['team']
        total_cost = component.credit_cost * quantity
        if team.credit < total_cost:
            raise serializers.ValidationError(f"Not enough credit. Required: {total_cost}, Available: {team.credit}")
        
        return attrs


class AddTeamCreditSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1)
    all_teams = serializers.BooleanField(default=True)
    team_id = serializers.PrimaryKeyRelatedField(queryset=Team.objects.all(), required=False)

    def validate(self, attrs):
        all_teams = attrs.get('all_teams')
        team_id = attrs.get('team_id')
        
        if not all_teams and not team_id:
            raise serializers.ValidationError("Team ID is required when not adding credit to all teams")
            
        return attrs