import json
from pathlib import Path
import subprocess

from django.conf import settings
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .forms import ConsentForm
from .models import (
    Movie,
    MovieReviewResponse,
    MovieSelection,
    ParticipantSession,
    Review,
    ScreenClip,
    WebcamClip,
)
from .movie_data import MOVIES
from .sst_reviews import build_movie_review_map


CONSENT_RUN_KEY = "consent_for_current_run"


def get_or_create_participant(request: HttpRequest) -> ParticipantSession:
    participant_id = request.session.get("participant_id")
    if participant_id:
        participant = ParticipantSession.objects.filter(id=participant_id).first()
        if participant:
            return participant

    participant = ParticipantSession.objects.create()
    request.session["participant_id"] = participant.id
    return participant


def append_chunk_to_media_file(uploaded_clip, relative_path: str) -> None:
    abs_path = Path(settings.MEDIA_ROOT) / relative_path
    abs_path.parent.mkdir(parents=True, exist_ok=True)
    with abs_path.open("ab") as destination:
        for chunk in uploaded_clip.chunks():
            destination.write(chunk)


def convert_webm_to_mp4(relative_webm_path: str, relative_mp4_path: str | None = None) -> str | None:
    src_path = Path(settings.MEDIA_ROOT) / relative_webm_path
    if not src_path.exists():
        return None

    if relative_mp4_path is None:
        relative_mp4_path = str(Path(relative_webm_path).with_suffix(".mp4"))
    dst_path = Path(settings.MEDIA_ROOT) / relative_mp4_path
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    temp_dst_path = dst_path.with_suffix(".part.mp4")

    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(src_path),
                "-c:v",
                "libx264",
                "-vf",
                "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(temp_dst_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError:
        return None

    temp_dst_path.replace(dst_path)
    return relative_mp4_path


def seed_movie_data() -> None:
    fallback_review_map = {item["imdb_id"]: item["reviews"] for item in MOVIES}
    try:
        sst_review_map = build_movie_review_map(list(fallback_review_map.keys()))
    except Exception:
        sst_review_map = {}

    for item in MOVIES:
        movie, _ = Movie.objects.update_or_create(
            imdb_id=item["imdb_id"],
            defaults={
                "title": item["title"],
                "year": item["year"],
                "genre": item["genre"],
                "poster_url": item["poster_url"],
                "description": item["description"],
            },
        )
        reviews = sst_review_map.get(item["imdb_id"], fallback_review_map[item["imdb_id"]])
        movie.reviews.all().delete()
        Review.objects.bulk_create(
            [
                Review(
                    movie=movie,
                    source=review.get("source", "SST"),
                    sentiment=review["sentiment"],
                    text=review["text"],
                )
                for review in reviews
            ]
        )


@require_http_methods(["GET", "POST"])
def consent_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)

    if request.method == "POST":
        form = ConsentForm(request.POST)
        if form.is_valid():
            participant.consent_given = True
            participant.consented_at = timezone.now()
            participant.participant_tag = form.cleaned_data.get("participant_tag", "")
            participant.save(update_fields=["consent_given", "consented_at", "participant_tag"])
            request.session[CONSENT_RUN_KEY] = True
            return redirect("survey_app:carousel")
    else:
        request.session[CONSENT_RUN_KEY] = False
        form = ConsentForm()

    return render(request, "survey_app/consent.html", {"form": form, "record_webcam": False})


@require_GET
def carousel_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    seed_movie_data()
    movies = Movie.objects.prefetch_related("reviews").all()
    return render(request, "survey_app/carousel.html", {"movies": movies, "record_webcam": True})


@require_GET
def movie_detail_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    movie = get_object_or_404(Movie.objects.prefetch_related("reviews"), id=movie_id)
    return render(request, "survey_app/movie_detail.html", {"movie": movie, "record_webcam": True})


@require_POST
def select_movie(request: HttpRequest, movie_id: int) -> JsonResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return JsonResponse({"error": "Consent required"}, status=403)

    movie = get_object_or_404(Movie, id=movie_id)
    MovieSelection.objects.create(participant=participant, movie=movie)
    return JsonResponse(
        {
            "ok": True,
            "movie_id": movie.id,
            "detail_url": f"/movies/{movie.id}/",
        }
    )


@require_GET
def movie_reviews_api(request: HttpRequest, movie_id: int) -> JsonResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return JsonResponse({"error": "Consent required"}, status=403)

    movie = get_object_or_404(Movie.objects.prefetch_related("reviews"), id=movie_id)
    reviews = [
        {"sentiment": review.sentiment, "text": review.text}
        for review in movie.reviews.all()
    ]
    return JsonResponse({"ok": True, "movie_id": movie.id, "reviews": reviews})


@require_POST
def submit_movie_response(request: HttpRequest, movie_id: int) -> JsonResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return JsonResponse({"error": "Consent required"}, status=403)

    movie = get_object_or_404(Movie, id=movie_id)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid payload"}, status=400)

    sentiment_choice = str(payload.get("sentiment_choice", "")).lower().strip()
    if sentiment_choice not in {"positive", "neutral", "negative"}:
        return JsonResponse({"ok": False, "error": "Invalid sentiment choice"}, status=400)

    try:
        rating_choice = float(payload.get("rating_choice"))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False, "error": "Invalid rating value"}, status=400)

    if rating_choice < 0.5 or rating_choice > 5.0 or (rating_choice * 2) % 1 != 0:
        return JsonResponse({"ok": False, "error": "Rating must be in 0.5 increments"}, status=400)

    MovieReviewResponse.objects.update_or_create(
        participant=participant,
        movie=movie,
        defaults={
            "review_text": str(payload.get("review_text", "")),
            "sentiment_choice": sentiment_choice,
            "rating_choice": rating_choice,
        },
    )
    return JsonResponse({"ok": True})


@require_POST
def upload_webcam_clip(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return HttpResponseForbidden("Consent required")

    clip = request.FILES.get("clip")
    session_stamp = request.POST.get("session_stamp")
    if clip is None or not session_stamp:
        return JsonResponse({"ok": False, "error": "Missing clip"}, status=400)

    temp_relative_path = f"tmp_recordings/webcam-{participant.id}-{session_stamp}.webm"
    append_chunk_to_media_file(clip, temp_relative_path)
    return JsonResponse({"ok": True})


@require_POST
def upload_screen_clip(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return HttpResponseForbidden("Consent required")

    clip = request.FILES.get("clip")
    session_stamp = request.POST.get("session_stamp")
    if clip is None or not session_stamp:
        return JsonResponse({"ok": False, "error": "Missing clip"}, status=400)

    temp_relative_path = f"tmp_recordings/screen-{participant.id}-{session_stamp}.webm"
    append_chunk_to_media_file(clip, temp_relative_path)
    return JsonResponse({"ok": True})


@require_POST
def finalize_webcam_clip(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return HttpResponseForbidden("Consent required")

    session_stamp = request.POST.get("session_stamp")
    if not session_stamp:
        return JsonResponse({"ok": False, "error": "Missing session_stamp"}, status=400)

    webm_relative_path = f"tmp_recordings/webcam-{participant.id}-{session_stamp}.webm"
    mp4_relative_path = f"webcam_clips/webcam-{participant.id}-{session_stamp}.mp4"
    converted_path = convert_webm_to_mp4(webm_relative_path, mp4_relative_path)
    if not converted_path:
        return JsonResponse({"ok": False, "error": "Conversion failed"}, status=500)

    WebcamClip.objects.get_or_create(participant=participant, clip=mp4_relative_path)

    webm_path = Path(settings.MEDIA_ROOT) / webm_relative_path
    if webm_path.exists():
        webm_path.unlink()

    return JsonResponse({"ok": True, "file": mp4_relative_path})


@require_POST
def finalize_screen_clip(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return HttpResponseForbidden("Consent required")

    session_stamp = request.POST.get("session_stamp")
    if not session_stamp:
        return JsonResponse({"ok": False, "error": "Missing session_stamp"}, status=400)

    webm_relative_path = f"tmp_recordings/screen-{participant.id}-{session_stamp}.webm"
    mp4_relative_path = f"screen_clips/screen-{participant.id}-{session_stamp}.mp4"
    converted_path = convert_webm_to_mp4(webm_relative_path, mp4_relative_path)
    if not converted_path:
        return JsonResponse({"ok": False, "error": "Conversion failed"}, status=500)

    ScreenClip.objects.get_or_create(participant=participant, clip=mp4_relative_path)

    webm_path = Path(settings.MEDIA_ROOT) / webm_relative_path
    if webm_path.exists():
        webm_path.unlink()

    return JsonResponse({"ok": True, "file": mp4_relative_path})
