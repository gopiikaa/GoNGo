import io
from datetime import timedelta

from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Group, User
from django.contrib.auth.decorators import login_required, user_passes_test

from django.utils import timezone
from django.utils.dateparse import parse_date
from django.utils.html import escape
from django.utils.text import slugify

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from .models import (
    Trip,
    Profile,
    Review,
    Destination,
    Accommodation,
    Activity
)

from .forms import (
    TripForm,
    SignupForm,
    ProfileForm,
    ReviewForm,
    get_destination_record
)


# CHECK WHETHER THE USER IS AN ADMIN
def is_admin(user):
    return user.is_authenticated and user.groups.filter(name='Admin').exists()


# AUTOMATICALLY SELECT AN AVAILABLE ACCOMMODATION
def get_available_accommodation(destination_record):

    return Accommodation.objects.filter(
        destination=destination_record,
        is_available=True
    ).order_by('accommodation_name').first()



# PREPARE A CONSISTENT ACTIVITY DISPLAY FOR MULTIPLE TRIPS
def prepare_trip_activity_display(trips):

    for trip in trips:

        selected_activity_names = list(
            trip.selected_activities.values_list(
                'activity_name',
                flat=True
            )
        )

        if selected_activity_names:
            trip.activities_display = ', '.join(selected_activity_names)
        else:
            trip.activities_display = 'Not specified'

    return trips


# USER SIGNUP
def signup(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            user_group, created = Group.objects.get_or_create(name='User')
            user.groups.add(user_group)

            login(request, user)

            return redirect('user_dashboard')

    else:
        form = SignupForm()

    return render(request, 'gongo/signup.html', {'form': form})


# USER LOGIN
def user_login(request):

    if request.user.is_authenticated:
        if is_admin(request.user):
            return redirect('admin_dashboard')
        else:
            return redirect('home')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if is_admin(user):
                return redirect('admin_dashboard')
            else:
                return redirect('home')

        else:
            return render(request, 'gongo/login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'gongo/login.html')


# USER LOGOUT
def user_logout(request):
    logout(request)
    return redirect('home')


# HOME PAGE
def home(request):

    # SESSION: Count the number of times the home page is visited
    visit_count = request.session.get('visit_count', 0)

    visit_count = visit_count + 1

    request.session['visit_count'] = visit_count

    context = {
        'visit_count': visit_count,
        'is_admin_user': False
    }

    if request.user.is_authenticated:

        context['is_admin_user'] = is_admin(request.user)

        if not context['is_admin_user']:

            trips = Trip.objects.filter(user=request.user)
            trips = prepare_trip_activity_display(trips)

            user_profile, created = Profile.objects.get_or_create(
                user=request.user
            )

            context.update({
                'trips': trips,
                'user_profile': user_profile
            })

    return render(request, 'gongo/home.html', context)


# DESTINATIONS PAGE
def destinations(request):

    destinations = [
        'Agra', 'Ahmedabad', 'Darjeeling', 'Delhi', 'Goa',
        'Hampi', 'Hyderabad', 'Jaipur', 'Jodhpur', 'Kevadia',
        'Kodaikanal', 'Manali', 'Matheran', 'Meghalaya',
        'Mumbai', 'Munnar', 'Mysore',
        'Rann of Kutch (Dhordo)', 'Shimla', 'Udaipur', 'Wayanad'
    ]

    destination_information = {

        'Agra': {
            'state': 'Uttar Pradesh',
            'accommodations': [
                {'name': 'The Oberoi Amarvilas', 'type': 'Luxury Hotel'},
                {'name': 'ITC Mughal', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Visit the Taj Mahal',
                'Explore Agra Fort',
                'Visit Mehtab Bagh'
            ]
        },

        'Ahmedabad': {
            'state': 'Gujarat',
            'accommodations': [
                {'name': 'Taj Skyline Ahmedabad', 'type': 'Luxury Hotel'},
                {'name': 'ITC Narmada', 'type': 'Luxury Hotel'}
            ],
            'activities': [
                'Visit Sabarmati Ashram',
                'Explore Adalaj Stepwell',
                'Take an Ahmedabad heritage walk'
            ]
        },

        'Darjeeling': {
            'state': 'West Bengal',
            'accommodations': [
                {'name': 'MAYFAIR Hill Resort', 'type': 'Heritage Resort'},
                {'name': 'Taj Chia Kutir Resort & Spa', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Enjoy a Darjeeling Himalayan Railway toy train ride',
                'Explore tea gardens',
                'Watch the sunrise at Tiger Hill'
            ]
        },

        'Delhi': {
            'state': 'Delhi',
            'accommodations': [
                {'name': 'Taj Mahal, New Delhi', 'type': 'Luxury Hotel'},
                {'name': 'Taj Palace, New Delhi', 'type': 'Luxury Hotel'}
            ],
            'activities': [
                'Visit India Gate',
                'Explore the Red Fort',
                'Visit Qutub Minar'
            ]
        },

        'Goa': {
            'state': 'Goa',
            'accommodations': [
                {'name': 'Taj Fort Aguada Resort & Spa', 'type': 'Beach Resort'},
                {'name': 'ITC Grand Goa', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Enjoy beach activities',
                'Experience water sports',
                'Explore Old Goa churches'
            ]
        },

        'Hampi': {
            'state': 'Karnataka',
            'accommodations': [
                {'name': 'Evolve Back, Hampi', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Explore Hampi monuments and temples',
                'Enjoy a coracle ride',
                'Explore the Hampi boulder landscapes'
            ]
        },

        'Hyderabad': {
            'state': 'Telangana',
            'accommodations': [
                {'name': 'Taj Krishna', 'type': 'Luxury Hotel'},
                {'name': 'Taj Falaknuma Palace', 'type': 'Heritage Hotel'}
            ],
            'activities': [
                'Visit Charminar',
                'Explore Golconda Fort',
                'Visit Ramoji Film City'
            ]
        },

        'Jaipur': {
            'state': 'Rajasthan',
            'accommodations': [
                {'name': 'The Oberoi Rajvilas', 'type': 'Luxury Resort'},
                {'name': 'Jai Mahal Palace', 'type': 'Heritage Hotel'}
            ],
            'activities': [
                'Explore Amber Fort',
                'Visit Hawa Mahal',
                'Explore Jaipur City Palace'
            ]
        },

        'Jodhpur': {
            'state': 'Rajasthan',
            'accommodations': [
                {'name': 'Umaid Bhawan Palace', 'type': 'Heritage Hotel'},
                {'name': 'Taj Hari Mahal', 'type': 'Luxury Hotel'}
            ],
            'activities': [
                'Visit Mehrangarh Fort',
                'Explore Jaswant Thada',
                'Take a Blue City heritage walk'
            ]
        },

        'Kevadia': {
            'state': 'Gujarat',
            'accommodations': [
                {'name': 'Praveg Tent City Narmada', 'type': 'Tent Resort'},
                {'name': 'Statue of Unity Tent City 1 by Evoke', 'type': 'Tent Resort'}
            ],
            'activities': [
                'Visit the Statue of Unity',
                'Explore the Valley of Flowers',
                'Visit Sardar Sarovar Dam'
            ]
        },

        'Kodaikanal': {
            'state': 'Tamil Nadu',
            'accommodations': [
                {'name': 'Great Trails Kodaikanal by GRT Hotels', 'type': 'Resort'},
                {'name': 'The Tamara Kodai', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Enjoy boating at Kodaikanal Lake',
                'Walk along Coaker’s Walk',
                'Visit Pillar Rocks'
            ]
        },

        'Manali': {
            'state': 'Himachal Pradesh',
            'accommodations': [
                {'name': 'Baragarh Resort & Spa', 'type': 'Luxury Resort'},
                {'name': 'Span Resort & Spa', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Explore Solang Valley',
                'Visit Hadimba Temple',
                'Enjoy mountain adventure activities'
            ]
        },

        'Matheran': {
            'state': 'Maharashtra',
            'accommodations': [
                {'name': 'Westend Hotel Matheran', 'type': 'Hotel'},
                {'name': 'The Byke Retreat', 'type': 'Resort'}
            ],
            'activities': [
                'Enjoy the Matheran toy train',
                'Visit Charlotte Lake',
                'Explore scenic viewpoints'
            ]
        },

        'Meghalaya': {
            'state': 'Meghalaya',
            'accommodations': [
                {'name': 'Courtyard by Marriott Shillong', 'type': 'Hotel'},
                {'name': 'Vivanta Meghalaya, Shillong', 'type': 'Hotel'}
            ],
            'activities': [
                'Explore living root bridges',
                'Visit Dawki and the Umngot River',
                'Visit Nohkalikai Falls'
            ]
        },

        'Mumbai': {
            'state': 'Maharashtra',
            'accommodations': [
                {'name': 'The Taj Mahal Palace, Mumbai', 'type': 'Luxury Hotel'},
                {'name': 'Sofitel Mumbai BKC', 'type': 'Luxury Hotel'}
            ],
            'activities': [
                'Visit the Gateway of India',
                'Enjoy Marine Drive',
                'Explore Elephanta Caves'
            ]
        },

        'Munnar': {
            'state': 'Kerala',
            'accommodations': [
                {'name': 'Kadalaar Bungalow', 'type': 'Heritage Bungalow'},
                {'name': 'Eden Woods Resorts & Spa', 'type': 'Resort'}
            ],
            'activities': [
                'Explore tea plantations',
                'Visit Eravikulam National Park',
                'Explore Mattupetty Dam'
            ]
        },

        'Mysore': {
            'state': 'Karnataka',
            'accommodations': [
                {'name': 'Radisson Blu Plaza Hotel, Mysore', 'type': 'Luxury Hotel'},
                {'name': 'The Windflower Resorts and Spa', 'type': 'Resort'}
            ],
            'activities': [
                'Visit Mysore Palace',
                'Explore Chamundi Hills',
                'Visit Brindavan Gardens'
            ]
        },

        'Rann of Kutch (Dhordo)': {
            'state': 'Gujarat',
            'accommodations': [
                {'name': 'White Rann Resort', 'type': 'Desert Resort'},
                {'name': 'Rann Utsav - The Tent City', 'type': 'Tent Accommodation'}
            ],
            'activities': [
                'Experience the White Rann sunset',
                'Enjoy Rann Utsav cultural programmes',
                'Visit Kala Dungar'
            ]
        },

        'Shimla': {
            'state': 'Himachal Pradesh',
            'accommodations': [
                {'name': 'Welcomhotel by ITC Hotels, Shimla', 'type': 'Hotel'},
                {'name': 'Snow Valley Resorts Shimla', 'type': 'Resort'}
            ],
            'activities': [
                'Explore Mall Road',
                'Visit Jakhu Temple',
                'Enjoy sightseeing at Kufri'
            ]
        },

        'Udaipur': {
            'state': 'Rajasthan',
            'accommodations': [
                {'name': 'The Oberoi Udaivilas', 'type': 'Luxury Resort'},
                {'name': 'Taj Lake Palace', 'type': 'Heritage Hotel'}
            ],
            'activities': [
                'Enjoy a Lake Pichola boat ride',
                'Visit City Palace',
                'Explore Saheliyon Ki Bari'
            ]
        },

        'Wayanad': {
            'state': 'Kerala',
            'accommodations': [
                {'name': 'Morickap Resort Wayanad', 'type': 'Resort'},
                {'name': 'Mountain Shadows Resort', 'type': 'Luxury Resort'}
            ],
            'activities': [
                'Explore Edakkal Caves',
                'Visit Banasura Sagar Dam',
                'Explore Soochipara Waterfalls'
            ]
        }
    }

    destination = request.GET.get('place', '')

    if destination in destinations:
        request.session['recent_destination'] = destination
        selected_destination = destination
    else:
        selected_destination = ''

    recent_destination = request.session.get(
        'recent_destination',
        ''
    )

    selected_destination_details = destination_information.get(
        selected_destination
    )

    if request.method == 'POST':

        if request.POST.get('delete_preference') == 'yes':

            response = render(request, 'gongo/destinations.html', {
                'recent_destination': recent_destination,
                'preferred_destination': '',
                'selected_destination': '',
                'selected_destination_details': None
            })

            response.delete_cookie('preferred_destination')

            return response

        preferred_destination = request.POST.get(
            'preferred_destination',
            ''
        )

        if preferred_destination in destinations:

            response = render(request, 'gongo/destinations.html', {
                'recent_destination': recent_destination,
                'preferred_destination': preferred_destination,
                'selected_destination': '',
                'selected_destination_details': None
            })

            response.set_cookie(
                'preferred_destination',
                preferred_destination,
                max_age=30 * 24 * 60 * 60
            )

            return response

    preferred_destination = request.COOKIES.get(
        'preferred_destination',
        ''
    )

    return render(request, 'gongo/destinations.html', {
        'recent_destination': recent_destination,
        'preferred_destination': preferred_destination,
        'selected_destination': selected_destination,
        'selected_destination_details': selected_destination_details
    })



# TRIP PLANNING
@login_required
def trip_plan(request):

    if request.method == 'POST':

        travel_date_value = request.POST.get('dot', '').strip()
        travel_date = parse_date(travel_date_value)

        minimum_date = timezone.localdate() + timedelta(days=3)

        if not travel_date or travel_date < minimum_date:
            return JsonResponse({
                'success': False,
                'errors': {
                    'travel_date': [
                        'Travel must be planned at least 3 days in advance.'
                    ]
                }
            }, status=400)

        destination_mapping = {
            'agra': 'Agra',
            'ahmedabad': 'Ahmedabad',
            'darjeeling': 'Darjeeling',
            'delhi': 'Delhi',
            'goa': 'Goa',
            'hampi': 'Hampi',
            'hyderabad': 'Hyderabad',
            'jaipur': 'Jaipur',
            'jodhpur': 'Jodhpur',
            'kevadia': 'Kevadia',
            'kodaikanal': 'Kodaikanal',
            'manali': 'Manali',
            'matheran': 'Matheran',
            'meghalaya': 'Meghalaya',
            'mumbai': 'Mumbai',
            'munnar': 'Munnar',
            'mysore': 'Mysore',
            'rann-of-kutch': 'Rann of Kutch (Dhordo)',
            'shimla': 'Shimla',
            'udaipur': 'Udaipur',
            'wayanad': 'Wayanad'
        }

        destination_value = request.POST.get('destination', '').strip()

        destination_name = destination_mapping.get(
            destination_value.lower(),
            destination_value
        )

        destination_record = get_destination_record(destination_name)

        if not destination_record:
            return JsonResponse({
                'success': False,
                'errors': {
                    'destination': ['Please select a valid destination.']
                }
            }, status=400)

        # Validate the optional accommodation preference.
        accommodation_name = request.POST.get(
            'accommodation', ''
        ).strip()

        accommodation = None

        if accommodation_name and accommodation_name != 'No Preference':

            accommodation = Accommodation.objects.filter(
                destination=destination_record,
                accommodation_name=accommodation_name,
                is_available=True
            ).first()

            if not accommodation:
                return JsonResponse({
                    'success': False,
                    'errors': {
                        'accommodation': [
                            'Please select a valid available accommodation '
                            'for this destination.'
                        ]
                    }
                }, status=400)

        # Automatically assign accommodation if the user has no preference.
        if accommodation is None:
            accommodation = get_available_accommodation(
                destination_record
            )

        # Validate selected activities against the chosen destination.
        selected_activity_names = request.POST.getlist('activity')

        selected_activities = list(
            Activity.objects.filter(
                destination=destination_record,
                activity_name__in=selected_activity_names
            )
        )

        if len(selected_activities) != len(set(selected_activity_names)):
            return JsonResponse({
                'success': False,
                'errors': {
                    'activity': [
                        'One or more selected activities are invalid.'
                    ]
                }
            }, status=400)

        form_data = {
            'traveller': request.POST.get('full name'),
            'email': request.POST.get('email'),
            'mobile': request.POST.get('mob'),
            'destination': destination_record.destination_name,
            'travel_date': travel_date_value,
            'duration_days': request.POST.get('duration_days'),
            'budget': request.POST.get('budget'),
            'trip_type': request.POST.get('trip_type'),
            'adults_count': request.POST.get('noa'),
            'children_count': request.POST.get('noc'),
            'comments': request.POST.get('message', '')
        }

        form = TripForm(form_data)

        if form.is_valid():

            trip = form.save(commit=False)

            trip.user = request.user
            trip.destination_record = destination_record
            trip.accommodation = accommodation

            trip.save()

            trip.selected_activities.set(selected_activities)

            expected_end_date = trip.expected_end_date

            if accommodation:
                success_message = (
                    'Trip saved successfully! Accommodation assigned: '
                    + accommodation.accommodation_name
                )
                assigned_accommodation = accommodation.accommodation_name

            else:
                success_message = (
                    'Trip saved successfully! However, no available '
                    'accommodation was found for this destination.'
                )
                assigned_accommodation = 'Not assigned'

            return JsonResponse({
                'success': True,
                'message': success_message,
                'accommodation_name': assigned_accommodation,
                'duration_days': trip.duration_days,
                'expected_end_date': expected_end_date.strftime('%d-%m-%Y')
            })

        return JsonResponse({
            'success': False,
            'errors': form.errors
        }, status=400)

    return render(request, 'gongo/trip_plan.html')


# CREATE NEW TRIP
@login_required
def create_trip(request):

    if request.method == 'POST':

        form = TripForm(request.POST)

        if form.is_valid():

            trip = form.save(commit=False)

            trip.user = request.user

            destination_record = get_destination_record(
                form.cleaned_data['destination']
            )

            trip.destination_record = destination_record

            # Automatically assign accommodation if none is selected.
            if not trip.accommodation_id:
                trip.accommodation = get_available_accommodation(
                    destination_record
                )

            trip.save()

            trip.selected_activities.set(
                form.cleaned_data['selected_activities']
            )

            return redirect('view_trips')

    else:
        form = TripForm()

    return render(request, 'gongo/trip_form.html', {
        'form': form
    })


# VIEW TRIPS
@login_required
def view_trips(request):

    if is_admin(request.user):
        trips = Trip.objects.all()
    else:
        trips = Trip.objects.filter(user=request.user)

    trips = prepare_trip_activity_display(trips)

    return render(request, 'gongo/trip_list.html', {
        'trips': trips,
        'is_admin_user': is_admin(request.user)
    })



# UPDATE TRIP
@login_required
def update_trip(request, id):

    trip = get_object_or_404(
        Trip,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        form = TripForm(request.POST, instance=trip)

        if form.is_valid():

            trip = form.save(commit=False)

            destination_record = get_destination_record(
                form.cleaned_data['destination']
            )

            trip.destination_record = destination_record

            # Ensure accommodation belongs to the selected destination.
            if (
                trip.accommodation_id
                and (
                    trip.accommodation.destination_id != destination_record.id
                    or not trip.accommodation.is_available
                )
            ):
                trip.accommodation = None

            # Assign an available accommodation if none is selected.
            if not trip.accommodation_id:
                trip.accommodation = get_available_accommodation(
                    destination_record
                )

            trip.save()

            trip.selected_activities.set(
                form.cleaned_data['selected_activities']
            )

            return redirect('view_trips')

    else:
        form = TripForm(instance=trip)

    return render(request, 'gongo/trip_form.html', {
        'form': form
    })


# DELETE TRIP
@login_required
def delete_trip(request, id):

    trip = get_object_or_404(
        Trip,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        trip.delete()
        return redirect('view_trips')

    return render(request, 'gongo/trip_confirm_delete.html', {
        'trip': trip
    })


# DELETE TRIP
@login_required
def delete_trip(request, id):

    if is_admin(request.user):
        trip = get_object_or_404(Trip, id=id)

    else:
        trip = get_object_or_404(
            Trip,
            id=id,
            user=request.user
        )

    if request.method == 'POST':
        trip.delete()
        return redirect('view_trips')

    return render(request, 'gongo/trip_confirm_delete.html', {
        'trip': trip
    })


# ADMIN DASHBOARD
@login_required
@user_passes_test(is_admin, login_url='user_dashboard')
def admin_dashboard(request):

    users = User.objects.all()
    trips = prepare_trip_activity_display(Trip.objects.all())

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(request, 'gongo/admin_dashboard.html', {
        'users': users,
        'trips': trips,
        'user_profile': user_profile
    })


# USER DASHBOARD
@login_required
def user_dashboard(request):

    trips = Trip.objects.filter(user=request.user)
    trips = prepare_trip_activity_display(trips)

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(request, 'gongo/user_dashboard.html', {
        'trips': trips,
        'user_profile': user_profile
    })


# PROFILE PICTURE UPLOAD AND MY TRIPS
@login_required
def profile(request):

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=user_profile
        )

        if form.is_valid():
            form.save()
            return redirect('profile')

    else:
        form = ProfileForm(instance=user_profile)

    trips = Trip.objects.filter(
        user=request.user
    ).order_by('-travel_date')

    trips = prepare_trip_activity_display(trips)

    for trip in trips:

        trip.can_mark_completed = (
            trip.status != 'Completed'
            and timezone.localdate() >= trip.expected_end_date
        )

        trip.trip_review = Review.objects.filter(
            trip=trip
        ).first()

    return render(request, 'gongo/profile.html', {
        'form': form,
        'user_profile': user_profile,
        'trips': trips
    })


# MARK TRIP AS COMPLETED
@login_required
def mark_trip_completed(request, id):

    trip = get_object_or_404(
        Trip,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        if (
            trip.status != 'Completed'
            and timezone.localdate() >= trip.expected_end_date
        ):
            trip.status = 'Completed'
            trip.save()

    return redirect('profile')


# ADD OR UPDATE TRIP REVIEW
@login_required
def review_trip(request, id):

    trip = get_object_or_404(
        Trip,
        id=id,
        user=request.user
    )

    if trip.status != 'Completed':
        return redirect('profile')

    review = Review.objects.filter(trip=trip).first()

    if request.method == 'POST':

        form = ReviewForm(request.POST, instance=review)

        if form.is_valid():

            review = form.save(commit=False)
            review.trip = trip
            review.save()

            return redirect('profile')

    else:
        form = ReviewForm(instance=review)

    return render(request, 'gongo/review_form.html', {
        'form': form,
        'trip': trip
    })



# DOWNLOAD TRIP PLAN AS PDF
@login_required
def download_trip_pdf(request, id):

    if is_admin(request.user):
        trip = get_object_or_404(Trip, id=id)

    else:
        trip = get_object_or_404(
            Trip,
            id=id,
            user=request.user
        )

    destination_name = trip.destination_record.destination_name

    accommodation_name = (
        trip.accommodation.accommodation_name
        if trip.accommodation
        else "No Preference"
    )

    activity_names = list(
        trip.selected_activities.values_list(
            'activity_name',
            flat=True
        )
    )

    activities_text = (
        ', '.join(activity_names)
        if activity_names
        else 'Not specified'
    )

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    title_style = styles['Title']
    normal_style = styles['Normal']

    heading_style = ParagraphStyle(
        'TripHeading',
        parent=styles['Heading2'],
        textColor=colors.HexColor('#176B5B')
    )

    content = []

    content.append(
        Paragraph("GoNGo - Your Trip Plan", title_style)
    )

    content.append(Spacer(1, 20))

    content.append(
        Paragraph("Travel Details", heading_style)
    )

    content.append(Spacer(1, 10))

    trip_details = [
        ["Trip ID", str(trip.id)],
        ["Traveller Name", trip.traveller],
        ["Email", trip.email],
        ["Mobile", trip.mobile],
        ["Destination", destination_name],
        ["Travel Date", str(trip.travel_date)],
        ["Budget", "INR " + str(trip.budget)],
        ["Trip Type", trip.trip_type],
        ["Adults", str(trip.adults_count)],
        ["Children", str(trip.children_count)],
        ["Accommodation", accommodation_name],
        ["Activities", activities_text],
        ["Additional Comments", trip.comments or "None"]
    ]

    table_data = []

    for label, value in trip_details:
        table_data.append([
            Paragraph(escape(label), normal_style),
            Paragraph(
                escape(str(value)).replace('\n', '<br/>'),
                normal_style
            )
        ])

    table = Table(
        table_data,
        colWidths=[2 * inch, 4 * inch]
    )

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E5F1ED')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))

    content.append(table)

    content.append(Spacer(1, 25))

    content.append(
        Paragraph(
            "Thank you for choosing GoNGo! Have a wonderful journey.",
            normal_style
        )
    )

    document.build(content)

    pdf = buffer.getvalue()
    buffer.close()

    filename = 'GoNGo_Trip_' + (
        slugify(destination_name) or str(trip.id)
    ) + '.pdf'

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="' + filename + '"'
    )

    return response



# PUBLIC PAGE TO DISPLAY ALL TRIP REVIEWS
def public_reviews(request):

    reviews = Review.objects.filter(
        trip__status='Completed'
    ).select_related(
        'trip',
        'trip__destination_record'
    ).order_by('-created_at')

    return render(request, 'gongo/public_reviews.html', {
        'reviews': reviews
    })
