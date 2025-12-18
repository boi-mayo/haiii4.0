FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive

# ---- Core build + Python deps ----
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential g++ cmake doxygen git \
    zlib1g-dev libunwind-dev libsnappy-dev liblz4-dev libxxhash-dev \
    python3 python3-pip curl ca-certificates \
    python3-pandas python3-matplotlib \
  && rm -rf /var/lib/apt/lists/*

# ---- Build DynamoRIO from source (64-bit) ----
RUN git clone --recurse-submodules -j4 https://github.com/DynamoRIO/dynamorio.git /opt/dynamorio-src \
  && mkdir /opt/dynamorio-src/build \
  && cd /opt/dynamorio-src/build \
  && cmake .. \
  && make -j"$(nproc)"

ENV DR_HOME=/opt/dynamorio-src/build

# ---- Course project files ----
WORKDIR /ece331_project2
COPY sort_bench.c run_cachesim.sh sweep_cachesim.sh parse_results.py plot_template.py ./
RUN chmod 755 *.sh

CMD ["/bin/bash","-lc","echo 'Inside container. Try: ./run_cachesim.sh mergesort 100000'"]