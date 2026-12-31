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
        movie="$dir/out/candidate.mp4"
        state=free
        if [ -e "$dir/brief.md" ]; then state=planned; fi
        if [ -e "$dir/card.md" ]; then state=production; fi
        if [ -e "$PWD/masters/part$n.mp4" ]; then state=released; movie="$PWD/masters/part$n.mp4"; fi
        case "$1" in
          prompt)
            case "$2" in
              check) printf '{"state":"%s"}\n' "$state" ;;
              produce)
                printf 'Make Studio Sample Part %s from the brief in %s/brief.md.\n' "$n" "$dir"
                if [ "$state" = production ]; then echo 'Production already started. Use gia status to resume.'; fi
                echo 'RESULT ok'
                ;;
              iterate)
                notes=$(head -n 1 "${5#@}")
                printf '{"prompt":"Continue Studio Sample Part %s with the notes below.\n\n%s"}\n' "$n" "$notes" | awk 'NR==1{printf "%s",$0;next}{printf "\\n%s",$0} END{print ""}'
                ;;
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
              elif printf '%s  films/%s/out/candidate.mp4\n' "$sha" "$n" | cmp -s - "$dir/out/candidate.sha256"; then valid=true; fi
              printf '{"stage":"%s","media":{"path":"%s","duration":55.0},"%s":{"path":"%s","sha256":"%s","%s":%s}}\n' "$stage" "$movie" "$kind" "$movie" "$sha" "$check" "$valid"
            else printf '{"stage":"%s"}\n' "$stage"
            fi
            ;;
          look)
            repairs=0
            if [ -e calls ]; then repairs=$(grep -c "^Continue $n ok " calls || :); fi
            broken=0
            if [ -e "broken$n" ]; then broken=$(cat "broken$n"); fi
            case "${3:-}" in
              --repair)
                if [ ! -e wordless ]; then echo 'Gus, right sleeve: it ends in a hollow ring.'; fi
                echo 'RESULT ok'
                ;;
              --tell)
                if [ -e delay_report ]; then echo "$n" >> reporting; sleep "$(cat delay_report)"; fi
                if [ -e blind ]; then line='Nobody could check this version.'
                elif [ "$repairs" -lt "$broken" ]; then line='Still broken at 0:03.'
                else line='A fresh viewer found none.'; fi
                printf '{"summary":["%s"]}\n' "$line"
                ;;
              *)
                printf '%s %s\n' "$n" "$repairs" >> looks
                if [ -e look_seconds ]; then sleep "$(cat look_seconds)"; fi
                if [ -e blind ]; then echo 'Nobody could look.'; exit 4; fi
                if [ "$repairs" -lt "$broken" ]; then echo 'One thing is broken.'; exit 1; fi
                echo 'Nothing is broken.'
                ;;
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
          if [ "$kind" = Make ]; then echo 'Half finished' > "$dir/card.md"; fi
          finish failed
          echo 'usage limit reached'
          exit 0
        fi
        page=$(printf '%s\n' "$text" | sed -n 's/^.*Its direction is in \(.*\)\.$/\1/p')
        if [ -n "$page" ] && [ ! -s "$page" ]; then exit 87; fi
        case "$kind" in
          Write)
            mkdir -p "$dir"
            {
              printf '# Film %s\n' "$n"
              if [ -n "$page" ]; then awk '/^## (What the owner asked for|Experiment)$/{getline; getline; print}' "$page"; fi
              printf '\nGus: Why are you late?\nMarv: I was gooning.\n'
            } > "$dir/script.md"
            ;;
          Plan)
            stat -c '%u:%g' "$dir" "$dir/script.md" > "$key.owners"
            cat "$dir/script.md" > "$dir/brief.md"
            if [ -n "$page" ]; then awk '/^## Experiment$/{getline; getline; print "Experiment: "$0}' "$page" >> "$dir/brief.md"; fi
            ;;
          Make|Continue)
            if [ "$kind" = Make ] && [ -f "$dir/brief.md" ]; then stat -c '%u:%g' "$dir" "$dir/brief.md" > "$key.owners"; fi
            mkdir -p "$dir/out"
            at=90
            if [ -e "late$n" ]; then at=400; fi
            printf '[{"speaker":"G","text":"Why are you late?","start":30,"end":80},{"speaker":"M","text":"I was gooning.","start":%s,"end":%s},{"speaker":"M","text":"I came, I saw, I goon by law.","start":1500,"end":1560}]\n' "$at" "$((at+30))" > "$dir/out/performance.json"
            echo '{"frames":1650,"shots":[{"start":0,"end":800,"set":"office"},{"start":800,"end":1650,"set":"street"}]}' > "$dir/out/shots.json"
            printf '# Studio Sample • Part %s • Film %s\n' "$n" "$n" > "$dir/card.md"
            echo "fake cut $key $start" > "$dir/out/candidate.mp4"
            sha256sum "films/$n/out/candidate.mp4" > "$dir/out/candidate.sha256"
            if [ -n "${GIA_SPLIT_BATCH:-}" ]; then
              sha=$(cut -d' ' -f1 "$dir/out/candidate.sha256")
              mkdir -p "$dir/out/audio" "$dir/out/checks"
              printf '{"candidate":{"sha256":"%s","frames":1650}}\n' "$sha" > "$dir/out/checks/review-packet.json"
              printf '["library/props/marv_pistol/sync.wav"]\n' > "$dir/out/audio/sources.json"
              printf '## Candidate %s\nRule 13 • gunshot • 150 • The starter pistol pops above the empty track.\n' "$sha" > "$dir/notes.md"
            fi
            ;;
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
