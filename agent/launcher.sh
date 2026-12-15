# Agent part of the reference: profile data for the shared launcher core
# (launcher/core.sh). It mirrors agent/profile.json; tests/test_alignment.py
# compares the two. The reference shell has no hooks.
# The core sources this file: it reads the AGENT_* data and hook outputs and
# defines the core state the hooks read.
# shellcheck shell=bash disable=SC2034,SC2154
AGENT_NAME=hull-core
AGENT_DISPLAY_NAME='Hull core'
AGENT_WRAPPER=hull-core.sh
AGENT_ENV_PREFIX=HULL_CORE
AGENT_LABEL_NAMESPACE=io.hull-core
AGENT_IMAGE=localhost/hull-core
AGENT_PROXY_IMAGE=localhost/hull-core-egress
AGENT_HOME=/hull-home
AGENT_COMMAND=bash
AGENT_EXEC=/usr/local/bin/bash
AGENT_CONFIG_DIR_ENV=HULL_CORE_CONFIG_DIR
AGENT_CONFIG_HOME=.config/hull-core
AGENT_SHARED_DIRS=()
AGENT_CACHE_DIRS=()
AGENT_SCRATCH_DIRS=()
AGENT_PRIVATE_SHARED_DIRS=0
AGENT_APPROVAL_BYPASS_ENV=
AGENT_EXEC_TMP=0
AGENT_INSTALL_FILES=()
AGENT_CREDENTIALS=()
AGENT_POLICY_HOSTS=()
# The shell keeps its history with its configuration, out of reach of toolchains.
AGENT_SESSION_ENV=(HISTFILE=/hull-home/.config/hull-core/bash_history)
AGENT_RESTRICTED_ENV=()
AGENT_PROVIDER_ENV=()
AGENT_UNSET_ENV=()
AGENT_RESERVED_ENV=()
