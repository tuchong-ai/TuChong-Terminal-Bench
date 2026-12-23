FROM python:3.12.14-slim-trixie@sha256:2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9

RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources \
    && apt-get -o Acquire::Retries=2 update \
    && apt-get install -y --no-install-recommends ffmpeg libglib2.0-0t64 \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip install --no-cache-dir numpy==2.2.6 opencv-python-headless==4.12.0.88

WORKDIR /workspace
COPY Media/ /workspace/Media/
COPY inputs.sha256 /tmp/inputs.sha256
RUN (cd Media && sha256sum -c /tmp/inputs.sha256) \
    && chmod -R a-w /workspace/Media && mkdir -p /workspace/output /workspace/work \
    && chmod 1777 /workspace/output /workspace/work
