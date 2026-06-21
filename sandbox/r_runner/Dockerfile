FROM r-base:4.4.1

RUN groupadd -r runner && useradd -r -g runner runner

# Install plumber
RUN R -e "install.packages('plumber', repos='https://cloud.r-project.org')"

WORKDIR /app
COPY runner.R .

RUN chown -R runner:runner /app
USER runner

EXPOSE 8002

CMD ["Rscript", "runner.R"]
