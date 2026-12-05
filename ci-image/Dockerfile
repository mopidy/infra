FROM debian:trixie-slim

LABEL org.opencontainers.image.source=https://github.com/mopidy/infra
LABEL org.opencontainers.image.description="Debian with the packages for the CI of Mopidy and its extensions"

ARG DEBIAN_FRONTEND=noninteractive
RUN <<EOT
set -eux

apt-get update -qy
apt-get upgrade -qy

# Tools for GitHub Actions. codecov-action uses curl and gpg.
apt-get install -qy --no-install-recommends \
    ca-certificates \
    curl \
    git \
    gpg

# GStreamer
apt-get install -qy --no-install-recommends \
    gir1.2-gst-plugins-base-1.0 \
    gir1.2-gstreamer-1.0 \
    gstreamer1.0-plugins-good

# C compiler for the Python packages that are built from source: pycairo,
# pygobject, and pyalsaaudio
apt-get install -qy --no-install-recommends \
    build-essential

# Build dependencies of pygobject. pygobject 3.50 needs libgirepository 1.0,
# and later versions need 2.0. The "3.13-lowest" tox envs test 3.50.
apt-get install -qy --no-install-recommends \
    libcairo2-dev \
    libgirepository1.0-dev \
    libgirepository-2.0-dev

# Build dependencies of pyalsaaudio, for mopidy-alsamixer
apt-get install -qy --no-install-recommends \
    libasound2-dev

rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Allow git to work with directories owned by other users
git config --system --add safe.directory '*'
EOT
