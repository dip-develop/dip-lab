#!/bin/sh
# GitHub tracking helper: milestones, the repo's Projects board and its Status field.
#
# All the logic lives here so an agent runs one allow-listed command instead of
# chaining several gh calls, and the Projects IDs are looked up in one place.
# Uses gh's built-in --jq: the image has no standalone jq.
#
# Mutating subcommands (set-milestone, board-add, status) change GitHub state.
# Callers must have the operator's approval for the change before they run them.
set -eu

usage() {
    cat >&2 <<'EOF'
usage:
  gh-track.sh milestones                      open milestones: number, title, due date
  gh-track.sh set-milestone <issue> <title>   set an issue's milestone
  gh-track.sh board-add <issue>               add an issue to the board (no-op if present)
  gh-track.sh status <issue> <option>         set Status: "Todo", "In progress" or "Done"
  gh-track.sh board                           board items: issue number and Status
environment:
  GH_REPO              owner/name (default: the current repo's origin)
  DEV_AGENT_PROJECT    board number (default: the board titled like the repo)
EOF
    exit 2
}

die() {
    echo "gh-track: $*" >&2
    exit 1
}

repo() {
    if [ -n "${GH_REPO:-}" ]; then
        printf '%s\n' "$GH_REPO"
    else
        gh repo view --json nameWithOwner --jq .nameWithOwner
    fi
}

# Board number: explicit, or the Projects board titled like the repo.
board_number() {
    if [ -n "${DEV_AGENT_PROJECT:-}" ]; then
        printf '%s\n' "$DEV_AGENT_PROJECT"
        return
    fi
    name="${REPO#*/}"
    num=$(gh project list --owner "$OWNER" --format json \
        --jq ".projects[] | select(.title == \"$name\") | .number" | head -n 1)
    [ -n "$num" ] || die "no board titled '$name' for $OWNER; set DEV_AGENT_PROJECT"
    printf '%s\n' "$num"
}

# Item id of an issue on the board; empty when the issue is not on it.
item_id() {
    gh project item-list "$BOARD" --owner "$OWNER" --format json --limit 1000 \
        --jq ".items[] | select(.content.number == $1) | .id" | head -n 1
}

require_issue() {
    case "${1:-}" in
        ''|*[!0-9]*) die "issue must be a number, got '${1:-}'" ;;
    esac
}

REPO=$(repo) || die "cannot read the repo; set GH_REPO"
OWNER="${REPO%%/*}"

cmd="${1:-}"
[ -n "$cmd" ] || usage
shift

case "$cmd" in
    milestones)
        [ $# -eq 0 ] || usage
        gh api "repos/$REPO/milestones?state=open" \
            --jq '.[] | "\(.number)\t\(.title)\t\(.due_on // "-")"'
        ;;

    set-milestone)
        [ $# -eq 2 ] || usage
        require_issue "$1"
        gh issue edit "$1" --repo "$REPO" --milestone "$2"
        ;;

    board-add)
        [ $# -eq 1 ] || usage
        require_issue "$1"
        BOARD=$(board_number)
        if [ -n "$(item_id "$1")" ]; then
            echo "issue #$1 is already on board $BOARD"
        else
            gh project item-add "$BOARD" --owner "$OWNER" \
                --url "https://github.com/$REPO/issues/$1" >/dev/null
            echo "added issue #$1 to board $BOARD"
        fi
        ;;

    status)
        [ $# -eq 2 ] || usage
        require_issue "$1"
        BOARD=$(board_number)
        PROJECT_ID=$(gh project view "$BOARD" --owner "$OWNER" --format json --jq .id)
        FIELD_ID=$(gh project field-list "$BOARD" --owner "$OWNER" --format json \
            --jq '.fields[] | select(.name == "Status") | .id' | head -n 1)
        [ -n "$FIELD_ID" ] || die "board $BOARD has no Status field"
        OPTION_ID=$(gh project field-list "$BOARD" --owner "$OWNER" --format json \
            --jq ".fields[] | select(.name == \"Status\") | .options[] | select(.name == \"$2\") | .id" \
            | head -n 1)
        [ -n "$OPTION_ID" ] || die "Status has no option '$2' on board $BOARD"
        ITEM=$(item_id "$1")
        if [ -z "$ITEM" ]; then
            gh project item-add "$BOARD" --owner "$OWNER" \
                --url "https://github.com/$REPO/issues/$1" >/dev/null
            ITEM=$(item_id "$1")
        fi
        [ -n "$ITEM" ] || die "could not place issue #$1 on board $BOARD"
        gh project item-edit --id "$ITEM" --project-id "$PROJECT_ID" \
            --field-id "$FIELD_ID" --single-select-option-id "$OPTION_ID" >/dev/null
        echo "issue #$1: Status set to '$2' on board $BOARD"
        ;;

    board)
        [ $# -eq 0 ] || usage
        BOARD=$(board_number)
        gh project item-list "$BOARD" --owner "$OWNER" --format json --limit 1000 \
            --jq '.items[] | "\(.content.number // "-")\t\(.status // "-")"'
        ;;

    *)
        usage
        ;;
esac
