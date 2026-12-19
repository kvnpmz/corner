# Directed scene v1
case ${1:-candidate} in
  prep|candidate|beat)
    if [[ -e "$o/checks/release/approval.json" || -e "$o/release/approval.json" ]]; then
      echo "Refusing to change an approved episode" >&2
      exit 3
    fi ;;
esac
case ${1:-candidate} in
  beat)
    if ! run next/prepare.py ready 2>/dev/null; then
      bash next/build.sh prep
    fi
    run next/prepare.py preview "$2"
    exit 0 ;;
  fit|turn|clip|workprint|look|candidate|review) run next/prepare.py ready ;;
esac
