from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    TaskCreateView,
    TaskDetailView,
    TaskListView,
    TaskAPIView,
    SubTaskDetailUpdateDeleteView,
    SubTaskListCreateView,
    CategoryViewSet
)

router = DefaultRouter()
router.register(
    r'categories',
    CategoryViewSet,
    basename='category'
)

urlpatterns = [
    path('tasks/create', TaskCreateView.as_view(), name='task-create'),
    path('tasks/<int:pk>', TaskDetailView.as_view(), name='task-detail'),
    path('tasks/', TaskListView.as_view(), name='task-list'),
    path('tasks/statistic', TaskAPIView.as_view(), name='task-statistic'),

    path('subtasks/', SubTaskListCreateView.as_view(), name='subtask-list'),
    path('subtasks/<int:pk>', SubTaskDetailUpdateDeleteView.as_view(), name='subtask-detail'),

    path('', include(router.urls)),
]