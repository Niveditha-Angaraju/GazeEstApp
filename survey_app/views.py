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
<<<<<<< HEAD
    NewsArticle,
    NewsArticleResponse,
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
    ParticipantSession,
    Review,
    ScreenClip,
    WebcamClip,
)
from .movie_data import MOVIES
<<<<<<< HEAD
from .news_data import NEWS_ARTICLES

CONSENT_RUN_KEY = "consent_for_current_run"
MINIMUM_REQUIRED_REVIEWS = 3
MINIMUM_REQUIRED_NEWS_ARTICLES = 2
ACTIVE_REVIEW_SESSION_KEY = "active_movie_review"
ACTIVE_ARTICLE_SESSION_KEY = "active_news_article"
=======
from .sst_reviews import build_movie_review_map


CONSENT_RUN_KEY = "consent_for_current_run"
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32


def get_or_create_participant(request: HttpRequest) -> ParticipantSession:
    participant_id = request.session.get("participant_id")
    if participant_id:
        participant = ParticipantSession.objects.filter(id=participant_id).first()
        if participant:
            return participant

    participant = ParticipantSession.objects.create()
    request.session["participant_id"] = participant.id
    return participant


<<<<<<< HEAD
def get_review_progress(participant: ParticipantSession) -> dict[str, int | bool]:
    reviewed_count = participant.movie_review_responses.count()
    remaining_required = max(MINIMUM_REQUIRED_REVIEWS - reviewed_count, 0)
    return {
        "reviewed_count": reviewed_count,
        "remaining_required": remaining_required,
        "minimum_met": reviewed_count >= MINIMUM_REQUIRED_REVIEWS,
    }


def get_news_progress(participant: ParticipantSession) -> dict[str, int | bool]:
    reviewed_count = participant.news_article_responses.count()
    remaining_required = max(MINIMUM_REQUIRED_NEWS_ARTICLES - reviewed_count, 0)
    return {
        "reviewed_count": reviewed_count,
        "remaining_required": remaining_required,
        "minimum_met": reviewed_count >= MINIMUM_REQUIRED_NEWS_ARTICLES,
    }


def get_active_review_text(request: HttpRequest, movie: Movie) -> str:
    active_review = request.session.get(ACTIVE_REVIEW_SESSION_KEY, {})
    if active_review.get("movie_id") == movie.id and active_review.get("review_text"):
        return str(active_review["review_text"])

    review = movie.reviews.first()
    review_text = review.text if review else ""
    request.session[ACTIVE_REVIEW_SESSION_KEY] = {
        "movie_id": movie.id,
        "review_text": review_text,
    }
    return review_text


def get_active_article_body(request: HttpRequest, article: NewsArticle) -> str:
    active_article = request.session.get(ACTIVE_ARTICLE_SESSION_KEY, {})
    if active_article.get("article_id") == article.id and active_article.get("body"):
        return str(active_article["body"])

    request.session[ACTIVE_ARTICLE_SESSION_KEY] = {
        "article_id": article.id,
        "body": article.body,
    }
    return article.body


=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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
<<<<<<< HEAD
=======
    fallback_review_map = {item["imdb_id"]: item["reviews"] for item in MOVIES}
    try:
        sst_review_map = build_movie_review_map(list(fallback_review_map.keys()))
    except Exception:
        sst_review_map = {}

>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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
<<<<<<< HEAD
        reviews = item["reviews"]
=======
        reviews = sst_review_map.get(item["imdb_id"], fallback_review_map[item["imdb_id"]])
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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


<<<<<<< HEAD
def seed_news_data() -> None:
    for item in NEWS_ARTICLES:
        NewsArticle.objects.update_or_create(
            slug=item["slug"],
            defaults={
                "headline": item["headline"],
                "source": item["source"],
                "summary": item["summary"],
                "body": item["body"],
                "is_fake": item["is_fake"],
            },
        )


@require_http_methods(["GET", "POST"])
def consent_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        participant = get_or_create_participant(request)
=======
@require_http_methods(["GET", "POST"])
def consent_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)

    if request.method == "POST":
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
        form = ConsentForm(request.POST)
        if form.is_valid():
            participant.consent_given = True
            participant.consented_at = timezone.now()
            participant.participant_tag = form.cleaned_data.get("participant_tag", "")
            participant.save(update_fields=["consent_given", "consented_at", "participant_tag"])
            request.session[CONSENT_RUN_KEY] = True
<<<<<<< HEAD
            return redirect("/movies/?start_capture=1")
    else:
        participant = ParticipantSession.objects.create()
        request.session["participant_id"] = participant.id
        request.session[CONSENT_RUN_KEY] = False
        request.session.pop(ACTIVE_REVIEW_SESSION_KEY, None)
        request.session.pop(ACTIVE_ARTICLE_SESSION_KEY, None)
        form = ConsentForm()
    return render(
        request,
        "survey_app/consent.html",
        {
            "form": form,
            "record_webcam": False,
            "reset_capture_session": True,
        },
    )
=======
            return redirect("survey_app:carousel")
    else:
        request.session[CONSENT_RUN_KEY] = False
        form = ConsentForm()

    return render(request, "survey_app/consent.html", {"form": form, "record_webcam": False})
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32


@require_GET
def carousel_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    seed_movie_data()
<<<<<<< HEAD
    reviewed_movie_ids = participant.movie_review_responses.values_list("movie_id", flat=True)
    movies = Movie.objects.prefetch_related("reviews").exclude(id__in=reviewed_movie_ids)
    progress = get_review_progress(participant)
    return render(
        request,
        "survey_app/carousel.html",
        {
            "movies": movies,
            "progress": progress,
            "record_webcam": True,
        },
    )


@require_GET
def news_carousel_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    seed_news_data()
    responded_article_ids = participant.news_article_responses.values_list("article_id", flat=True)
    articles = NewsArticle.objects.exclude(id__in=responded_article_ids)
    progress = get_news_progress(participant)
    return render(
        request,
        "survey_app/news_carousel.html",
        {
            "articles": articles,
            "progress": progress,
            "record_webcam": True,
        },
    )
=======
    movies = Movie.objects.prefetch_related("reviews").all()
    return render(request, "survey_app/carousel.html", {"movies": movies, "record_webcam": True})
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32


@require_GET
def movie_detail_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    movie = get_object_or_404(Movie.objects.prefetch_related("reviews"), id=movie_id)
<<<<<<< HEAD
    if participant.movie_review_responses.filter(movie=movie).exists():
        return redirect("survey_app:carousel")
    MovieSelection.objects.create(participant=participant, movie=movie)
    review_text = get_active_review_text(request, movie)
    return render(
        request,
        "survey_app/movie_detail.html",
        {
            "movie": movie,
            "review_text": review_text,
            "record_webcam": True,
        },
    )


@require_http_methods(["GET", "POST"])
def movie_questions_view(request: HttpRequest, movie_id: int) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    movie = get_object_or_404(Movie.objects.prefetch_related("reviews"), id=movie_id)
    if participant.movie_review_responses.filter(movie=movie).exists():
        return redirect("survey_app:carousel")

    review_text = get_active_review_text(request, movie)
    if request.method == "POST":
        sentiment_choice = str(request.POST.get("sentiment_choice", "")).lower().strip()
        if sentiment_choice not in {"positive", "neutral", "negative"}:
            return render(
                request,
                "survey_app/movie_questions.html",
                {
                    "movie": movie,
                    "review_text": review_text,
                    "error_message": "Select a sentiment option.",
                    "selected_sentiment": sentiment_choice,
                    "selected_rating": request.POST.get("rating_choice", ""),
                    "record_webcam": True,
                },
            )

        try:
            rating_choice = float(request.POST.get("rating_choice"))
        except (TypeError, ValueError):
            rating_choice = 0

        if rating_choice < 0.5 or rating_choice > 5.0 or (rating_choice * 2) % 1 != 0:
            return render(
                request,
                "survey_app/movie_questions.html",
                {
                    "movie": movie,
                    "review_text": review_text,
                    "error_message": "Select a rating in 0.5 star increments.",
                    "selected_sentiment": sentiment_choice,
                    "selected_rating": request.POST.get("rating_choice", ""),
                    "record_webcam": True,
                },
            )

        MovieReviewResponse.objects.create(
            participant=participant,
            movie=movie,
            review_text=review_text,
            sentiment_choice=sentiment_choice,
            rating_choice=rating_choice,
        )
        request.session.pop(ACTIVE_REVIEW_SESSION_KEY, None)
        progress = get_review_progress(participant)
        return render(
            request,
            "survey_app/review_submitted.html",
            {
                "minimum_met": progress["minimum_met"],
                "record_webcam": True,
            },
        )

    return render(
        request,
        "survey_app/movie_questions.html",
        {
            "movie": movie,
            "review_text": review_text,
            "record_webcam": True,
        },
    )


@require_GET
def news_detail_view(request: HttpRequest, article_id: int) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    article = get_object_or_404(NewsArticle, id=article_id)
    if participant.news_article_responses.filter(article=article).exists():
        return redirect("survey_app:news_carousel")

    article_body = get_active_article_body(request, article)
    return render(
        request,
        "survey_app/news_detail.html",
        {
            "article": article,
            "article_body": article_body,
            "record_webcam": True,
        },
    )


@require_http_methods(["GET", "POST"])
def news_questions_view(request: HttpRequest, article_id: int) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    article = get_object_or_404(NewsArticle, id=article_id)
    if participant.news_article_responses.filter(article=article).exists():
        return redirect("survey_app:news_carousel")

    article_body = get_active_article_body(request, article)
    if request.method == "POST":
        classification_choice = str(request.POST.get("classification_choice", "")).lower().strip()
        if classification_choice not in {"real", "fake"}:
            return render(
                request,
                "survey_app/news_questions.html",
                {
                    "article": article,
                    "article_body": article_body,
                    "error_message": "Choose whether the article is real or fake.",
                    "selected_classification": classification_choice,
                    "record_webcam": True,
                },
            )

        NewsArticleResponse.objects.create(
            participant=participant,
            article=article,
            classification_choice=classification_choice,
        )
        request.session.pop(ACTIVE_ARTICLE_SESSION_KEY, None)
        progress = get_news_progress(participant)
        remaining_articles = NewsArticle.objects.exclude(
            id__in=participant.news_article_responses.values_list("article_id", flat=True)
        ).exists()
        return render(
            request,
            "survey_app/news_submitted.html",
            {
                "has_more_articles": remaining_articles,
                "minimum_met": progress["minimum_met"],
                "record_webcam": True,
            },
        )

    return render(
        request,
        "survey_app/news_questions.html",
        {
            "article": article,
            "article_body": article_body,
            "record_webcam": True,
        },
    )
=======
    return render(request, "survey_app/movie_detail.html", {"movie": movie, "record_webcam": True})
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32


@require_POST
def select_movie(request: HttpRequest, movie_id: int) -> JsonResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return JsonResponse({"error": "Consent required"}, status=403)

    movie = get_object_or_404(Movie, id=movie_id)
<<<<<<< HEAD
    if participant.movie_review_responses.filter(movie=movie).exists():
        return JsonResponse({"error": "Movie already reviewed"}, status=409)
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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
<<<<<<< HEAD
    if participant.movie_review_responses.filter(movie=movie).exists():
        return JsonResponse({"error": "Movie already reviewed"}, status=409)
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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
<<<<<<< HEAD
    if participant.movie_review_responses.filter(movie=movie).exists():
        return JsonResponse({"ok": False, "error": "Movie already reviewed"}, status=409)
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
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

<<<<<<< HEAD
    MovieReviewResponse.objects.create(
        participant=participant,
        movie=movie,
        review_text=str(payload.get("review_text", "")),
        sentiment_choice=sentiment_choice,
        rating_choice=rating_choice,
    )
    progress = get_review_progress(participant)
    return JsonResponse(
        {
            "ok": True,
            "reviewed_count": progress["reviewed_count"],
            "remaining_required": progress["remaining_required"],
            "minimum_met": progress["minimum_met"],
            "carousel_url": "/movies/",
            "next_task_url": "/next-task/",
        }
    )


@require_GET
def next_task_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")
    if not get_review_progress(participant)["minimum_met"]:
        return redirect("survey_app:carousel")
    return redirect("survey_app:news_carousel")


@require_GET
def thank_you_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")
    return render(request, "survey_app/thank_you.html", {"record_webcam": True})


@require_GET
def capture_session_view(request: HttpRequest) -> HttpResponse:
    participant = get_or_create_participant(request)
    if not participant.consent_given or not request.session.get(CONSENT_RUN_KEY, False):
        return redirect("survey_app:consent")

    return render(request, "survey_app/capture_session.html", {"record_webcam": False})
=======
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
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32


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
