import datetime as dt

from django.http import HttpResponseForbidden
from django.utils.log import log_response


def require_htmx(func):
    def wrapper(request, *args, **kwargs):
        if not request.htmx:
            response = HttpResponseForbidden()
            log_response(
                "Not Allowed: this is a HTMX only url",
                response=response,
                request=request,
            )
            return response
        return func(request, *args, **kwargs)

    return wrapper


def dans_l_annee_fiscale(date: dt.date, annee: int) -> bool:
    start_date = dt.date(year=annee, month=5, day=1)
    end_date = dt.date(year=annee + 1, month=4, day=30)

    return date >= start_date and date <= end_date
