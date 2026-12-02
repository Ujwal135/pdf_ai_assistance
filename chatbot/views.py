from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from chatbot.serializers import ChatQuestionSerializer
from chatbot.services.generation import GenerationService

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from chatbot.serializers import ChatQuestionSerializer
from chatbot.services.generation import GenerationService

class ChatAPIView(APIView):

    def post(self, request):

        serializer = ChatQuestionSerializer(data=request.data)

        if serializer.is_valid():

            question = serializer.validated_data["question"]
            document_id = serializer.validated_data.get("document_id")

            try:
                service = GenerationService()

                result = service.ask_question(
                    question=question,
                    document_id=document_id
                )

                return Response(
                    result,
                    status=status.HTTP_200_OK
                )

            except Exception as e:
                return Response(
                    {
                        "error": "Something went wrong while generating the answer.",
                        "details": str(e)
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
