from rest_framework.pagination import PageNumberPagination, CursorPagination

class TaskPagination(PageNumberPagination):
    page_size = 5

class CustomCursorPagination(CursorPagination):
    page_size = 6
    ordering = '-id'