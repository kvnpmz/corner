#!/usr/bin/env bash
set -u
mode="${1:-pass}"
case "$mode" in
  pass)
    echo "PASS preflight normal"
    echo "status pass"
    echo "Encoded candidate in 183.64"
    sha=$(printf 'a%.0s' $(seq 1 64))
    echo "$sha  out/part12/candidate.mp4"
    exit 0
    ;;
  fail)
    echo "starting mode fail"
    echo "Traceback (most recent call last):"
    echo "  File \"fake\", line 1, in <module>"
    echo "AssertionError: synthetic boom"
    echo "FAIL exhaustive"
    exit 1
    ;;
  slow)
    sleep 0.8
    echo "PASS slow build finished"
    exit 0
    ;;
  long)
    sleep 20
    echo "PASS long build finished"
    exit 0
    ;;
  *)
    echo "PASS mode $mode"
    exit 0
    ;;
esac
