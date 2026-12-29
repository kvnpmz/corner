namespace Gia;

public static partial class AuditReport
{
    static readonly (string Label,string Value)[] Glance =
    [
        ("Film","{title}"),
        ("Goose session","{goose}"),
        ("Thread","{threads}"),
        ("Kickoff","{kickoff}"),
        ("Release reply","{reply}"),
        ("From kickoff to release, min","{elapsed:.0f}"),
        ("**Agent active, min**","**{active:.1f}**"),
        ("Asleep or cut off inside a round, min","{asleep:.0f}"),
        ("Waiting for you between rounds, min","{waiting:.1f}"),
        ("Rounds / your messages","{rounds} / {messages}"),
        ("Model","{models}"),
        ("Model steps","{steps:,}"),
        ("Tool calls, of them waits","{calls:,}, {waits}"),
        ("Input tokens","{input:,}"),
        ("Of which cached","{cached_share:.2%}"),
        ("Uncached input","{uncached:,}"),
        ("Output tokens, of them reasoning","{output:,}, {reasoning:,}"),
        ("Context per step, mean / peak","{context:,.0f} / {peak:,}"),
        ("Compactions, seconds","{fold_secs}"),
        ("Images viewed","{images}"),
        ("Logged commands, min","{run_min:.1f}"),
        ("Queued for a free slot, min","{queued:.1f}"),
        ("Goose's cost estimate","${cost:.2f}"),
    ];

    static readonly (string Label,string Value)[] Cues =
    [
        ("Shots / starting at a named moment","{shots} / {named_shots}"),
        ("Cameras fixed / built-in move / own code","{fixed_cameras} / {moving_cameras} / {own_cameras}"),
        ("Cues / at a named moment","{cues} / {named_cues}"),
        ("Kinds of cue","{cue_kinds}"),
        ("Cues with settings of their own","{tuned_cues}"),
        ("Actors / placed by the engine / with idle life","{actors} / {placed_actors} / {idle_actors}"),
        ("Named moments, marks, surfaces, props","{names}"),
        ("Lines / takes tried","{lines} / {takes}"),
        ("Engine and kit modules its code uses","{engine}"),
    ];

    static readonly (string Label,string Value)[] Programming =
    [
        ("Calls that changed film code + other calls with Python","{patch_calls} + {inline_calls}"),
        ("**Their output tokens, share of all output**","**{programming_output:,} · {programming_share:.0%}**"),
        ("In round one","{programming_first:,} of {first_output:,}"),
        ("Minutes before those calls","{programming_min:.1f}"),
        ("Calls that changed only the script, cues or voices, output","{directing_calls} · {directing_output:,}"),
    ];

    static readonly (string Label,string Value)[] Differences =
    [
        ("Shots, lines, seconds","{shots}, {lines}, {seconds:.1f}"),
        ("New lines of own code","{new_code}"),
        ("Round one, min","{first_round:.1f}"),
        ("Kickoff to first draft / first full copy, min","{to_draft:.1f} / {to_copy:.1f}"),
        ("Drafts failed or stopped","{drafts_failed} of {drafts}"),
        ("Full copies failed or stopped","{copies_failed} of {copies}"),
        ("Passing copies replaced in round one","{replaced}"),
        ("First passing copy to hand-over, min","{handover:.1f}"),
        ("Your notes, rounds and min","{notes}, {notes_min:.1f}"),
        ("Pure looks / work that also looked","{looks} / {carried_looks}"),
    ];

    static readonly (string Label,string Value)[] Waits =
    [
        ("full copies that failed","copy failed"),
        ("full copies that passed","copy"),
        ("quick pre-checks","pre"),
        ("standalone scene checks","check"),
        ("repeated full verification","verify"),
        ("drafts that failed or were stopped","draft failed"),
        ("drafts that passed","draft"),
        ("previews and rehearsals","preview"),
        ("voices, take lock and prep","voice"),
        ("the queue for a free slot","queue"),
        ("the listener","listen"),
        ("scene trials and eye checks","trial"),
        ("the gate","gate"),
        ("the release","release"),
        ("everything else: own scripts, frames, reads, short looks","other"),
    ];

    static readonly (string Label,string Value)[] Logged =
    [
        ("`prepare N`, quick pre-check","prepare"),
        ("`prepare N --candidate`, full copy","candidate"),
        ("`verify N` by itself","verify"),
        ("`check N`","check"),
        ("`build N workprint`, draft","workprint"),
        ("`direct N` preview, rehearse, compile","preview rehearse compile"),
        ("`build N` voices, approve, prep","voices approve prep"),
        ("`direct N` trial, eyes, where, levels","trial eyes where levels"),
    ];

    static readonly (string Label,string Value)[] Unlogged =
    [
        ("`direct N trial`","trial"),
        ("`direct N eyes`","eyes"),
        ("`direct N check`","aim"),
        ("`listen`, `review --listen`","listen"),
        ("`review N`","review"),
        ("`gate N`","gate"),
        ("`release N`","release"),
    ];

    static readonly (string Label,string Value)[] Purposes =
    [
        ("Reads","read"),
        ("Pure looks","look"),
        ("GIA commands","cli"),
        ("The agent's own checks","probe"),
        ("Frames","frames"),
        ("Listening","listen"),
        ("Edits and other","edit"),
    ];

    static readonly (string Label,string Value)[] Triggers =
    [
        ("A look at a running command, nothing else","look"),
        ("A file read","read"),
        ("The answer of a GIA command","cli"),
        ("A check of the agent's own","probe"),
        ("Frames viewed","frames"),
        ("A listening answer","listen"),
        ("An edit, your message or a fresh summary","edit user -"),
    ];

    static readonly (string Label,string Value)[] Carried =
    [
        ("File reads, guides and code","read"),
        ("Pictures and what came with them","frames"),
        ("Output of the agent's own checks","probe"),
        ("Output of GIA commands","cli"),
        ("Output of looks at running commands","look"),
        ("Listening, edits, other","listen edit"),
    ];

    static readonly (string Label,string Value)[] Looks =
    [
        ("The command was still running","running"),
        ("Its answer had already been there","ready"),
        ("The look waited until the answer came","waited"),
    ];

    static readonly (string Label,string Value)[] Baseline =
    [
        ("Active min","{active:.1f}"),
        ("Round 1 min","{first_round:.1f}"),
        ("Steps","{steps}"),
        ("Input M","{input_m:.1f}"),
        ("Output k","{output_k:.0f}"),
        ("Images","{images}"),
        ("CLI min","{run_min:.1f}"),
        ("Failed candidates","{copies_failed} of {copies}{late}"),
        ("Pre-checks","{prechecks}{checks}"),
        ("Previews","{previews}"),
        ("Your messages","{messages}"),
    ];

    static readonly (string Label,string Value)[] Pace =
    [
        ("Steps / active min","{step_rate:.1f}"),
        ("Input / active min","{input_rate:.2f}M"),
        ("Min with build running","{building:.1f}"),
        ("Looks alone / carried","{looks} / {carried_looks}"),
        ("First compaction after","{first_fold}"),
        ("Passing candidate alone / overlapped","{alone} / {shared} s"),
        ("Notes min","{notes_min:.1f}"),
    ];

    static readonly (string Label,string Value)[] Crew =
    [
        ("Own code","{code}"),
        ("Of it new","{new_code}"),
        ("Programming calls","{programming_calls}"),
        ("Programming output","{programming_output:,}"),
        ("Share of output","{programming_share:.0%}"),
        ("Programming min","{programming_min:.1f}"),
        ("Named shot starts","{named_shots} of {shots}"),
        ("Named cue times","{named_cues} of {cues}"),
        ("Own cameras","{own_cameras}"),
        ("Lines / takes","{lines} / {takes}"),
    ];

    static readonly (string Label,string Value)[] DigestColumns =
    [
        ("part","{part}"),
        ("active","{active:.1f}"),
        ("round 1","{first_round:.1f}"),
        ("steps","{steps}"),
        ("input","{input_m:.1f}M"),
        ("output","{output_k:.0f}k"),
        ("looks","{looks}+{carried_looks}"),
        ("drafts","{drafts_failed}/{drafts}"),
        ("copies","{copies_failed}/{copies}"),
        ("notes","{notes}"),
        ("own code","{code}"),
        ("programming","{programming_share:.0%}"),
    ];

    static readonly (string Name,string Key,string? Total,int Places,bool Adds)[] Measures =
    [
        ("Note rounds between review and release","notes",null,0,true),
        ("Shots","shots",null,0,true),
        ("Spoken lines","lines",null,0,true),
        ("Film seconds","seconds",null,1,true),
        ("Build time shared with another film","together","build_min",0,false),
        ("**Active min**","active",null,1,true),
        ("Thinking min","thinking",null,1,true),
        ("Blocked min","blocked",null,1,true),
        ("**Round one min**","first_round",null,1,true),
        ("Round one steps","first_steps",null,0,true),
        ("Round one input","first_input",null,0,true),
        ("Round one output","first_output",null,0,true),
        ("Kickoff to first draft, min","to_draft",null,1,false),
        ("Kickoff to first full copy, min","to_copy",null,1,false),
        ("First voice job, seconds per second of speech","voice_secs","speech",1,false),
        ("Voices, take lock and prep, run min","voices",null,1,true),
        ("Runs queued for a free slot, min","queued",null,1,true),
        ("Drafts, run min","draft_min",null,1,true),
        ("Drafts failed or stopped, of all","drafts_failed","drafts",0,false),
        ("Their run min","drafts_failed_min",null,1,true),
        ("Full copies, run min","copy_min",null,1,true),
        ("Full copies failed or stopped, of all","copies_failed","copies",0,false),
        ("Their run min","copies_failed_min",null,1,true),
        ("Failed only after the movie was drawn","copies_failed_late",null,0,true),
        ("Passing copies replaced in round one","replaced",null,0,true),
        ("First passing copy to hand-over, min","handover",null,1,false),
        ("Previews and rehearsals, run min","preview_min",null,1,true),
        ("Checks inside builds, min","check_min",null,1,true),
        ("Note rounds, min","notes_min",null,1,true),
        ("Release rounds, min","release_min",null,1,true),
        ("Steps","steps",null,0,true),
        ("Tool calls","calls",null,0,true),
        ("**Input**","input",null,0,true),
        ("Uncached input","uncached",null,0,true),
        ("Uncached on the first step after a pause","cold",null,0,false),
        ("**Output**","output",null,0,true),
        ("Reasoning within it","reasoning",null,0,true),
        ("Images","images",null,0,true),
        ("Compactions","folds",null,0,true),
        ("Logged commands, min","run_min",null,1,true),
        ("Logged commands failed or stopped, of all","runs_failed","runs",0,false),
        ("Pure looks","looks",null,0,true),
        ("Of them, job still running","looks_running",null,0,true),
        ("Input after pure looks","look_input",null,0,true),
        ("Work that also looked","carried_looks",null,0,true),
        ("Goose's estimate, $","cost",null,2,true),
        ("Same tokens at one fixed rate, $","rated",null,2,true),
        ("**Own code, counted lines**","code",null,0,true),
        ("Of them new","new_code",null,0,true),
        ("**Programming share of output**","programming_output","output",0,false),
        ("Programming min","programming_min",null,1,true),
        ("Shots starting at a named moment","named_shots","shots",0,false),
        ("Cues at a named moment","named_cues","cues",0,false),
        ("Shots with a camera in own code","own_cameras","shots",0,false),
    ];
}
