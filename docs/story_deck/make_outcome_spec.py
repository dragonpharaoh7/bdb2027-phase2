"""5-slide outcome deck: each slide is the IU title band plus one custom hero visual (figures/story/deck/o1..o5.png).
Writes docs/story_deck/deck_spec.json. Then build_deck.py and post_build.py as before."""
import json
S = []
def sl(title, sub, foot, img, notes, eyebrow):
    S.append(dict(layout="05 Content // Open Canvas", eyebrow=eyebrow, title=title, subhead=sub, footnote=foot, fields={"Content": "x"}, img=img, notes=notes))
sl("Push and Brake Are One Measure of Burst", "Acceleration out of a turn and the stop into it, from the Combine wave drill",
   "*Combine wave drill tracking, 99 linemen. Push and Brake correlate at 0.74 (0.80 among the 50 with a pressure score).", "o1.png",
   "Start with what I measured. In the wave drill a lineman slides, stops and reverses. After each reversal the sensor shows a burst of acceleration. That is Push. The stop into the reversal is Brake. They correlate at point seven four across 99 linemen, so they are essentially one measure of burst out of a turn. I lead with Push. Logan Johnson, IU Indianapolis.",
   "INSIDE THE WAVE DRILL // BDB 2027")
sl("It Matters for Tackles: Quicker Push, Less Pressure", "Push against pressure allowed over expected, 23 tackles and 22 guards",
   "*Push in SD within position and Combine class. Pressure over expected from 2023 to 2025 game tracking. Exploratory.", "o2.png",
   "Where does it matter? Tackles. Among 23 tackles the correlation is plus point five seven. Guards are plus point one seven, and five centers are too few to say. Tackles block edge rushers in more space, which is where the old scouting belief says quick feet matter. The data point the same way. Pressure here is measured against what the situation predicted, so a long dropback against a blitz does not count against the lineman.",
   "WHERE IT MATTERS")
sl("Push Predicts Pressure. Size and Speed Do Not.", "Correlation with allowing less pressure than expected",
   "*50 to 65 linemen with a score. Draft slot +0.36 (n 63). Push after draft slot among tackles +0.53 (n 23). Exploratory.", "o3.png",
   "Why care? Weight, forty speed and the mirror drill explain none of it. Push is the one Combine score that does. Draft slot also helps, plus point three six, so I am not claiming the draft is wrong. But among tackles Push and draft slot barely overlap, and Push still holds after removing draft slot, plus point five three. So the drill sees something the draft order does not fully price in. Fifty to sixty-five linemen. Exploratory.",
   "WHY CARE")
sl("Where Push and Draft Slot Disagree, Look Closer", "Tackles by draft pick and Push; color is pressure allowed vs expected",
   "*23 tackles, 2023 to 2025 classes. Travis, Belton and Mbow have under 220 snaps. Exploratory.", "o4.png",
   "Here is where it helps. The drill is most useful when it disagrees with the draft. Trapilo went in the second round, pick 56, and has the top Push of any tackle and 2.6 points fewer pressures than expected, though on only 248 snaps. Latham went seventh with a low Push and allowed 2.2 points more. Paris Johnson, pick six, fits weakly. Two do not fit. Travis has a quick Push and allowed more, on 159 snaps. Membou has a below-average Push and allowed less. So three of five fit. Among the ten first-round tackles, the quicker half allowed one point fewer pressures than expected, against about zero for the slower half. It is a flag, not a verdict.",
   "WHAT IT FLAGS")
sl("A Flag for Film, Not a Draft Grade", "What a team does with it, and what it is not",
   "*23 tackles, 50 linemen. Correlations, not causes. Honors and career notes are in docs/oline-names-sources.md.", "o5.png",
   "To close. A tackle with a high Push and a late slot deserves a closer look. A first-round tackle with a low Push deserves a second one. Pull the pass-set film for those players. It is not a grade. Twenty-three tackles, fifty linemen, one drill, correlations only. Next I would score the next Combine class, record the coach's point cue, because the coach points and the turn timing is partly his, and match each lineman to the rushers he faced. Questions welcome.",
   "WHAT IT MEANS")
json.dump(dict(pills=[], slides=S), open('docs/story_deck/deck_spec.json', 'w'), indent=1); print(len(S))
