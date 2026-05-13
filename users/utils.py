import re
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import (
    AVATAR_BACKGROUND_COLOR,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    AVATAR_TEXT_ANCHOR,
    AVATAR_TEXT_COLOR,
    AVATAR_VERTICAL_OFFSET,
)

from .models import User
from .services import normalize_phone


def validate_phone(phone, instance=None):
    if not phone:
        return None

    phone = normalize_phone(phone)

    if not re.match(r"^\+7\d{10}$", phone):
        raise ValidationError(
            "Телефон должен быть в формате 8XXXXXXXXXX или +7XXXXXXXXXX"
        )

    users = User.objects.filter(phone=phone)

    if instance:
        users = users.exclude(pk=instance.pk)

    if users.exists():
        raise ValidationError("Этот номер телефона уже используется")

    return phone


def generate_avatar(name, email):
    image = Image.new(
        "RGB",
        (AVATAR_SIZE, AVATAR_SIZE),
        AVATAR_BACKGROUND_COLOR,
    )

    draw = ImageDraw.Draw(image)

    letter = name[0].upper() if name else "U"

    try:
        font = ImageFont.truetype("arial.ttf", AVATAR_FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox(AVATAR_TEXT_ANCHOR, letter, font=font)

    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    position = (
        (AVATAR_SIZE - text_width) / 2,
        (AVATAR_SIZE - text_height) / 2 - AVATAR_VERTICAL_OFFSET,
    )

    draw.text(position, letter, fill=AVATAR_TEXT_COLOR, font=font)

    buffer = BytesIO()
    image.save(buffer, format="PNG")

    filename = f"avatar_{email.replace('@', '_')}.png"

    return ContentFile(buffer.getvalue(), name=filename)