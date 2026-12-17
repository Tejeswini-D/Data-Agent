FROM python:3.13-slim
RUN pip install pandas
WORKDIR /data
USER nobody