import uuid

from django.db import models


class ParticipantSession(models.Model):
    session_uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    participant_tag = models.CharField(max_length=64, blank=True)
    consent_given = models.BooleanField(default=False)
    consented_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.session_uuid)


class Movie(models.Model):
    imdb_id = models.CharField(max_length=16, unique=True)
    title = models.CharField(max_length=200)
    year = models.PositiveIntegerField()
    genre = models.CharField(max_length=120)
    poster_url = models.URLField(blank=True)
    description = models.TextField()

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.year})"


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    source = models.CharField(max_length=50, default="SST")
    sentiment = models.CharField(max_length=12, default="neutral")
    text = models.TextField()


class MovieSelection(models.Model):
    participant = models.ForeignKey(
        ParticipantSession,
        on_delete=models.CASCADE,
        related_name="selections",
    )
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    selected_at = models.DateTimeField(auto_now_add=True)


class WebcamClip(models.Model):
    participant = models.ForeignKey(
        ParticipantSession,
        on_delete=models.CASCADE,
        related_name="webcam_clips",
    )
    clip = models.FileField(upload_to="webcam_clips/")
    created_at = models.DateTimeField(auto_now_add=True)


class ScreenClip(models.Model):
    participant = models.ForeignKey(
        ParticipantSession,
        on_delete=models.CASCADE,
        related_name="screen_clips",
    )
    clip = models.FileField(upload_to="screen_clips/")
    created_at = models.DateTimeField(auto_now_add=True)


class MovieReviewResponse(models.Model):
    participant = models.ForeignKey(
        ParticipantSession,
        on_delete=models.CASCADE,
        related_name="movie_review_responses",
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    review_text = models.TextField(blank=True)
    sentiment_choice = models.CharField(max_length=12)
    rating_choice = models.DecimalField(max_digits=2, decimal_places=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["participant", "movie"],
                name="unique_movie_response_per_participant",
            )
        ]
<<<<<<< HEAD


class NewsArticle(models.Model):
    slug = models.SlugField(unique=True)
    headline = models.CharField(max_length=255)
    source = models.CharField(max_length=120)
    summary = models.TextField()
    body = models.TextField()
    is_fake = models.BooleanField(default=False)

    class Meta:
        ordering = ["headline"]

    def __str__(self) -> str:
        return self.headline


class NewsArticleResponse(models.Model):
    participant = models.ForeignKey(
        ParticipantSession,
        on_delete=models.CASCADE,
        related_name="news_article_responses",
    )
    article = models.ForeignKey(
        NewsArticle,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    classification_choice = models.CharField(max_length=12)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["participant", "article"],
                name="unique_news_response_per_participant",
            )
        ]
=======
>>>>>>> 0cbf213a3b63d5e61085cccd8c91e9e107b84e32
