FROM 618187721717.dkr.ecr.us-east-1.amazonaws.com/baseline-repository:python3.10-golden-image-v3
LABEL maintainer="support@inadev.com"
ARG DEBIAN_FRONTEND=noninteractive

COPY . /opt/application

RUN yum update -y && \
    yum install shadow-utils -y && \
    pip3 install --no-cache-dir setuptools==70.0.0 && \
    python3 -m pip install --upgrade pip && \   
    python3 -m pip install --no-cache-dir -r /opt/application/requirements.txt --timeout=3600 --ignore-installed && \
    python3 -m pip uninstall -y pip

EXPOSE 9333

RUN /usr/sbin/useradd -m -s /bin/bash appuser
USER appuser

WORKDIR /opt/application

CMD streamlit run main.py --server.port 9333