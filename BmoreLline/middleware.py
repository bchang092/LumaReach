from django.http import HttpResponsePermanentRedirect


def canonical_site(get_response):
    aliases = {"baltimorelifeline.site", "www.baltimorelifeline.site", "www.lumareach.org"}

    def middleware(request):
        host = request.get_host().lower().split(":", 1)[0].rstrip(".")
        if request.method in {"GET", "HEAD"} and (
            host in aliases or (host == "lumareach.org" and not request.is_secure())
        ):
            return HttpResponsePermanentRedirect("https://lumareach.org" + request.get_full_path())
        return get_response(request)

    return middleware
