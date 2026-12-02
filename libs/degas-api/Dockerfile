FROM astral/uv:0.11@sha256:77280f2f771df71f90786c314fe1bbc1e023feac652969bbf139c280babf2eb7 AS uv

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS builder

COPY --from=uv /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=never
ENV UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /build/degas-api

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=libs/degas-api/pyproject.toml,target=/build/degas-api/pyproject.toml \
    --mount=type=bind,source=libs/degas-api/uv.lock,target=/build/degas-api/uv.lock \
    uv sync --frozen --no-dev --no-editable --no-install-project

COPY libs/degas-api /build/degas-api

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable

# pydegas comes from PyPI (0.0.1, pinned in uv.lock) by default. With
# --build-arg PYDEGAS_SOURCE=archive it is replaced by the source in
# libs/pydegas; its dependencies are the ones already installed from uv.lock.
ARG PYDEGAS_SOURCE=pypi
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=libs/pydegas,target=/build/pydegas,rw \
    case "$PYDEGAS_SOURCE" in \
      pypi) ;; \
      archive) uv pip install --python /opt/venv/bin/python --no-deps \
                 --reinstall-package pydegas /build/pydegas ;; \
      *) echo "PYDEGAS_SOURCE must be pypi or archive" >&2; exit 1 ;; \
    esac

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS runtime

ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DEGAS_API_DB_PATH=/data/sessions.db

RUN useradd --system --no-create-home --uid 1001 appuser && \
    mkdir -p /data && chown appuser /data

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD ["degas-api", "health"]

ENTRYPOINT ["degas-api"]
CMD ["serve", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
