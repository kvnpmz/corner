namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    const string Pictures="""
        for arg do last=$arg; done
        printf '%s\n' "$*" >> pictures
        printf 'synthetic sheet\n' > "$last"
        """;

    const string Gateway="""
        [ "$1" = --project ] && [ "$2" = "$PWD" ] || exit 80
        shift 2
        printf '%s\n' "$*" >> requests
        case "$1" in
          numbers) printf 'desktop fixture\n' > collection; cat collection; exit 0 ;;
          doctor) if [ -e doctor.json ]; then cat doctor.json; else printf '%s\n' '{"ok":true,"capabilities":[{"name":"voices","ok":true,"detail":""}]}'; fi; exit 0 ;;
          prompt) n=$3 ;;
          *) n=$2 ;;
        esac
        dir="$PWD/films/$n"
        movie="$dir/out/candidate_$n.mp4"
        state=free
        if [ -e "$dir/brief.md" ]; then state=planned; fi
        if [ -e "$dir/card.md" ]; then state=production; fi
        if [ -e "$PWD/masters/part$n.mp4" ]; then state=released; movie="$PWD/masters/part$n.mp4"; fi
        case "$1" in
          prompt)
            case "$2" in
              check) printf '{"state":"%s"}\n' "$state" ;;
            esac
            ;;
          status)
            if [ -e "fake-status-$n" ]; then cat "fake-status-$n"; exit 0; fi
            kind=candidate
            stage=not-started
            if [ -e "$movie" ]; then stage=candidate-ready; fi
            if [ "$state" = released ]; then stage=released; kind=master; fi
            if [ "$3" = --brief ]; then printf 'Part %s • %s\n' "$n" "$stage"
            elif [ -e "$movie" ]; then
              sha=$(sha256sum "$movie" | cut -d' ' -f1)
              check=sidecar_ok
              valid=false
              if [ "$kind" = master ]; then check=verified; valid=true
              elif printf '%s  films/%s/out/candidate_%s.mp4\n' "$sha" "$n" "$n" | cmp -s - "$dir/out/candidate.sha256"; then valid=true; fi
              printf '{"stage":"%s","media":{"path":"%s","duration":55.0},"%s":{"path":"%s","sha256":"%s","%s":%s}}\n' "$stage" "$movie" "$kind" "$movie" "$sha" "$check" "$valid"
            else printf '{"stage":"%s"}\n' "$stage"
            fi
            ;;
          look)
            case "${3:-}" in
              --tell)
                if [ -e delay_report ]; then echo "$n" >> reporting; sleep "$(cat delay_report)"; fi
                if [ -e blind ]; then line='Nobody could check this version.'
                else line='A fresh viewer found none.'; fi
                printf '{"summary":["%s"]}\n' "$line"
                ;;
              *) exit 82 ;;
            esac
            ;;
          *) exit 81 ;;
        esac
        """;

    const string Chat="""
        [ "$HOME" = "$PWD" ] || exit 84
        [ -z "${XDG_DATA_HOME:-}" ] && [ -z "${XDG_CACHE_HOME:-}" ] && [ -z "${XDG_CONFIG_HOME:-}" ] || exit 85
        [ "$1" = run ] && [ "$2" = --provider ] && [ "$4" = --model ] && [ "$6" = --name ] && [ "$8" = -q ] && [ "$9" = -t ] || exit 86
        text=${10}
        kind=$(printf '%s\n' "$text" | head -1 | cut -d' ' -f1)
        n=$(printf '%s\n' "$text" | head -1 | sed 's/^.*Part \([0-9]*\).*/\1/')
        key=$kind-$n
        dir="$PWD/films/$n"
        start=$(date +%s%N)
        printf '%s %s %s %s %s %s %s\n' "$kind" "$n" "$start" "$3" "$5" "${CLAUDE_CODE_DISABLE_AUTO_MEMORY:-none}" "$7" >> starts
        printf '%s\n' "$text" >> "$key.prompts"
        printf 'working on %s\n' "$key"
        printf 'sample note\n' >&2
        finish() { printf '%s %s %s %s %s\n' "$kind" "$n" "$1" "$start" "$(date +%s%N)" >> calls; }
        if [ -f "detach-$key" ]; then
          setsid /bin/sh -c 'echo $$ > nested; exec sleep 60' &
          wait
        fi
        if [ -e "slow-$kind" ]; then sleep "$(cat "slow-$kind")"
        elif [ -e delay ]; then sleep "$(cat delay)"
        else sleep .02; fi
        prev=0
        if [ -e calls ]; then prev=$(grep -c "^$kind $n " calls || :); fi
        if [ -e "fail-$key" ] && [ "$prev" -lt "$(cat "fail-$key")" ]; then
          finish failed
          echo 'usage limit reached'
          exit 0
        fi
        case "$kind" in
          Describe)
            place="$SHOWRUNNER_LEARNING/describe/part$n"
            [ -e "$place/film.md" ] && [ -s "$place/opening.jpg" ] && [ -s "$place/story.jpg" ] || exit 88
            cat "$place/film.md" > "$key.evidence"
            if [ -e sloppy ] && [ "$prev" -eq 0 ]; then
              sed 's/called out/something new/' told.json > "$place/description.json"
            else
              sed "s/Two men argue about something small./Film $n is about being late./" told.json > "$place/description.json"
            fi
            ;;
          *) exit 89 ;;
        esac
        finish ok
        echo done
        """;
}
