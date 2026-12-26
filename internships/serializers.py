from rest_framework import serializers
from .models import StudentProfile, InternshipRequest

class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'full_name', 'email', 'gpa', 'major']
        extra_kwargs = {
            'student_id': {'validators': []},  # Allows updating an existing profile in nested writes
        }

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError("GPA must be at least 2.00 to apply for an internship.")
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(
        queryset=StudentProfile.objects.all(),
        required=False
    )
    student_detail = StudentProfileSerializer(required=False, write_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id', 'student', 'student_detail', 'company_name',
            'position', 'start_date', 'end_date', 'status', 'created_at'
        ]
        read_only_fields = ['status', 'created_at']

    def validate(self, data):
        start_date = data.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = data.get('end_date', getattr(self.instance, 'end_date', None))

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })

        if not self.instance and not data.get('student') and not data.get('student_detail'):
            raise serializers.ValidationError({
                "student": "Provide either a student ID or a nested student_detail object."
            })
        return data

    def create(self, validated_data):
        student_data = validated_data.pop('student_detail', None)
        if student_data:
            user = self.context['request'].user
            student_profile, _ = StudentProfile.objects.update_or_create(
                user=user,
                defaults=student_data
            )
            validated_data['student'] = student_profile
        return InternshipRequest.objects.create(**validated_data)

    def update(self, instance, validated_data):
        student_data = validated_data.pop('student_detail', None)
        if student_data:
            profile = instance.student
            for attr, value in student_data.items():
                setattr(profile, attr, value)
            profile.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep['student_detail'] = StudentProfileSerializer(instance.student).data
        return rep