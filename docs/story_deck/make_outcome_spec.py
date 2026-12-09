"""5-slide outcome deck: each slide is the IU title band plus one custom hero visual (figures/story/deck/o1..o5.png).
Writes docs/story_deck/deck_spec.json. Then build_deck.py and post_build.py as before."""
import json
S = []
def sl(title, sub, foot, img, notes, eyebrow):
    S.append(dict(layout="05 Content // Open Canvas", eyebrow=eyebrow, title=title, subhead=sub, footnote=foot, fields={"Content": "x"}, img=img, notes=notes))
sl("Push and Brake Are One Thing: Burst Out of a Turn", "The wave drill makes a lineman slide, stop and reverse. Push is the burst out.",
   "*Combine wave drill tracking, 99 linemen. Push and Brake correlate at 0.74.", "o1.png",
   "The wave drill is a string of turns, like a pass set. After each turn the sensor shows a burst. That is Push. The stop into the turn is Brake. They run together, point seven four, so they are the same thing: burst out of a turn. I use Push. Logan Johnson, IU Indianapolis.",
   "INSIDE THE WAVE DRILL // BDB 2027")
sl("Tackles With Quick Push Allow Less Pressure", "Push against pressure allowed over expected, 23 tackles and 22 guards",
   "*Push in SD within position and Combine class. Pressure over expected from 2023 to 2025 game tracking.", "o2.png",
   "It matters for tackles. Plus point five seven. Guards are plus point one seven. Tackles face edge rushers in space, and that is where quick feet win. Scouts have always said so. Now there is a number on it. Pressure is scored against what the situation predicted, so a long dropback against a blitz does not count against the lineman.",
   "WHERE IT MATTERS")
sl("Push Predicts Pressure. Size and Speed Do Not.", "Correlation with allowing less pressure than expected",
   "*50 to 65 linemen with a score. Draft slot +0.36 (n 63). Push after draft slot, tackles +0.53 (n 23).", "o3.png",
   "Why care? Weight, forty speed and the mirror drill do not predict pressure. Push does. Draft slot helps too, plus point three six. But among tackles Push and draft slot barely overlap, and Push still adds after draft slot comes out, plus point five three. The drill sees what the draft order misses.",
   "WHY CARE")
sl("Quick Push, Late Pick. Slow Push, Top Pick.", "Tackles by draft pick and Push; color is pressure allowed vs expected",
   "*23 tackles, 2023 to 2025 classes, pressure over expected from game tracking.", "o4.png",
   "Here is what the drill adds. Trapilo went at pick 56 and has the quickest Push of any tackle. He allowed two point six fewer pressures than expected. Latham went at pick seven with a slow Push and allowed two point two more. Paris Johnson, pick six, slow Push, allowed more. Travis and Membou went the other way, and I show them. Among the ten first-round tackles, the quicker half allowed a point fewer pressures than expected. The slower half allowed about the same as expected.",
   "WHAT IT FINDS")
sl("Use Push to Pick Which Tackles to Watch", "What a team does with it",
   "*23 tackles, 50 linemen, 2023 to 2025 Combine classes.", "o5.png",
   "What a team does with it. Pull the film on tackles with a quick Push and a late pick. Ask the same about first-round tackles with a slow Push. Next I score the 2026 Combine class, record the coach's point cue, and match each lineman to the rushers he faced. Questions welcome.",
   "WHAT IT MEANS")
json.dump(dict(pills=[], slides=S), open('docs/story_deck/deck_spec.json', 'w'), indent=1); print(len(S))
