"""5-slide outcome deck: each slide is the IU title band plus one custom hero visual (figures/story/deck/o1..o5.png).
Writes docs/story_deck/deck_spec.json. Then build_deck.py and post_build.py as before."""
import json
S = []
def sl(title, sub, foot, img, notes, eyebrow):
    S.append(dict(layout="02 Section Divider", title=title, fields={"Title": title}, full=img, notes=notes))
sl("Does burst in the wave drill show up as less pressure?", "", "", "q.png",
   "Here is the question. Does a lineman's burst in the Combine wave drill show up as less pressure allowed in the NFL? The Combine sensor tracks every turn. Game tracking scores every pass block. I connect the two.",
   "THE QUESTION")
sl("Can a Combine drill see pass protection?", "", "", "mot.png",
   "Why this matters. Teams draft linemen on size and forty speed, and neither goes with pressure allowed. The Combine sensor tracks how a lineman moves ten times a second. Ninety-nine linemen are scored in the wave drill over three classes. I score forty-six thousand pass-block snaps from game tracking, and ask whether the drill sees pass protection before the draft.",
   "MOTIVATION")
sl("Stop in, burst out", "The wave drill makes a lineman slide, stop and reverse. Push is the burst out.",
   "*Combine wave drill tracking, 99 linemen. Push and Brake correlate at 0.74.", "v1B.png",
   "The wave drill is a string of turns, like a pass set. After each turn the sensor shows a burst. That is Push. The stop into the turn is Brake. They run together at point seven four, two halves of one move, burst out of a turn. I lead with Push. Logan Johnson, IU Indianapolis.",
   "METHODS")
sl("Pressure is scored against the situation", "", "*Logistic model, 46,364 pass-block snaps.", "poe.png",
   "One thing on how I score pressure. A long drop against two rushers breaks down far more often than a quick one against a single rusher. So each snap gets an expected pressure from drop time, rushers faced, position and weight. Trapilo allowed pressure on six point nine percent of snaps where the situation predicted eleven point seven. Latham allowed twelve point one where it predicted nine point four. A lineman is judged on that gap, not on the raw rate.",
   "METHODS")
sl("Quick feet pay off at tackle", "Push against pressure allowed over expected, 23 tackles and 22 guards",
   "*Push in SD within position and Combine class. Pressure over expected from 2023 to 2025 game tracking.", "v2A.png",
   "It matters for tackles. Plus point five seven. Guards are plus point one seven. Tackles face edge rushers in space, and that is where quick feet win. Scouts have always said so. Now there is a number on it. Pressure is scored against what the situation predicted, so a long dropback against a blitz does not count against the lineman.",
   "RESULTS")
sl("Size and speed say nothing about pressure, Push does", "Correlation with allowing less pressure than expected",
   "*50 to 65 linemen with a score. Draft slot +0.36 (n 63). Push after draft slot, tackles +0.53 (n 23).", "v3B.png",
   "Why care? Weight, forty speed and the mirror drill do not predict pressure. Push does. Draft slot helps too, plus point three six. But among tackles Push and draft slot barely overlap, and Push still adds after draft slot comes out, plus point five three. The drill sees what the draft order misses.",
   "RESULTS")
sl("Quick Push, late pick, slow Push, top pick", "Tackles by draft pick and Push; color is pressure allowed vs expected",
   "*23 tackles, 2023 to 2025 classes, pressure over expected from game tracking.", "v4B.png",
   "Here is what the drill adds. Trapilo went at pick 56 and has the quickest Push of any tackle. He allowed two point six fewer pressures than expected. Latham went at pick seven with a slow Push and allowed two point two more. Paris Johnson, pick six, slow Push, allowed more. Travis and Membou went the other way, and I show them. Among the ten first-round tackles, the quicker half allowed a point fewer pressures than expected. The slower half allowed about the same as expected.",
   "RESULTS")
sl("Watch the film on quick tackles", "What a team does with it",
   "*23 tackles, 50 linemen, 2023 to 2025 Combine classes.", "v5B.png",
   "What a team does with it. Pull the film on tackles with a quick Push and a late pick. Ask the same about first-round tackles with a slow Push. Fifty linemen carry the numbers, they are correlations, and the rusher each lineman faced is not tracked. That is what the next step fixes. Next I score the 2026 Combine class, record the coach's point cue, and match each lineman to the rushers he faced. Questions welcome.",
   "DISCUSSION")
json.dump(dict(pills=[], slides=S), open('docs/story_deck/deck_spec.json', 'w'), indent=1); print(len(S))
