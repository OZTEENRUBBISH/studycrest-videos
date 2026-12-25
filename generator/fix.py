"""StudyCrest PROBLEM -> FIX reels (owner's instruction, 29 Nov 2026): every reel shows StudyCrest solving a real student problem.

  0-2 s    HOOK      logo and name on screen from the first frame + the problem in one line (said and shown)
  2-7 s    PROBLEM   a real exam-style question, handwritten working with the slip in it
  7-20 s   FIX       StudyCrest checks line by line: ticks, the flag on the exact step, the hint, the fixed line
  20-27 s  RESULT    the right answer in one line
  last     OFFER     "Try StudyCrest free for 30 days. $0 for your first 30 days. Cancel before day 30 and you're never charged. Promo code in bio."

The narration drives the timeline: each script line is (spoken text, role, cue[, caption text]); the cue starts the matching
visual at the moment the line is spoken. Built on the pilot.py working engine (same paper, handwriting, ticks and flags).

  fix.py audio <key>      narration (voice.py), music bed + effects (soundlib.py), caption timings; must print "all lines fit"
  fix.py stills <key>     contact sheet fix-<key>.jpg: LOOK at it before rendering
  fix.py render <key>     silent/fix-<key>.mp4, then muxes out/fix-<key>.mp4 and prints a transcript of the finished audio
  fix.py caption <key>    the post caption
Text stays out of the top 150 px, the bottom 380 px and the right 150 px (TikTok's buttons): everything is centred on x = 490.
"""
import os, sys, json, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw
from brand import *
import pilot as P
from pilot import PAPER, INK, MUTE, BLU, FLAG, OK, PEACH, HINT, HANDINK, Q3

BASE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 30
CX, X0, X1 = 490, 50, 930                    # centre line and card edges (right 150 px kept clear)
CARD_Y0, CARD_Y1 = 452, 1318
OFFER = [("Try StudyCrest free for thirty days.", "offer", "o1", "Try StudyCrest free for 30 days."),
         ("Zero dollars for your first thirty days.", "offer", "o2", "$0 for your first 30 days."),
         ("Cancel before day thirty and you're never charged.", "offer", "o3", "Cancel before day 30 and you're never charged."),
         ("Promo code in bio.", "offer", "o4")]
# @studycrestbusiness reels: the promo code lives in the bio of the main page, so the last line names it
OFFER_BIZ = OFFER[:3] + [("The promo code is in the bio on the StudyCrest app page.", "offer", "o4", "The promo code is in the bio at @studycrestapp.")]

FIX = {
 # problem: silly slips losing marks. subject: finance. 5000 x 0.06 x 18 = 5400 (wrong: months used as years); 5000 x 0.06 x 1.5 = 450.
 "finance-interest": dict(tag="FINANCE · SIMPLE INTEREST", problem="silly slips losing marks", subject="finance",
    q="$5,000 is invested at 6% p.a. simple interest for 18 months. Find the interest earned.",
    lines=["I = P × r × t", "= 5000 × 0.06 × 18", "= $5400"], wrong=1,
    hint="Hint: is the time in years?", fix="= 5000 × 0.06 × 1.5", final="= $450",
    hook=Q3("Lost marks", "on a question", "you understood?"), cover=("Lost marks on", "a question you", "understood?"),
    heads=dict(problem=("You knew the method.", "So where did the marks go?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "$450 interest.")),
    script=[("Lost marks on a question you actually understood?", "hook", "hook"),
            ("Five thousand dollars, six percent, eighteen months.", "explain", "q", "$5,000 at 6% for 18 months."),
            ("You know the formula, so you write it out.", "explain", "w0"),
            ("And you get five thousand four hundred dollars.", "explain", "w2", "And you get $5,400."),
            ("More interest than you put in? Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the time in years?", "explain", "hint"),
            ("Eighteen months is one point five years.", "explain", "fix", "18 months is 1.5 years."),
            ("The real interest? Four hundred and fifty dollars!", "reveal", "final", "The real interest? $450!"),
            ("Caught while you're still writing.", "explain", "result")] + OFFER,
    hook_caption="Lost marks on a question you actually understood? 😩", hashtags="#finance #simpleinterest #businessstudies"),
 # problem: not knowing what will be on the test. subject: physics. Feature: Test Predictor, shown with the real screens in app/ (the app's own sample
 # predicted test: Year 11 Physics, Dynamics, 10 questions, 22 marks, 35 min; sections 6 + 10 + 6 = 22 marks).
 "physics-test-predictor": dict(kind="screens", tag="PHYSICS · TEST PREDICTOR", problem="not knowing what will be on the test", subject="physics",
    notice=("Year 11 Physics", "Module 2: Dynamics", ["In class, this Friday", "10 questions · 22 marks · 35 minutes", "Forces, Newton's laws, friction,", "momentum, energy and impulse"]),
    doubt="but which questions?",
    hook=Q3("Test on Friday.", "No idea", "what's on it?"), cover=("Test on Friday.", "No idea", "what's on it?"), cover_hand="Test: Friday", hook_marks="?",
    heads=dict(problem=("The notice gives the topic.", "Not the questions."), check=("Test Predictor builds", "a practice test to match."),
               struct=("Same sections.", "Same 35 minutes."), result=("Sit the test", "before the test.")),
    script=[("Test on Friday, and no idea what's on it?", "hook", "hook"),
            ("The notice says dynamics. Ten questions, twenty-two marks.", "explain", "q", "The notice says dynamics. 10 questions, 22 marks."),
            ("But which questions? Nobody tells you that.", "explain", "doubt"),
            ("Now give that notice to StudyCrest.", "explain", "scan"),
            ("Its Test Predictor builds a practice test to match.", "explain", "match"),
            ("Multiple choice, short answer, extended response.", "explain", "sections"),
            ("A timer gives you the same thirty-five minutes.", "explain", "timer", "A timer gives you the same 35 minutes."),
            ("Sit it with your pen, then get it marked.", "explain", "mark"),
            ("Now you've sat the test before the test!", "reveal", "result")] + OFFER,
    body="StudyCrest's Test Predictor writes a practice test from your test notice and a past paper: the same number of questions and marks, with new questions. Sit it against the timer, then get it marked.",
    hook_caption="Test on Friday, and no idea what's on it? 😬", hashtags="#physics #dynamics #practicetest"),
 # problem: not knowing why an answer is wrong. subject: chemistry. CaCO3: 40 + 12 + 3 x 16 = 100 g/mol; 0.25 x 100 = 25 g.
 # wrong: one oxygen counted, 40 + 12 + 16 = 68; 0.25 x 68 = 17 g.
 "chemistry-molar-mass": dict(tag="CHEMISTRY · MOLAR MASS", problem="not knowing why an answer is wrong", subject="chemistry",
    q="Find the mass of 0.25 mol of calcium carbonate, CaCO3. (Ca = 40, C = 12, O = 16)",
    lines=["m = n × M", "M = 40 + 12 + 16 = 68", "m = 0.25 × 68 = 17 g"], wrong=1,
    hint="Hint: how many oxygens are in CO3?", fix="M = 40 + 12 + 48 = 100", final="m = 0.25 × 100 = 25 g",
    hook=Q3("Wrong answer.", "And no idea", "why?"), cover=("Wrong answer.", "And no idea", "why?"),
    heads=dict(problem=("Your answer doesn't match.", "But which line is wrong?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "25 g, not 17 g.")),
    script=[("Got it wrong, and no idea why?", "hook", "hook"),
            ("A quarter of a mole of calcium carbonate.", "explain", "q", "0.25 mol of calcium carbonate."),
            ("Mass is moles times molar mass.", "explain", "w0"),
            ("And you get seventeen grams.", "explain", "w2", "And you get 17 grams."),
            ("The answer key says twenty-five. But why?", "explain", "doubt", "The answer key says 25. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, how many oxygens?", "explain", "hint"),
            ("Three oxygens make forty-eight, not sixteen.", "explain", "fix", "Three oxygens make 48, not 16."),
            ("The mass? Twenty-five grams!", "reveal", "final", "The mass? 25 grams!"),
            ("Now you know exactly where it went wrong.", "explain", "result")] + OFFER,
    hook_caption="Got it wrong, and no idea why? 🤔", hashtags="#chemistry #moles #chemistrystudent"),
 # problem: silly slips losing marks. subject: maths. Hypotenuse 13, side 5: x² = 13² − 5² = 144, x = 12 cm.
 # wrong: the squares added as if x were the hypotenuse, 13² + 5² = 194, x = 13.9 cm (longer than the hypotenuse).
 "maths-pythagoras": dict(tag="MATHS · PYTHAGORAS", problem="silly slips losing marks", subject="maths",
    q="A right-angled triangle has a hypotenuse of 13 cm and one side of 5 cm. Find the length of the other side, x.",
    lines=["a² + b² = c²", "x² = 13² + 5² = 194", "x ≈ 13.9 cm"], wrong=1,
    hint="Hint: which side is the hypotenuse?", fix="x² = 13² − 5² = 144", final="x = 12 cm",
    hook=Q3("One small slip.", "Whole answer", "gone?"), cover=("One small slip.", "Whole answer", "gone?"),
    heads=dict(problem=("You knew the rule.", "One slip took the marks."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "x = 12 cm.")),
    script=[("One small slip, and the whole answer is gone?", "hook", "hook"),
            ("A right triangle. Hypotenuse thirteen, one side five.", "explain", "q", "A right triangle. Hypotenuse 13, one side 5."),
            ("You know Pythagoras, so you write it out.", "explain", "w0"),
            ("You get thirteen point nine centimetres.", "explain", "w2", "You get 13.9 centimetres."),
            ("Longer than the hypotenuse? That can't be right.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, which side is the hypotenuse?", "explain", "hint"),
            ("Thirteen is the longest side, so you subtract.", "explain", "fix", "13 is the longest side, so you subtract."),
            ("The missing side? Twelve centimetres!", "reveal", "final", "The missing side? 12 centimetres!"),
            ("Caught while you're still writing.", "explain", "result")] + OFFER,
    hook_caption="One small slip, and the whole answer is gone? 😩", hashtags="#maths #pythagoras #mathshelp"),
 # problem: running out of practice questions. subject: physics. Feature: Practice Questions, shown with the real screen app/pq.png (your question ->
 # a practice question: same topic and skills, a new situation, new numbers, a different thing to work out), then the real line-by-line check (app/check.png).
 "physics-practice-questions": dict(kind="screens", screen="pq", tag="PHYSICS · PRACTICE QUESTIONS", problem="running out of practice questions", subject="physics",
    paper_tag="PAST PAPER", notice=("Year 11 Physics", "Kinematics: past paper", ["Question 1: done", "Question 2: done", "Question 3: done", "All 12 questions: done, twice"]),
    doubt="nothing left!",
    hook=Q3("Run out of", "practice", "questions?"), cover=("Run out of", "practice", "questions?"), cover_hand="Q12: done", hook_marks="?",
    heads=dict(problem=("Past paper: finished.", "Nothing left to practise."), check=("Practice Questions writes", "a new one from yours."),
               struct=("Same topic and skills.", "New situation, new numbers."), mark=("Then StudyCrest checks", "every line you write."), result=("Fresh questions", "to practise on.")),
    script=[("Run out of practice questions?", "hook", "hook"),
            ("You've done the whole past paper. Twice.", "explain", "q"),
            ("Every question's used up. Now what?", "explain", "doubt"),
            ("Now show one question to StudyCrest.", "explain", "scan"),
            ("Practice Questions writes you a new one.", "explain", "match"),
            ("Same topic. Same skills.", "explain", "sections"),
            ("But a new situation, and new numbers.", "explain", "timer"),
            ("Then every line of your working gets checked.", "explain", "mark"),
            ("Now you've got fresh questions to try!", "reveal", "result")] + OFFER,
    body="StudyCrest's Practice Questions takes a question you've already done and writes you a new one: the same topic and skills, with a new situation, new numbers and a different thing to work out. Then it checks every line of your working while you write.",
    hook_caption="Run out of practice questions? 😬", hashtags="#physics #kinematics #practicequestions"),
 # problem: not knowing why an answer is wrong. subject: nursing dosage. 0.25 mg = 250 micrograms; 250 / 125 = 2 tablets.
 # wrong: the units not matched, 0.25 / 125 = 0.002 tablets.
 "nursing-tablets": dict(tag="NURSING · TABLET DOSES", problem="not knowing why an answer is wrong", subject="nursing dosage",
    q="A patient is prescribed 0.25 mg of a medicine. The stock tablets are 125 micrograms each. How many tablets?",
    lines=["tablets = dose ÷ stock", "= 0.25 ÷ 125", "= 0.002 tablets"], wrong=1,
    hint="Hint: are both in the same unit?", fix="= 250 mcg ÷ 125 mcg", final="= 2 tablets",
    hook=Q3("Wrong answer.", "But which", "line?"), cover=("Wrong answer.", "But which", "line?"),
    heads=dict(problem=("Your answer doesn't match.", "But which line is wrong?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "2 tablets, not 0.002.")),
    script=[("Wrong answer, but which line is wrong?", "hook", "hook"),
            ("The dose is a quarter of a milligram.", "explain", "q", "The dose is 0.25 milligrams."),
            ("Each tablet is one hundred and twenty-five micrograms.", "explain", "w0", "Each tablet is 125 micrograms."),
            ("You divide, and get a tiny fraction.", "explain", "w2"),
            ("The answer key says two tablets. But why?", "explain", "doubt", "The answer key says 2 tablets. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, are the units the same?", "explain", "hint"),
            ("That dose is two hundred and fifty micrograms.", "explain", "fix", "That dose is 250 micrograms."),
            ("So the answer? Two tablets!", "reveal", "final", "So the answer? 2 tablets!"),
            ("Now you know exactly where it went wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, but which line is wrong? 🤔", hashtags="#nursing #nursingstudent #drugcalculations"),
 # problem: silly slips losing marks. subject: engineering. 12 kN = 12,000 N; area 40 x 20 = 800 mm2; 12000 / 800 = 15 N/mm2 = 15 MPa.
 # wrong: the force left in kilonewtons, 12 / 800 = 0.015.
 "engineering-stress": dict(tag="ENGINEERING · STRESS", problem="silly slips losing marks", subject="engineering",
    q="A 12 kN load pulls on a steel bar with a 40 mm × 20 mm cross-section. Find the stress in MPa.",
    lines=["stress = F ÷ A", "= 12 ÷ (40 × 20)", "= 0.015 MPa"], wrong=1,
    hint="Hint: is the force in newtons?", fix="= 12000 ÷ (40 × 20)", final="= 15 MPa",
    hook=Q3("Right method.", "Wrong answer.", "Again?"), cover=("Right method.", "Wrong answer.", "Again?"),
    heads=dict(problem=("You knew the formula.", "So why is it so small?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "15 MPa.")),
    script=[("Right method, wrong answer, again?", "hook", "hook"),
            ("A twelve kilonewton load on a steel bar.", "explain", "q", "A 12 kilonewton load on a steel bar."),
            ("Stress is force over area, so you divide.", "explain", "w0"),
            ("You get zero point zero one five megapascals.", "explain", "w2", "You get 0.015 megapascals."),
            ("That looks far too small. But why?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, check the units of force.", "explain", "hint"),
            ("Twelve kilonewtons is twelve thousand newtons.", "explain", "fix", "12 kilonewtons is 12,000 newtons."),
            ("The real stress? Fifteen megapascals!", "reveal", "final", "The real stress? 15 megapascals!"),
            ("Caught while you're still writing.", "explain", "result")] + OFFER,
    hook_caption="Right method, wrong answer, again? 😩", hashtags="#engineering #engineeringstudent #mechanics"),
 # problem: leaving study to the night before. subject: physics. Feature: Test Predictor, shown with the real screens in app/ (the app's own sample
 # predicted test: Year 11 Physics, Dynamics, 10 questions, 22 marks, 35 min; sections 6 + 10 + 6 = 22 marks). One night left: sit one practice test and get it marked.
 "physics-night-before": dict(kind="screens", tag="PHYSICS · NIGHT BEFORE", problem="leaving study to the night before", subject="physics",
    notice=("Year 11 Physics", "Module 2: Dynamics", ["In class, tomorrow morning", "10 questions · 22 marks · 35 minutes", "Forces, Newton's laws, friction,", "momentum, energy and impulse"]),
    doubt="where do I start?",
    hook=Q3("Test tomorrow.", "Haven't", "started?"), cover=("Test tomorrow.", "Haven't", "started?"), cover_hand="Test: tomorrow", hook_marks="?",
    heads=dict(problem=("The test is tomorrow.", "One night left."), check=("Test Predictor builds", "a practice test to match."),
               struct=("Same sections.", "Same 35 minutes."), result=("One night.", "One real practice run.")),
    script=[("Test tomorrow, and you haven't started?", "hook", "hook"),
            ("It's dynamics. Ten questions, twenty-two marks.", "explain", "q", "It's dynamics. 10 questions, 22 marks."),
            ("One night left. Where do you even start?", "explain", "doubt"),
            ("Start by giving that notice to StudyCrest.", "explain", "scan"),
            ("Its Test Predictor builds a practice test to match.", "explain", "match"),
            ("Multiple choice, short answer, extended response.", "explain", "sections"),
            ("A timer gives you the real thirty-five minutes.", "explain", "timer", "A timer gives you the real 35 minutes."),
            ("Sit it tonight, then get it marked.", "explain", "mark"),
            ("Now you know what to fix before tomorrow!", "reveal", "result")] + OFFER,
    body="Left it to the night before? StudyCrest's Test Predictor writes a practice test from your test notice and a past paper: the same number of questions and marks, with new questions. Sit it against the timer tonight, then get it marked so you can see what to fix.",
    hook_caption="Test tomorrow, and you haven't started? 😬", hashtags="#physics #dynamics #lastminutestudy"),
 # problem: not knowing why an answer is wrong. subject: accounting. Straight line: (50000 − 5000) / 5 = 9000 a year.
 # wrong: the residual value left out, 50000 / 5 = 10000 a year.
 "accounting-depreciation": dict(tag="ACCOUNTING · DEPRECIATION", problem="not knowing why an answer is wrong", subject="accounting",
    q="A machine costs $50,000, with a residual value of $5,000 and a useful life of 5 years. Find the annual straight-line depreciation.",
    lines=["(cost − residual) ÷ life", "= 50000 ÷ 5", "= $10,000 a year"], wrong=1,
    hint="Hint: what about the residual value?", fix="= (50000 − 5000) ÷ 5", final="= $9,000 a year",
    hook=Q3("Marked wrong.", "And nobody", "says why?"), cover=("Marked wrong.", "And nobody", "says why?"),
    heads=dict(problem=("Your answer was marked wrong.", "But which line is it?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "$9,000, not $10,000.")),
    script=[("Marked wrong, and nobody tells you why?", "hook", "hook"),
            ("The machine costs fifty thousand dollars, over five years.", "explain", "q", "The machine costs $50,000, over 5 years."),
            ("Straight-line depreciation, so you divide by five.", "explain", "w0", "Straight-line depreciation, so you divide by 5."),
            ("You get ten thousand dollars a year.", "explain", "w2", "You get $10,000 a year."),
            ("The answer key says nine thousand. But why?", "explain", "doubt", "The answer key says $9,000. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, what about the residual value?", "explain", "hint"),
            ("Take off the five thousand first, then divide.", "explain", "fix", "Take off the $5,000 first, then divide."),
            ("The real answer? Nine thousand dollars a year!", "reveal", "final", "The real answer? $9,000 a year!"),
            ("Now you know exactly where it went wrong.", "explain", "result")] + OFFER,
    hook_caption="Marked wrong, and nobody tells you why? 🤔", hashtags="#accounting #depreciation #accountingstudent"),
 # problem: silly slips losing marks. subject: economics. CPI 80 -> 84: rise 4; inflation = 4 / 80 = 5%.
 # wrong: the rise divided by the new index, 4 / 84 = 4.76% (written 4.8%).
 "economics-inflation": dict(tag="ECONOMICS · INFLATION", problem="silly slips losing marks", subject="economics",
    q="The consumer price index rises from 80 to 84 over one year. Find the annual inflation rate.",
    lines=["rise = 84 − 80 = 4", "rate = 4 ÷ 84", "= 4.8%"], wrong=1,
    hint="Hint: divide by which year's index?", fix="rate = 4 ÷ 80", final="= 5%",
    hook=Q3("Silly mistake.", "Marks gone.", "Again?"), cover=("Silly mistake.", "Marks gone.", "Again?"),
    heads=dict(problem=("You knew the method.", "One slip changed the answer."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "5%, not 4.8%.")),
    script=[("Another silly mistake, and the marks are gone?", "hook", "hook"),
            ("The price index climbs from eighty to eighty-four.", "explain", "q", "The price index climbs from 80 to 84."),
            ("That's a rise of four, so you divide.", "explain", "w0", "That's a rise of 4, so you divide."),
            ("You write four point eight percent.", "explain", "w2", "You write 4.8%."),
            ("Looks right. But is it?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the rise. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, which year goes underneath?", "explain", "hint"),
            ("Divide by the old index, eighty.", "explain", "fix", "Divide by the old index, 80."),
            ("The real answer? Exactly five percent!", "reveal", "final", "The real answer? Exactly 5%!"),
            ("Caught before you hand it in.", "explain", "result")] + OFFER,
    hook_caption="Another silly mistake, and the marks are gone? 😩", hashtags="#economics #inflation #economicsstudent"),
 # problem: leaving study to the night before. subject: law. Damages $80,000, plaintiff 25% contributorily negligent: reduced BY 25%, 80000 x 0.75 = $60,000.
 # wrong: 25% of the damages taken instead, 80000 x 0.25 = $20,000. Told as: revising late the night before, nobody to check the working, so the check does it now.
 "law-night-before": dict(tag="LAW · DAMAGES", problem="leaving study to the night before", subject="law",
    q="Damages are assessed at $80,000. The plaintiff is found 25% contributorily negligent. Calculate the award.",
    lines=["reduce damages by 25%", "= 80000 × 0.25", "= $20,000"], wrong=1,
    hint="Hint: reduced by 25%, or to 25%?", fix="= 80000 × 0.75", final="= $60,000",
    hook=Q3("Night before.", "Nobody to", "check it?"), cover=("Night before.", "Nobody to", "check it?"),
    heads=dict(problem=("Exam tomorrow. It's late.", "Who checks your working now?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "$60,000, not $20,000.")),
    script=[("Cramming the night before, with nobody to check it?", "hook", "hook"),
            ("Eighty thousand dollars in damages, cut by twenty-five percent.", "explain", "q", "$80,000 in damages, cut by 25%."),
            ("It's late, so you rush the working.", "explain", "w0"),
            ("And you get twenty thousand dollars.", "explain", "w2", "And you get $20,000."),
            ("Is that right? There's nobody to ask.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the rule. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, by a quarter, or to a quarter?", "explain", "hint"),
            ("Take a quarter off. That leaves seventy-five percent.", "explain", "fix", "Take a quarter off. That leaves 75%."),
            ("The real award? Sixty thousand dollars!", "reveal", "final", "The real award? $60,000!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Cramming the night before, with nobody to check your working? 😬", hashtags="#law #lawstudent #torts"),
 # problem: not knowing why an answer is wrong. subject: finance. Compound interest: 2000 x 1.05² = 2000 x 1.1025 = $2,205.
 # wrong: the two years multiplied instead of used as the power, 2000 x 1.05 x 2 = $4,200.
 "finance-compound": dict(tag="FINANCE · COMPOUND INTEREST", problem="not knowing why an answer is wrong", subject="finance",
    q="$2,000 is invested at 5% p.a., compounded annually, for 2 years. Find the final amount.",
    lines=["A = P × (1 + r)²", "= 2000 × 1.05 × 2", "= $4,200"], wrong=1,
    hint="Hint: squared, or times 2?", fix="= 2000 × 1.05²", final="= $2,205",
    hook=Q3("Answer key", "says no.", "But why?"), cover=("Answer key", "says no.", "But why?"),
    heads=dict(problem=("Your answer doesn't match.", "But which line is wrong?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "$2,205, not $4,200.")),
    script=[("The answer key says no, and you can't see why?", "hook", "hook"),
            ("Two thousand dollars at five percent, for two years.", "explain", "q", "$2,000 at 5%, for 2 years."),
            ("It's compound interest, so you write the formula.", "explain", "w0"),
            ("And you get four thousand two hundred dollars.", "explain", "w2", "And you get $4,200."),
            ("The answer key says a lot less. But why?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, squared, or times two?", "explain", "hint"),
            ("Two years is a power, not a times.", "explain", "fix"),
            ("The real amount? Two thousand two hundred and five dollars!", "reveal", "final", "The real amount? $2,205!"),
            ("Now you know exactly where it went wrong.", "explain", "result")] + OFFER,
    hook_caption="The answer key says no, and you can't see why? 🤔", hashtags="#finance #compoundinterest #businessstudies"),
 # problem: silly slips losing marks. subject: maths. Discriminant of 2x² − 3x − 5 = 0: a = 2, b = −3, c = −5, so b² − 4ac = 9 − 4(2)(−5) = 9 + 40 = 49.
 # wrong: the minus sign on c dropped, 9 − 40 = −31 (which would mean no real solutions; 49 means two: x = 2.5 and x = −1).
 "maths-discriminant": dict(tag="MATHS · QUADRATICS", problem="silly slips losing marks", subject="maths",
    q="Find the discriminant of 2x² − 3x − 5 = 0. How many real solutions does it have?",
    lines=["b² − 4ac, with c = −5", "= 9 − 40", "= −31, no solutions"], wrong=1,
    hint="Hint: minus times a minus?", fix="= 9 + 40", final="= 49, two solutions",
    hook=Q3("One tiny", "minus sign.", "Marks gone?"), cover=("One tiny", "minus sign.", "Marks gone?"),
    heads=dict(problem=("You knew the formula.", "One sign changed everything."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "49, two solutions.")),
    script=[("Lost marks to one tiny minus sign?", "hook", "hook"),
            ("Find the discriminant of this quadratic.", "explain", "q"),
            ("You know the formula, so you write it down.", "explain", "w0"),
            ("Your answer comes out as negative thirty-one.", "explain", "w2", "Your answer comes out as −31."),
            ("No solutions at all? Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("Here's the hint: minus times a minus?", "explain", "hint"),
            ("Two minuses make a plus. Add the forty.", "explain", "fix", "Two minuses make a plus. Add the 40."),
            ("The real answer? Forty-nine!", "reveal", "final", "The real answer? 49!"),
            ("Two real solutions, caught before you hand it in.", "explain", "result")] + OFFER,
    hook_caption="Lost marks to one tiny minus sign? 😩", hashtags="#maths #quadratics #mathsstudent"),
 # problem: leaving study to the night before. subject: chemistry. n = c x V: 250 mL = 0.250 L, so 0.40 x 0.250 = 0.10 mol.
 # wrong: the volume left in millilitres, 0.40 x 250 = 100 mol. Told as: only started tonight, racing through, so the check catches the slip now.
 "chemistry-night-before": dict(tag="CHEMISTRY · CONCENTRATION", problem="leaving study to the night before", subject="chemistry",
    q="A beaker holds 250 mL of 0.40 mol/L sodium chloride solution. How many moles of NaCl does it contain?",
    lines=["n = c × V", "= 0.40 × 250", "= 100 mol"], wrong=1,
    hint="Hint: is the volume in litres?", fix="= 0.40 × 0.250", final="= 0.10 mol",
    hook=Q3("Exam tomorrow.", "Only started", "tonight?"), cover=("Exam tomorrow.", "Only started", "tonight?"),
    heads=dict(problem=("One night to revise.", "No time for slips."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "0.1 mol, not 100.")),
    script=[("Exam tomorrow, and you only started tonight?", "hook", "hook"),
            ("Find the moles in two hundred and fifty millilitres.", "explain", "q", "Find the moles in 250 mL."),
            ("No time to waste, so you race through it.", "explain", "w0"),
            ("And you get one hundred moles.", "explain", "w2", "And you get 100 moles."),
            ("In one small beaker? That can't be right.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the volume in litres?", "explain", "hint"),
            ("That's zero point two five litres.", "explain", "fix", "That's 0.25 litres."),
            ("The real answer? Zero point one moles!", "reveal", "final", "The real answer? 0.1 moles!"),
            ("You caught it tonight, with time to spare.", "explain", "result")] + OFFER,
    hook_caption="Exam tomorrow, and you only started tonight? 😬", hashtags="#chemistry #moles #lastminutestudy"),
 # problem: not knowing why an answer is wrong. subject: physics. KE = 0.5 x m x v²: 72 km/h = 72 / 3.6 = 20 m/s, so 0.5 x 1200 x 20² = 240,000 J.
 # wrong: the speed left in km/h, 0.5 x 1200 x 72² = 3,110,400 J (about thirteen times too big).
 "physics-kinetic-energy": dict(tag="PHYSICS · KINETIC ENERGY", problem="not knowing why an answer is wrong", subject="physics",
    q="A 1,200 kg car travels at 72 km/h. Find its kinetic energy.",
    lines=["KE = 0.5 × m × v²", "= 0.5 × 1200 × 72²", "= 3,110,400 J"], wrong=1,
    hint="Hint: is the speed in m/s?", fix="= 0.5 × 1200 × 20²", final="= 240,000 J",
    hook=Q3("Answer's", "miles off.", "But why?"), cover=("Answer's", "miles off.", "But why?"),
    heads=dict(problem=("Your answer is far too big.", "But which line is wrong?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "240,000 J, not 3 million.")),
    script=[("Your answer is miles off, and you can't see why?", "hook", "hook"),
            ("A car at seventy-two kilometres an hour.", "explain", "q", "A car at 72 km/h."),
            ("You know the energy formula, so you write it.", "explain", "w0"),
            ("You get over three million joules.", "explain", "w2", "You get over 3 million joules."),
            ("The answer key says far less. But why?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the speed in metres per second?", "explain", "hint"),
            ("Seventy-two kilometres an hour is twenty metres per second.", "explain", "fix", "72 km/h is 20 m/s."),
            ("The real energy? Two hundred and forty thousand joules!", "reveal", "final", "The real energy? 240,000 joules!"),
            ("Now you know exactly where it went wrong.", "explain", "result")] + OFFER,
    hook_caption="Your answer is miles off, and you can't see why? 🤔", hashtags="#physics #kineticenergy #physicsstudent"),
 # problem: silly slips losing marks. subject: nursing dosage. Drip rate = volume x drop factor / time in minutes:
 # 1000 x 15 = 15,000 drops; 10 h = 600 min; 15,000 / 600 = 25 drops/min. wrong: the time left in hours, 15,000 / 10 = 1,500 (= 25 drops a second).
 "nursing-drip-rate": dict(tag="NURSING · DRIP RATES", problem="silly slips losing marks", subject="nursing dosage",
    q="1,000 mL of saline is to run over 10 hours. The giving set delivers 15 drops per mL. Find the drip rate in drops per minute.",
    lines=["rate = volume × drops per mL ÷ time", "= 1000 × 15 ÷ 10", "= 1500 drops/min"], wrong=1,
    hint="Hint: is the time in minutes?", fix="= 1000 × 15 ÷ 600", final="= 25 drops/min",
    hook=Q3("Knew the formula.", "Still lost", "the marks?"), cover=("Knew the formula.", "Still lost", "the marks?"),
    heads=dict(problem=("You knew the formula.", "So why is it so fast?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right rate:", "25 drops a minute.")),
    script=[("You knew the formula, and still lost the marks?", "hook", "hook"),
            ("A one litre drip, over ten hours.", "explain", "q", "A 1 litre drip, over 10 hours."),
            ("Volume times drop factor, divided by time.", "explain", "w0"),
            ("You get fifteen hundred drops a minute.", "explain", "w2", "You get 1,500 drops a minute."),
            ("Twenty-five drops a second? That can't be right.", "explain", "doubt", "25 drops a second? That can't be right."),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the time in minutes?", "explain", "hint"),
            ("Ten hours is six hundred minutes.", "explain", "fix", "10 hours is 600 minutes."),
            ("The real rate? Twenty-five drops a minute!", "reveal", "final", "The real rate? 25 drops a minute!"),
            ("One slip, caught before it cost you marks.", "explain", "result")] + OFFER,
    hook_caption="You knew the formula, and still lost the marks? 😩", hashtags="#nursing #nursingstudent #driprate"),
 # problem: leaving study to the night before. subject: engineering. Ohm's law V = I x R: 20 mA = 0.020 A, so 0.020 x 4700 = 94 V.
 # wrong: the current left in milliamps, 20 x 4700 = 94,000 V (a thousand times too big).
 "engineering-night-before": dict(tag="ENGINEERING · OHM'S LAW", problem="leaving study to the night before", subject="engineering",
    q="A 4,700 ohm resistor carries a current of 20 mA. Find the voltage across it.",
    lines=["V = I × R", "= 20 × 4700", "= 94,000 V"], wrong=1,
    hint="Hint: is the current in amps?", fix="= 0.020 × 4700", final="= 94 V",
    hook=Q3("It's midnight.", "Exam at nine.", "Still slipping?"), cover=("It's midnight.", "Exam at nine.", "Still slipping?"),
    heads=dict(problem=("It's late. You're tired.", "That's when slips happen."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "94 V, not 94,000.")),
    script=[("Midnight before the exam, and still making slips?", "hook", "hook"),
            ("Twenty milliamps through a resistor. Find the voltage.", "explain", "q", "20 milliamps through a resistor. Find the voltage."),
            ("You're tired, so you rush the working.", "explain", "w0"),
            ("And you get ninety-four thousand volts.", "explain", "w2", "And you get 94,000 volts."),
            ("On one tiny resistor? That can't be right.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the current in amps?", "explain", "hint"),
            ("Twenty milliamps is zero point zero two amps.", "explain", "fix", "20 milliamps is 0.02 amps."),
            ("The real answer? Ninety-four volts!", "reveal", "final", "The real answer? 94 volts!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Midnight before the exam, and still making slips? 😬", hashtags="#engineering #engineeringstudent #ohmslaw"),
 # problem: not knowing why an answer is wrong. subject: economics. GDP per person: $1.5 trillion = 1,500,000 million, so 1,500,000 ÷ 25 = $60,000.
 # wrong: a trillion taken as a thousand million, 1,500 million ÷ 25 million = $60 (a thousand times too small).
 "economics-gdp-per-person": dict(tag="ECONOMICS · GDP PER PERSON", problem="not knowing why an answer is wrong", subject="economics",
    q="A country's GDP is $1.5 trillion and its population is 25 million. Find the GDP per person.",
    lines=["GDP per person = GDP ÷ population", "= 1,500 million ÷ 25 million", "= $60"], wrong=1,
    hint="Hint: how big is a trillion?", fix="= 1,500,000 million ÷ 25 million", final="= $60,000",
    hook=Q3("Wrong answer.", "Which line", "did it?"), cover=("Wrong answer.", "Which line", "did it?"),
    heads=dict(problem=("The answer looks wrong.", "But which line is it?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "$60,000, not $60.")),
    script=[("Wrong answer, and no idea which line did it?", "hook", "hook"),
            ("One point five trillion dollars, twenty-five million people.", "explain", "q", "$1.5 trillion, 25 million people."),
            ("GDP per person, so you divide.", "explain", "w0"),
            ("And you get sixty dollars each.", "explain", "w2", "And you get $60 each."),
            ("Sixty dollars a year? That can't be right.", "explain", "doubt", "$60 a year? That can't be right."),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, how big is a trillion?", "explain", "hint"),
            ("A trillion is a million million.", "explain", "fix"),
            ("The real answer? Sixty thousand dollars each!", "reveal", "final", "The real answer? $60,000 each!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, and no idea which line did it? 🤔", hashtags="#economics #gdp #economicsstudent"),
 # problem: silly slips losing marks. subject: accounting. Selling price = cost x (1 + markup): 40% = 0.40, so 80 x 1.40 = $112.
 # wrong: the percentage used as a whole number, 80 x (1 + 40) = 80 x 41 = $3,280 for an $80 jacket.
 "accounting-markup": dict(tag="ACCOUNTING · MARKUP", problem="silly slips losing marks", subject="accounting",
    q="A shop buys a jacket for $80 and adds a 40% markup on cost. Find the selling price.",
    lines=["price = cost × (1 + markup)", "= 80 × (1 + 40)", "= $3,280"], wrong=1,
    hint="Hint: what is 40% as a decimal?", fix="= 80 × (1 + 0.40)", final="= $112",
    hook=Q3("One decimal point.", "All the marks", "gone?"), cover=("One decimal point.", "All the marks", "gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so high?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right price:", "$112, not $3,280.")),
    script=[("One missing decimal point, and the marks are gone?", "hook", "hook"),
            ("An eighty dollar jacket, with a forty percent markup.", "explain", "q", "An $80 jacket, with a 40% markup."),
            ("Cost times one plus the markup.", "explain", "w0"),
            ("And you get three thousand two hundred and eighty dollars.", "explain", "w2", "And you get $3,280."),
            ("For one jacket? That can't be right.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, what's forty percent as a decimal?", "explain", "hint", "The hint says, what's 40% as a decimal?"),
            ("Forty percent is zero point four, not forty.", "explain", "fix", "40% is 0.4, not 40."),
            ("The real price? One hundred and twelve dollars!", "reveal", "final", "The real price? $112!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One missing decimal point, and the marks are gone? 😩", hashtags="#accounting #accountingstudent #markup"),
 # problem: leaving study to the night before. subject: maths. Volume of a tank: 80 cm = 0.8 m, so 2 x 1.5 x 0.8 = 2.4 cubic metres.
 # wrong: the depth left in centimetres, 2 x 1.5 x 80 = 240 cubic metres (a hundred times too big).
 "maths-night-before": dict(tag="MATHS · VOLUME", problem="leaving study to the night before", subject="maths",
    q="A water tank is 2 m long, 1.5 m wide and 80 cm deep. Find its volume in cubic metres.",
    lines=["V = length × width × depth", "= 2 × 1.5 × 80", "= 240 m³"], wrong=1,
    hint="Hint: is the depth in metres?", fix="= 2 × 1.5 × 0.8", final="= 2.4 m³",
    hook=Q3("Exam in", "the morning.", "Answer looks off?"), cover=("Exam in", "the morning.", "Answer looks off?"),
    heads=dict(problem=("One night left. You're rushing.", "That's when slips happen."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "2.4 m³, not 240.")),
    script=[("Exam in the morning, and your answer looks off?", "hook", "hook"),
            ("A tank two metres long, eighty centimetres deep.", "explain", "q", "A tank 2 metres long, 80 centimetres deep."),
            ("One night left, so you rush it.", "explain", "w0"),
            ("And you get two hundred and forty cubic metres.", "explain", "w2", "And you get 240 cubic metres."),
            ("That would fill a swimming pool. Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the depth in metres?", "explain", "hint"),
            ("Eighty centimetres is zero point eight metres.", "explain", "fix", "80 centimetres is 0.8 metres."),
            ("The real answer? Two point four cubic metres!", "reveal", "final", "The real answer? 2.4 cubic metres!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Exam in the morning, and your answer looks off? 😬", hashtags="#maths #volume #mathsstudent"),
 # problem: not knowing why an answer is wrong. subject: chemistry. Percentage yield = actual ÷ theoretical × 100: 10.0 ÷ 12.5 × 100 = 80%.
 # wrong: the two masses the wrong way round, 12.5 ÷ 10.0 × 100 = 125% (a yield above 100% cannot happen).
 "chemistry-percent-yield": dict(tag="CHEMISTRY · PERCENTAGE YIELD", problem="not knowing why an answer is wrong", subject="chemistry",
    q="The theoretical yield of a reaction is 12.5 g. A student collects 10.0 g of product. Find the percentage yield.",
    lines=["% yield = actual ÷ theoretical × 100", "= 12.5 ÷ 10.0 × 100", "= 125%"], wrong=1,
    hint="Hint: which mass is the actual yield?", fix="= 10.0 ÷ 12.5 × 100", final="= 80%",
    hook=Q3("Wrong answer.", "But you can't", "see why?"), cover=("Wrong answer.", "But you can't", "see why?"),
    heads=dict(problem=("The answer can't be right.", "But where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "80%, not 125%.")),
    script=[("Wrong answer, but you can't see why?", "hook", "hook"),
            ("You could make twelve point five grams. You got ten.", "explain", "q", "You could make 12.5 grams. You got 10."),
            ("Percentage yield, so you divide.", "explain", "w0"),
            ("And you get one hundred and twenty-five percent.", "explain", "w2", "And you get 125%."),
            ("More than a hundred percent? That can't happen.", "explain", "doubt", "More than 100%? That can't happen."),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, which one is the actual yield?", "explain", "hint"),
            ("The ten grams you collected goes on top.", "explain", "fix", "The 10 grams you collected goes on top."),
            ("The real answer? Eighty percent!", "reveal", "final", "The real answer? 80%!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, but you can't see why? 🤔", hashtags="#chemistry #percentageyield #chemistrystudent"),
 # problem: silly slips losing marks. subject: physics. Pressure = force ÷ area: 300 cm² = 300 ÷ 10,000 = 0.03 m², so 600 ÷ 0.03 = 20,000 Pa.
 # wrong: the area left in square centimetres, 600 ÷ 300 = 2 Pa (ten thousand times too small).
 "physics-pressure": dict(tag="PHYSICS · PRESSURE", problem="silly slips losing marks", subject="physics",
    q="A student weighing 600 N stands on the floor. Their shoes cover an area of 300 cm². Find the pressure on the floor in pascals.",
    lines=["P = F ÷ A", "= 600 ÷ 300", "= 2 Pa"], wrong=1,
    hint="Hint: is the area in square metres?", fix="= 600 ÷ 0.03", final="= 20,000 Pa",
    hook=Q3("Forgot to", "convert.", "Marks gone?"), cover=("Forgot to", "convert.", "Marks gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so tiny?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "20,000 Pa, not 2.")),
    script=[("Forgot to convert, and the marks are gone?", "hook", "hook"),
            ("Six hundred newtons, on three hundred square centimetres.", "explain", "q", "600 newtons, on 300 square centimetres."),
            ("Pressure is force over area, so you divide.", "explain", "w0"),
            ("And you get two pascals.", "explain", "w2", "And you get 2 pascals."),
            ("Only two? From a whole person?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the area in square metres?", "explain", "hint"),
            ("In square metres, that's zero point zero three.", "explain", "fix", "In square metres, that's 0.03."),
            ("The real answer? Twenty thousand pascals!", "reveal", "final", "The real answer? 20,000 pascals!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="Forgot to convert, and the marks are gone? 😩", hashtags="#physics #pressure #physicsstudent"),
 # ── StudyCrest Business (@studycrestbusiness): keys start with "biz-", script ends with OFFER_BIZ, biz=True ──
 # problem: a ratio worked upside down. subject: economics. Price 20 -> 25 = +25%; quantity 400 -> 320 = -20%.
 # wrong: 25 / -20 = -1.25 (reads as elastic); right: -20 / 25 = -0.8 (inelastic).
 "nursing-night-before": dict(tag="NURSING · IV FLUIDS", problem="leaving study to the night before", subject="nursing",
    q="A patient is prescribed 1.5 L of saline over 12 hours. Find the pump rate in mL per hour.",
    lines=["rate = volume ÷ time", "= 1.5 ÷ 12", "= 0.125 mL/h"], wrong=1,
    hint="Hint: is the volume in mL?", fix="= 1500 ÷ 12", final="= 125 mL/h",
    hook=Q3("Dosage test", "tomorrow.", "Still cramming?"), cover=("Dosage test", "tomorrow.", "Still cramming?"),
    heads=dict(problem=("It's late. You're rushing.", "That's when slips happen."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "125 mL/h, not 0.125.")),
    script=[("Dosage test tomorrow, and you're still cramming?", "hook", "hook"),
            ("One point five litres of saline, over twelve hours.", "explain", "q", "1.5 litres of saline, over 12 hours."),
            ("It's late, so you rush the working.", "explain", "w0"),
            ("And you get zero point one two five.", "explain", "w2", "And you get 0.125."),
            ("That's almost nothing at all. Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the volume in millilitres?", "explain", "hint"),
            ("One point five litres is fifteen hundred millilitres.", "explain", "fix", "1.5 litres is 1,500 millilitres."),
            ("The real rate? One hundred and twenty-five millilitres an hour!", "reveal", "final", "The real rate? 125 millilitres an hour!"),
            ("You caught it tonight, before the test.", "explain", "result")] + OFFER,
    hook_caption="Dosage test tomorrow, and you're still cramming? 😬", hashtags="#nursing #nursingstudent #dosagecalculations"),
 # problem: not knowing why an answer is wrong. subject: engineering. Power = work ÷ time: 2 minutes = 120 s, so 60,000 ÷ 120 = 500 W.
 # wrong: the time left in minutes, 60,000 ÷ 2 = 30,000 W (sixty times too big); the answer key disagrees and the hint asks about seconds.
 "engineering-power": dict(tag="ENGINEERING · POWER", problem="not knowing why an answer is wrong", subject="engineering",
    q="A motor does 60,000 J of work in 2 minutes. Find its power in watts.",
    lines=["P = W ÷ t", "= 60,000 ÷ 2", "= 30,000 W"], wrong=1,
    hint="Hint: is the time in seconds?", fix="= 60,000 ÷ 120", final="= 500 W",
    hook=Q3("Marked wrong.", "Can't find", "the mistake?"), cover=("Marked wrong.", "Can't find", "the mistake?"),
    heads=dict(problem=("The answer key says 500 W.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "500 W, not 30,000.")),
    script=[("Marked wrong, and you can't find the mistake?", "hook", "hook"),
            ("Sixty thousand joules of work, in two minutes.", "explain", "q", "60,000 joules of work, in 2 minutes."),
            ("You know the formula, so you divide.", "explain", "w0"),
            ("And you get thirty thousand watts.", "explain", "w2", "And you get 30,000 watts."),
            ("The answer key says five hundred. But why?", "explain", "doubt", "The answer key says 500. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the time in seconds?", "explain", "hint"),
            ("Two minutes is one hundred and twenty seconds.", "explain", "fix", "2 minutes is 120 seconds."),
            ("The real power? Five hundred watts!", "reveal", "final", "The real power? 500 watts!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="Marked wrong, and you can't find the mistake? 🤔", hashtags="#engineering #engineeringstudent #power"),
 # problem: silly slips losing marks. subject: finance. Dividend yield = dividend ÷ price × 100: 50 cents = $0.50, so 0.50 ÷ 20 × 100 = 2.5%.
 # wrong: the dividend left in cents, 50 ÷ 20 × 100 = 250% (a hundred times too big: more than the share costs, every year).
 "finance-dividend-yield": dict(tag="FINANCE · DIVIDEND YIELD", problem="silly slips losing marks", subject="finance",
    q="A share costs $20 and pays a dividend of 50 cents a year. Find the dividend yield as a percentage.",
    lines=["yield = dividend ÷ price × 100", "= 50 ÷ 20 × 100", "= 250%"], wrong=1,
    hint="Hint: is the dividend in dollars?", fix="= 0.50 ÷ 20 × 100", final="= 2.5%",
    hook=Q3("One tiny slip.", "All the marks", "gone?"), cover=("One tiny slip.", "All the marks", "gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so huge?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "2.5%, not 250%.")),
    script=[("One tiny slip, and all the marks are gone?", "hook", "hook"),
            ("A twenty dollar share pays fifty cents a year.", "explain", "q", "A $20 share pays 50 cents a year."),
            ("Yield is dividend over price, so you divide.", "explain", "w0"),
            ("And you get two hundred and fifty percent.", "explain", "w2", "And you get 250%."),
            ("More than the share is worth? No way.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the dividend in dollars?", "explain", "hint"),
            ("Fifty cents is zero point five dollars.", "explain", "fix", "50 cents is 0.5 dollars."),
            ("The real yield? Two point five percent!", "reveal", "final", "The real yield? 2.5%!"),
            ("You caught it before it cost you marks.", "explain", "result")] + OFFER,
    hook_caption="One tiny slip, and all the marks are gone? 😩", hashtags="#finance #financestudent #dividends"),
 # problem: not knowing why an answer is wrong. subject: maths. Distance = speed × time: 20 minutes = 20/60 of an hour, so 90 × 20/60 = 30 km.
 # wrong: the time left in minutes, 90 × 20 = 1,800 km (sixty times too far: twenty hours of travel, not twenty minutes).
 "maths-distance-minutes": dict(tag="MATHS · SPEED AND DISTANCE", problem="not knowing why an answer is wrong", subject="maths",
    q="A train travels at 90 km/h for 20 minutes. How far does it go, in kilometres?",
    lines=["d = speed × time", "= 90 × 20", "= 1,800 km"], wrong=1,
    hint="Hint: is the time in hours?", fix="= 90 × 20/60", final="= 30 km",
    hook=Q3("Wrong answer.", "No idea", "why?"), cover=("Wrong answer.", "No idea", "why?"),
    heads=dict(problem=("The answer key says 30 km.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "30 km, not 1,800.")),
    script=[("Wrong answer, and no idea why?", "hook", "hook"),
            ("A train does ninety kilometres an hour, for twenty minutes.", "explain", "q", "A train does 90 km/h, for 20 minutes."),
            ("Distance is speed times time, so you multiply.", "explain", "w0"),
            ("And you get one thousand eight hundred kilometres.", "explain", "w2", "And you get 1,800 kilometres."),
            ("The answer key says thirty. But why?", "explain", "doubt", "The answer key says 30. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the time in hours?", "explain", "hint"),
            ("Twenty minutes is a third of an hour.", "explain", "fix"),
            ("The real distance? Thirty kilometres!", "reveal", "final", "The real distance? 30 kilometres!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, and no idea why? 🤔", hashtags="#maths #mathsstudent #speeddistancetime"),
 "biz-econ-elasticity": dict(biz=True, tag="ECONOMICS · ELASTICITY", problem="a ratio worked upside down", subject="economics",
    q="Price rises from $20 to $25 and quantity demanded falls from 400 to 320. Find the price elasticity of demand.",
    lines=["Q: −20%    P: +25%", "PED = 25% ÷ −20%", "= −1.25, elastic"], wrong=1,
    hint="Hint: which change goes on top?", fix="PED = −20% ÷ 25%", final="= −0.8, inelastic",
    hook=Q3("Elasticity", "answer", "upside down?"), cover=("Elasticity", "answer", "upside down?"),
    heads=dict(problem=("You knew the formula.", "So why is it wrong?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "−0.8, inelastic.")),
    script=[("Was your elasticity answer upside down?", "hook", "hook"),
            ("Price jumps from twenty dollars to twenty-five.", "explain", "q", "Price jumps from $20 to $25."),
            ("Demand drops twenty percent, so you divide.", "explain", "w0", "Demand drops 20%, so you divide."),
            ("That gives you minus one point two five.", "explain", "w2", "That gives you −1.25."),
            ("So it's elastic? But demand moved less than price!", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one gets a tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, which goes on top?", "explain", "hint"),
            ("Quantity goes on top, price underneath.", "explain", "fix"),
            ("The real answer? Negative zero point eight!", "reveal", "final", "The real answer? −0.8!"),
            ("Caught while you're still writing.", "explain", "result")] + OFFER_BIZ,
    hook_caption="Was your elasticity answer upside down? 🙃", hashtags="#economics #elasticity #economicsstudent #businessstudent"),
 # problem: leaving study to the night before. subject: accounting. Break-even units = fixed costs ÷ contribution per unit:
 # contribution = 50 − 30 = $20, so 12,000 ÷ 20 = 600 units. wrong: the $50 selling price used as the contribution, 12,000 ÷ 50 = 240 units.
 "accounting-night-before": dict(tag="ACCOUNTING · BREAK-EVEN", problem="leaving study to the night before", subject="accounting",
    q="Fixed costs are $12,000. Each unit sells for $50 and costs $30 to make. Find the break-even point in units.",
    lines=["units = fixed costs ÷ contribution", "= 12000 ÷ 50", "= 240 units"], wrong=1,
    hint="Hint: is $50 the contribution per unit?", fix="= 12000 ÷ 20", final="= 600 units",
    hook=Q3("Accounting exam", "tomorrow.", "Just started?"), cover=("Accounting exam", "tomorrow.", "Just started?"),
    heads=dict(problem=("It's late. You're racing.", "That's when slips happen."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "600 units, not 240.")),
    script=[("Big accounting exam tomorrow, and you just started?", "hook", "hook", "Accounting exam tomorrow, and you just started?"),
            ("Fixed costs, twelve thousand dollars. Find the break-even point.", "explain", "q", "Fixed costs, $12,000. Find the break-even point."),
            ("It's late, so you race through it.", "explain", "w0"),
            ("And you get two hundred and forty units.", "explain", "w2", "And you get 240 units."),
            ("That feels too low. Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is fifty dollars the contribution?", "explain", "hint", "The hint asks, is $50 the contribution?"),
            ("Each unit costs thirty, so it's only twenty.", "explain", "fix", "Each unit costs $30, so it's only $20."),
            ("The real break-even? Six hundred units!", "reveal", "final", "The real break-even? 600 units!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Accounting exam tomorrow, and you just started? 😬", hashtags="#accounting #accountingstudent #breakeven"),
 # problem: silly slips losing marks. subject: chemistry. Charles's law needs kelvin: 6.0 × 127 ÷ 27 = 28.2 L (wrong, Celsius); 27 + 273 = 300 K, 127 + 273 = 400 K, 6.0 × 400 ÷ 300 = 8.0 L.
 "chemistry-gas-kelvin": dict(tag="CHEMISTRY · GAS LAWS", problem="silly slips losing marks", subject="chemistry",
    q="A gas fills 6.0 L at 27 °C. It is heated to 127 °C at constant pressure. Find its new volume.",
    lines=["V2 = V1 × T2 ÷ T1", "= 6.0 × 127 ÷ 27", "= 28.2 L"], wrong=1,
    hint="Hint: are the temperatures in kelvin?", fix="= 6.0 × 400 ÷ 300", final="= 8.0 L",
    hook=Q3("Right formula.", "Wrong units.", "Marks gone?"), cover=("Right formula.", "Wrong units.", "Marks gone?"),
    heads=dict(problem=("The formula was right.", "So why is it so big?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "8 L, not 28.2 L.")),
    script=[("Right formula, wrong units, and the marks are gone?", "hook", "hook"),
            ("Six litres of gas gets heated up.", "explain", "q", "6 litres of gas gets heated up."),
            ("Volume follows temperature, so you plug them in.", "explain", "w0"),
            ("And you get about twenty-eight litres.", "explain", "w2", "And you get about 28 litres."),
            ("Nearly five times bigger? That can't be right.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the temperature in kelvin?", "explain", "hint"),
            ("Add two hundred and seventy-three to both.", "explain", "fix", "Add 273 to both."),
            ("The real volume? Eight litres!", "reveal", "final", "The real volume? 8 litres!"),
            ("You caught it before it cost you marks.", "explain", "result")] + OFFER,
    hook_caption="Right formula, wrong units, and the marks are gone? 😩", hashtags="#chemistry #chemistrystudent #gaslaws"),
 # problem: leaving study to the night before. subject: physics. Wavelength = speed ÷ frequency needs hertz: 340 ÷ 2 = 170 m (wrong, kHz); 2 kHz = 2000 Hz, 340 ÷ 2000 = 0.17 m = 17 cm.
 "physics-wave-night-before": dict(tag="PHYSICS · WAVES", problem="leaving study to the night before", subject="physics",
    q="A speaker plays a 2 kHz note. Sound travels at 340 m/s. Find the wavelength of the note.",
    lines=["wavelength = speed ÷ frequency", "= 340 ÷ 2", "= 170 m"], wrong=1,
    hint="Hint: is the frequency in hertz?", fix="= 340 ÷ 2000", final="= 0.17 m",
    hook=Q3("Physics exam", "tomorrow.", "Just started?"), cover=("Physics exam", "tomorrow.", "Just started?"),
    heads=dict(problem=("One night left.", "You're rushing it."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "0.17 m, not 170 m.")),
    script=[("Physics exam tomorrow, and you only just started?", "hook", "hook"),
            ("Sound from a speaker. Find its wavelength.", "explain", "q"),
            ("It's late, so you race through it.", "explain", "w0"),
            ("And you get one hundred and seventy metres.", "explain", "w2", "And you get 170 metres."),
            ("That's longer than a football field!", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, check the frequency units.", "explain", "hint"),
            ("Two kilohertz means two thousand hertz.", "explain", "fix", "2 kHz means 2,000 hertz."),
            ("The real wavelength? Seventeen centimetres!", "reveal", "final", "The real wavelength? 17 centimetres!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Physics exam tomorrow, and you only just started? 😬", hashtags="#physics #physicsstudent #waves"),
 # problem: not knowing why an answer is wrong. subject: nursing dosage. Dose = mg per kg × weight in kg: 3,500 g = 3.5 kg, so 10 × 3.5 = 35 mg.
 # wrong: the weight left in grams, 10 × 3,500 = 35,000 mg (a thousand times too big); the answer key disagrees and the hint asks about kilograms.
 "nursing-weight-grams": dict(tag="NURSING · DOSE BY WEIGHT", problem="not knowing why an answer is wrong", subject="nursing dosage",
    q="A newborn weighs 3,500 g. The order is 10 mg of a medicine per kg. Find the dose in mg.",
    lines=["dose = mg per kg × weight", "= 10 × 3,500", "= 35,000 mg"], wrong=1,
    hint="Hint: is the weight in kg?", fix="= 10 × 3.5", final="= 35 mg",
    hook=Q3("Wrong answer.", "Can't see", "why?"), cover=("Wrong answer.", "Can't see", "why?"),
    heads=dict(problem=("The answer key says 35 mg.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "35 mg, not 35,000.")),
    script=[("Wrong answer, and you can't see why?", "hook", "hook"),
            ("A newborn weighs three thousand five hundred grams.", "explain", "q", "A newborn weighs 3,500 grams."),
            ("The order is ten milligrams per kilogram.", "explain", "w0", "The order is 10 milligrams per kilogram."),
            ("You multiply, and get thirty-five thousand.", "explain", "w2", "You multiply, and get 35,000."),
            ("The answer key says thirty-five. But why?", "explain", "doubt", "The answer key says 35. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the weight in kilograms?", "explain", "hint"),
            ("That baby weighs three point five kilograms.", "explain", "fix", "That baby weighs 3.5 kilograms."),
            ("The real dose? Thirty-five milligrams!", "reveal", "final", "The real dose? 35 milligrams!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, and you can't see why? 🤔", hashtags="#nursing #nursingstudent #dosagecalculations"),
 # problem: silly slips losing marks. subject: engineering. Torque = force × distance: 30 cm = 0.3 m, so 200 × 0.3 = 60 N m.
 # wrong: the spanner length left in centimetres, 200 × 30 = 6,000 N m (a hundred times too big); the hint asks about metres.
 "engineering-torque-cm": dict(tag="ENGINEERING · TORQUE", problem="silly slips losing marks", subject="engineering",
    q="A 200 N force pushes on the end of a 30 cm spanner. Find the torque on the bolt in N m.",
    lines=["torque = F × d", "= 200 × 30", "= 6,000 N m"], wrong=1,
    hint="Hint: is the distance in metres?", fix="= 200 × 0.3", final="= 60 N m",
    hook=Q3("Simple question.", "Silly slip.", "Marks gone?"), cover=("Simple question.", "Silly slip.", "Marks gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so huge?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "60 N m, not 6,000.")),
    script=[("A silly slip, and the marks are gone?", "hook", "hook"),
            ("A two hundred newton push on a spanner.", "explain", "q", "A 200 newton push on a spanner."),
            ("Torque is force times distance, so you multiply.", "explain", "w0"),
            ("The answer comes out as six thousand.", "explain", "w2", "The answer comes out as 6,000."),
            ("Six thousand? From just one hand?", "explain", "doubt", "6,000? From just one hand?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the distance in metres?", "explain", "hint"),
            ("Thirty centimetres is zero point three metres.", "explain", "fix", "30 centimetres is 0.3 metres."),
            ("The real torque? Sixty newton metres!", "reveal", "final", "The real torque? 60 newton metres!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="A silly slip, and the marks are gone? 😩", hashtags="#engineering #engineeringstudent #torque"),
 # problem: leaving study to the night before. subject: economics. Unemployment rate = unemployed ÷ labour force × 100, both in the same units:
 # 600 thousand = 0.6 million, so 0.6 ÷ 12 × 100 = 5%. wrong: the thousands left beside the millions, 600 ÷ 12 × 100 = 5,000%; the hint asks about millions.
 "economics-night-before": dict(tag="ECONOMICS · UNEMPLOYMENT", problem="leaving study to the night before", subject="economics",
    q="600 thousand people are unemployed. The labour force is 12 million. Find the unemployment rate.",
    lines=["rate = unemployed ÷ labour force × 100", "= 600 ÷ 12 × 100", "= 5,000%"], wrong=1,
    hint="Hint: are both numbers in millions?", fix="= 0.6 ÷ 12 × 100", final="= 5%",
    hook=Q3("Economics exam", "tomorrow.", "Still cramming?"), cover=("Economics exam", "tomorrow.", "Still cramming?"),
    heads=dict(problem=("Exam in the morning.", "You're racing through."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "5%, not 5,000%.")),
    script=[("Economics exam tomorrow, and you're still cramming?", "hook", "hook"),
            ("Find a country's unemployment rate.", "explain", "q"),
            ("It's late, so you rush the numbers.", "explain", "w0"),
            ("And you get five thousand percent.", "explain", "w2", "And you get 5,000 percent."),
            ("Five thousand percent unemployed? That's impossible!", "explain", "doubt", "5,000 percent unemployed? That's impossible!"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, are both in millions?", "explain", "hint"),
            ("Six hundred thousand is zero point six million.", "explain", "fix", "600 thousand is 0.6 million."),
            ("The real rate? Five percent!", "reveal", "final", "The real rate? 5 percent!"),
            ("You fixed it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Economics exam tomorrow, and you're still cramming? 😬", hashtags="#economics #economicsstudent #unemployment"),
 # problem: not knowing why an answer is wrong. subject: finance. Present value = future value ÷ (1 + r): 1,100 ÷ 1.1 = $1,000.
 # wrong: multiplied instead of divided, 1,100 × 1.1 = $1,210 (more today than the money is worth in a year); the hint asks times or divide.
 "finance-present-value": dict(tag="FINANCE · PRESENT VALUE", problem="not knowing why an answer is wrong", subject="finance",
    q="You will receive $1,100 in one year. The interest rate is 10% p.a. Find its present value.",
    lines=["PV = FV ÷ (1 + r)", "= 1100 × 1.1", "= $1,210"], wrong=1,
    hint="Hint: times, or divided by?", fix="= 1100 ÷ 1.1", final="= $1,000",
    hook=Q3("Answer key", "disagrees.", "Which line?"), cover=("Answer key", "disagrees.", "Which line?"),
    heads=dict(problem=("The answer key says $1,000.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "$1,000, not $1,210.")),
    script=[("The answer key disagrees, and you can't see why?", "hook", "hook"),
            ("One thousand one hundred dollars, coming in one year.", "explain", "q", "$1,100, coming in one year."),
            ("You want its value today, at ten percent.", "explain", "w0", "You want its value today, at 10 percent."),
            ("You get one thousand two hundred and ten dollars.", "explain", "w2", "You get $1,210."),
            ("The answer key says one thousand. But why?", "explain", "doubt", "The answer key says $1,000. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, times, or divided by?", "explain", "hint"),
            ("For today's value you divide, not multiply.", "explain", "fix"),
            ("The real value today? One thousand dollars!", "reveal", "final", "The real value today? $1,000!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="The answer key disagrees, and you can't see why? 🤔", hashtags="#finance #financestudent #presentvalue"),
 # problem: silly slips losing marks. subject: accounting. Inventory value = units × cost per unit, cost in dollars: 75 cents = $0.75,
 # so 2,400 × 0.75 = $1,800. wrong: the cost left in cents, 2,400 × 75 = $180,000 (a hundred times too big); the hint asks about dollars.
 "accounting-inventory-cents": dict(tag="ACCOUNTING · INVENTORY", problem="silly slips losing marks", subject="accounting",
    q="A shop holds 2,400 pens that cost 75 cents each. Find the value of this inventory in dollars.",
    lines=["value = units × cost", "= 2400 × 75", "= $180,000"], wrong=1,
    hint="Hint: is the cost in dollars?", fix="= 2400 × 0.75", final="= $1,800",
    hook=Q3("Easy question.", "Marks lost.", "How?"), cover=("Easy question.", "Marks lost.", "How?"),
    heads=dict(problem=("You knew the formula.", "So why is it so huge?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "$1,800, not $180,000.")),
    script=[("Easy question, and you still lost the marks?", "hook", "hook"),
            ("Two thousand four hundred pens, seventy-five cents each.", "explain", "q", "2,400 pens, 75 cents each."),
            ("You multiply the units by the cost.", "explain", "w0"),
            ("You get one hundred and eighty thousand dollars.", "explain", "w2", "You get $180,000."),
            ("One hundred and eighty thousand? For pens?", "explain", "doubt", "$180,000? For pens?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, is the cost in dollars?", "explain", "hint"),
            ("Seventy-five cents is zero point seven five dollars.", "explain", "fix", "75 cents is 0.75 dollars."),
            ("The real value? One thousand eight hundred dollars!", "reveal", "final", "The real value? $1,800!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="Easy question, and you still lost the marks? 😩", hashtags="#accounting #accountingstudent #inventory"),
 # problem: leaving study to the night before. subject: maths. Map scale: 1 cm stands for 500 m = 0.5 km, so 6 cm is 6 × 0.5 = 3 km.
 # wrong: the scale left in metres when the answer is wanted in km, 6 × 500 = 3,000 km; the hint asks whether the scale is in km.
 "maths-map-scale-night-before": dict(tag="MATHS · MAP SCALE", problem="leaving study to the night before", subject="maths",
    q="On a map, 1 cm stands for 500 m. Two towns are 6 cm apart on the map. Find the real distance in km.",
    lines=["distance = map length × scale", "= 6 × 500", "= 3,000 km"], wrong=1,
    hint="Hint: is the scale in km?", fix="= 6 × 0.5", final="= 3 km",
    hook=Q3("Maths test", "tomorrow.", "Rushing it?"), cover=("Maths test", "tomorrow.", "Rushing it?"),
    heads=dict(problem=("One night left.", "You're racing through."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "3 km, not 3,000.")),
    script=[("Maths test tomorrow, and you're rushing it?", "hook", "hook"),
            ("Two towns, six centimetres apart on a map.", "explain", "q", "Two towns, 6 centimetres apart on a map."),
            ("It's late, so you race through it.", "explain", "w0"),
            ("And you get three thousand kilometres.", "explain", "w2", "And you get 3,000 kilometres."),
            ("Three thousand? Between two towns?", "explain", "doubt", "3,000? Between two towns?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the scale in kilometres?", "explain", "hint"),
            ("Five hundred metres is zero point five kilometres.", "explain", "fix", "500 metres is 0.5 kilometres."),
            ("The real distance? Three kilometres!", "reveal", "final", "The real distance? 3 kilometres!"),
            ("You fixed it tonight, before the test.", "explain", "result")] + OFFER,
    hook_caption="Maths test tomorrow, and you're rushing it? 😬", hashtags="#maths #mathsstudent #mapscale"),
 # problem: not knowing why an answer is wrong. subject: chemistry. Heat q = m × c × temperature rise, with c = 4.18 J per gram per °C, so the
 # mass must be in grams: 2 kg = 2,000 g, 2,000 × 4.18 × 10 = 83,600 J. wrong: the mass left in kilograms, 2 × 4.18 × 10 = 83.6 J
 # (a thousand times too small); the answer key says 83,600 J and the hint asks whether the mass is in grams.
 "chemistry-heat-kilograms": dict(tag="CHEMISTRY · HEAT ENERGY", problem="not knowing why an answer is wrong", subject="chemistry",
    q="2 kg of water is heated by 10 °C. Water's c is 4.18 J per gram per °C. Find the heat needed in J.",
    lines=["q = m × c × temp rise", "= 2 × 4.18 × 10", "= 83.6 J"], wrong=1,
    hint="Hint: is the mass in grams?", fix="= 2,000 × 4.18 × 10", final="= 83,600 J",
    hook=Q3("Answer key", "says no.", "But why?"), cover=("Answer key", "says no.", "But why?"),
    heads=dict(problem=("The answer key says 83,600 J.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "83,600 J, not 83.6.")),
    script=[("The answer key says no, and you can't see why?", "hook", "hook"),
            ("Two kilograms of water, heated by ten degrees.", "explain", "q", "2 kilograms of water, heated by 10 degrees."),
            ("You know the formula, so you multiply.", "explain", "w0"),
            ("And you get about eighty-four joules.", "explain", "w2", "And you get about 84 joules."),
            ("The answer key says thousands more. But why?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, should that be in grams?", "explain", "hint"),
            ("Two kilograms is two thousand grams.", "explain", "fix", "2 kilograms is 2,000 grams."),
            ("The real answer? Eighty-three thousand six hundred joules!", "reveal", "final", "The real answer? 83,600 joules!"),
            ("Now you know exactly which line was wrong.", "explain", "result")] + OFFER,
    hook_caption="The answer key says no, and you can't see why? 🤔", hashtags="#chemistry #chemistrystudent #heatenergy"),
 # problem: silly slips losing marks. subject: physics. Momentum p = m × v with the mass in kilograms: 150 g = 0.15 kg, so 0.15 × 20 = 3 kg m/s.
 # wrong: the mass left in grams, 150 × 20 = 3,000 kg m/s (a thousand times too big); the hint asks whether the mass is in kilograms.
 "physics-momentum-grams": dict(tag="PHYSICS · MOMENTUM", problem="silly slips losing marks", subject="physics",
    q="A 150 g cricket ball travels at 20 m/s. Find its momentum in kg m/s.",
    lines=["p = m × v", "= 150 × 20", "= 3,000 kg m/s"], wrong=1,
    hint="Hint: is the mass in kilograms?", fix="= 0.15 × 20", final="= 3 kg m/s",
    hook=Q3("One tiny slip.", "Whole answer", "wrong?"), cover=("One tiny slip.", "Whole answer", "wrong?"),
    heads=dict(problem=("You knew the formula.", "So why is it so huge?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "3 kg m/s, not 3,000.")),
    script=[("One tiny slip, and the whole answer's wrong?", "hook", "hook"),
            ("A cricket ball, one hundred and fifty grams.", "explain", "q", "A cricket ball, 150 grams."),
            ("You know the formula, so you multiply.", "explain", "w0"),
            ("The answer comes out as three thousand.", "explain", "w2", "The answer comes out as 3,000."),
            ("Three thousand? From a cricket ball?", "explain", "doubt", "3,000? From a cricket ball?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, is the mass in kilograms?", "explain", "hint"),
            ("That ball is zero point one five kilograms.", "explain", "fix", "That ball is 0.15 kilograms."),
            ("The real momentum? Just three, not three thousand!", "reveal", "final", "The real momentum? Just 3, not 3,000!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One tiny slip, and the whole answer's wrong? 😩", hashtags="#physics #physicsstudent #momentum"),
 # problem: leaving study to the night before. subject: nursing. Liquid medicine: volume = dose ÷ strength × 5 mL with both in milligrams:
 # 0.5 g = 500 mg, so 500 ÷ 250 × 5 = 10 mL. wrong: the dose left in grams, 0.5 ÷ 250 × 5 = 0.01 mL (a thousand times too small, less than
 # one drop at the standard 20 drops per mL = 0.05 mL a drop); the hint asks whether the dose is in mg.
 "nursing-syrup-night-before": dict(tag="NURSING · LIQUID MEDICINE", problem="leaving study to the night before", subject="nursing",
    q="A child is prescribed 0.5 g of a medicine. The syrup holds 250 mg in every 5 mL. Find the volume to give in mL.",
    lines=["volume = dose ÷ strength × 5", "= 0.5 ÷ 250 × 5", "= 0.01 mL"], wrong=1,
    hint="Hint: is the dose in mg?", fix="= 500 ÷ 250 × 5", final="= 10 mL",
    hook=Q3("Dosage test", "tomorrow.", "Just started?"), cover=("Dosage test", "tomorrow.", "Just started?"),
    heads=dict(problem=("Nearly midnight.", "You rush the working."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "10 mL, not 0.01.")),
    script=[("Dosage test tomorrow, and you only just started?", "hook", "hook"),
            ("Half a gram of medicine, given as a syrup.", "explain", "q", "0.5 grams of medicine, given as a syrup."),
            ("It's nearly midnight, so you rush it.", "explain", "w0"),
            ("And you get zero point zero one millilitres.", "explain", "w2", "And you get 0.01 millilitres."),
            ("That's less than a single drop. Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the dose in milligrams?", "explain", "hint"),
            ("Half a gram is five hundred milligrams.", "explain", "fix", "0.5 grams is 500 milligrams."),
            ("The real volume? Ten millilitres!", "reveal", "final", "The real volume? 10 millilitres!"),
            ("You caught it tonight, before the test.", "explain", "result")] + OFFER,
    hook_caption="Dosage test tomorrow, and you only just started? 😬", hashtags="#nursing #nursingstudent #dosagecalculations"),
 # problem: not knowing why an answer is wrong. subject: engineering. Mass = density × volume with the volume in cubic metres:
 # 2,000 cm³ = 2,000 ÷ 1,000,000 = 0.002 m³, so 7,850 × 0.002 = 15.7 kg. wrong: the volume left in cm³, 7,850 × 2,000 = 15,700,000 kg
 # (a million times too big); the answer key says 15.7 kg and the hint asks whether the volume is in m³.
 "engineering-density-volume": dict(tag="ENGINEERING · DENSITY", problem="not knowing why an answer is wrong", subject="engineering",
    q="A steel block has a volume of 2,000 cm³. Steel's density is 7,850 kg/m³. Find the mass of the block in kg.",
    lines=["m = density × volume", "= 7,850 × 2,000", "= 15,700,000 kg"], wrong=1,
    hint="Hint: is the volume in m³?", fix="= 7,850 × 0.002", final="= 15.7 kg",
    hook=Q3("Your answer's", "way off.", "But where?"), cover=("Your answer's", "way off.", "But where?"),
    heads=dict(problem=("The answer key says 15.7 kg.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "15.7 kg, not millions.")),
    script=[("Your answer is way off, and you can't see where?", "hook", "hook"),
            ("A steel block, two thousand cubic centimetres.", "explain", "q", "A steel block, 2,000 cubic centimetres."),
            ("You know the formula, so you multiply.", "explain", "w0"),
            ("And you get nearly sixteen million kilograms.", "explain", "w2", "And you get nearly 16 million kilograms."),
            ("The answer key says millions less. But why?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the volume in cubic metres?", "explain", "hint"),
            ("One cubic metre holds a million cubic centimetres.", "explain", "fix", "1 cubic metre holds a million cubic centimetres."),
            ("The real mass? Fifteen point seven kilograms!", "reveal", "final", "The real mass? 15.7 kilograms!"),
            ("Now you know which line went wrong.", "explain", "result")] + OFFER,
    hook_caption="Your answer's way off, and you can't see where? 🤔", hashtags="#engineering #engineeringstudent #density"),
 # problem: silly slips losing marks. subject: economics. Real GDP = nominal GDP ÷ GDP deflator × 100: 500 ÷ 125 × 100 = $400 billion.
 # wrong: the × 100 dropped, 500 ÷ 125 = $4 billion (a hundred times too small); the hint asks where the × 100 went.
 "economics-real-gdp": dict(tag="ECONOMICS · REAL GDP", problem="silly slips losing marks", subject="economics",
    q="Nominal GDP is $500 billion and the GDP deflator is 125. Find real GDP in billions of dollars.",
    lines=["real = nominal ÷ deflator × 100", "= 500 ÷ 125", "= $4 billion"], wrong=1,
    hint="Hint: where did the × 100 go?", fix="= 500 ÷ 125 × 100", final="= $400 billion",
    hook=Q3("One step missing.", "Whole answer", "gone?"), cover=("One step missing.", "Whole answer", "gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so small?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "$400 billion, not 4.")),
    script=[("One step missing, and the whole answer's gone?", "hook", "hook"),
            ("Nominal GDP, five hundred billion dollars.", "explain", "q", "Nominal GDP, $500 billion."),
            ("You know the formula, so you divide.", "explain", "w0"),
            ("And real GDP comes out as four billion.", "explain", "w2", "And real GDP comes out as $4 billion."),
            ("Four billion? Where did the economy go?", "explain", "doubt", "$4 billion? Where did the economy go?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, where's the times one hundred?", "explain", "hint", "The hint asks, where's the × 100?"),
            ("Put it back, and multiply by one hundred.", "explain", "fix", "Put it back, and multiply by 100."),
            ("Real GDP? Four hundred billion dollars!", "reveal", "final", "Real GDP? $400 billion!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One step missing, and the whole answer's gone? 😩", hashtags="#economics #economicsstudent #gdp"),
 # problem: not knowing what will be on the test. subject: physics. Test Predictor's real screens (the sample test: 10 questions, 22 marks, 35 minutes;
 # 6 + 10 + 6 = 22 marks), told as six topics on the notice and no idea which to revise. The notice lists six topics: forces, Newton's laws, friction, momentum, energy, impulse.
 "physics-what-to-revise": dict(kind="screens", tag="PHYSICS · TEST PREDICTOR", problem="not knowing what will be on the test", subject="physics",
    notice=("Year 11 Physics", "Module 2: Dynamics", ["In class, next Wednesday", "10 questions · 22 marks · 35 minutes", "Forces, Newton's laws, friction,", "momentum, energy and impulse"]),
    doubt="which topic first?",
    hook=Q3("Test next week.", "What do you", "even revise?"), cover=("Test next week.", "What do you", "even revise?"), cover_hand="Six topics...", hook_marks="?",
    heads=dict(problem=("Six topics on the notice.", "Which ones do you revise?"), check=("Test Predictor builds", "a practice test to match."),
               struct=("Same sections.", "Same 35 minutes."), result=("Sit it, get it marked,", "see what needs work.")),
    script=[("A test next week, and no idea what to revise?", "hook", "hook"),
            ("The notice lists six topics. Twenty-two marks.", "explain", "q", "The notice lists six topics. 22 marks."),
            ("Which topic do you study first?", "explain", "doubt"),
            ("Stop guessing. Give that notice to StudyCrest.", "explain", "scan"),
            ("Its Test Predictor builds a practice test to match.", "explain", "match"),
            ("Multiple choice, short answer, extended response.", "explain", "sections"),
            ("A timer gives you the same thirty-five minutes.", "explain", "timer", "A timer gives you the same 35 minutes."),
            ("Sit it with your pen, then get it marked.", "explain", "mark"),
            ("Now you can see what needs work!", "reveal", "result")] + OFFER,
    body="A test notice gives you the topics, not the questions. StudyCrest's Test Predictor writes a practice test from your test notice and a past paper: the same number of questions and marks, with new questions. Sit it against the timer, then get it marked so you can see what needs more work.",
    hook_caption="Test next week, and no idea what to revise? 😬", hashtags="#physics #dynamics #practicetest"),
 # problem: not knowing why an answer is wrong. subject: maths. Area of a circle with a diameter of 10 m, pi taken as 3.14: r = 10 ÷ 2 = 5 m,
 # so A = 3.14 × 5 × 5 = 78.5 m². wrong: the diameter used as the radius, 3.14 × 10 × 10 = 314 m² (four times too big); the answer key says
 # 78.5 m² and the hint asks whether 10 m is the radius.
 "maths-circle-diameter": dict(tag="MATHS · AREA OF A CIRCLE", problem="not knowing why an answer is wrong", subject="maths",
    q="A round garden bed has a diameter of 10 m. Find its area in m². Use 3.14 for pi.",
    lines=["A = 3.14 × r × r", "= 3.14 × 10 × 10", "= 314 m²"], wrong=1,
    hint="Hint: is 10 m the radius?", fix="= 3.14 × 5 × 5", final="= 78.5 m²",
    hook=Q3("Right formula.", "Wrong answer.", "But why?"), cover=("Right formula.", "Wrong answer.", "But why?"),
    heads=dict(problem=("The answer key says 78.5 m².", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "78.5 m², not 314.")),
    script=[("Right formula, wrong answer, and no idea why?", "hook", "hook"),
            ("The garden bed is ten metres across.", "explain", "q", "The garden bed is 10 metres across."),
            ("You know the area formula, so you multiply.", "explain", "w0"),
            ("And you get three hundred and fourteen square metres.", "explain", "w2", "And you get 314 square metres."),
            ("The answer key says seventy-eight point five. Why?", "explain", "doubt", "The answer key says 78.5. Why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is ten metres the radius?", "explain", "hint", "The hint asks, is 10 metres the radius?"),
            ("Ten is the diameter. The radius is five.", "explain", "fix", "10 is the diameter. The radius is 5."),
            ("The real area? Seventy-eight point five square metres!", "reveal", "final", "The real area? 78.5 square metres!"),
            ("Now you know which line went wrong.", "explain", "result")] + OFFER,
    hook_caption="Right formula, wrong answer, and no idea why? 🤔", hashtags="#maths #mathsstudent #areaofacircle"),
 # problem: silly slips losing marks. subject: accounting. Straight-line depreciation for each MONTH: (cost − residual) ÷ months of life.
 # 36,000 − 6,000 = 30,000 and 5 years = 60 months, so 30,000 ÷ 60 = $500 a month. wrong: the life left in years, 30,000 ÷ 5 = $6,000
 # "a month" (twelve times too big: the van would be written off in 30,000 ÷ 6,000 = 5 months); the hint asks whether the life is in months.
 "accounting-depreciation-months": dict(tag="ACCOUNTING · DEPRECIATION", problem="silly slips losing marks", subject="accounting",
    q="A van cost $36,000. Its residual value is $6,000 and its useful life is 5 years. Find the straight-line depreciation for each month.",
    lines=["dep = (cost − residual) ÷ months", "= 30,000 ÷ 5", "= $6,000 a month"], wrong=1,
    hint="Hint: is the life in months?", fix="= 30,000 ÷ 60", final="= $500 a month",
    hook=Q3("One word missed.", "All the marks", "gone?"), cover=("One word missed.", "All the marks", "gone?"),
    heads=dict(problem=("You knew the method.", "So why is it so big?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "$500 a month, not $6,000.")),
    script=[("One word missed, and all the marks are gone?", "hook", "hook"),
            ("A van that cost thirty-six thousand dollars.", "explain", "q", "A van that cost $36,000."),
            ("You know the method, so you divide.", "explain", "w0"),
            ("And you get six thousand dollars a month.", "explain", "w2", "And you get $6,000 a month."),
            ("At that rate, it's written off in five months!", "explain", "doubt", "At that rate, it's written off in 5 months!"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, is the life in months?", "explain", "hint"),
            ("Five years means sixty months.", "explain", "fix", "5 years means 60 months."),
            ("The real answer? Five hundred dollars a month!", "reveal", "final", "The real answer? $500 a month!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One word missed, and all the marks are gone? 😩", hashtags="#accounting #accountingstudent #depreciation"),
 # problem: running out of practice questions. subject: physics. Practice Questions with the real screens app/pq.png and app/check.png again, told as a test on
 # Friday and one revision sheet of eight questions, all done. Says only what the screens show: a new question from yours, same topic and skills, a new situation, new numbers.
 "physics-more-practice": dict(kind="screens", screen="pq", tag="PHYSICS · PRACTICE QUESTIONS", problem="running out of practice questions", subject="physics",
    paper_tag="REVISION SHEET", notice=("Year 11 Physics", "Motion: revision sheet", ["Question 1: done", "Question 2: done", "Question 3: done", "All 8 questions: done"]),
    doubt="is that all?",
    hook=Q3("Test on Friday.", "One worksheet", "to practise?"), cover=("Test on Friday.", "One worksheet", "to practise?"), cover_hand="Q8: done", hook_marks="?",
    heads=dict(problem=("One revision sheet.", "Every question done."), check=("Practice Questions writes", "a new one from yours."),
               struct=("Same topic and skills.", "New situation, new numbers."), mark=("Then StudyCrest checks", "every line you write."), result=("More practice", "before the test.")),
    script=[("One worksheet, and the test is on Friday?", "hook", "hook"),
            ("Eight questions. All of them are done.", "explain", "q", "8 questions. All of them are done."),
            ("Is that really all the practice you get?", "explain", "doubt"),
            ("Give one of those questions to StudyCrest.", "explain", "scan"),
            ("Practice Questions writes a new one from it.", "explain", "match"),
            ("Same topic. Same skills.", "explain", "sections"),
            ("A new situation, with new numbers.", "explain", "timer"),
            ("Then your working gets checked, line by line.", "explain", "mark"),
            ("Now you can keep going until Friday!", "reveal", "result")] + OFFER,
    body="One revision sheet isn't much practice. StudyCrest's Practice Questions takes a question you've already done and writes you a new one: the same topic and skills, with a new situation, new numbers and a different thing to work out. Then it checks every line of your working while you write.",
    hook_caption="Test on Friday, and only one worksheet to practise on? 😬", hashtags="#physics #physicsstudent #practicequestions"),
 # problem: not knowing why an answer is wrong. subject: finance. Return on an investment = profit ÷ cost. Bought for $2,000, sold for $2,500:
 # profit 2,500 − 2,000 = 500; 500 ÷ 2,000 = 0.25 = 25%. wrong: the profit divided by the selling price, 500 ÷ 2,500 = 0.2 = 20%;
 # the answer key says 25% and the hint asks whether $2,500 is what was paid.
 "finance-return-cost": dict(tag="FINANCE · RETURN ON INVESTMENT", problem="not knowing why an answer is wrong", subject="finance",
    q="You buy shares for $2,000 and sell them for $2,500. Find your return as a percentage of what you paid.",
    lines=["return = profit ÷ cost", "= 500 ÷ 2,500", "= 20%"], wrong=1,
    hint="Hint: is $2,500 what you paid?", fix="= 500 ÷ 2,000", final="= 25%",
    hook=Q3("Marked wrong.", "And you can't", "see why?"), cover=("Marked wrong.", "And you can't", "see why?"),
    heads=dict(problem=("The answer key says 25%.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "25%, not 20%.")),
    script=[("Marked wrong, and you can't see why?", "hook", "hook"),
            ("Shares bought for two thousand dollars.", "explain", "q", "Shares bought for $2,000."),
            ("You made five hundred, so you divide.", "explain", "w0", "You made $500, so you divide."),
            ("And you get a return of twenty percent.", "explain", "w2", "And you get a return of 20%."),
            ("The answer key says twenty-five. Why?", "explain", "doubt", "The answer key says 25. Why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is that what you paid?", "explain", "hint"),
            ("You paid two thousand, not two thousand five hundred.", "explain", "fix", "You paid $2,000, not $2,500."),
            ("The real return? Twenty-five percent!", "reveal", "final", "The real return? 25 percent!"),
            ("Now you know which line went wrong.", "explain", "result")] + OFFER,
    hook_caption="Marked wrong, and you can't see why? 🤔", hashtags="#finance #financestudent #investing"),
 # problem: silly slips losing marks. subject: chemistry. Moles = mass ÷ molar mass, with the mass in grams. A 500 mg tablet of calcium carbonate
 # (molar mass 40.08 + 12.01 + 3 × 16.00 = 100.09, given as 100 g/mol): 500 mg = 0.5 g; 0.5 ÷ 100 = 0.005 mol. wrong: the mass left in
 # milligrams, 500 ÷ 100 = 5 mol, a thousand times too big (5 mol × 100 g/mol = 500 g, half a kilogram in one tablet).
 "chemistry-moles-milligrams": dict(tag="CHEMISTRY · MOLES", problem="silly slips losing marks", subject="chemistry",
    q="An antacid tablet holds 500 mg of calcium carbonate (molar mass 100 g/mol). How many moles is that?",
    lines=["n = mass ÷ molar mass", "= 500 ÷ 100", "= 5 mol"], wrong=1,
    hint="Hint: is the mass in grams?", fix="= 0.5 ÷ 100", final="= 0.005 mol",
    hook=Q3("One wrong unit.", "All the marks", "gone?"), cover=("One wrong unit.", "All the marks", "gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it so big?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "0.005 mol, not 5 mol.")),
    script=[("One wrong unit, and all the marks are gone?", "hook", "hook"),
            ("One tablet. Five hundred milligrams.", "explain", "q", "One tablet. 500 milligrams."),
            ("You know the formula, so you divide.", "explain", "w0"),
            ("And you get five moles.", "explain", "w2", "And you get 5 moles."),
            ("Five moles would weigh half a kilogram!", "explain", "doubt", "5 moles would weigh half a kilogram!"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint says, is that in grams?", "explain", "hint"),
            ("Five hundred milligrams is half a gram.", "explain", "fix", "500 milligrams is half a gram."),
            ("The real answer? Zero point zero zero five moles!", "reveal", "final", "The real answer? 0.005 moles!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One wrong unit, and all the marks are gone? 😩", hashtags="#chemistry #chemistrystudent #moles"),
 "engineering-strain-night-before": dict(tag="ENGINEERING · STRAIN", problem="leaving study to the night before", subject="engineering",
    q="A steel rod 2 m long stretches by 1 mm under a load. Find the strain in the rod.",
    lines=["strain = extension ÷ length", "= 1 ÷ 2", "= 0.5"], wrong=1,
    hint="Hint: is the extension in metres?", fix="= 0.001 ÷ 2", final="= 0.0005",
    hook=Q3("Engineering exam", "tomorrow.", "Rushing it?"), cover=("Engineering exam", "tomorrow.", "Rushing it?"),
    heads=dict(problem=("It's late.", "You rush the working."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "0.0005, not 0.5.")),
    script=[("Engineering exam tomorrow, and you're rushing it?", "hook", "hook"),
            ("A steel rod stretches by a single millimetre.", "explain", "q"),
            ("It's late, so you rush the working.", "explain", "w0"),
            ("And you get a strain of zero point five.", "explain", "w2", "And you get a strain of 0.5."),
            ("A rod that grows by half its length? No way.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is that in metres?", "explain", "hint"),
            ("In metres, that's zero point zero zero one.", "explain", "fix", "In metres, that's 0.001."),
            ("The real strain? Zero point zero zero zero five!", "reveal", "final", "The real strain? 0.0005!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Engineering exam tomorrow, and you're rushing it? 😬", hashtags="#engineering #engineeringstudent #mechanics"),
 # problem: not knowing why an answer is wrong. subject: nursing dosage. A daily dose shared into equal doses: 30 mg per kg × 20 kg = 600 mg a day,
 # ÷ 3 doses = 200 mg each. wrong: multiplied by the 3 doses instead of divided, 30 × 20 × 3 = 1,800 mg (nine times too big); the answer key disagrees
 # and the hint asks whether it is shared between the 3 doses.
 "nursing-daily-dose": dict(tag="NURSING · DIVIDED DOSES", problem="not knowing why an answer is wrong", subject="nursing dosage",
    q="A child weighing 20 kg is ordered 30 mg per kg per day, in 3 equal doses. Find each dose in mg.",
    lines=["each dose = daily dose ÷ 3", "= 30 × 20 × 3", "= 1,800 mg"], wrong=1,
    hint="Hint: is it shared between 3 doses?", fix="= 30 × 20 ÷ 3", final="= 200 mg",
    hook=Q3("Answer key", "says you're", "wrong. Why?"), cover=("Answer key", "says you're", "wrong. Why?"),
    heads=dict(problem=("The answer key says 200 mg.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "200 mg, not 1,800.")),
    script=[("The answer key says you're wrong. But why?", "hook", "hook"),
            ("A child weighs twenty kilograms.", "explain", "q", "A child weighs 20 kilograms."),
            ("Thirty milligrams per kilogram, in three doses.", "explain", "w0", "30 milligrams per kilogram, in 3 doses."),
            ("You get one thousand eight hundred milligrams.", "explain", "w2", "You get 1,800 milligrams."),
            ("The answer key says two hundred. But why?", "explain", "doubt", "The answer key says 200. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is that shared between three?", "explain", "hint", "The hint asks, is that shared between 3?"),
            ("Three doses means divide by three.", "explain", "fix", "3 doses means divide by 3."),
            ("The real dose? Two hundred milligrams!", "reveal", "final", "The real dose? 200 milligrams!"),
            ("Now you know which line went wrong.", "explain", "result")] + OFFER,
    hook_caption="The answer key says you're wrong, and you can't see why? 🤔", hashtags="#nursing #nursingstudent #dosagecalculations"),
 # problem: silly slips losing marks. subject: economics. An exchange rate: A$1 buys US$0.80, so A$400 × 0.80 = US$320.
 # wrong: divided by the rate instead of multiplied, 400 ÷ 0.80 = US$500 (more US dollars than Australian, when each one buys less than one);
 # the hint asks times the rate, or divided.
 "economics-exchange-rate": dict(tag="ECONOMICS · EXCHANGE RATES", problem="silly slips losing marks", subject="economics",
    q="One Australian dollar buys 0.80 US dollars. Convert A$400 into US dollars.",
    lines=["US$ = A$ × rate", "= 400 ÷ 0.80", "= US$500"], wrong=1,
    hint="Hint: times the rate, or divided?", fix="= 400 × 0.80", final="= US$320",
    hook=Q3("One wrong sign.", "All the marks", "gone?"), cover=("One wrong sign.", "All the marks", "gone?"),
    heads=dict(problem=("You knew the formula.", "So why is it more?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("The right answer:", "US$320, not 500.")),
    script=[("One wrong sign, and all the marks are gone?", "hook", "hook"),
            ("You're changing four hundred dollars.", "explain", "q", "You're changing 400 Australian dollars."),
            ("One dollar buys eighty US cents.", "explain", "w0", "One dollar buys 80 US cents."),
            ("You get five hundred dollars.", "explain", "w2", "You get 500 US dollars."),
            ("More money than you started with? Really?", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, should you multiply?", "explain", "hint"),
            ("Multiply by the rate instead.", "explain", "fix"),
            ("The real answer? Three hundred and twenty dollars!", "reveal", "final", "The real answer? 320 US dollars!"),
            ("Caught on the line where it happened.", "explain", "result")] + OFFER,
    hook_caption="One wrong sign, and all the marks are gone? 😩", hashtags="#economics #economicsstudent #exchangerates"),
 # problem: leaving study to the night before. subject: maths. The gradient of the line through (1, 2) and (4, 11): rise = 11 − 2 = 9,
 # run = 4 − 1 = 3, gradient = 9 ÷ 3 = 3. wrong: rise and run swapped in the rush, 3 ÷ 9 = 0.33 (a line that climbs 9 for every 3 across
 # cannot have a gradient under 1); the hint asks whether the rise is on top.
 "maths-gradient-night-before": dict(tag="MATHS · GRADIENT", problem="leaving study to the night before", subject="maths",
    q="A line passes through the points (1, 2) and (4, 11). Find the gradient of the line.",
    lines=["gradient = rise ÷ run", "= 3 ÷ 9", "= 0.33"], wrong=1,
    hint="Hint: is the rise on top?", fix="= 9 ÷ 3", final="= 3",
    hook=Q3("Maths exam", "tomorrow.", "Rushing it?"), cover=("Maths exam", "tomorrow.", "Rushing it?"),
    heads=dict(problem=("It's late.", "You rush the working."), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Fixed tonight:", "3, not 0.33.")),
    script=[("Your maths exam is tomorrow. Rushing it?", "hook", "hook"),
            ("A line runs through two points.", "explain", "q"),
            ("It's late, so you rush the working.", "explain", "w0"),
            ("And you get a gradient of zero point three three.", "explain", "w2", "And you get a gradient of 0.33."),
            ("But the line climbs steeply. Something's off.", "explain", "doubt"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the rise on top?", "explain", "hint"),
            ("The rise is nine. The run is three.", "explain", "fix", "The rise is 9. The run is 3."),
            ("The real gradient is three!", "reveal", "final", "The real gradient is 3!"),
            ("You caught it tonight, before the exam.", "explain", "result")] + OFFER,
    hook_caption="Maths exam tomorrow, and you're rushing it? 😬", hashtags="#maths #mathstudent #algebra"),
 # problem: not knowing why an answer is wrong. subject: accounting. A $220 price includes 10% GST: 220 x 0.10 = 22 (wrong: 10% of the price that
 # already has the GST in it); the price before GST is 200, the GST is 20, 200 + 20 = 220, so GST = 220 / 11 = 20.
 "accounting-gst-included": dict(tag="ACCOUNTING · GST", problem="not knowing why an answer is wrong", subject="accounting",
    q="A price of $220 includes 10% GST. How much of the $220 is GST?",
    lines=["price = before GST + GST", "GST = 220 × 0.10", "= $22"], wrong=1,
    hint="Hint: does $220 include the GST?", fix="GST = 220 ÷ 11", final="= $20",
    hook=Q3("Wrong answer.", "And you can't", "see why?"), cover=("Wrong answer.", "And you can't", "see why?"),
    heads=dict(problem=("The answer key says $20.", "So where's the mistake?"), check=("StudyCrest checks", "every line you write."),
               flag=("Flagged:", "line 2."), result=("Now you know why:", "$20, not $22.")),
    script=[("Wrong answer, and you can't see why?", "hook", "hook"),
            ("The price is two hundred and twenty dollars.", "explain", "q", "The price is $220."),
            ("It includes ten percent tax, so you multiply.", "explain", "w0", "It includes 10% tax, so you multiply."),
            ("And you get twenty-two dollars of tax.", "explain", "w2", "And you get $22 of tax."),
            ("The answer key says twenty. But why?", "explain", "doubt", "The answer key says 20. But why?"),
            ("Now every line gets checked by StudyCrest.", "explain", "scan"),
            ("Line one, the formula. Tick!", "explain", "tick"),
            ("Line two gets a flag!", "explain", "flag"),
            ("The hint asks, is the tax already in there?", "explain", "hint"),
            ("So you divide the price by eleven.", "explain", "fix", "So you divide the price by 11."),
            ("The real answer? Twenty dollars!", "reveal", "final", "The real answer? $20!"),
            ("Now you know which line went wrong.", "explain", "result")] + OFFER,
    hook_caption="Wrong answer, and you can't see why? 🤔", hashtags="#accounting #accountingstudent #gst"),
}

# ---------------------------------------------------------------- timeline from the narration
_tl = {}
def timeline(key):
    if key not in _tl:
        p = f"{BASE}/timings/fix-{key}.json"
        if not os.path.exists(p): sys.exit(f"run: python3 fix.py audio {key}")
        _tl[key] = json.load(open(p))
    return _tl[key]

def shown(entry): return entry[3] if len(entry) > 3 else entry[0]

def caprows(text, d=None):
    d = d or ImageDraw.Draw(Image.new("RGB", (8, 8))); f = font("ExtraBold", 54); rows, row, roww = [], [], 0
    for i, w in enumerate(text.split()):
        ww = d.textlength(w, font=f)
        if row and roww + 16 + ww > 840: rows.append((row, roww)); row, roww = [], 0
        roww += (16 if row else 0) + ww; row.append((i, w, ww))
    rows.append((row, roww)); return rows

def build_audio(key):
    import voice
    from soundlib import SR, place, whoosh, hit, chime, tickfx, pencil, music_bed
    from scipy import signal
    S = FIX[key]; sc = S["script"]
    long = [shown(e) for e in sc if len(caprows(shown(e))) > 2]
    if long: sys.exit("too long for the two caption rows, shorten: %r" % long)
    words = [len(e[0].split()) for e in sc if e[1] != "offer"]
    if max(words) > 10 or min(words) < 4: print("note: narration lines should be 4 to 10 words:", [e[0] for e in sc if e[1] != "offer" and not 4 <= len(e[0].split()) <= 10])
    os.makedirs(BASE + "/wav", exist_ok=True); os.makedirs(BASE + "/timings", exist_ok=True)
    path, times = voice.speak_lines([(e[0], e[1]) for e in sc], out=f"{BASE}/wav/fix-{key}-voice.wav", lead=0.15)
    tot = round(times[-1][1] + 1.0, 3); n = int(tot * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    T = {e[2]: times[i][0] for i, e in enumerate(sc)}; fx = np.zeros((n, 2)); scr = S.get("kind") == "screens"
    bed = music_bed(tot, lift_at=T["result" if scr else "fix"])
    for c in (("q", "scan", "match", "o1") if scr else ("q", "scan", "o1")): place(fx, whoosh(), T[c] - 0.22)                     # a whoosh on each cut
    if scr:      # real-screen kind: a soft hit on the doubt, ticks as each part of the test is pointed out, a bright chime on the result
        place(fx, pencil(0.8), T["doubt"] + 0.1, pan=-0.15); place(fx, hit(0.26), T["doubt"] + 0.75)
        place(fx, tickfx(1568), T["match"] + 1.5)
        for k in range(3): place(fx, tickfx(1175 + 196 * k, 0.05), T["sections"] + 0.15 + k * (times[[e[2] for e in sc].index("sections")][1] - T["sections"]) / 3)
        place(fx, tickfx(1568), T["timer"] + 0.5); place(fx, tickfx(1760, 0.05), T["mark"] + 1.3)
        place(fx, chime(), T["result"] + 0.5); place(fx, chime(("A5", "C#6", "E6"), 0.085), T["result"] + 1.5)
        place(fx, tickfx(2093, 0.05), T["o4"] + 0.05)
    nw = S.get("wrong", 0)
    if not scr:      # the working-engine effects belong to the line-by-line kind only
        for c, off in (("w0", 0.0), ("w0", 1.0), ("w2", 0.0)): place(fx, pencil(0.85), T[c] + off + 0.05, pan=-0.15)
        place(fx, tickfx(1568), T["tick"] + 0.55)                                           # line 1 gets its tick
        place(fx, hit(), T["flag"] + 0.42)                                                  # soft hit when the mistake is flagged
        place(fx, tickfx(1175, 0.045), T["hint"] + 0.1)
        place(fx, pencil(0.8), T["fix"] + 0.1, pan=-0.15); place(fx, chime(), T["fix"] + 0.95)          # bright chime on the fix
        place(fx, pencil(0.7), T["final"] + 0.6, pan=-0.15); place(fx, chime(("A5", "C#6", "E6"), 0.085), T["final"] + 1.35)
        place(fx, tickfx(2093, 0.05), T["o4"] + 0.05)
    env = np.sqrt(signal.sosfilt(signal.butter(1, 6, "lowpass", fs=SR, output="sos"), vo ** 2).clip(0)); duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.7 * SR):] = np.linspace(1, 0, int(0.7 * SR))
    m = np.tanh(((bed + fx) * duck[:, None] * 0.9 + vo[:, None] * 0.9) * fade[:, None]); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(f"{BASE}/wav/fix-{key}.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    json.dump(dict(total=tot, engine="+".join(voice.engines_used()), lines=[[times[i][0], times[i][1], e[0], shown(e), e[2]] for i, e in enumerate(sc)]), open(f"{BASE}/timings/fix-{key}.json", "w"), indent=0)
    _tl.pop(key, None); ok = 20 <= tot <= 35
    print(f"fix-{key}", "all lines fit" if ok else f"LENGTH {tot}s is outside 20 to 35 s", f"| total {tot}s | voice {'+'.join(voice.engines_used())}", flush=True); return ok

# ---------------------------------------------------------------- drawing
def brand(im, d):
    lg = logo(64); im.paste(lg, (64, 164), lg); d.text((144, 172), "StudyCrest", font=font("Bold", 44), fill=INK)

def headline(d, y, a_text, b_text, t, b_col=BLU, size=74):
    for i, (text, weight, col) in enumerate([(a_text, "Serif", INK), (b_text, "SerifItalic", b_col)]):
        a = ease((t - 0.08 * i) / 0.4); f = fit(d, text, weight, size, X1 - 72, 44)
        d.text((64, y + i * int(size * 1.14) + (1 - a) * 22), text, font=f, fill=mix(PAPER, col, a))

def hook_frame(S, t):
    """The problem, big, with the name and logo: all of it on screen from the very first frame."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im); brand(im, d); size = 122
    size = min(fit(d, tx, wt, 122, X1 - 80, 60).size for tx, wt, _ in S["hook"])
    for i, (text, weight, col) in enumerate(S["hook"]):
        a = 1.0 if i < 2 else ease((t + 0.25) / 0.4); d.text((64, 430 + i * int(size * 1.16) + (1 - a) * 20), text, font=font(weight, size), fill=mix(PAPER, col, a))
    mk = S.get("hook_marks")
    for k, (txt, x, y, st) in enumerate([("−2", 560, 850, 0.35), ("−1", 250, 975, 0.8), ("−3", 600, 1095, 1.25)]):      # red-pen marks landing
        if t < st: continue
        a = ease((t - st) / 0.25); P.hand(im, mk or txt, (x + (48 if mk else 0), y), 150, FLAG, a)
        d.arc((x - 40, y - 10, x + 190, y + 190), 20, 20 + int(340 * a), fill=FLAG, width=7)
    return im

_base = {}
def card_base(S):
    if S["tag"] in _base: return _base[S["tag"]]
    im = Image.new("RGB", (W, H), PAPER); cw, ch = X1 - X0, CARD_Y1 - CARD_Y0
    sh, pad = P.shadowed((cw, ch), 40); im.paste(sh, (X0 - pad, CARD_Y0 - pad), sh)
    card = Image.new("RGB", (cw, ch), (255, 255, 255)); cd = ImageDraw.Draw(card)
    for gx in range(0, cw, 48): cd.line((gx, 0, gx, ch), fill=(238, 240, 250), width=2)
    for gy in range(0, ch, 48): cd.line((0, gy, cw, gy), fill=(238, 240, 250), width=2)
    cd.rectangle((0, 0, cw, 232), fill=(255, 255, 255)); cd.line((0, 232, cw, 232), fill=(228, 230, 240), width=2)
    tf = font("Bold", 25); tw = cd.textlength(S["tag"], font=tf) + 36
    cd.rounded_rectangle((40, 30, 40 + tw, 74), 10, fill=(234, 239, 255)); cd.text((58, 37), S["tag"], font=tf, fill=BLU)
    qf = font("Serif", 37); y = 90; ql = wrap(cd, S["q"], qf, cw - 84)
    assert len(ql) <= 3, "question too long for the card: shorten it"
    for l in ql: cd.text((40, y), l, font=qf, fill=INK); y += 46
    c = rounded(card, 40); im.paste(c, (X0, CARD_Y0), c); d = ImageDraw.Draw(im); brand(im, d)
    _base[S["tag"]] = im; return im

LY = [CARD_Y0 + 252 + i * 104 for i in range(3)]; HINT_Y = CARD_Y0 + 572; FIX_Y = CARD_Y0 + 668; FINAL_Y = CARD_Y0 + 762
def card_frame(S, T, t):
    im = card_base(S).copy(); d = ImageDraw.Draw(im); nw = S["wrong"]; hd = S["heads"]
    if t < T["scan"]: headline(d, 252, *hd["problem"], t - T["q"])
    elif t < T["flag"] + 0.35: headline(d, 252, *hd["check"], t - T["scan"])
    elif t < T["final"] + 0.5: headline(d, 252, *hd["flag"], t - T["flag"] - 0.35, b_col=FLAG)
    else: headline(d, 252, *hd["result"], t - T["final"] - 0.5, b_col=OK)
    tw = [T["w0"] + 0.1, T["w0"] + 1.1, T["w2"] + 0.1]; tflag = T["flag"] + 0.4; tfix = T["fix"] + 0.15; tfinal = T["final"] + 0.6
    # the check sweeping down the working
    if T["scan"] + 0.3 <= t < tflag + 0.2:
        k = 0 if t < T["tick"] + 0.5 else min(nw, 1 + int((t - T["tick"] - 0.5) / 0.5)) if nw > 1 else nw
        k = min(k, nw) if t >= T["tick"] + 0.5 else 0
        if t >= tflag - 0.25: k = nw
        d.rounded_rectangle((X0 + 22, LY[k] - 4, X1 - 22, LY[k] + 94), 18, fill=(240, 244, 255), outline=(206, 218, 255), width=3)
    if t >= tflag + 0.2 and t < tfix + 9:
        a = ease((t - tflag - 0.2) / 0.3); d.rounded_rectangle((X0 + 22, LY[nw] - 4, X1 - 22, LY[nw] + 94), 18, fill=mix((255, 255, 255), (255, 241, 236), a))
    for i, text in enumerate(S["lines"]):
        if t < tw[i]: continue
        col = HANDINK
        if i == nw and t >= tflag: col = mix(HANDINK, FLAG, (t - tflag) / 0.3)
        if i > nw and t >= tfix: col = mix(HANDINK, (178, 182, 198), (t - tfix) / 0.4)
        w = P.hand(im, text, (X0 + 48, LY[i]), 74, col, (t - tw[i]) / 0.8, maxw=660)
        if i >= nw and t >= tfix:
            pp = ease((t - tfix) / 0.35); d.line((X0 + 40, LY[i] + 56, X0 + 40 + (w + 16) * pp, LY[i] + 50), fill=FLAG if i == nw else (178, 182, 198), width=6)
    if T["doubt"] <= t < T["scan"] + 0.3:      # the student's own doubt: a red question mark beside the answer
        a = ease((t - T["doubt"] - 0.15) / 0.3); x = X1 - 150; y = LY[2] - 8
        if a > 0: P.hand(im, "?", (x, y), 120, FLAG, a)
    for i in range(nw + 1):                    # ticks, then the flag, as in the app
        ti = (T["tick"] + 0.55 + 0.45 * i) if i < nw else tflag
        if t < ti: continue
        a = ease((t - ti) / 0.25); cx, cy = X1 - 84, LY[i] + 46
        if i == nw: P.flag(d, cx, cy, a)
        else: P.tick(d, cx, cy, a)
    if t >= T["hint"]:
        a = ease((t - T["hint"]) / 0.35); hf = fit(d, S["hint"], "SemiBold", 35, X1 - X0 - 176)
        d.rounded_rectangle((X0 + 40, HINT_Y, X1 - 40, HINT_Y + 78), 22, fill=mix((255, 255, 255), PEACH, a))
        d.ellipse((X0 + 62, HINT_Y + 22, X0 + 96, HINT_Y + 56), outline=mix(PEACH, HINT, a), width=5)
        d.text((X0 + 114, HINT_Y + 39 - hf.size * 0.62), S["hint"], font=hf, fill=mix(PEACH, HINT, a))
    if t >= tfix:
        P.hand(im, S["fix"], (X0 + 48, FIX_Y), 72, OK, (t - tfix) / 0.8, maxw=660)
        if t >= tfix + 0.8: P.tick(d, X1 - 84, FIX_Y + 46, ease((t - tfix - 0.8) / 0.25), OK)
    if t >= tfinal:
        P.hand(im, S["final"], (X0 + 48, FINAL_Y), 76, OK, (t - tfinal) / 0.7, maxw=660)
        if t >= tfinal + 0.75: P.tick(d, X1 - 84, FINAL_Y + 48, ease((t - tfinal - 0.75) / 0.25), OK)
    return im

# ---- the real-screen kind (Test Predictor, Practice Questions): the situation on paper, then real screens from app/
_shots = {}
def shot(name, box, w):
    k = (name, box, w)
    if k not in _shots:
        src = _shots.setdefault(name, Image.open(f"{BASE}/app/{name}").convert("RGB")); h = int(w * (box[3] - box[1]) / (box[2] - box[0]))
        _shots[k] = rounded(src.resize((w, h), Image.LANCZOS, box=box), 26)
    return _shots[k]
def window(im, d, name, box, y, a, w=860):
    """A real screen crop on a soft card, sliding up as it appears. Returns (x, y, scale) for highlights."""
    c = shot(name, box, w); x = CX - w // 2; y = int(y + (1 - a) * 36)
    if a <= 0: return x, y, w / (box[2] - box[0])
    sh, pad = P.shadowed((w + 20, c.size[1] + 20), 36); im.paste(sh, (x - 10 - pad, y - 10 - pad), sh)
    d.rounded_rectangle((x - 10, y - 10, x + w + 10, y + c.size[1] + 10), 34, fill=(236, 240, 255)); im.paste(c, (x, y), c); return x, y, w / (box[2] - box[0])
def ring(d, win, box, src, a, col=None):
    """Highlight a part of the screen: src is the rectangle in the screenshot's own pixels."""
    if a <= 0: return
    x, y, k = win; r = (x + (src[0] - box[0]) * k - 10, y + (src[1] - box[1]) * k - 8, x + (src[2] - box[0]) * k + 10, y + (src[3] - box[1]) * k + 8)
    d.rounded_rectangle(r, 16, outline=mix(PAPER, col or FLAG, a), width=6)
SAMPLE_TOP, SAMPLE_SEC = (0, 36, 860, 350), (18, 590, 700, 898)
def notice_base(S):
    if ("n", S["tag"]) in _base: return _base[("n", S["tag"])]
    im = Image.new("RGB", (W, H), PAPER); cw, ch = X1 - X0, 640; y0 = 560
    sh, pad = P.shadowed((cw, ch), 40); im.paste(sh, (X0 - pad, y0 - pad), sh); d = ImageDraw.Draw(im); d.rounded_rectangle((X0, y0, X1, y0 + ch), 40, fill=(255, 255, 255))
    tf = font("Bold", 25); tw = d.textlength(S.get("paper_tag", "TEST NOTICE"), font=tf) + 36; d.rounded_rectangle((X0 + 40, y0 + 34, X0 + 40 + tw, y0 + 78), 10, fill=(234, 239, 255)); d.text((X0 + 58, y0 + 41), S.get("paper_tag", "TEST NOTICE"), font=tf, fill=BLU)
    a, b, rows = S["notice"]; d.text((X0 + 40, y0 + 104), a, font=font("Serif", 62), fill=INK); d.text((X0 + 40, y0 + 184), b, font=font("SerifItalic", 50), fill=BLU)
    d.line((X0 + 40, y0 + 270, X1 - 40, y0 + 270), fill=(228, 230, 240), width=2); y = y0 + 296
    for r in rows: d.text((X0 + 40, y), r, font=fit(d, r, "Medium", 38, cw - 80), fill=INK if r is rows[0] or r is rows[1] else MUTE); y += 58
    brand(im, d); _base[("n", S["tag"])] = im; return im
def screens_frame(S, T, t):
    hd = S["heads"]
    if t < T["scan"] - 0.12:      # the situation: the notice, and the doubt written across it
        im = notice_base(S).copy(); d = ImageDraw.Draw(im); headline(d, 252, *hd["problem"], t - T["q"])
        if t >= T["doubt"] + 0.1:
            a = (t - T["doubt"] - 0.1) / 0.8; w = P.hand(im, S["doubt"], (X0 + 150, 1068), 104, FLAG, a, maxw=700)
            if a >= 1: pp = ease((t - T["doubt"] - 0.9) / 0.3); d.line((X0 + 146, 1176, X0 + 146 + (w + 12) * pp, 1168), fill=FLAG, width=7)
        return im
    if S.get("screen") == "pq": return pq_frame(S, T, t)
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im); brand(im, d)
    if t < T["sections"] - 0.1: headline(d, 252, *hd["check"], t - T["scan"])
    elif t < T["result"] - 0.1: headline(d, 252, *hd["struct"], t - T["sections"] + 0.1)
    else: headline(d, 252, *hd["result"], t - T["result"] + 0.1, b_col=OK)
    lf = font("SemiBold", 28); d.text((64, 446), "Real screens from the StudyCrest app (sample test)", font=lf, fill=mix(PAPER, BLU, ease((t - T["scan"]) / 0.4)))
    if t < T["match"] - 0.12:      # Test Predictor itself, then the predicted test waiting in it
        window(im, d, "tp_landing.png", (20, 18, 720, 150), 500, ease((t - T["scan"]) / 0.45))
        window(im, d, "tp_landing.png", (4, 420, 770, 680), 708, ease((t - T["scan"] - 0.7) / 0.45)); return im
    w1 = window(im, d, "tp_sample.png", SAMPLE_TOP, 500, ease((t - T["match"] + 0.12) / 0.45))
    ring(d, w1, SAMPLE_TOP, (14, 146, 432, 178), ease((t - T["match"] - 1.5) / 0.3) if t < T["sections"] else 0)                 # 10 questions, 22 marks, 35 min
    if t >= T["timer"] and t < T["mark"]: ring(d, w1, SAMPLE_TOP, (40, 226, 850, 342), ease((t - T["timer"] - 0.5) / 0.3), BLU)   # Start test + the timer line
    y2 = 500 + w1[2] * (SAMPLE_TOP[3] - SAMPLE_TOP[1]) + 46
    if t >= T["sections"] - 0.1 and t < T["result"] - 0.1:
        w2 = window(im, d, "tp_sample.png", SAMPLE_SEC, y2, ease((t - T["sections"] + 0.1) / 0.45)); en = T["timer"]
        if t < en:
            k = min(2, int(3 * (t - T["sections"]) / max(0.1, en - T["sections"]))); ys = [(634, 708), (722, 794), (808, 884)][k]
            ring(d, w2, SAMPLE_SEC, (30, ys[0], 690, ys[1]), ease((t - T["sections"] - k * (en - T["sections"]) / 3) / 0.25), BLU)
        if t >= T["mark"]:      # sat with a pen, then marked: a handwritten tick-and-mark stamp over the test
            a = (t - T["mark"] - 0.9) / 0.5
            if a > 0: P.hand(im, "marked", (X1 - 400, int(y2) + 262), 84, OK, a); P.tick(d, X1 - 440, int(y2) + 310, ease(a), OK)
    elif t >= T["result"] - 0.1:
        a = ease((t - T["result"] + 0.1) / 0.45); window(im, d, "tp_landing.png", (20, 462, 756, 672), y2, a)
        if t >= T["result"] + 0.5: P.hand(im, "done!", (X1 - 330, int(y2) + 300), 110, OK, (t - T["result"] - 0.5) / 0.5)
    return im

PQ_YOURS, PQ_NEW = (30, 30, 738, 210), (832, 30, 1540, 210)
def pq_frame(S, T, t):
    """Practice Questions: your question, then the new one written from it (real screen app/pq.png), then the real line-by-line check (app/check.png)."""
    hd = S["heads"]; im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im); brand(im, d); res = t >= T["result"] - 0.1
    if t < T["sections"] - 0.1: headline(d, 252, *hd["check"], t - T["scan"])
    elif t < T["mark"] - 0.1: headline(d, 252, *hd["struct"], t - T["sections"] + 0.1)
    elif not res: headline(d, 252, *hd["mark"], t - T["mark"] + 0.1)
    else: headline(d, 252, *hd["result"], t - T["result"] + 0.1, b_col=OK)
    lf = font("SemiBold", 28); d.text((64, 446), "Real screens from the StudyCrest app", font=lf, fill=mix(PAPER, BLU, ease((t - T["scan"]) / 0.4)))
    if t >= T["mark"] - 0.1 and not res:      # the check: a tick, a flag on the exact step and a hint
        box = (62, 56, 702, 366); w3 = window(im, d, "check.png", box, 520, ease((t - T["mark"] + 0.1) / 0.45))
        ring(d, w3, box, (96, 196, 672, 252), ease((t - T["mark"] - 0.9) / 0.3) if t < T["mark"] + 1.7 else 0); ring(d, w3, box, (100, 262, 668, 336), ease((t - T["mark"] - 1.7) / 0.3), BLU); return im
    w1 = window(im, d, "pq.png", PQ_YOURS, 500, 1.0 if res else ease((t - T["scan"]) / 0.45)); h1 = int(w1[2] * (PQ_YOURS[3] - PQ_YOURS[1])); y2 = 500 + h1 + 112
    a2 = 1.0 if res else ease((t - T["match"] + 0.1) / 0.45)
    if a2 > 0:      # the arrow from your question down to the new one
        cy = 500 + h1 + 56; col = mix(PAPER, BLU, a2); d.line((CX, cy - 26, CX, cy + 20), fill=col, width=9); d.line((CX - 24, cy - 2, CX, cy + 24, CX + 24, cy - 2), fill=col, width=9, joint="curve")
    w2 = window(im, d, "pq.png", PQ_NEW, y2, a2)
    if T["sections"] <= t < T["timer"]:
        a = ease((t - T["sections"] - 0.1) / 0.3); ring(d, w1, PQ_YOURS, (56, 56, 286, 88), a, BLU); ring(d, w2, PQ_NEW, (858, 56, 1172, 88), a, BLU)
    elif T["timer"] <= t < T["mark"]: ring(d, w2, PQ_NEW, (856, 96, 1512, 184), ease((t - T["timer"] - 0.4) / 0.3), BLU)
    if res and t >= T["result"] + 0.5: P.hand(im, "new!", (X1 - 330, int(y2) + h1 + 24), 110, OK, (t - T["result"] - 0.5) / 0.5)
    return im

def cen(d, y, text, f, fill): d.text((CX - d.textlength(text, font=f) / 2, y), text, font=f, fill=fill)
def offer_frame(T, t, S=None):
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im); lg = logo(132); im.paste(lg, (CX - 66, 270), lg); cen(d, 424, "StudyCrest", font("Bold", 58), INK)
    for i, (txt, wt, col) in enumerate([("Try StudyCrest free", "Serif", INK), ("for 30 days.", "SerifItalic", BLU)]):
        a = ease((t - T["o1"] - 0.1 * i) / 0.4); cen(d, 570 + i * 112 + (1 - a) * 22, txt, fit(d, txt, wt, 96, 840), mix(PAPER, col, a))
    b = ease((t - T["o2"]) / 0.4); cen(d, 850, "$0 for your first 30 days.", font("SemiBold", 52), mix(PAPER, INK, b))
    c = ease((t - T["o3"]) / 0.4); cen(d, 946, "Cancel before day 30", font("Medium", 42), mix(PAPER, MUTE, c)); cen(d, 1002, "and you're never charged.", font("Medium", 42), mix(PAPER, MUTE, c))
    e = ease((t - T["o4"]) / 0.35); pill = "Promo code in bio at @studycrestapp" if (S or {}).get("biz") else "Promo code in bio"; pf = fit(d, pill, "SemiBold", 48, 760); bw = d.textlength(pill, font=pf) + 120
    d.rounded_rectangle((CX - bw / 2, 1110, CX + bw / 2, 1216), 53, fill=mix(PAPER, BLU, e)); cen(d, 1163 - pf.size * 0.62, pill, pf, mix(PAPER, (255, 255, 255), e))
    cen(d, 1262, "iPad  ·  iPhone  ·  Mac  ·  Web", font("Medium", 36), mix(PAPER, MUTE, e)); return im

def captions(im, tl, t):
    """Word by word, in time with the voice: the word being spoken sits in a blue pill."""
    L = tl["lines"]
    for k, (st, en, _, text, _) in enumerate(L):
        nxt = L[k + 1][0] if k + 1 < len(L) else tl["total"]
        if st - 0.04 <= t < min(en + 0.3, nxt - 0.04): break
    else: return
    d = ImageDraw.Draw(im); f = font("ExtraBold", 54); words = text.split(); wts = [len(w) + 2 for w in words]; tot = float(sum(wts)); acc = 0; cur = len(words) - 1
    for i, wgt in enumerate(wts):
        if (t - st) < (en - st) * (acc + wgt) / tot: cur = i; break
        acc += wgt
    rows = caprows(text, d); y = 1356 if len(rows) > 1 else 1398
    for row, roww in rows[:2]:
        x = CX - roww / 2
        for i, w, ww in row:
            if i == cur: d.rounded_rectangle((x - 13, y - 5, x + ww + 13, y + 71), 17, fill=BLU)
            d.text((x, y), w, font=f, fill=(255, 255, 255) if i == cur else (INK if i < cur else (150, 152, 162))); x += ww + 16
        y += 84

def frame(key, t):
    S = FIX[key]; tl = timeline(key); T = {l[4]: l[0] for l in tl["lines"]}
    if t < T["q"] - 0.12: im = hook_frame(S, t)
    elif t >= T["o1"] - 0.12: im = offer_frame(T, t, S)
    elif S.get("kind") == "screens": im = screens_frame(S, T, t)
    else: im = card_frame(S, T, t)
    captions(im, tl, t); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 9), fill=(228, 226, 220)); d.rectangle((0, 0, W * min(1.0, t / tl["total"]), 9), fill=BLU); return im

def cover(key):
    """Designed cover: the problem as the headline, inside the centre square so the profile grid keeps it."""
    S = FIX[key]; im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lg = logo(84); f = font("Bold", 58); w = d.textlength("StudyCrest", font=f); x = int((W - w - 84 - 22) / 2); im.paste(lg, (x, 470), lg); d.text((x + 106, 478), "StudyCrest", font=f, fill=INK)
    lines = S["cover"]; size = min(fit(d, tx, "Serif", 132, W - 150, 70).size for tx in lines); y = 630
    for i, tx in enumerate(lines): centered(d, W, y, tx, font("SerifItalic" if i == len(lines) - 1 else "Serif", size), BLU if i == len(lines) - 1 else INK); y += int(size * 1.14)
    y += 40; sh, pad = P.shadowed((900, 190), 40); im.paste(sh, (90 - pad, y - pad), sh); d.rounded_rectangle((90, y, 990, y + 190), 40, fill=(255, 255, 255))
    if S.get("kind") == "screens": P.hand(im, S["cover_hand"], (140, y + 36), 104, HANDINK, 1.0, maxw=660); P.hand(im, "?", (880, y + 22), 130, FLAG, 1.0)
    else: P.hand(im, S["lines"][S["wrong"]], (140, y + 42), 92, HANDINK, 1.0, maxw=660); P.flag(d, 900, y + 95, 1.0)
    tf = font("Bold", 34); tag = "FIXED WITH STUDYCREST · " + S["tag"].split(" · ")[0]; tw = d.textlength(tag, font=tf) + 60; cy = y + 240
    d.rounded_rectangle(((W - tw) / 2, cy, (W + tw) / 2, cy + 70), 16, fill=(226, 233, 255)); centered(d, W, cy + 14, tag, tf, BLU); return im

def caption(key):
    S = FIX[key]
    body = S.get("body") or "StudyCrest checks every line of your working while you write: a tick when it's right, a flag on the exact step that's wrong, and a hint to fix it."
    return (f"{S['hook_caption']}\n\n{body}\n\n"
            f"Try StudyCrest free for 30 days with the promo code in {'the bio at @studycrestapp' if S.get('biz') else 'our bio'}. You pay $0 for the first 30 days, and if you cancel before day 30 you're never charged.\n\n"
            f"#studytok #studytips #studentlife #examseason {S['hashtags']}")

if __name__ == "__main__":
    mode, key = sys.argv[1], sys.argv[2]
    if mode == "audio": sys.exit(0 if build_audio(key) else 1)
    elif mode == "caption": print(caption(key))
    elif mode == "cover": cover(key).save(sys.argv[3], quality=92); print("cover", sys.argv[3])
    elif mode == "stills":
        tl = timeline(key); ts = [float(x) for x in sys.argv[3:]] or [0.0, 1.5] + [round(l[0] + 0.75 * (l[1] - l[0]), 2) for l in tl["lines"][1:]] + [tl["total"] - 0.3]
        cols = 6; rows = (len(ts) + 1 + cols - 1) // cols; sheet = Image.new("RGB", (cols * 324, rows * 576), (40, 40, 40))
        ims = [frame(key, t) for t in ts] + [cover(key)]
        for i, im in enumerate(ims):
            th = im.resize((324, 576), Image.LANCZOS); dd = ImageDraw.Draw(th)      # guides: the areas TikTok covers
            if i < len(ts): dd.line((0, 45, 324, 45), fill=(255, 0, 255)); dd.line((0, 462, 324, 462), fill=(255, 0, 255)); dd.line((279, 0, 279, 576), fill=(255, 0, 255))
            sheet.paste(th, ((i % cols) * 324, (i // cols) * 576))
        sheet.save(f"{BASE}/fix-{key}.jpg", quality=88); print("stills", ts)
    elif mode == "render":
        tl = timeline(key); os.makedirs(BASE + "/silent", exist_ok=True); os.makedirs(BASE + "/out", exist_ok=True); sil = f"{BASE}/silent/fix-{key}.mp4"; out = f"{BASE}/out/fix-{key}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sil], stdin=subprocess.PIPE)
        for i in range(int(tl["total"] * FPS)): p.stdin.write(frame(key, i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sil, "-i", f"{BASE}/wav/fix-{key}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        import voice
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", out, "-ac", "1", "-ar", "48000", "-f", "f64le", "-"], capture_output=True, check=True); a = np.frombuffer(r.stdout, dtype="<f8")
        heard = " ".join(voice.transcribe(a[int(s * 48000) - 4800: int(e * 48000) + 7200]) for s, e, *_ in tl["lines"])
        print("rendered", out, "\ntranscript of the finished audio:", heard)
