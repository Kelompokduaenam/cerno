#!/usr/bin/env bash
set -euo pipefail
umask 077
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
usage() {
    echo 'Usage: bash deploy/linux/cerno.sh /absolute/private/deploy.env proxy|https COMMAND [ARG]'
    echo 'Commands: check build start status logs stop cleanup admin backup restore'
    exit 2
}
[[ $# -ge 3 ]] || usage
config="$1"; mode="$2"; action="$3"; shift 3
[[ "$config" = /* && -f "$config" ]] || usage
config="$(realpath -- "$config")"
case "$config" in "$root"/*) echo 'Config must be outside repository.' >&2; exit 2;; esac
[[ "$(stat -c %a "$config")" = 600 ]] || { echo 'Set config permissions to 600.' >&2; exit 2; }
case "$mode" in proxy|https) ;; *) usage;; esac
compose=(docker compose --project-name cerno-staging --env-file "$config" -f "$root/deploy/linux/compose.yml" -f "$root/deploy/linux/compose.$mode.yml")
case "$action" in
    check) "${compose[@]}" config --quiet ;;
    build)
        [[ $(df -Pk "$root" | awk 'END {print $4}') -ge 8388608 ]] || { echo 'Need at least 8 GiB free before build.' >&2; exit 1; }
        "${compose[@]}" build api web ;;

    start)
        [[ $(df -Pk /var/lib/docker | awk 'END {print $4}') -ge 2097152 ]] || { echo 'Need at least 2 GiB free on Docker filesystem.' >&2; exit 1; }
        # Keep traffic/workers stopped during migration and startup cleanup.
        "${compose[@]}" stop web api worker cleanup
        "${compose[@]}" up -d --wait db
        "${compose[@]}" run --rm --no-deps migrate
        "${compose[@]}" run --rm --no-deps api python /app/verify_models.py
        "${compose[@]}" run --rm --no-deps cleanup python -m app.maintenance
        # Dependencies were completed above; never reuse a stale migration success.
        "${compose[@]}" up -d --wait --no-deps api worker cleanup
        "${compose[@]}" up -d --no-deps web
        ;;
    status) "${compose[@]}" ps -a ;;
    logs)
        # Only sanitized operational logs; no DB or API traceback dump by default.
        "${compose[@]}" logs --tail 100 worker cleanup
        ;;
    stop) "${compose[@]}" stop ;;
    cleanup) "${compose[@]}" run --rm --no-deps cleanup python -m app.maintenance ;;
    admin)
        [[ $# = 1 ]] || usage
        "${compose[@]}" run --rm --no-deps api python -m app.admin_cli "$1"
        ;;
    backup)
        [[ $# = 1 && "$1" = /* && ! -e "$1" ]] || usage
        target="$(realpath -m -- "$1")"
        case "$target" in "$root"/*) echo 'Backup must be outside repository.' >&2; exit 2;; esac
        mkdir -p -- "$(dirname -- "$target")"
        temp="$(mktemp "${target}.partial.XXXXXX")"
        trap 'rm -f -- "$temp"' EXIT
        "${compose[@]}" exec -T db pg_dump -U cerno -d cerno -Fc > "$temp"
        chmod 600 "$temp"
        mv -n -- "$temp" "$target"
        echo 'Private database backup created.'
        ;;
    restore)
        [[ $# = 2 && -f "$1" && "$2" = --confirm-replace-database ]] || usage
        echo 'Stopping application before database replacement.'
        "${compose[@]}" stop web api worker cleanup
        "${compose[@]}" up -d --wait db
        "${compose[@]}" exec -T db pg_restore --list < "$1" > /dev/null
        # pg_restore returns nonzero on errors; app stays stopped if any step fails.
        "${compose[@]}" exec -T db dropdb -U cerno --if-exists --force cerno
        "${compose[@]}" exec -T db createdb -U cerno -O cerno cerno
        "${compose[@]}" exec -T db pg_restore -U cerno -d cerno --exit-on-error --no-owner --no-privileges < "$1"
        "${compose[@]}" run --rm --no-deps migrate
        "${compose[@]}" run --rm --no-deps cleanup python -m app.maintenance
        echo 'Restore and cleanup complete. Application remains stopped; use start when ready.'
        ;;
    *) usage ;;
esac
