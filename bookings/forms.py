from django import forms
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from datetime import datetime, timedelta

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    TIME_CHOICES = [
        ('09:00', '09:00 AM'),
        ('09:30', '09:30 AM'),
        ('10:00', '10:00 AM'),
        ('10:30', '10:30 AM'),
        ('11:00', '11:00 AM'),
        ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'),
        ('12:30', '12:30 PM'),
        ('13:00', '01:00 PM'),
        ('13:30', '01:30 PM'),
        ('14:00', '02:00 PM'),
        ('14:30', '02:30 PM'),
        ('15:00', '03:00 PM'),
        ('15:30', '03:30 PM'),
        ('16:00', '04:00 PM'),
        ('16:30', '04:30 PM'),
        ('17:00', '05:00 PM'),
    ]

    time = forms.ChoiceField(
        choices=TIME_CHOICES,
        widget=forms.Select(attrs={
            'class': 'select select-bordered w-full'
        })
    )

    class Meta:
        model = Appointment
        fields = ['service', 'date', 'time', 'notes']
        widgets = {
            'service': forms.Select(attrs={
                'class': 'select select-bordered w-full'
            }),
            'date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'input input-bordered w-full'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'textarea textarea-bordered w-full',
                'rows': 3,
                'placeholder': 'Add any notes or special requests...'
            }),
        }

    def clean_date(self):
        selected_date = self.cleaned_data.get('date')
        today = timezone.localdate()

        if selected_date < today:
            raise forms.ValidationError(
                "You cannot book an appointment in the past."
            )

        return selected_date

    def clean(self):
        cleaned_data = super().clean()

        service = cleaned_data.get('service')
        date = cleaned_data.get('date')
        time_value = cleaned_data.get('time')

        if service and date and time_value:
            time_value = datetime.strptime(time_value, "%H:%M").time()
            cleaned_data['time'] = time_value

            new_start = datetime.combine(date, time_value)
            new_end = new_start + timedelta(minutes=service.duration_minutes)

            # Prevent appointments from ending after business hours
            business_end = datetime.combine(date, datetime.strptime("17:00", "%H:%M").time())

            if new_end > business_end:
                raise forms.ValidationError(
                    "This appointment would end after business hours. Please choose an earlier time."
                )

            existing_appointments = Appointment.objects.filter(
                service=service,
                date=date
            )

            if self.instance.pk:
                existing_appointments = existing_appointments.exclude(pk=self.instance.pk)

            for appointment in existing_appointments:
                existing_start = datetime.combine(appointment.date, appointment.time)
                existing_end = existing_start + timedelta(
                    minutes=appointment.service.duration_minutes
                )

                if new_start < existing_end and new_end > existing_start:
                    raise forms.ValidationError(
                        "This appointment overlaps with an existing booking. Please choose another time."
                    )

        return cleaned_data


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'input input-bordered w-full',
            'placeholder': 'Username'
        })
    )

    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'input input-bordered w-full',
            'placeholder': 'Password'
        })
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'input input-bordered w-full',
            'placeholder': 'Confirm Password'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']