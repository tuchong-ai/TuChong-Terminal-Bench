FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64

WORKDIR /app
RUN pip install --no-cache-dir Pillow==11.3.0 numpy==2.0.2 harbor-rewardkit[image]==0.2.4 \
    && mkdir -p /app/output
COPY input/ /app/input/
COPY l2d_scene.py render_scene.py scene_operations.py /app/
