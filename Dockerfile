FROM ubuntu:22.04

WORKDIR /app

RUN apt-get clean && rm -rf /var/lib/apt/lists/* && apt-get update

# zlib / bz2 / lzma / sqlite3 headers: without them CPython builds without those modules
# (judge_server already has the runtime libraries)
RUN apt-get -y install build-essential cmake bzip2 libseccomp-dev libffi-dev libssl-dev \
    zlib1g-dev libbz2-dev liblzma-dev libsqlite3-dev
