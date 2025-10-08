from rest_framework import serializers

from .models import JobOpening, JobPortal, Recommendation, Resume


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = '__all__'
        read_only_fields = ('user',)


class JobPortalSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobPortal
        fields = '__all__'


class JobOpeningSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobOpening
        fields = '__all__'


class RecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = '__all__'

