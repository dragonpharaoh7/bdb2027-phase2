# Deck requirements, slide plan and speaker notes

## Phase III presentation requirements: what could and could not be verified
- Verified in `knowledge/claude/bdb2027-phase3-plan.md`: presentation Wed 12/9 (the plan's suggested 5 slides: question and why OL pass pro, POE defined and its reliability, what did not work, the wave lead with its caveat, what the final notebook will show); the grader's Phase II feedback asked for accessible code and further validation of the constructed metrics; Phase III scoring in the plan is notebook 60, executive summary 5, contribution narrative 10 (out of 75).
- Not verified: a slide count or time limit for the Phase III presentation, whether the presentation itself is graded, and whether the course wants code shown on slides. The Phase II assignment text only gives the Phase II rubric (motivation 10, methods 30, results 30, discussion 20, presentation 10). No Phase III assignment text is in the project files.
- How the deck covers the feedback: slides 3 and 4 validate the metric (calibration, reliability, team share); the code is the repo plus the Kaggle notebook (to be linked on the closing slide or in the notes once public); limits and next steps are slides 13 and 14.
- Length: 15 slides plus 1 appendix, about 10 to 12 minutes at under a minute a slide. If the limit is shorter, drop slides 6 (class view), 10 (draft context) and 12 or 13 first; the lead, findings 1 to 4 and limits carry the story.

## Slide by slide: must say, and notes

### 1. INSIDE THE WAVE DRILL
Notes: I looked at one Combine drill, the wave drill, and asked what it tells us about pass protection in the NFL. The answer is something, but not everything. I will show one lead finding and four smaller ones that fill in the picture.

### 2. Push Leads; Four Findings Add Depth
Notes: The lead is Push. Push is how hard a lineman accelerates out of each direction change. Linemen with a higher Push allowed less pressure than the situation predicted. Then four findings. Stopping hard tells the same story as Push. Tempo is a separate thread. Tackles carry the link. And the drill does not describe how a set looks. All of it is exploratory. Fifty linemen.

### 3. Pressure Is Scored Against the Situation
Notes: Pressure allowed depends on the situation. A long dropback against a blitz is not a quick throw. So I score each lineman against what the situation predicted. I kept 65 linemen with 100 or more snaps. Fifty had enough wave drill reversals to score.

### 4. Expected Pressure Is Calibrated Within One Point
Notes: Before I use the score I check it. The model is calibrated. Predicted and observed pressure match within one point in every group. The lineman score itself is noisy. Reliability is 0.51. Teams explain much of it, and that makes sense because linemen block as a unit. So I read everything after this as a lead.

### 5. Push Is the Burst Out of Each Direction Change
Notes: This is one rep. Every dip in speed is a reversal. The red dot is the push after it. Push is the burst out of the turn. Brake is the stop into the turn. Tempo is how many turns per second. I compare each lineman with others at the same position and from the same Combine class.

### 6. Lead: Quickest Third Allowed 1.3 Fewer Points
Notes: This is the lead. Sort the 50 linemen into thirds by Push. The quickest third allowed 0.4 points less pressure than expected. The slowest third allowed 0.8 points more. That is a gap of 1.3 points. In raw rate it is 8.0 percent against 10.6 percent. The overall correlation is moderate and the interval just reaches zero. I call it a lead.

### 7. The Lead Holds in Each Class, Fades Among Teammates
Notes: The wave drill reads lower in each later class, with the same 40 speed. Something changed in how it was run or recorded. So I compare linemen within their own class. There the link is stronger, and it points the same way in all three classes. Among teammates on the same team it fades. Team and scheme are part of the signal.

### 8. Finding 1: Stopping and Going Are One Signal
Notes: Brake is the hardest stop into a turn. It also goes with less pressure. But Brake and Push are the same signal. After I remove Push, Brake has nothing left. The mirror drill and the forty show nothing. So the first finding is that stopping and going are one idea.

### 9. Finding 2: More Turns, More Pressure, Faster Set
Notes: Tempo is turns per second. Linemen who turn more often per second allowed more pressure. The sign holds in every class. It holds after I remove Push. Yet the same linemen set faster in games. More turns per second means shorter, narrower shuffles. Maybe choppy reversals against committed slides. I cannot confirm that. This is the oddest finding and the most independent.

### 10. Finding 3: Tackles Carry the Push Link
Notes: Split by position, the Push link is strongest among tackles. It is plus 0.57 for tackles and plus 0.17 for guards. Five centers is too few to say. Tackles face edge rushers in more space, which fits. But it is an exploratory split. The checks on the right also show the lead holds by class and that Tempo adds to Push.

### 11. Finding 4: Pressure Tracks the Drill, Not the Set
Notes: This is the whole map. Eleven parts of the drill against ten in-game aspects. Bold cells clear zero. Pressure lines up with push, brake, exit speed, peak speed and abruptness. They overlap heavily. The set shows little. Retreat depth, first movement, gap and sacks show nothing. Sixteen of 110 cells clear zero. Chance gives about five. Fourteen are in the pressure columns, which move together. So I do not count them as independent.

### 12. Context: Draft Leans on Weight and 40 Speed
Notes: One piece of context. Does the draft already price this in? Earlier picks go with weight and forty speed. Neither links to pressure here. Push is not what the draft rewards. Earlier picks still allowed less pressure, so draft order carries information the Combine measures do not. A wave read could add to it, but this sample cannot show that.

### 13. Four Things That Would Change the Answer
Notes: Four limits. Fifty linemen carry the result. Both measures are noisy, with reliability near 0.5. Team context is part of the pressure score. And the drill changed between classes for a reason I could not document. I also looked at many drills and subgroups, so the larger correlations are probably a bit optimistic. These are correlations, not causes.

### 14. Three Steps Would Firm Up the Lead
Notes: Three next steps. First, confirm how the drill was run in each class. Second, repeat the test on the next class. Third, test Tempo and the tackle split directly, and add the rusher each lineman faced. If it holds, the wave drill becomes a flag for film study. It is not a draft grade.

### 15. THANK YOU
Notes: That is the story. A hard push goes with less pressure. Tempo is a separate thread. The drill says little about the set. I am happy to take questions.

### 16. Appendix: What the Wave Drill Says and Does Not Say
Notes: Backup slide. What the drill says, what it does not say, and what is unclear.
