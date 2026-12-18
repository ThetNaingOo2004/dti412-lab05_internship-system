from rest_framework import generics
from .models import InternshipRequest
from .serializers import InternshipRequestSerializer

class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer

    # Challenge B: Filter by ?status=APPROVED (case-insensitive)
    def get_queryset(self):
        queryset = InternshipRequest.objects.select_related('student').all()
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.select_related('student').all()
    serializer_class = InternshipRequestSerializer