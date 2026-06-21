FROM python:3.13.11-slim



COPY --from=ghcr.io/astral-sh/uv:latest /uv /Scripts/

WORKDIR /code
COPY ingest_data.py .
ENV PATH="/code/.venv/Scripts:$PATH"

COPY pyproject.toml .python-version uv.lock ./
RUN pip install uv
RUN uv sync --locked
RUN pip install sqlalchemy psycopg2-binary argparse tqdm
RUN apt-get update && apt-get install -y wget

RUN pip install pandas pyarrow
# Not required if we install dependencies in the same layer, but good practice to separate them
# COPY pipeline.py .


ENTRYPOINT ["python","ingest_data.py"]