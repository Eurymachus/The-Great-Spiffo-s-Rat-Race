from django.contrib import admin
from django.shortcuts import render
from django.urls import reverse
from django.http import HttpResponse
from django.template.loader import render_to_string


def page_not_found(request, exception):
    response = render(request, "404.html", status=404)
    response["Cache-Control"] = "no-store"
    return response


def permission_denied(request, exception):
    if request.path.startswith(reverse("admin:index")) and admin.site.has_permission(request):
        match = request.resolver_match
        model_admin = getattr(getattr(match, "func", None), "model_admin", None)
        destination = "this page"
        if model_admin and match.url_name.endswith("_changelist"):
            destination = str(model_admin.model._meta.verbose_name_plural)
        response = render(request, "admin/permission_denied.html", {
            **admin.site.each_context(request),
            "title": "Permission denied",
            "permission_message": f"You don't have permission to view {destination}.",
        }, status=403)
        response["Cache-Control"] = "no-store"
        return response
    return public_error(request, 403, "Access denied", "You don't have permission to view this page.")


def public_error(request, status, title, message):
    response = render(request, "public_error.html", {"error_title": title, "error_message": message}, status=status)
    response["Cache-Control"] = "no-store"
    return response


def csrf_failure(request, reason=""):
    request.account_audit_outcome = "csrf-rejected"
    return public_error(request, 403, "Please refresh and try again", "We couldn't verify this request. Return to the form, refresh the page and try again.")


def bad_request(request, exception):
    # Invalid hosts and malformed requests must not reach request context processors.
    return standalone_error(400, "Request not understood", "We couldn't understand this request. Please return to home and try again.")


def server_error(request):
    return standalone_error(500, "Something went wrong", "We couldn't complete your request. Please try again in a little while.")


def standalone_error(status, title, message):
    # No request context or database-backed navigation during a server failure.
    response = HttpResponse(render_to_string("server_error.html", {
        "error_title": title, "error_message": message,
    }), status=status)
    response["Cache-Control"] = "no-store"
    return response
