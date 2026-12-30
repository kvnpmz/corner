return {
    {
        title="Two hands on a pistol • ready + brace",
        source="virtual_crew/part27/cues.json",
        props={ggun={at="G.L", grip="pistol"}},
        actions={
            {"g_gun", "G", "hand", 0, {side="L", pose="ready", wrist={-0.04, 0.095, 0.155}, rise=0}},
            {"g_brace", "G", "hand", 0, {side="R", to="ggun", grip="brace", rise=0}},
        }
    },
    {
        title="Phone at the ear • handset",
        source="virtual_crew/part27/cues.json",
        props={bobs={at="B.ear.R", by="ear", turn={0, 3, 23}, solid={box={0.078, 0.164, 0.012}, at={0, -0.082, 0}}, spots={ear={-0.03, 0.058, -0.022}}}},
        actions={
            {"b_phone", "B", "hand", 0, {side="R", to="bobs", grip="handset", rise=0}},
        }
    },
    {
        title="Phone from pocket to ear • handset",
        source="virtual_crew/part27/cues.json",
        props={phone={at="M.pocket", solid={box={0.078, 0.164, 0.012}, at={0, -0.082, 0}}, spots={ear={0.03, 0.058, -0.016}}}},
        actions={
            {"m_phone", "M", "hand", "moment.pocket+88", {side="L", to="phone", grip="handset", rise=40}},
            {"answer", "phone", "move", "cue.m_phone.peak+60", {to="M.ear", by="ear", turn={0, -3, -23}, over=60, arc={0.02, -0.03, 0.28}}},
        }
    },
    {
        title="Hand over a dish • rim",
        source="virtual_crew/part28/cues.json",
        props={dish={at={-0.554, 0.753, 0.151}, solid={cylinder={0.1, 0.04}}, spots={potato={0, 0.08, 0}}}},
        actions={
            {"c_push", "C", "hand", 0, {side="L", to="dish", grip="rim", ["until"]=26, fall=22}},
            {"push", "dish", "move", 29, {to={-0.554, 0.753, -0.069}, over=32}},
            {"f_pull", "F", "hand", "cue.push.peak+8", {side="R", to="dish", grip="rim", ["until"]="cue.pull.peak-1", fall=22}},
            {"pull", "dish", "move", "cue.f_pull.peak+21", {to={-0.554, 0.753, -0.178}, over=19}},
        }
    },
    {
        title="Open a hinged lid or folder • pinch + pivot",
        source="virtual_crew/part26/cues.json",
        props={lid={at="case.hinge", solid={box={0.434, 0.074, 0.3}, at={0, -0.015, 0.15}}, spots={corner={-0.218, 0.031, 0.303}, left={-0.153, 0.02, 0.312}, right={0.153, 0.02, 0.312}, palm={0.08, 0.059, 0.15}, tap={-0.118, 0.059, 0.201}, above={-0.118, 0.115, 0.201}, back={0.143, 0.059, 0.261}}}},
        actions={
            {"g_lift", "G", "hand", "shot.open.start+2", {side="L", to="lid.corner", grip="pinch", pivot=1, rise=34, ["until"]="shot.contents.start-2", fall=41}},
            {"opens", "lid", "move", "cue.g_lift.peak+51", {turn={-96, 0, 0}, over=50}},
        }
    },
    {
        title="Carry a cake or box in both hands • under",
        source="virtual_crew/part25/cues.json",
        props={cake={at="G.front", solid={cylinder={0.098, 0.064}}}},
        actions={
            {"g_enter", "G", "walk", "line.song.start+66", {to={-0.4, 1.5}, over=68}},
            {"g_cake", "G", "hand", 0, {side="both", to="cake", grip="under", rise=0, ["until"]="shot.street.start"}},
        }
    },
}
