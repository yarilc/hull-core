# Reference sandbox image: a Bash shell with the shared base of the agent
# wrappers, no agent CLI and no npm package; optional tools such as OpenSpec
# come from the operator toolchain library. Image inputs are pinned; update
# them only through the documented maintenance procedure (docs/validation.md).
FROM docker.io/library/node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070

# Bash history lives in the configuration directory, which is the persistent
# writable state in both the shared and the isolated state mode.
ENV DEBIAN_FRONTEND=noninteractive \
    HULL_CORE_CONFIG_DIR=/hull-home/.config/hull-core \
    HISTFILE=/hull-home/.config/hull-core/bash_history \
    EDITOR=nano \
    VISUAL=nano \
    HOME=/hull-home

# Debian packages are fetched only over verified HTTPS, so builds need no outbound
# port 80. The slim base has no ca-certificates, so the pinned base's Node.js root
# certificates verify the fetches until Debian ca-certificates is installed. With
# host CA trust enabled, the selected bundle arrives as the optional build-ca
# secret (never stored in a layer) and is appended for TLS-intercepting networks.
# The temporary bundle stays readable by apt's _apt user and is removed in this step.
RUN --mount=type=secret,id=build-ca,required=false \
    node -e 'process.stdout.write(require("tls").rootCertificates.join("\n") + "\n")' \
        > /tmp/apt-bootstrap-ca.pem \
    && if [ -s /run/secrets/build-ca ]; then cat /run/secrets/build-ca >> /tmp/apt-bootstrap-ca.pem; fi \
    && sed -i 's|^URIs: http://|URIs: https://|' /etc/apt/sources.list.d/debian.sources \
    && apt-get -o Acquire::https::CAInfo=/tmp/apt-bootstrap-ca.pem update \
    && apt-get -o Acquire::https::CAInfo=/tmp/apt-bootstrap-ca.pem install --no-install-recommends -y \
        bash \
        bzip2 \
        bubblewrap \
        ca-certificates \
        coreutils \
        curl \
        diffutils \
        file \
        findutils \
        gawk \
        git \
        grep \
        jq \
        less \
        nano \
        patch \
        podman \
        procps \
        python3 \
        ripgrep \
        sed \
        tar \
        unzip \
        util-linux \
        xz-utils \
        zip \
    && rm -f /tmp/apt-bootstrap-ca.pem \
    && echo 'unset historylog' >> /etc/nanorc \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /hull-home /workspace \
    && chmod 1777 /hull-home

WORKDIR /workspace
COPY network/relay.py network/mux.py network/revisions.py /opt/hull-egress/
ENTRYPOINT ["bash"]
