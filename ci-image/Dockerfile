FROM debian:trixie-slim

LABEL org.opencontainers.image.source=https://github.com/mopidy/infra

# Install required Debian packages
ENV DEBIAN_FRONTEND=noninteractive
RUN <<EOT
set -eux

apt-get update -qy

# Tools for GitHub Actions. codecov-action uses curl and gpg.
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    ca-certificates \
    curl \
    git \
    gpg

# GStreamer
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    gir1.2-gst-plugins-base-1.0 \
    gir1.2-gstreamer-1.0 \
    gstreamer1.0-plugins-good

# C compiler for the Python packages that are built from source: pycairo,
# pygobject, and pyalsaaudio
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    build-essential

# Build dependencies of pygobject. pygobject 3.50 needs libgirepository 1.0,
# and later versions need 2.0. The "3.13-lowest" tox envs test 3.50.
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    libcairo2-dev \
    libgirepository1.0-dev \
    libgirepository-2.0-dev

# Build dependencies of pyalsaaudio, for mopidy-alsamixer
apt-get install -qyy \
    -o APT::Install-Recommends=false \
    -o APT::Install-Suggests=false \
    libasound2-dev

apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
EOT

# Allow git to work with directories owned by other users
RUN git config --system --add safe.directory '*'
