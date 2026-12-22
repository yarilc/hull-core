#!/usr/bin/env bash
# Run a reference release's host verification on one host (docs/propagation.md, "Releases").
#
# Usage: bash tools/release-run.sh [--only <name>[,<name>...]] <tag>
#
# Reference-only: run it on WSL or on the macOS Podman Machine, from a clean
# hull-core checkout whose HEAD is the commit of the annotated release tag
# hull-ref-N (git switch --detach hull-ref-N when main is ahead). It refuses,
# with exit status 2 and before anything is written, a tag name that is not
# hull-ref-N, a tag that is not annotated, a HEAD that is not the tag's
# commit, and any modified or untracked file. It then runs the entries that
# `python3 -I tools/select-tests.py --full --checklist` prints, in order:
# - preflight: the commit and tag, versions, cgroups, OCI runtime and free
#   space; less than 1 GiB free in the home or temporary directory builds and
#   runs nothing;
# - builds: the runtime image (--hull-build under maintenance), the guard
#   toolchain image from network/guard-build.Containerfile and the engine
#   image from the checklist's preparation command, without pulling base
#   images, each with its log and image ID; a failed build runs no entry;
# - entries: the unit tests (on the host's Python 3.11 or later, else in the
#   runtime image just built), lint, checks and runner modes, each with its
#   full log, even after an earlier failure; manual steps and workspace checks
#   (which need every sibling checkout) are listed as not run.
# The logs, the checklist, the image lists and a summary go to a new directory
# ~/sbx-logs-hull-core-<tag>-<host>-<time>, packed into <directory>.tar.gz.
# --only runs the preflight, the builds and only the named entries.
# The exit status is zero only when every build and entry passed and no test
# skipped because an image was not prepared; it is 2 for a refused tag or
# argument, and 1 otherwise.
#
# It never commits, switches branches, fetches, pushes, removes images or
# containers, or changes the checkout; besides its logs, archive and private
# temporary directory it only changes the tags of the three images it builds.
# The common runner code is in tools/run-common.sh, shared with
# tools/adoption-run.sh.
#
# Test-only variables: HULL_RELEASE_CHECKOUT (the checkout, instead of this
# file's), HULL_RELEASE_HOST_PYTHON (the Python of the host unit tests) and
# HULL_RELEASE_MIN_FREE_KIB (the free space floor).
set -Euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
# shellcheck source=tools/run-common.sh
source "$here/run-common.sh"
checkout=${HULL_RELEASE_CHECKOUT:-$(cd -- "$here/.." && pwd -P)}
run_min_free_kib=${HULL_RELEASE_MIN_FREE_KIB:-1048576}
run_host_python=${HULL_RELEASE_HOST_PYTHON:-python3}
run_manual_suffix=' (not run)'

usage() {
    printf 'Usage: bash tools/release-run.sh [--only <name>[,<name>...]] <tag>\n' >&2
    printf 'Run it from a clean checkout at the annotated tag hull-ref-N: git switch --detach <tag>\n' >&2
    exit 2
}

refuse() {
    printf 'release-run: %s\n' "$*" >&2
    exit 2
}

only=''
case "${1:-}" in
    --only) (( $# >= 2 )) || usage; only=$2; shift 2 ;;
    --only=*) only=${1#--only=}; shift ;;
    -h|--help) usage ;;
esac
(( $# == 1 )) || usage
tag=$1

# Tag gate: nothing is written before it passes.
[[ "$tag" =~ ^hull-ref-[1-9][0-9]*$ ]] || refuse "$tag is not a release tag name (hull-ref-N)"
[[ "$(git -C "$checkout" cat-file -t "refs/tags/$tag" 2>/dev/null)" == tag ]] \
    || refuse "$tag is not an annotated tag of $checkout"
head=$(git -C "$checkout" rev-parse HEAD) || refuse "cannot read HEAD in $checkout"
commit=$(git -C "$checkout" rev-parse "$tag^{commit}") || refuse "cannot read the commit of $tag"
[[ "$head" == "$commit" ]] \
    || refuse "HEAD is $head, not $commit of $tag; run git switch --detach $tag first"
changes=$(git -C "$checkout" status --porcelain) || refuse "cannot read the status of $checkout"
[[ -z "$changes" ]] || refuse "the checkout has modified or untracked files:"$'\n'"$changes"

checklist=$(cd -- "$checkout" && python3 -I -B tools/select-tests.py --full --checklist) || exit 1
run_read_checklist "$checklist"
run_select_only release-run "$only"
runtime=$(image_of runtime)
toolchain=$(image_of toolchain)
if [[ -z "$runtime" || -z "$toolchain" ]]; then
    printf 'release-run: the full checklist names no runtime or toolchain image\n' >&2
    exit 1
fi
run_open_logs "hull-core-$tag" "$checklist"

# run_command <kind> <command> <log>, called by run_entries: the checkout's own
# command, through Bash because a command may quote $PWD.
run_command() {
    (cd -- "$checkout" && bash -c "$2") > "$3" 2>&1
}

# build <name> <image> <command...>: one build from the checkout, with its log and image ID.
builds=passed
build() {
    local status
    (cd -- "$checkout" && "${@:3}") > "$logs/build-$1.log" 2>&1
    status=$?
    if (( status == 0 )); then
        note "build $1 exit=0"
        note "image $1: $(podman image inspect --format '{{.Id}}' "$2" 2>&1)"
    else
        note "build $1 exit=$status, see build-$1.log"
        builds=failed
    fi
}

# Preflight.
if ! run_preflight "$checkout" "tag: $tag; only: ${only:-all}"; then
    note 'preflight failed: nothing built or run'
    finish failed
fi

# Builds.
build runtime "$runtime" env HULL_CORE_NETWORK=unrestricted HULL_CORE_MAINTENANCE=1 ./hull-core.sh --hull-build
build toolchain "$toolchain" podman build --pull=never --tag "$toolchain" \
    --file network/guard-build.Containerfile network
for i in "${!kinds[@]}"; do
    [[ "${kinds[$i]}" == prepare ]] || continue
    image=''
    [[ ! "${commands[$i]}" =~ --tag\ ([^ ]+) ]] || image=${BASH_REMATCH[1]}
    build "${names[$i]}" "$image" bash -c "${commands[$i]}"
done
if [[ "$builds" != passed ]]; then
    note 'builds failed: no entry run'
    finish failed
fi

# Entries.
result=passed
run_entries "$checkout" || result=failed
finish "$result"
