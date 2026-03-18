from django import forms


class ConsentForm(forms.Form):
    participant_tag = forms.CharField(
        max_length=64,
        required=False,
        label="Participant ID (optional)",
    )
    consent = forms.BooleanField(
        required=True,
        label=(
            "I understand that webcam and screen feed may be recorded during this survey "
            "for research purposes, and I consent to proceed."
        ),
    )
