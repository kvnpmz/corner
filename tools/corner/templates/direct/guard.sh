# Directed scene v1
case ${1:-candidate} in
  prep|candidate|beat)
    if [[ -e "$o/checks/release/approval.json" || -e "$o/release/approval.json" ]]; then
      echo "Refusing to change an approved episode" >&2
      exit 3
    fi ;;
esac
case ${1:-candidate} in
  movie-setup) exit 0 ;;  # The shared entry point has run this wrapper's storage and roster checks.
  beat|workprint|look|candidate)
    exec sh next/run engine/render_cut.py "${1:-candidate}" "${@:2}" ;;
  fit|turn|clip|review) run next/prepare.py ready ;;
esac
