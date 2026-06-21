FROM r-base:4.4.1

RUN groupadd -r runner && useradd -r -g runner runner

# Install system deps needed by plumber/httpuv
RUN apt-get update && apt-get install -y --no-install-recommends \
        libsodium-dev libssl-dev libcurl4-openssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install plumber (runs as root so it lands in the global library)
RUN R -e "install.packages(c('plumber','jsonlite'), repos='https://cloud.r-project.org', Ncpus=2)"

WORKDIR /app
COPY runner.R .

RUN chown -R runner:runner /app
USER runner

EXPOSE 8002

CMD ["Rscript", "-e", "plumber::plumb('/app/runner.R')$run(host='0.0.0.0', port=8002)"]
