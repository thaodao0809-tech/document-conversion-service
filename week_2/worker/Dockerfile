FROM public.ecr.aws/lambda/python:3.12-x86_64
ENV HOME=/tmp
ENV TMPDIR=/tmp
RUN dnf update -y && \
    dnf install -y \
        wget \
        tar \
        gzip \
        findutils \
        libxslt \
        poppler-utils \
        fontconfig \
        dejavu-sans-fonts \
        dejavu-serif-fonts \
        google-noto-sans-fonts \
        google-noto-serif-fonts \
        cairo \
        cups-libs \
        dbus-libs \
        libSM \
        libICE \
        libX11 \
        libXext \
        libXrender \
        libXinerama \
        mesa-libGL && \
    fc-cache -f -v && \
    dnf clean all && \
    rm -rf /var/cache/dnf
RUN set -eux && \
    cd /tmp && \
    wget -q --show-progress \
        "https://downloadarchive.documentfoundation.org/libreoffice/old/24.8.4.2/rpm/x86_64/LibreOffice_24.8.4.2_Linux_x86-64_rpm.tar.gz" \
        -O lo.tar.gz && \
    tar -xzf lo.tar.gz && \
    RPM_DIR="$(find /tmp -maxdepth 3 -type d -name RPMS -print -quit)" && \
    test -n "$RPM_DIR" && \
    rpm -Uvh "$RPM_DIR"/*.rpm && \
    ln -sf /opt/libreoffice24.8/program/soffice /usr/local/bin/libreoffice && \
    libreoffice --version && \
    rm -rf /tmp/lo.tar.gz /tmp/LibreOffice_*
COPY requirements.txt ${LAMBDA_TASK_ROOT}/
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ${LAMBDA_TASK_ROOT}/
CMD ["app.handler"]