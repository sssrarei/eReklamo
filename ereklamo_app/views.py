from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .forms import RegisterForm, ComplaintForm, SuggestionForm
from .models import Complaint, ComplaintStatusHistory


def home_view(request):
    return render(request, "home.html")


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    next_url = request.GET.get("next")

    if request.method == "GET" and next_url:
        messages.warning(
            request,
            "You need to log in first to continue."
        )

    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )

        if user:
            login(request, user)

            if next_url:
                return redirect(next_url)

            return redirect("home")

        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")



def logout_view(request):
    logout(request)
    return redirect("login")


@login_required(login_url="login")
def submit_complaint_view(request):
    if request.method == "POST":
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.user = request.user
            complaint.save()

            ComplaintStatusHistory.objects.create(
                complaint=complaint,
                previous_status="",
                new_status=complaint.status,
                changed_by=request.user,
                remarks="Complaint submitted",
            )

            messages.success(request, "Your complaint has been submitted.")
            return redirect("complaint_submit")
    else:
        form = ComplaintForm()

    history = Complaint.objects.filter(user=request.user)

    return render(
        request,
        "complaints/complaint_form.html",
        {"form": form, "history": history},
    )




@login_required(login_url="login")
def submit_suggestion_view(request):
    if request.method == "POST":
        form = SuggestionForm(request.POST)
        if form.is_valid():
            suggestion = form.save(commit=False)
            suggestion.user = request.user
            suggestion.save()

            messages.success(request, "Your suggestion has been submitted.")
            return redirect("suggestion_submit")
    else:
        form = SuggestionForm()

    return render(request, "suggestions/suggestion_form.html", {"form": form})

def about_view(request):
    return render(request, "about.html")


def faq_view(request):
    return render(request, "faq.html")