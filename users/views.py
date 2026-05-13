from http import HTTPStatus

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render

from team_finder.constants import (
    FILTER_FAVORITE_AUTHORS,
    FILTER_MY_PROJECT_PARTICIPANTS,
    FILTER_MY_PROJECTS_LIKED_BY,
    FILTER_PARTICIPATED_PROJECT_AUTHORS,
    USERS_PER_PAGE,
)
from team_finder.services import paginate_queryset

from .forms import (
    EditProfileForm,
    LoginForm,
    PasswordChangeUserForm,
    RegisterForm,
)
from .models import User
from .services import get_ordered_users


def register_view(request):
    form = RegisterForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect("users:login")

    return render(request, "users/register.html", {"form": form})


def login_view(request):
    form = LoginForm(request.POST or None)

    if form.is_valid():
        login(request, form.cleaned_data["user"])
        return redirect("projects:list")

    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:list")


def user_detail(request, user_id):
    profile_user = User.objects.filter(pk=user_id).first()

    if profile_user is None:
        return JsonResponse(
            {"status": "error", "message": "User not found"},
            status=HTTPStatus.NOT_FOUND,
        )

    return render(
        request,
        "users/user-details.html",
        {
            "user": profile_user,
        },
    )


@login_required
def edit_profile(request):
    form = EditProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )

    if form.is_valid():
        form.save()
        return redirect("users:detail", user_id=request.user.pk)

    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    form = PasswordChangeUserForm(
        user=request.user,
        data=request.POST or None,
    )

    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)

        return redirect("users:detail", user_id=request.user.pk)

    return render(request, "users/change_password.html", {"form": form})


def users_list(request):
    participants = get_ordered_users()
    active_filter = request.GET.get("filter")

    if request.user.is_authenticated and active_filter:
        current_user = request.user

        if active_filter == FILTER_FAVORITE_AUTHORS:
            participants = User.objects.filter(
                owned_projects__interested_users=current_user
            ).distinct()

        elif active_filter == FILTER_PARTICIPATED_PROJECT_AUTHORS:
            participants = User.objects.filter(
                owned_projects__participants=current_user
            ).distinct()

        elif active_filter == FILTER_MY_PROJECTS_LIKED_BY:
            participants = User.objects.filter(
                favorites__owner=current_user
            ).distinct()

        elif active_filter == FILTER_MY_PROJECT_PARTICIPANTS:
            participants = User.objects.filter(
                participated_projects__owner=current_user
            ).distinct()

    page_obj = paginate_queryset(request, participants, USERS_PER_PAGE)

    return render(
        request,
        "users/participants.html",
        {
            "participants": page_obj,
            "page_obj": page_obj,
            "active_filter": active_filter,
            "active_skill": active_filter,
        },
    )