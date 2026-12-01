
import re
from datetime import timedelta

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify

from .models import Trip, Profile, Activity, Destination, Review


# Find a destination record using its name or URL-friendly name.
def get_destination_record(destination_value):

    if not destination_value:
        return None

    destination_value = str(destination_value).strip()

    destination = Destination.objects.filter(
        destination_name__iexact=destination_value
    ).first()

    if destination:
        return destination

    if slugify(destination_value) == "rann-of-kutch":
        destination = Destination.objects.filter(
            destination_name__iexact="Rann of Kutch (Dhordo)"
        ).first()

        if destination:
            return destination

    destination_slug = slugify(destination_value)

    for destination in Destination.objects.all():
        if slugify(destination.destination_name) == destination_slug:
            return destination

    return None


class TripForm(forms.ModelForm):

    # This is a form-only field.
    # The database stores the destination through destination_record.
    destination = forms.CharField(
        label="Destination",
        required=True
    )

    class Meta:
        model = Trip

        fields = [
            "traveller",
            "email",
            "mobile",
            "destination",
            "travel_date",
            "duration_days",
            "budget",
            "trip_type",
            "adults_count",
            "children_count",
            "comments",
        ]

        widgets = {
            "travel_date": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),

            "duration_days": forms.NumberInput(
                attrs={
                    "min": 1,
                }
            ),

            "budget": forms.NumberInput(
                attrs={
                    "min": 2000,
                }
            ),

            "adults_count": forms.NumberInput(
                attrs={
                    "min": 1,
                }
            ),

            "children_count": forms.NumberInput(
                attrs={
                    "min": 0,
                }
            ),

            "comments": forms.Textarea(
                attrs={
                    "rows": 3,
                }
            ),
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Enforce the three-day minimum in the date picker.
        minimum_date = timezone.localdate() + timedelta(days=3)

        self.fields["travel_date"].widget.attrs["min"] = (
            minimum_date.isoformat()
        )

        # Determine the selected destination.
        if self.is_bound:
            destination_value = self.data.get("destination")
        elif self.instance and self.instance.destination_record_id:
            destination_value = (
                self.instance.destination_record.destination_name
            )
        else:
            destination_value = None

        if destination_value and not self.is_bound:
            self.fields["destination"].initial = destination_value

        destination_record = get_destination_record(destination_value)

        # Add the activity selection field dynamically.
        self.fields["selected_activities"] = (
            forms.ModelMultipleChoiceField(
                queryset=Activity.objects.none(),
                required=False,
                widget=forms.CheckboxSelectMultiple(),
                label="Select Activities",
            )
        )

        if destination_record:

            self.fields["selected_activities"].queryset = (
                Activity.objects.filter(
                    destination=destination_record
                ).order_by("activity_name")
            )

        # Display previously selected activities when editing a trip.
        if self.instance and self.instance.pk:

            self.fields["selected_activities"].initial = (
                self.instance.selected_activities.values_list(
                    "pk",
                    flat=True
                )
            )

    def clean_travel_date(self):

        travel_date = self.cleaned_data.get("travel_date")

        if travel_date:

            minimum_date = timezone.localdate() + timedelta(days=3)

            if travel_date < minimum_date:

                raise forms.ValidationError(
                    "Travel must be planned at least 3 days in advance."
                )

        return travel_date

    def clean_budget(self):

        budget = self.cleaned_data.get("budget")

        if budget is not None and budget < 2000:

            raise forms.ValidationError(
                "The minimum trip budget must be ₹2,000."
            )

        return budget

    def clean_duration_days(self):

        duration = self.cleaned_data.get("duration_days")

        if duration is not None and duration < 1:

            raise forms.ValidationError(
                "Trip duration must be at least one day."
            )

        return duration

    def clean_adults_count(self):

        adults = self.cleaned_data.get("adults_count")

        if adults is not None and adults < 1:

            raise forms.ValidationError(
                "At least one adult is required."
            )

        return adults

    def clean_children_count(self):

        children = self.cleaned_data.get("children_count")

        if children is not None and children < 0:

            raise forms.ValidationError(
                "Number of children cannot be negative."
            )

        return children

    def clean_mobile(self):

        mobile = self.cleaned_data.get("mobile", "").strip()

        if not re.fullmatch(r"[0-9]{10}", mobile):

            raise forms.ValidationError(
                "Enter a valid 10-digit mobile number."
            )

        return mobile

    def clean(self):

        cleaned_data = super().clean()

        destination_value = cleaned_data.get("destination")

        destination_record = get_destination_record(destination_value)

        if not destination_record:

            self.add_error(
                "destination",
                "Please select a valid destination."
            )

        selected_activities = cleaned_data.get("selected_activities")

        if selected_activities:

            if not destination_record:

                self.add_error(
                    "selected_activities",
                    "Please select a valid destination first."
                )

            else:

                invalid_activities = selected_activities.exclude(
                    destination=destination_record
                )

                if invalid_activities.exists():

                    self.add_error(
                        "selected_activities",
                        "Please select activities belonging to your destination."
                    )

        return cleaned_data


class SignupForm(UserCreationForm):

    email = forms.EmailField()

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile

        fields = [
            "profile_picture",
        ]


class ReviewForm(forms.ModelForm):

    rating = forms.TypedChoiceField(
        choices=[
            (1, "1 Star"),
            (2, "2 Stars"),
            (3, "3 Stars"),
            (4, "4 Stars"),
            (5, "5 Stars"),
        ],
        coerce=int,
        label="Rating",
    )

    class Meta:
        model = Review

        fields = [
            "rating",
            "review_text",
        ]

        widgets = {
            "review_text": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Share your travel experience..."
                }
            ),
        }
