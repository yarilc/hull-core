# shellcheck shell=bash
# Common part of the host runners tools/adoption-run.sh and tools/release-run.sh.
#
# Reference-only, like the runners, which source it from their own directory.
# A runner sets the variables below after sourcing it, then:
# - reads its checklist (kind, name and command lines) with run_read_checklist;
# - checks --only with run_select_only, before anything is written;
# - opens its new log directory with run_open_logs;
# - records the environment and checks free space with run_preflight;
# - runs its own preparation, then run_entries, then finish with the result.
# run_entries runs the unit entry itself and calls the runner's
# run_command <kind> <command> <log> for each lint, check and mode entry: it
# runs the command from the checkout, may set `where`, and returns its status.

# The Python of the host unit tests, and the free space floor in KiB.
run_host_python=python3
run_min_free_kib=1048576
# Arguments appended to the unit command, and the volumes added to its run in
# the runtime image besides the checkout.
run_unit_args=()
run_unit_volumes=()
# Appended to each manual line of the summary.
run_manual_suffix=''

kinds=()
names=()
commands=()
entry_names=()
selected=' '
logs=''
summary=''
not_prepared=0
where=''

run_read_checklist() {
    local kind name command
    kinds=()
    names=()
    commands=()
    while IFS=$'\t' read -r kind name command; do
        [[ -n "$kind" ]] || continue
        kinds+=("$kind")
        names+=("$name")
        commands+=("$command")
    done <<< "$1"
}

# run_select_only <tool> <comma-separated names or empty>: the entries to run.
run_select_only() {
    local i name wanted
    entry_names=()
    for i in "${!kinds[@]}"; do
        case "${kinds[$i]}" in
            unit|lint|check|mode) entry_names+=("${names[$i]}") ;;
        esac
    done
    selected=" ${entry_names[*]} "
    [[ -n "$2" ]] || return 0
    selected=' '
    IFS=',' read -ra wanted <<< "$2"
    for name in "${wanted[@]}"; do
        if [[ " ${entry_names[*]} " != *" $name "* ]]; then
            printf '%s: no checklist entry %s; the entries are: %s\n' "$1" "$name" "${entry_names[*]}" >&2
            exit 2
        fi
        selected+="$name "
    done
}

# run_open_logs <label> <checklist>: ~/sbx-logs-<label>-<host>-<time>[-N], never reused.
run_open_logs() {
    local host base count=1
    host=$(hostname -s 2>/dev/null || printf '%s' "${HOSTNAME%%.*}")
    base="$HOME/sbx-logs-$1-$host-$(date +%Y%m%d-%H%M%S)"
    logs=$base
    while [[ -e "$logs" || -e "$logs.tar.gz" ]]; do
        count=$((count + 1))
        logs="$base-$count"
    done
    mkdir -- "$logs" || exit 1
    summary="$logs/summary.txt"
    printf '%s\n' "$2" > "$logs/checklist.txt"
}

note() {
    printf '%s\n' "$*" | tee -a "$summary"
}

image_of() {
    local i
    for i in "${!kinds[@]}"; do
        [[ "${kinds[$i]}" == image && "${names[$i]}" == "$1" ]] && printf '%s' "${commands[$i]}"
    done
    return 0
}

tags() {
    podman images --format '{{.Repository}}:{{.Tag}}' | sort > "$1"
}

finish() {
    podman images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | sort > "$logs/images-after.txt" 2>&1
    note "result: $1"
    note "archive: $logs.tar.gz"
    tar -czf "$logs.tar.gz" -C "$(dirname -- "$logs")" "$(basename -- "$logs")"
    [[ "$1" == passed ]]
    exit $?
}

# run_preflight <checkout> <context line>: env.txt and images-before.txt; fails
# when the home or temporary directory has less than the floor free.
run_preflight() {
    local path free status=0
    {
        printf 'checkout: %s\n' "$1"
        git -C "$1" log -1 --format='commit: %H %d'
        git -C "$1" status --porcelain | sed 's/^/status: /'
        printf '%s\n' "$2"
        uname -srm
        podman version
        podman info --format 'cgroups: {{.Host.CgroupManager}} {{.Host.CgroupControllers}}; runtime: {{.Host.OCIRuntime.Name}} {{.Host.OCIRuntime.Version}}'
        df -Pk "$HOME" /tmp
        "$run_host_python" --version
    } > "$logs/env.txt" 2>&1
    podman images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | sort > "$logs/images-before.txt" 2>&1
    for path in "$HOME" /tmp; do
        free=$(df -Pk -- "$path" | awk 'NR == 2 {print $4}')
        if [[ ! "$free" =~ ^[0-9]+$ ]] || (( free < run_min_free_kib )); then
            note "preflight: ${free:-unknown} KiB free in $path, below $run_min_free_kib KiB"
            status=1
        fi
    done
    return "$status"
}

# run_unit <log> <checkout> <command>: on the host's Python 3.11 or later, else
# in the runtime image without network, each time with private test storage.
run_unit() {
    local words private runtime status
    read -ra words <<< "$3"
    if "$run_host_python" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
        private=$(mktemp -d "$HOME/.sbx-test-XXXXXX")
        where="host $("$run_host_python" --version 2>&1)"
        (cd -- "$2" && HULL_TEST_TMPDIR="$private" "$run_host_python" "${words[@]:1}" "${run_unit_args[@]}") > "$1" 2>&1
        status=$?
        [[ "$private" == "$HOME"/.sbx-test-* ]] && rm -rf -- "$private"
    else
        runtime=$(image_of runtime)
        where="runtime image $runtime (host $("$run_host_python" --version 2>&1) is older than 3.11)"
        podman run --rm --network=none --userns=keep-id --user "$(id -u):$(id -g)" \
            --volume "$2:$2" "${run_unit_volumes[@]}" --workdir "$2" \
            --mount type=tmpfs,destination=/hull-test-tmp,tmpfs-mode=0700,U=true,tmpfs-size=1g \
            --env HULL_TEST_TMPDIR=/hull-test-tmp --entrypoint python3 "$runtime" \
            "${words[@]:1}" "${run_unit_args[@]}" > "$1" 2>&1
        status=$?
    fi
    return "$status"
}

# run_skips <log>: "<test>\t<reason>" for each skipped test, in unittest's form
# ("<test> ... skipped '<reason>'") and in tools/parallel_tests.py's
# ("skip '<reason>'  <test>  (<seconds>s)").
run_skips() {
    sed -nE -e "s/^ *(.*) \.\.\. skipped '(.*)'\$/\1\t\2/p" \
        -e "s/^skip (['\"])(.*)\1  ([^ ]+)  \([0-9.]+s\)\$/\3\t\2/p" "$1"
}

# run_entries <checkout>: every selected entry in checklist order, each into its
# own log, also after a failure; manual steps and workspace checks are listed.
# It fails when an entry failed or a test skipped because an image was not prepared.
run_entries() {
    local i kind name log line id reason status failed=0
    for i in "${!kinds[@]}"; do
        kind=${kinds[$i]}
        name=${names[$i]}
        case "$kind" in
            manual) note "manual: ${commands[$i]}$run_manual_suffix"; continue ;;
            workspace) note "workspace: $name: ${commands[$i]} (not run)"; continue ;;
            unit|lint|check|mode) ;;
            *) continue ;;
        esac
        [[ "$selected" == *" $name "* ]] || continue
        log="$logs/$name.log"
        where=''
        [[ "$name" != setup-runtime ]] || tags "$logs/tags-before.txt"
        if [[ "$kind" == unit ]]; then
            run_unit "$log" "$1" "${commands[$i]}"
        else
            run_command "$kind" "${commands[$i]}" "$log"
        fi
        status=$?
        line=$(grep -E '^(OK|FAILED)' "$log" | tail -n 1)
        note "$name exit=$status ${line:-no result line}${where:+ ($where)}"
        (( status == 0 )) || failed=1
        if [[ "$name" == setup-runtime ]]; then
            tags "$logs/tags-after.txt"
            if diff "$logs/tags-before.txt" "$logs/tags-after.txt" > "$logs/tags-diff.txt"; then
                note 'setup-runtime tags: equal before and after'
            else
                note 'setup-runtime tags: different, see tags-diff.txt'
            fi
        fi
        while IFS=$'\t' read -r id reason; do
            [[ -n "$id" ]] || continue
            if [[ "$reason" == prepare\ * ]]; then
                note "  NOT PREPARED: $id: $reason"
                not_prepared=1
            else
                note "  skipped: $id: $reason"
            fi
        done < <(run_skips "$log")
    done
    (( failed == 0 && not_prepared == 0 ))
}
