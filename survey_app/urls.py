from django.urls import path

from . import views

app_name = "survey_app"

urlpatterns = [
    path("", views.consent_view, name="consent"),
    path("movies/", views.carousel_view, name="carousel"),
    path("movies/<int:movie_id>/", views.movie_detail_view, name="movie_detail"),
    path("api/movies/<int:movie_id>/select/", views.select_movie, name="select_movie"),
    path("api/movies/<int:movie_id>/reviews/", views.movie_reviews_api, name="movie_reviews_api"),
    path("api/movies/<int:movie_id>/response/", views.submit_movie_response, name="submit_movie_response"),
    path("api/webcam/upload/", views.upload_webcam_clip, name="upload_webcam_clip"),
    path("api/webcam/finalize/", views.finalize_webcam_clip, name="finalize_webcam_clip"),
    path("api/screen/upload/", views.upload_screen_clip, name="upload_screen_clip"),
    path("api/screen/finalize/", views.finalize_screen_clip, name="finalize_screen_clip"),
]
