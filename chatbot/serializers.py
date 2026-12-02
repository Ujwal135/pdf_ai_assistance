from rest_framework import serializers



class ChatQuestionSerializer(serializers.Serializer):

    question = serializers.CharField(
        required=True,
        max_length=1000,
        trim_whitespace=True
    )
    document_id = serializers.IntegerField(
        required=False,
        min_value=1)