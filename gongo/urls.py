
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home and Authentication URLs
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),

    # Forgot Password URLs
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='gongo/password_reset.html'
        ),
        name='password_reset'
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='gongo/password_reset_done.html'
        ),
        name='password_reset_done'
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='gongo/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='gongo/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # GoNGo Navigation URLs
    path('destinations/', views.destinations, name='destinations'),
    path('plan-trip/', views.trip_plan, name='trip_plan'),

    # Public Reviews
    path('reviews/', views.public_reviews, name='public_reviews'),

    # CRUD URLs
    path('trips/', views.view_trips, name='view_trips'),
    path('trips/add/', views.create_trip, name='create_trip'),
    path('trips/edit/<int:id>/', views.update_trip, name='update_trip'),
    path('trips/delete/<int:id>/', views.delete_trip, name='delete_trip'),

    # Review Submission
    path('trips/<int:id>/review/', views.review_trip, name='review_trip'),

    # Mark Trip as Completed
    path(
        'trips/<int:id>/complete/',
        views.mark_trip_completed,
        name='mark_trip_completed'
    ),

    # Profile URL
    path('profile/', views.profile, name='profile'),

    # Download Trip PDF
    path(
        'trips/<int:id>/download/',
        views.download_trip_pdf,
        name='download_trip_pdf'
    ),
]
