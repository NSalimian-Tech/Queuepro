from django.urls import path
from .views import (
    HomeView,
    AppointmentListView,
    AppointmentCreateView,
    AppointmentUpdateView,
    AppointmentDeleteView,
    RegisterView,
    cancel_appointment,
    ServiceListView,
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('dashboard/', AppointmentListView.as_view(), name='appointment-list'),
    path('services/', ServiceListView.as_view(), name='service-list'),
    path('register/', RegisterView.as_view(), name='register'),
    path('appointments/new/', AppointmentCreateView.as_view(), name='appointment-create'),
    path('appointments/<int:pk>/edit/', AppointmentUpdateView.as_view(), name='appointment-update'),
    path('appointments/<int:pk>/delete/', AppointmentDeleteView.as_view(), name='appointment-delete'),
    path('appointments/<int:pk>/cancel/', cancel_appointment, name='appointment-cancel'),
]