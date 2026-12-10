from rest_framework import generics, status
from django.db.models import Count
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from .pagination import TaskPagination
from django.utils import timezone
from .models import Task, SubTask, DeletedCategory, Category
from .serializers import TaskSerializer, SubTaskSerializer, CategorySerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

class TaskCreateView(generics.ListCreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]


    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = ['status', 'deadline']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at']
    ordering = ['created_at']


class TaskListView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        day_of_week = request.query_params.get('day_of_week')
        tasks = Task.objects.all()


        if day_of_week:
            days = {
                'monday': 0,
                'tuesday': 1,
                'wednesday': 2,
                'thursday': 3,
                'friday': 4,
                'saturday': 5,
                'sunday': 6,
            }
            day = days.get(day_of_week.lower())
            if day is None:
                return Response({'error': 'Invalid day of week'

                }, status=status.HTTP_400_BAD_REQUEST)
            tasks = [task for task in tasks if task.deadline.weekday() == day]

        total_tasks = Task.objects.count()

        serializer = TaskSerializer(tasks, many=True)

        return Response({
            'total_tasks': total_tasks,
            'tasks': serializer.data,
        })



class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]


class TaskAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        tasks = Task.objects.all()
        total_tasks = Task.objects.count()


        status_counts = tasks.values('status').annotate(Count('status')).order_by('-status')

        overdue_tasks = tasks.filter(deadline__lt=timezone.now()).exclude(status='completed').count()

        return Response({
            'total_tasks': total_tasks,
            'status_counts': status_counts,
            'overdue_tasks': overdue_tasks,
        })

class SubTaskListCreateView(generics.ListCreateAPIView):
    queryset = SubTask.objects.all()
    serializer_class = SubTaskSerializer
    permission_classes = [IsAuthenticated]

    pagination_class = TaskPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = ['status', 'deadline']

    search_fields = ['title', 'description']

    ordering_fields = ['created_at']
    ordering = ['created_at']

class SubTaskDetailUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SubTask.objects.all()
    serializer_class = SubTaskSerializer
    permission_classes = [IsAuthenticated]

class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    queryset = Category.objects.all()
    permission_classes = [IsAuthenticated]
    @action(detail=False, methods=['get'])
    def count_tasks(self, request):
        categories = self.get_queryset().annotate(
            tasks_count=Count('task', distinct=True)
        )
        data = [
            {
                'id': category.id,
                'name': category.name,
                'tasks_count': category.tasks_count
            }
            for category in categories
        ]
        return Response(data)