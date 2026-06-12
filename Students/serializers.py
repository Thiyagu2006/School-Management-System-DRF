from rest_framework.serializers import ModelSerializer
from .models import Task, RankSheet


class Task_serializer(ModelSerializer):

    class Meta:

        model = Task
        fields = '__all__'

class RankSheet_serializer(ModelSerializer):

    class Meta:

        model = RankSheet
        fields = '__all__'