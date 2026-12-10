FROM redis@sha256:1f88291b4c57bdf249f02eb085a8669889b2d2954e91d4de5118a5da6b78dd53 AS upstream
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*
FROM upstream AS build
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libssl-dev procps tcl
COPY source /src
WORKDIR /src
RUN make -C src -j"$(nproc)" BUILD_TLS=yes MALLOC=libc OPTIMIZATION=-O2 redis-cli redis-sentinel \
    && ./runtest-sentinel --single 05-manual --single 06-ckquorum --single 08-hostname-conf
FROM upstream
COPY --from=build /src/src/redis-server /usr/local/bin/redis-server
