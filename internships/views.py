from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import StudentProfile, InternshipRequest
from .serializers import StudentProfileSerializer, InternshipRequestSerializer
from .permissions import IsStudentOrReadOnly

class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related('student__user').all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]

    # Challenge B: Filtering & Search
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status']
    search_fields = ['company_name', 'position']

    @action(detail=True, methods=['post'], url_path='approve')
    def approve_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'APPROVED'
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request successfully approved.",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='reject')
    def reject_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'REJECTED'
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request rejected.",
            "data": serializer.data
        }, status=status.HTTP_200_OK)