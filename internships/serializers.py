from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest

User = get_user_model()

# Challenge A: Nested Serializer for Student details
class StudentNestedSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        roles = list(obj.groups.values_list('name', flat=True))
        if roles:
            return ", ".join(roles)
        return "Admin" if obj.is_superuser else "Unassigned"


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentNestedSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id', 'student', 'company_name', 'position',
            'start_date', 'end_date', 'status', 'created_at'
        ]
        read_only_fields = ['id', 'student', 'status', 'created_at']

    # Challenge C: Ensure start_date is strictly earlier than end_date
    def validate(self, data):
        start_date = data.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = data.get('end_date', getattr(self.instance, 'end_date', None))

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be strictly later than start date.'
            })
        return data