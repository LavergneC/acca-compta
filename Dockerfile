FROM ghcr.io/astral-sh/uv:python3.14-bookworm

ENV DJANGO_SETTINGS_MODULE=config.settings.production

RUN apt-get update ; apt-get install -y gettext

# Install requirements
COPY uv.lock uv.lock
COPY pyproject.toml pyproject.toml
RUN uv sync --locked

COPY config config/
COPY deployment deployment/
COPY manage.py manage.py

# Copy translation files
COPY locale locale/

# Copy the application code
COPY acca_compta acca_compta/

CMD ["sh", "-c", "./deployment/run_acca-compta.sh"]
