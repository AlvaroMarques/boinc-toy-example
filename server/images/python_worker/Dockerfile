# 1. Fetch the uv binary
FROM ghcr.io/astral-sh/uv:latest AS uv_bin

# 2. Base Python Image
FROM python:3.11-slim

# 3. Copy uv into the container
COPY --from=uv_bin /uv /uvx /bin/

# 4. Ingest the Build Arguments from docker-compose.yml
ARG BOINC_USER
ARG PROJECT_ROOT

# 5. Set them as Environment Variables
ENV BOINC_USER=$BOINC_USER \
    PROJECT_ROOT=$PROJECT_ROOT

# 6. Create the matching user so file permissions align on the shared volume
RUN adduser --disabled-password --gecos "" $BOINC_USER

# 7. Set the default working directory
WORKDIR /root/host_scripts

# 8. Install the Docker SDK globally using uv
RUN uv pip install --system docker

# 9. Keep the container alive in the background so we can 'exec' into it
CMD ["tail", "-f", "/dev/null"]
