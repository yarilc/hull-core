#!/usr/bin/env bash
# Run a wrapper adoption's validation on one host (docs/propagation.md, step 3).
#
# Usage: bash tools/adoption-run.sh [--only <name>[,<name>...]] <wrapper-checkout> <old-tag> <new-tag>
#
# Reference-only: run it from this checkout on the operator's host, after the
# wrapper checkout has adopted <new-tag>. It runs the commands that
# `tools/propagate.py --checklist` prints for that range, in order:
# - preflight: the checkout's commit, versions, free space and the images the
#   commands need; a missing image or less than 1 GiB free runs no command;
# - preparation: the engine image, rebuilt from the checkout when the tag
#   changes its inputs, with its ID and capability label recorded;
# - entries: the host unit tests (on the host's Python 3.11 or later, else in
#   the runtime image) and the runner modes, each with its full log, even
#   after an earlier failure.
# The logs, the image lists and a summary go to a new directory
# ~/sbx-logs-<wrapper>-<tag>-<host>-<time>, packed into <directory>.tar.gz.
# --only runs the preflight, the preparation and only the named entries.
# The exit status is zero only when every entry passed and no test skipped
# because an image was not prepared.
#
# It never commits, switches branches, fetches, pushes, removes images or
# containers, or changes the checkout; besides its logs, archive and private
# temporary directory it only rebuilds the engine image tag.
#
# The common runner code is in tools/run-common.sh, shared with
# tools/release-run.sh.
#
# Test-only variables: HULL_ADOPTION_REFERENCE (the reference checkout that
# tools/propagate.py reads, through its --reference option),
# HULL_ADOPTION_HOST_PYTHON (the Python of the host unit tests) and
# HULL_ADOPTION_MIN_FREE_KIB (the free space floor).
set -Euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=tools/run-common.sh
source "$here/run-common.sh"
reference=${HULL_ADOPTION_REFERENCE:-$(cd -- "$here/.." && pwd -P)}
run_min_free_kib=${HULL_ADOPTION_MIN_FREE_KIB:-1048576}
run_host_python=${HULL_ADOPTION_HOST_PYTHON:-python3}
run_unit_args=(-v)
run_unit_volumes=(--volume "$reference:$reference:ro")

usage() {
    printf 'Usage: bash tools/adoption-run.sh [--only <name>[,<name>...]] <wrapper-checkout> <old-tag> <new-tag>\n' >&2
    exit 2
}

only=''
case "${1:-}" in
    --only) (( $# >= 2 )) || usage; only=$2; shift 2 ;;
    --only=*) only=${1#--only=}; shift ;;
    -h|--help) usage ;;
esac
(( $# == 3 )) || usage
checkout=$(cd -- "$1" 2>/dev/null && pwd -P) || { printf 'adoption-run: no checkout at %s\n' "$1" >&2; exit 2; }
old=$2
new=$3

propagate=(python3 -I "$here/propagate.py" "$checkout" "$old" "$new" --checklist)
[[ -z "${HULL_ADOPTION_REFERENCE:-}" ]] || propagate+=(--reference "$HULL_ADOPTION_REFERENCE")
checklist=$("${propagate[@]}") || exit 1
run_read_checklist "$checklist"
run_select_only adoption-run "$only"
run_open_logs "$(basename -- "$checkout")-$new" "$checklist"

# run_command <kind> <command> <log>, called by run_entries.
run_command() {
    local words
    read -ra words <<< "$2"
    if [[ "$1" == check ]]; then
        # The printed command names the hull-core sibling; run this reference's own copy of the tool instead.
        where="reference $(basename -- "${words[2]}")"
        (cd -- "$checkout" && "${words[0]}" "${words[1]}" "$here/$(basename -- "${words[2]}")" "${words[@]:3}") > "$3" 2>&1
    else
        (cd -- "$checkout" && "${words[@]}") > "$3" 2>&1
    fi
}

# Preflight.
preflight=passed
run_preflight "$checkout" "range: $old -> $new; only: ${only:-all}" || preflight=failed
for i in "${!kinds[@]}"; do
    [[ "${kinds[$i]}" == image ]] || continue
    if ! podman image exists "${commands[$i]}"; then
        note "preflight: missing ${names[$i]} image ${commands[$i]}"
        preflight=failed
    fi
done
if [[ "$preflight" != passed ]]; then
    note 'preflight failed: no command run'
    finish failed
fi

# Preparation.
result=passed
for i in "${!kinds[@]}"; do
    [[ "${kinds[$i]}" == prepare ]] || continue
    read -ra words <<< "${commands[$i]}"
    (cd -- "$checkout" && "${words[@]}") > "$logs/prepare-${names[$i]}.log" 2>&1
    status=$?
    note "prepare ${names[$i]} exit=$status"
    (( status == 0 )) || result=failed
    if [[ "${names[$i]}" == engine && "${commands[$i]}" =~ --tag\ ([^ ]+) ]]; then
        note "engine image: $(podman image inspect --format '{{.Id}} label={{index .Labels "io.containers.capabilities"}}' \
            "${BASH_REMATCH[1]}" 2>&1)"
    fi
done

# Entries.
run_entries "$checkout" || result=failed
finish "$result"
