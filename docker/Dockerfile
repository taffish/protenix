ARG PYTHON_IMAGE=python:3.11.13-slim-bookworm

FROM ${PYTHON_IMAGE} AS builder

ARG PROTENIX_VERSION=2.0.0
ARG PROTENIX_SOURCE_SHA256=1f0945a698e1f6ca661fe505fd0300eb86e85651d0e82b87ffbee7a324530e51
ARG PROTENIX_SOURCE_URL=https://github.com/bytedance/Protenix/archive/refs/tags/v2.0.0.tar.gz

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_INDEX_URL=https://pypi.org/simple \
    LAYERNORM_TYPE=torch

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        curl; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    mkdir -p /opt/protenix/source /opt/protenix/share/source /usr/local/libexec; \
    curl -fL --retry 8 --retry-delay 5 --connect-timeout 30 \
        "${PROTENIX_SOURCE_URL}" \
        -o "/opt/protenix/share/source/protenix-v${PROTENIX_VERSION}.tar.gz"; \
    echo "${PROTENIX_SOURCE_SHA256}  /opt/protenix/share/source/protenix-v${PROTENIX_VERSION}.tar.gz" \
        | sha256sum -c -; \
    tar -xzf "/opt/protenix/share/source/protenix-v${PROTENIX_VERSION}.tar.gz" \
        -C /opt/protenix/source --strip-components=1; \
    test "$(python -c 'exec(open("/opt/protenix/source/protenix/version.py").read()); print(__version__)')" = "${PROTENIX_VERSION}"

RUN set -eux; \
    python -m pip install --upgrade pip setuptools wheel; \
    python -m pip install --prefer-binary \
        "torch==2.7.1" \
        "torchvision==0.22.1" \
        "torchaudio==2.7.1"; \
    python -m pip install --prefer-binary \
        -r /opt/protenix/source/requirements.txt; \
    python -m pip install --no-deps /opt/protenix/source; \
    python -m pip check; \
    mv /usr/local/bin/protenix /usr/local/libexec/protenix-upstream; \
    chmod 0755 /usr/local/libexec/protenix-upstream; \
    python -m pip freeze | LC_ALL=C sort > /opt/protenix/share/python-packages.txt; \
    cp /opt/protenix/source/LICENSE /opt/protenix/share/UPSTREAM-LICENSE; \
    rm -rf \
        /opt/protenix/source/.github \
        /opt/protenix/source/assets \
        /opt/protenix/source/benchmark \
        /opt/protenix/source/tests \
        /root/.cache \
        /tmp/* \
        /usr/local/lib/python3.11/site-packages/torch/include \
        /usr/local/lib/python3.11/site-packages/torch/share/cmake; \
    find /opt/protenix/source/docs -type f -name '*.pdf' -delete

FROM ${PYTHON_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONNOUSERSITE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PROTENIX_ROOT_DIR=/opt/protenix-data \
    LAYERNORM_TYPE=torch \
    MPLCONFIGDIR=/tmp/matplotlib \
    NUMBA_CACHE_DIR=/tmp/numba \
    XDG_CACHE_HOME=/tmp/xdg-cache \
    XDG_CONFIG_HOME=/tmp/xdg-config \
    XDG_DATA_HOME=/tmp/xdg-data

COPY --from=builder /usr/local /usr/local
COPY --from=builder /opt/protenix /opt/protenix
COPY docker/protenix-assets.py /usr/local/libexec/protenix-assets.py
COPY docker/protenix-entrypoint.py /usr/local/bin/protenix
COPY docker/testdata /opt/protenix/share/testdata

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        hmmer \
        kalign; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*; \
    chmod 0755 \
        /usr/local/bin/protenix \
        /usr/local/libexec/protenix-assets.py \
        /usr/local/libexec/protenix-upstream; \
    ln -s /usr/local/libexec/protenix-assets.py /usr/local/bin/protenix-download-assets; \
    ln -s /usr/local/libexec/protenix-assets.py /usr/local/bin/protenix-check-assets; \
    ln -s /usr/local/libexec/protenix-upstream /usr/local/bin/protenix-upstream; \
    dpkg-query -W -f='${Package}\t${Version}\n' | LC_ALL=C sort \
        > /opt/protenix/share/system-packages.tsv

RUN set -eux; \
    protenix --version 2>&1 | grep -F "2.0.0" >/dev/null; \
    protenix --help 2>&1 | grep -F "pred" >/dev/null; \
    protenix pred --help 2>&1 | grep -F -- "--model_name" >/dev/null; \
    protenix json --help 2>&1 | grep -F -- "--out_dir" >/dev/null; \
    protenix msa --help 2>&1 | grep -F -- "--msa_server_mode" >/dev/null; \
    protenix mt --help 2>&1 | grep -F -- "--seqres_database_path" >/dev/null; \
    protenix prep --help 2>&1 | grep -F -- "--rna_central_database_path" >/dev/null; \
    protenix-download-assets --help 2>&1 | grep -F "Download Protenix model and common assets" >/dev/null; \
    protenix-check-assets --help 2>&1 | grep -F "Validate a Protenix asset cache" >/dev/null; \
    protenix-download-assets --dry-run 2>&1 | grep -F "protenix_base_default_v1.0.0.pt" >/dev/null; \
    tmp="$(mktemp -d)"; \
    if protenix-check-assets --data-root "$tmp" >"$tmp/check.log" 2>&1; then \
        cat "$tmp/check.log" >&2; \
        exit 1; \
    fi; \
    grep -F "missing" "$tmp/check.log" >/dev/null; \
    rm -rf "$tmp"; \
    tmp="$(mktemp -d)"; \
    PROTENIX_ROOT_DIR=/opt/protenix/share/testdata protenix json \
        --input /opt/protenix/share/testdata/tiny.pdb \
        --out_dir "$tmp"; \
    test -s "$tmp/tiny.json"; \
    python -c 'import json, sys; data = json.load(open(sys.argv[1])); assert data[0]["name"] == "tiny"; assert data[0]["sequences"][0]["ligand"]["ligand"] == "CCD_GLY"' "$tmp/tiny.json"; \
    rm -rf "$tmp"; \
    python -c 'import importlib.metadata as md; import torch, rdkit, biotite, gemmi, Bio, deepspeed, triton; assert md.version("protenix") == "2.0.0"; assert torch.__version__.startswith("2.7.1"); assert md.version("cuequivariance-torch") == "0.8.0"; assert md.version("cuequivariance-ops-torch-cu12") == "0.8.0"; dist = md.distribution("cuequivariance-ops-cu12"); assert dist.version == "0.8.0"; assert any(str(path).endswith("cuequivariance_ops/lib/libcue_ops.so") for path in dist.files)'; \
    for command in hmmsearch hmmbuild jackhmmer nhmmer hmmalign; do "$command" -h 2>&1 | grep -F "HMMER" >/dev/null; done; \
    kalign --version 2>&1 | grep -E '[0-9]+\.[0-9]+' >/dev/null; \
    rm -rf /tmp/taf-protenix-* /tmp/matplotlib /tmp/numba /tmp/xdg-cache /tmp/xdg-config /tmp/xdg-data

ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=protenix

WORKDIR /workspace

LABEL org.opencontainers.image.title="TAFFISH Protenix" \
      org.opencontainers.image.description="Protenix 2.0.0 biomolecular structure prediction runtime" \
      org.opencontainers.image.source="https://github.com/taffish/protenix" \
      org.opencontainers.image.licenses="Apache-2.0"
