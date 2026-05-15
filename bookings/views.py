from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404

from .models import Appointment, Service
from .forms import AppointmentForm, CustomUserCreationForm


class HomeView(TemplateView):
    template_name = 'bookings/home.html'


class AppointmentListView(LoginRequiredMixin, ListView):
    model = Appointment
    template_name = 'bookings/appointment_list.html'
    context_object_name = 'appointments'

    def get_queryset(self):
        queryset = Appointment.objects.filter(user=self.request.user)

        status = self.request.GET.get('status')
        search = self.request.GET.get('search')

        if status:
            queryset = queryset.filter(status=status)

        if search:
            queryset = queryset.filter(service__name__icontains=search)

        return queryset.order_by('date', 'time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user_appointments = Appointment.objects.filter(user=self.request.user)

        context['total_appointments'] = user_appointments.count()
        context['pending_appointments'] = user_appointments.filter(status='pending').count()
        context['confirmed_appointments'] = user_appointments.filter(status='confirmed').count()
        context['cancelled_appointments'] = user_appointments.filter(status='cancelled').count()

        return context

    def get_template_names(self):
        if self.request.headers.get('HX-Request'):
            return ['bookings/appointment_cards.html']
        return [self.template_name]


class AppointmentCreateView(LoginRequiredMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'bookings/appointment_form.html'
    success_url = reverse_lazy('appointment-list')

    def get_initial(self):
        initial = super().get_initial()
        service_id = self.request.GET.get('service')

        if service_id:
            initial['service'] = service_id

        return initial

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        service_id = self.request.GET.get('service')
        if service_id:
            form.fields['service'].disabled = True

        return form

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Appointment created successfully.")
        return super().form_valid(form)


class AppointmentUpdateView(LoginRequiredMixin, UpdateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = 'bookings/appointment_form.html'
    success_url = reverse_lazy('appointment-list')

    def get_queryset(self):
        return Appointment.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Appointment updated successfully.")
        return super().form_valid(form)


class AppointmentDeleteView(LoginRequiredMixin, DeleteView):
    model = Appointment
    template_name = 'bookings/appointment_confirm_delete.html'
    success_url = reverse_lazy('appointment-list')

    def get_queryset(self):
        return Appointment.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Appointment deleted successfully.")
        return super().form_valid(form)


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        messages.success(
            self.request,
            "Your account has been created successfully. Please log in."
        )
        return super().form_valid(form)


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        user=request.user
    )

    appointment.status = 'cancelled'
    appointment.save()

    messages.success(request, "Appointment cancelled successfully.")
    return redirect('appointment-list')


class ServiceListView(ListView):
    model = Service
    template_name = 'bookings/services.html'
    context_object_name = 'services'