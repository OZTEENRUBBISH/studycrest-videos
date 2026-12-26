"""StudyCrest CHALLENGE reels (owner's instruction, 9 Dec 2026): more engaging, more sign-ups.

The Problem -> Fix reels (fix.py) were calm, 30+ seconds long and a quarter of each one was an offer card; views fell
after the switch. This format turns the same checked working into a game the viewer plays:

  0 s      the working is ALREADY on screen with a huge hook ("Only ONE line is wrong.") and the StudyCrest badge
  ~2 s     "Three seconds. Go!"  -> 3-second countdown with ticks: numbered lines, "Comment the line number"
  ~6 s     "Time's up! It's line two."  flash, StudyCrest's check sweeps down, ticks, the flag, zoom on the slip
  ~7 s     why it's wrong (the hint), then the fixed line and the right answer in green
  ~11 s    "Comment below. Did you get it before StudyCrest?"  (comments push reach)
  ~13 s    "Try StudyCrest free. Link in bio."  end sheet: free study app + AI checks free 30 days with code STUDY30
  total 14 to 22 s, dark and bold, big type, so it reads on a phone with the sound off.

  challenge.py audio <key>    narration (voice.py) + countdown ticks + music bed; must print "all lines fit"
  challenge.py stills <key>   contact sheet ch-<key>.jpg (pink lines = areas Instagram/TikTok cover): LOOK at it
  challenge.py render <key>   out/ch-<key>.mp4 and a transcript of the finished audio
  challenge.py cover <key> <path.jpg>
  challenge.py caption <key>

Honesty rules for every entry: check every number by running the arithmetic; the wrong line must really lead to the
wrong answer and the fix to the right one; only claim what StudyCrest does. "Free" claims stay exact: the StudyCrest
app is free to use (notes, documents, grade calculator, timer, sync; no card needed); AI checks, Test Predictor and
Practice Questions are Pro, free for the first 30 days with the code STUDY30. No statistics, testimonials or user numbers.
"""
import os, sys, json, wave, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from brand import font, logo, ease, mix, fit, wrap, rounded
import pilot as P

BASE = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 30
CX, X0, X1 = 490, 50, 930                       # everything centred on x = 490; the right 150 px stay clear
BG, BG2 = (8, 11, 28), (24, 38, 104)
YEL, WHITE, DIM = (255, 210, 48), (255, 255, 255), (152, 162, 204)
RED, GRN, BLUE = (226, 58, 46), (22, 163, 98), (72, 112, 255)
INK, HANDINK, PEACH, HINTC = (18, 22, 40), (24, 34, 98), (255, 238, 226), (160, 50, 16)
CARD_Y0, CARD_Y1 = 560, 1398
LY = [CARD_Y0 + 254 + i * 110 for i in range(3)]; HINT_Y = CARD_Y0 + 588; FIX_Y = CARD_Y0 + 664; FINAL_Y = CARD_Y0 + 738
CAP_Y = 1420                                    # caption / countdown zone, ends above y = 1540
COUNT = 3.0
CODE = "STUDY30"

# hook headline (shown; *word* = highlighted) and the line that is said
HOOKS = {
    "one-line":    (["Only *ONE* line", "is wrong."], "Only one line is wrong. Find it!"),
    "teacher":     (["Your teacher", "takes *marks* here."], "Your teacher takes marks here. Where?"),
    "looks-right": (["Looks right.", "*It isn't.*"], "This looks right. It isn't. Find the slip!"),
    "one-slip":    (["One slip.", "*Marks gone.*"], "One slip, and the marks are gone. Spot it?"),
}

# Entries. why = the spoken reason (4 to 10 words); fix_say = the spoken fix + answer; *_show = caption text.
CH = {
 # 20 mA = 0.020 A; V = 0.020 x 4700 = 94 V. Wrong: 20 x 4700 = 94,000 V (milliamps used as amps).
 "engineering-ohms": dict(tag="ENGINEERING · OHM'S LAW", hook="one-line",
    q="A 4,700 ohm resistor carries a current of 20 mA. Find the voltage across it.",
    lines=["V = I × R", "= 20 × 4700", "= 94,000 V"], wrong=1,
    hint="20 mA is 0.020 A, not 20 A", fix="= 0.020 × 4700", final="= 94 V",
    why="The current's in milliamps, not amps.", why_show="The current's in milliamps, not amps.",
    fix_say="Fix it, and it's ninety-four volts.", fix_show="Fix it, and it's 94 volts.",
    result=["*94 V*,", "not 94,000."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#engineering #engineeringstudent #ohmslaw #physics"),
 # 40% markup on $80: 80 x 1.40 = $112. Wrong: 80 x 41 = $3,280 (40% used as 40, plus the 1).
 "accounting-markup": dict(tag="ACCOUNTING · MARKUP", hook="teacher",
    q="A jacket costs the shop $80. It adds a 40% markup. What is the selling price?",
    lines=["Price = cost × (1 + markup)", "= 80 × (1 + 40)", "= $3,280"], wrong=1,
    hint="40% as a decimal is 0.40", fix="= 80 × (1 + 0.40)", final="= $112",
    why="Forty percent is zero point four, not forty.", why_show="40% is 0.4, not 40.",
    fix_say="Fix it, and it's one hundred and twelve dollars.", fix_show="Fix it, and it's $112.",
    result=["*$112*,", "not $3,280."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#accounting #business #commerce #finance"),
 # Revenue $40m -> $50m: change 10; 10 / 40 x 100 = 25%. Wrong: 10 / 50 x 100 = 20% (divided by the new value).
 "biz-finance-percent-change": dict(tag="FINANCE · PERCENTAGE CHANGE", hook="looks-right",
    q="A company's revenue rose from $40 million to $50 million. Find the percentage change.",
    lines=["% change = change ÷ old × 100", "= 10 ÷ 50 × 100", "= 20%"], wrong=1,
    hint="Divide by the old value, 40, not 50", fix="= 10 ÷ 40 × 100", final="= 25%",
    why="Divide by the old value, not the new one.", why_show="Divide by the old value, not the new one.",
    fix_say="Fix it, and it's twenty-five percent.", fix_show="Fix it, and it's 25%.",
    result=["*25%*,", "not 20%."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#finance #business #commerce #businessstudent"),
 # 0.5 g = 500 mg; 500 / 250 = 2 tablets. Wrong: 0.5 / 250 = 0.002 tablets (grams used as milligrams).
 "nursing-tablets": dict(tag="NURSING · DOSAGE", hook="one-slip",
    q="A patient is prescribed 0.5 g of a medicine. Each tablet is 250 mg. How many tablets?",
    lines=["Tablets = dose ÷ strength", "= 0.5 ÷ 250", "= 0.002 tablets"], wrong=1,
    hint="0.5 g is 500 mg, not 0.5 mg", fix="= 500 ÷ 250", final="= 2 tablets",
    why="The dose is in grams, not milligrams.", why_show="The dose is in grams, not milligrams.",
    fix_say="Fix it, and you get two tablets.", fix_show="Fix it, and you get 2 tablets.",
    result=["*2 tablets*,", "not 0.002."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#nursing #nursingstudent #nursingschool #dosagecalculations"),
 # 2x − 6 = 10: add 6, 2x = 16, x = 8 (check 2 x 8 − 6 = 10). Wrong: 2x = 10 − 6 = 4, x = 2 (6 subtracted instead of added; 2 x 2 − 6 = −2).
 "maths-equation": dict(tag="MATHS · EQUATIONS", hook="looks-right",
    q="Solve the equation 2x − 6 = 10 to find x.",
    lines=["2x − 6 = 10", "2x = 10 − 6", "x = 2"], wrong=1,
    hint="Add 6 to both sides: 10 + 6", fix="2x = 10 + 6", final="x = 8",
    why="You add six to both sides, not subtract.", why_show="You add 6 to both sides, not subtract.",
    fix_say="Fix it, and the answer is eight.", fix_show="Fix it, and the answer is 8.",
    result=["*x = 8*,", "not x = 2."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#maths #math #algebra #mathstudent"),
 # 45 min = 0.75 h; 90 / 0.75 = 120 km/h. Wrong: 90 / 45 = 2 km/h (minutes used as hours).
 "physics-speed": dict(tag="PHYSICS · AVERAGE SPEED", hook="one-line",
    q="A car travels 90 km in 45 minutes. Find its average speed in km/h.",
    lines=["speed = distance ÷ time", "= 90 ÷ 45", "= 2 km/h"], wrong=1,
    hint="45 minutes is 0.75 h, not 45 h", fix="= 90 ÷ 0.75", final="= 120 km/h",
    why="The time's in minutes, not hours.", why_show="The time's in minutes, not hours.",
    fix_say="Fix it, and it's one hundred and twenty kilometres an hour.", fix_show="Fix it, and it's 120 km/h.",
    result=["*120 km/h*,", "not 2."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#physics #physicsstudent #science #stem"),
 # 250 mL = 0.250 L; n = 2 x 0.250 = 0.5 mol. Wrong: 2 x 250 = 500 mol (millilitres used as litres).
 "chemistry-concentration": dict(tag="CHEMISTRY · MOLES", hook="teacher",
    q="A flask holds 250 mL of a 2 mol/L salt solution. How many moles of salt are in it?",
    lines=["n = c × V", "= 2 × 250", "= 500 mol"], wrong=1,
    hint="250 mL is 0.250 L, not 250 L", fix="= 2 × 0.250", final="= 0.5 mol",
    why="The volume's in millilitres, not litres.", why_show="The volume's in millilitres, not litres.",
    fix_say="Fix it, and you get half a mole.", fix_show="Fix it, and you get 0.5 mol.",
    result=["*0.5 mol*,", "not 500."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # 4 + 8 + 9 + 11 = 32; four scores, 32 / 4 = 8. Wrong: 32 / 5 = 6.4 (divided by five, but there are four scores).
 "statistics-mean": dict(tag="STATISTICS · MEAN", hook="one-slip",
    q="A student scores 4, 8, 9 and 11 on four quizzes. Find the mean score.",
    lines=["mean = sum ÷ count", "= 32 ÷ 5", "= 6.4"], wrong=1,
    hint="There are 4 scores, so divide by 4", fix="= 32 ÷ 4", final="= 8",
    why="There are four scores, not five.", why_show="There are 4 scores, not 5.",
    fix_say="Fix it, and the mean is eight.", fix_show="Fix it, and the mean is 8.",
    result=["*Mean = 8*,", "not 6.4."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#statistics #stats #maths #datascience"),
 # 6 months = 0.5 years; I = 5000 x 0.12 x 0.5 = $300. Wrong: 5000 x 0.12 x 6 = $3,600 (months used as years).
 "finance-interest-months": dict(tag="FINANCE · SIMPLE INTEREST", hook="looks-right",
    q="You borrow $5,000 at 12% simple interest a year. Find the interest for 6 months.",
    lines=["I = P × r × t", "= 5000 × 0.12 × 6", "= $3,600"], wrong=1,
    hint="6 months is 0.5 years, not 6", fix="= 5000 × 0.12 × 0.5", final="= $300",
    why="Six months is half a year, not six.", why_show="6 months is half a year, not 6.",
    fix_say="Fix it, and it's three hundred dollars.", fix_show="Fix it, and it's $300.",
    result=["*$300*,", "not $3,600."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#finance #financestudent #business #commerce"),
 # Real rate = nominal − inflation = 7 − 3 = 4%. Wrong: 7 + 3 = 10% (inflation added instead of subtracted).
 "economics-real-interest": dict(tag="ECONOMICS · REAL INTEREST RATE", hook="one-line",
    q="A bank pays 7% interest a year and inflation is 3%. Estimate the real interest rate.",
    lines=["real = nominal − inflation", "= 7 + 3", "= 10%"], wrong=1,
    hint="Take inflation off: 7 − 3, not 7 + 3", fix="= 7 − 3", final="= 4%",
    why="You subtract inflation, you don't add it.", why_show="You subtract inflation, you don't add it.",
    fix_say="Fix it, and the real rate is four percent.", fix_show="Fix it, and the real rate is 4%.",
    result=["*4%*,", "not 10%."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#economics #economicsstudent #business #commerce"),
 # 500 g = 0.5 kg; F = m x a = 0.5 x 4 = 2 N. Wrong: 500 x 4 = 2000 N (grams used as kilograms).
 "physics-force-grams": dict(tag="PHYSICS · FORCE", hook="teacher",
    q="A 500 g ball accelerates at 4 m/s². Find the net force on the ball.",
    lines=["F = m × a", "= 500 × 4", "= 2000 N"], wrong=1,
    hint="500 g is 0.5 kg, not 500", fix="= 0.5 × 4", final="= 2 N",
    why="Five hundred grams is half a kilogram.", why_show="500 g is half a kilogram.",
    fix_say="Fix it, and the force is only two.", fix_show="Fix it, and the force is only 2 N.",
    result=["*2 N*,", "not 2000 N."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#physics #physicsstudent #science #stem"),
 # n = m / M = 36 / 18 = 2 mol. Wrong: 18 / 36 = 0.5 mol (molar mass divided by mass: the fraction is upside down).
 "chemistry-moles": dict(tag="CHEMISTRY · MOLES", hook="one-slip",
    q="A beaker holds 36 g of water. Its molar mass is 18 g/mol. How many moles is that?",
    lines=["n = m ÷ M", "= 18 ÷ 36", "= 0.5 mol"], wrong=1,
    hint="Mass goes on top: 36 ÷ 18", fix="= 36 ÷ 18", final="= 2 mol",
    why="Divide the mass by the molar mass.", why_show="Divide the mass by the molar mass.",
    fix_say="Fix it, and it's two moles.", fix_show="Fix it, and it's 2 moles.",
    result=["*2 mol*,", "not 0.5 mol."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # 2 + 3 x 4: multiply first, 3 x 4 = 12, 2 + 12 = 14. Wrong: 2 + 3 = 5 first, 5 x 4 = 20 (added before multiplying).
 "maths-order": dict(tag="MATHS · ORDER OF OPERATIONS", hook="one-line",
    q="Work out 2 + 3 × 4 without a calculator. Show your working.",
    lines=["2 + 3 × 4", "= 5 × 4", "= 20"], wrong=1,
    hint="Multiply first: 3 × 4 = 12", fix="= 2 + 12", final="= 14",
    why="You multiply before you add.", why_show="You multiply before you add.",
    fix_say="Fix it, and the answer is fourteen.", fix_show="Fix it, and the answer is 14.",
    result=["*14*,", "not 20."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#maths #math #bodmas #mathstudent"),
 # Break-even units = fixed ÷ (price − cost) = 6000 / (30 − 10) = 6000 / 20 = 300. Wrong: 6000 / (30 + 10) = 6000 / 40 = 150 (cost added instead of subtracted).
 "accounting-breakeven": dict(tag="ACCOUNTING · BREAK-EVEN", hook="looks-right",
    q="Fixed costs are $6,000. A shirt sells for $30 and costs $10 to make. Find the break-even units.",
    lines=["units = fixed ÷ (price − cost)", "= 6000 ÷ (30 + 10)", "= 150 units"], wrong=1,
    hint="Take the cost off: 30 − 10, not 30 + 10", fix="= 6000 ÷ (30 − 10)", final="= 300 units",
    why="You subtract the cost, you don't add it.", why_show="You subtract the cost, you don't add it.",
    fix_say="Fix it, and it's three hundred units.", fix_show="Fix it, and it's 300 units.",
    result=["*300 units*,", "not 150."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#accounting #accountingstudent #breakeven #business"),
 # 25% of 80 = 0.25 x 80 = 20; sale price = 80 − 20 = $60. Wrong: 80 − 25 = $55 (25% taken off as $25).
 "finance-discount": dict(tag="FINANCE · DISCOUNTS", hook="teacher",
    q="An $80 jacket is 25% off. Find the sale price.",
    lines=["price = 80 − 25% of 80", "= 80 − 25", "= $55"], wrong=1,
    hint="25% of 80 is 20, not 25", fix="= 80 − 20", final="= $60",
    why="Twenty-five percent of eighty is twenty.", why_show="25% of 80 is 20.",
    fix_say="Fix it, and the answer is sixty dollars.", fix_show="Fix it, and the answer is $60.",
    result=["*$60*,", "not $55."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#finance #maths #percentages #businessstudent"),
 # Efficiency = output ÷ input × 100 = 400 / 500 × 100 = 80%. Wrong: 500 / 400 × 100 = 125% (input and output swapped).
 "engineering-efficiency": dict(tag="ENGINEERING · EFFICIENCY", hook="one-slip",
    q="A motor takes in 500 W of power and puts out 400 W. Find its efficiency.",
    lines=["eff = output ÷ input × 100", "= 500 ÷ 400 × 100", "= 125%"], wrong=1,
    hint="Output is 400 W, input is 500 W", fix="= 400 ÷ 500 × 100", final="= 80%",
    why="The output goes on top, not the input.", why_show="The output goes on top, not the input.",
    fix_say="Fix it, and it's eighty percent.", fix_show="Fix it, and it's 80 percent.",
    result=["*80%*,", "not 125%."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#engineering #engineeringstudent #physics #stem"),
 # Median of 7, 3, 9, 5, 1: sorted 1, 3, 5, 7, 9, middle = 5. Wrong: middle of the unsorted list = 9.
 "statistics-median": dict(tag="STATISTICS · THE MEDIAN", hook="one-line",
    q="Find the median of the scores 7, 3, 9, 5, 1.",
    lines=["median = middle value", "list: 7, 3, 9, 5, 1", "= 9"], wrong=1,
    hint="Sort the list first", fix="sorted: 1, 3, 5, 7, 9", final="= 5",
    why="The scores aren't in order yet.", why_show="The scores aren't in order yet.",
    fix_say="Sort them, and the median is five.", fix_show="Sort them, and the median is 5.",
    result=["*5*,", "not 9."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#statistics #maths #median #statsstudent"),
 # KE = 0.5 x m x v² = 0.5 x 2 x 3² = 0.5 x 2 x 9 = 9 J. Wrong: 0.5 x 2 x 3 = 3 J (the speed not squared).
 "physics-kinetic-energy": dict(tag="PHYSICS · KINETIC ENERGY", hook="looks-right",
    q="A 2 kg ball moves at 3 m/s. Find its kinetic energy.",
    lines=["KE = 0.5 × m × v²", "= 0.5 × 2 × 3", "= 3 J"], wrong=1,
    hint="v² is 3 × 3 = 9, not 3", fix="= 0.5 × 2 × 9", final="= 9 J",
    why="The speed has to be squared.", why_show="The speed has to be squared.",
    fix_say="Square it, and the answer is nine.", fix_show="Square it, and the answer is 9 J.",
    result=["*9 J*,", "not 3 J."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#physics #physicsstudent #kineticenergy #stem"),
 # y = x² − 4 at x = −3: (−3)² = 9, 9 − 4 = 5. Wrong: −9 − 4 = −13 (the square of a negative left negative).
 "maths-negative-square": dict(tag="MATHS · SUBSTITUTION", hook="teacher",
    q="Find the value of y = x² − 4 when x = −3.",
    lines=["y = x² − 4", "= −9 − 4", "= −13"], wrong=1,
    hint="(−3) × (−3) is +9, not −9", fix="= 9 − 4", final="= 5",
    why="Squaring a negative gives a positive.", why_show="Squaring a negative gives a positive.",
    fix_say="Fix it, and the answer is five.", fix_show="Fix it, and the answer is 5.",
    result=["*5*,", "not −13."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#maths #mathstudent #algebra #gcsemaths"),
 # 1 L = 1000 mL; rate = 1000 ÷ 8 = 125 mL/h. Wrong: 1 ÷ 8 = 0.125 mL/h (litres used as millilitres).
 "nursing-infusion-rate": dict(tag="NURSING · INFUSION RATE", hook="one-slip",
    q="A patient needs 1 L of saline over 8 hours. Find the rate in mL per hour.",
    lines=["Rate = volume ÷ time", "= 1 ÷ 8", "= 0.125 mL/h"], wrong=1,
    hint="1 L is 1000 mL, not 1 mL", fix="= 1000 ÷ 8", final="= 125 mL/h",
    why="The volume's in litres, not millilitres.", why_show="The volume's in litres, not millilitres.",
    fix_say="Fix it, and you get one hundred and twenty-five.", fix_show="Fix it, and you get 125 mL/h.",
    result=["*125 mL/h*,", "not 0.125."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#nursing #nursingstudent #nursingschool #dosagecalculations"),
 # 25 °C in kelvin: 25 + 273 = 298 K. Wrong: 25 − 273 = −248 K (273 subtracted instead of added; kelvin is never negative).
 "chemistry-kelvin": dict(tag="CHEMISTRY · TEMPERATURE", hook="one-line",
    q="A gas is at 25 °C. Convert this temperature to kelvin.",
    lines=["K = °C + 273", "= 25 − 273", "= −248 K"], wrong=1,
    hint="Add 273: 25 + 273, not 25 − 273", fix="= 25 + 273", final="= 298 K",
    why="You add two hundred and seventy-three, not subtract.", why_show="You add 273, not subtract.",
    fix_say="Fix it, and it's two hundred and ninety-eight kelvin.", fix_show="Fix it, and it's 298 kelvin.",
    result=["*298 K*,", "not −248."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # PED = % change in quantity ÷ % change in price = 20 ÷ 10 = 2 (elastic). Wrong: 10 ÷ 20 = 0.5 (price change put on top).
 "economics-elasticity": dict(tag="ECONOMICS · ELASTICITY", hook="looks-right",
    q="Price rises 10% and quantity demanded falls 20%. Find the price elasticity of demand.",
    lines=["PED = %Q change ÷ %P change", "= 10 ÷ 20", "= 0.5"], wrong=1,
    hint="Quantity goes on top: 20 ÷ 10", fix="= 20 ÷ 10", final="= 2",
    why="The quantity change goes on top, not price.", why_show="The quantity change goes on top, not price.",
    fix_say="Fix it, and you get two.", fix_show="Fix it, and you get 2.",
    result=["*2*,", "not 0.5."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#economics #economicsstudent #microeconomics #business"),
 # 20 cm = 0.2 m; torque = 50 x 0.2 = 10 N m. Wrong: 50 x 20 = 1000 N m (centimetres used as metres).
 "engineering-torque": dict(tag="ENGINEERING · TORQUE", hook="teacher",
    q="A 50 N force pushes on a spanner 20 cm from the bolt. Find the torque in N m.",
    lines=["T = F × d", "= 50 × 20", "= 1000 N m"], wrong=1,
    hint="20 cm is 0.2 m, not 20 m", fix="= 50 × 0.2", final="= 10 N m",
    why="The distance is in centimetres, not metres.", why_show="The distance is in centimetres, not metres.",
    fix_say="Fix it, and the torque is ten.", fix_show="Fix it, and you get 10 N m.",
    result=["*10 N m*,", "not 1000."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#engineering #engineeringstudent #physics #stem"),
 # Range of 4, 9, 2, 7: highest 9, lowest 2, 9 - 2 = 7. Wrong: 9 - 4 = 5 (the first score taken as the lowest).
 "statistics-range": dict(tag="STATISTICS · THE RANGE", hook="one-slip",
    q="Find the range of the scores 4, 9, 2, 7.",
    lines=["range = highest − lowest", "= 9 − 4", "= 5"], wrong=1,
    hint="The lowest score is 2, not 4", fix="= 9 − 2", final="= 7",
    why="Four isn't the lowest score here.", why_show="4 isn't the lowest score here.",
    fix_say="Fix it, and the range is seven.", fix_show="Fix it, and the range is 7.",
    result=["*7*,", "not 5."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#statistics #maths #statsstudent #datascience"),
 # a = (v - u) / t = (30 - 10) / 5 = 20 / 5 = 4 m/s². Wrong: 30 / 5 = 6 m/s² (the starting speed not subtracted).
 "physics-acceleration": dict(tag="PHYSICS · ACCELERATION", hook="one-line",
    q="A car goes from 10 m/s to 30 m/s in 5 seconds. Find its acceleration.",
    lines=["a = (v − u) ÷ t", "= 30 ÷ 5", "= 6 m/s²"], wrong=1,
    hint="v − u is 30 − 10 = 20, not 30", fix="= 20 ÷ 5", final="= 4 m/s²",
    why="The starting speed wasn't subtracted.", why_show="The starting speed wasn't subtracted.",
    fix_say="Fix it, and the acceleration is four.", fix_show="Fix it, and it's 4 m/s².",
    result=["*4 m/s²*,", "not 6."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#physics #physicsstudent #science #stem"),
 # I = P x r x t = 2000 x 0.05 x 3 = $300. Wrong: 2000 x 5 x 3 = $30,000 (5% used as 5, not 0.05).
 "finance-interest-percent": dict(tag="FINANCE · SIMPLE INTEREST", hook="looks-right",
    q="You invest $2,000 at 5% simple interest a year. Find the interest after 3 years.",
    lines=["I = P × r × t", "= 2000 × 5 × 3", "= $30,000"], wrong=1,
    hint="5% is 0.05, not 5", fix="= 2000 × 0.05 × 3", final="= $300",
    why="Five percent isn't five. Divide by one hundred.", why_show="5% isn't 5. Divide by 100.",
    fix_say="Fix it, and it's three hundred dollars.", fix_show="Fix it, and it's $300.",
    result=["*$300*,", "not $30,000."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#finance #financestudent #business #commerce"),
 # Equity = assets − liabilities = 90,000 − 35,000 = $55,000. Wrong: 90,000 + 35,000 = $125,000 (liabilities added instead of subtracted).
 "accounting-equity": dict(tag="ACCOUNTING · EQUITY", hook="teacher",
    q="A business has assets of $90,000 and liabilities of $35,000. Find the owner's equity.",
    lines=["equity = assets − liabilities", "= 90,000 + 35,000", "= $125,000"], wrong=1,
    hint="Subtract liabilities: 90,000 − 35,000", fix="= 90,000 − 35,000", final="= $55,000",
    why="Subtract the liabilities. Don't add them.", why_show="Subtract the liabilities. Don't add them.",
    fix_say="Fix it, and equity is fifty-five thousand dollars.", fix_show="Fix it, and equity is $55,000.",
    result=["*$55,000*,", "not $125,000."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#accounting #accountingstudent #business #commerce"),
 # Area of a triangle = 0.5 x base x height = 0.5 x 10 x 6 = 30 cm². Wrong: 10 x 6 = 60 cm² (the half left out).
 "maths-triangle-area": dict(tag="MATHS · AREA OF A TRIANGLE", hook="one-slip",
    q="A triangle has a base of 10 cm and a height of 6 cm. Find its area.",
    lines=["A = 0.5 × b × h", "= 10 × 6", "= 60 cm²"], wrong=1,
    hint="Halve it: 0.5 × 10 × 6", fix="= 0.5 × 10 × 6", final="= 30 cm²",
    why="You forgot to multiply by a half.", why_show="You forgot to multiply by a half.",
    fix_say="Fix it, and the area is thirty.", fix_show="Fix it, and the area is 30 cm².",
    result=["*30 cm²*,", "not 60."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#maths #mathsstudent #geometry #mathshelp"),
 # Density = mass ÷ volume = 240 ÷ 30 = 8 g/cm³. Wrong: 30 ÷ 240 = 0.125 g/cm³ (mass and volume swapped).
 "chemistry-density": dict(tag="CHEMISTRY · DENSITY", hook="one-line",
    q="A metal block has a mass of 240 g and a volume of 30 cm³. Find its density.",
    lines=["density = mass ÷ volume", "= 30 ÷ 240", "= 0.125 g/cm³"], wrong=1,
    hint="Mass goes on top: 240 ÷ 30", fix="= 240 ÷ 30", final="= 8 g/cm³",
    why="The mass and the volume are swapped.", why_show="The mass and the volume are swapped.",
    fix_say="Fix it, and the density is eight.", fix_show="Fix it, and the density is 8 g/cm³.",
    result=["*8 g/cm³*,", "not 0.125."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # 15 mg per kg for a 20 kg child: 15 x 20 = 300 mg. Wrong: 15 ÷ 20 = 0.75 mg (divided by the weight instead of multiplied).
 "nursing-dose-weight": dict(tag="NURSING · DOSE BY WEIGHT", hook="looks-right",
    q="A child weighs 20 kg. The dose is 15 mg per kg of body weight. Find the dose.",
    lines=["dose = mg per kg × weight", "= 15 ÷ 20", "= 0.75 mg"], wrong=1,
    hint="Multiply by the weight: 15 × 20", fix="= 15 × 20", final="= 300 mg",
    why="You multiply by the weight, not divide.", why_show="You multiply by the weight, not divide.",
    fix_say="Fix it, and the dose is three hundred milligrams.", fix_show="Fix it, and the dose is 300 mg.",
    result=["*300 mg*,", "not 0.75."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#nursing #nursingstudent #nursingschool #dosagecalculations"),
 # 2 red + 8 blue = 10 marbles; P(red) = 2 ÷ 10 = 0.2. Wrong: 2 ÷ 8 = 0.25 (divided by the blue marbles, not the total).
 "statistics-probability": dict(tag="STATISTICS · PROBABILITY", hook="teacher",
    q="A bag holds 2 red marbles and 8 blue marbles. One is picked at random. Find P(red).",
    lines=["P(red) = red ÷ total", "= 2 ÷ 8", "= 0.25"], wrong=1,
    hint="Total is 2 + 8 = 10: 2 ÷ 10", fix="= 2 ÷ 10", final="= 0.2",
    why="The total is ten marbles, not eight.", why_show="The total is 10 marbles, not 8.",
    fix_say="Fix it, and the probability is zero point two.", fix_show="Fix it, and the probability is 0.2.",
    result=["*0.2*,", "not 0.25."],
    hook_caption="Your teacher takes marks here. Can you see where in 3 seconds?", hashtags="#statistics #probability #maths #mathsstudent"),
 # P = I² x R = 2² x 10 = 4 x 10 = 40 W. Wrong: 2 x 10 = 20 W (the current not squared).
 "engineering-power-loss": dict(tag="ENGINEERING · POWER LOSS", hook="one-slip",
    q="A current of 2 A flows through a 10 ohm resistor. Find the power lost as heat.",
    lines=["P = I² × R", "= 2 × 10", "= 20 W"], wrong=1,
    hint="I² is 2 × 2 = 4, not 2", fix="= 4 × 10", final="= 40 W",
    why="The current has to be squared first.", why_show="The current has to be squared first.",
    fix_say="Square it, and the power is forty watts.", fix_show="Square it, and the power is 40 watts.",
    result=["*40 W*,", "not 20 W."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#engineering #engineeringstudent #electricalengineering #stem"),
 # 50 cents = $0.50; TR = 0.50 x 400 = $200. Wrong: 50 x 400 = $20,000 (cents used as dollars).
 "economics-revenue-cents": dict(tag="ECONOMICS · TOTAL REVENUE", hook="one-line",
    q="A stall sells 400 apples at 50 cents each. Find the total revenue in dollars.",
    lines=["TR = P × Q", "= 50 × 400", "= $20,000"], wrong=1,
    hint="50 cents is $0.50, not $50", fix="= 0.50 × 400", final="= $200",
    why="The price is fifty cents, not fifty dollars.", why_show="The price is 50 cents, not 50 dollars.",
    fix_say="Fix it, and it's two hundred dollars.", fix_show="Fix it, and it's $200.",
    result=["*$200*,", "not $20,000."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#economics #economicsstudent #business #commerce"),
 # 2 minutes = 120 s; P = W / t = 6000 / 120 = 50 W. Wrong: 6000 / 2 = 3000 W (minutes used as seconds).
 "physics-power-minutes": dict(tag="PHYSICS · POWER", hook="looks-right",
    q="A motor does 6,000 J of work in 2 minutes. Find its power in watts.",
    lines=["P = W ÷ t", "= 6000 ÷ 2", "= 3000 W"], wrong=1,
    hint="2 minutes is 120 s, not 2 s", fix="= 6000 ÷ 120", final="= 50 W",
    why="The time's in minutes, not seconds.", why_show="The time's in minutes, not seconds.",
    fix_say="Fix it, and it's fifty watts.", fix_show="Fix it, and it's 50 watts.",
    result=["*50 W*,", "not 3000."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#physics #physicsstudent #science #stem"),
 # Straight-line depreciation = (cost − residual) ÷ life = (12,000 − 2,000) ÷ 5 = $2,000 a year. Wrong: 12,000 ÷ 5 = $2,400 (residual value not taken off).
 "accounting-depreciation-residual": dict(tag="ACCOUNTING · DEPRECIATION", hook="teacher",
    q="A $12,000 van has a residual value of $2,000 and a 5 year life. Find the yearly depreciation.",
    lines=["D = (cost − residual) ÷ life", "= 12,000 ÷ 5", "= $2,400"], wrong=1,
    hint="Take off the $2,000 residual first", fix="= 10,000 ÷ 5", final="= $2,000",
    why="The residual value wasn't taken off first.", why_show="The residual value wasn't taken off first.",
    fix_say="Fix it, and it's two thousand dollars a year.", fix_show="Fix it, and it's $2,000 a year.",
    result=["*$2,000*,", "not $2,400."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#accounting #accountingstudent #business #commerce"),
 # Perimeter of a rectangle = 2 x (l + w) = 2 x (8 + 5) = 26 cm. Wrong: 2 x 8 + 5 = 21 cm (only the length doubled).
 "maths-perimeter": dict(tag="MATHS · PERIMETER", hook="one-slip",
    q="A rectangle is 8 cm long and 5 cm wide. Find its perimeter.",
    lines=["P = 2 × (l + w)", "= 2 × 8 + 5", "= 21 cm"], wrong=1,
    hint="Double the width too: 2 × (8 + 5)", fix="= 2 × 13", final="= 26 cm",
    why="Only the length was doubled.", why_show="Only the length was doubled.",
    fix_say="Fix it, and it's twenty-six centimetres.", fix_show="Fix it, and it's 26 cm.",
    result=["*26 cm*,", "not 21."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#maths #mathsstudent #geometry #mathshelp"),
 # Dilution: c2 = c1 x V1 ÷ V2 = 2 x 50 ÷ 200 = 0.5 mol/L. Wrong: 2 x 200 ÷ 50 = 8 mol/L (the two volumes swapped; a diluted acid cannot get stronger).
 "chemistry-dilution": dict(tag="CHEMISTRY · DILUTION", hook="one-line",
    q="50 mL of 2 mol/L acid is diluted with water to 200 mL. Find the new concentration.",
    lines=["c2 = c1 × V1 ÷ V2", "= 2 × 200 ÷ 50", "= 8 mol/L"], wrong=1,
    hint="Start volume on top: 2 × 50 ÷ 200", fix="= 2 × 50 ÷ 200", final="= 0.5 mol/L",
    why="The two volumes are swapped.", why_show="The two volumes are swapped.",
    fix_say="Fix it, and you get half a mole per litre.", fix_show="Fix it, and you get 0.5 mol/L.",
    result=["*0.5 mol/L*,", "not 8."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # Profit margin = profit ÷ revenue = (500 − 400) ÷ 500 = 100 ÷ 500 = 20%. Wrong: 100 ÷ 400 = 25% (divided by the cost, not the revenue; that is the markup).
 "finance-profit-margin": dict(tag="FINANCE · PROFIT MARGIN", hook="looks-right",
    q="A shop buys a phone for $400 and sells it for $500. Find the profit margin.",
    lines=["margin = profit ÷ revenue", "= 100 ÷ 400", "= 25%"], wrong=1,
    hint="Revenue is the $500 sale, not the $400 cost", fix="= 100 ÷ 500", final="= 20%",
    why="That's the cost, not the revenue.", why_show="That's the cost, not the revenue.",
    fix_say="Fix it, and the margin is twenty percent.", fix_show="Fix it, and the margin is 20%.",
    result=["*20%*,", "not 25%."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#finance #financestudent #business #commerce"),
 # Pressure = force ÷ area = 600 ÷ 2 = 300 Pa. Wrong: 600 × 2 = 1200 Pa (multiplied by the area instead of divided).
 "engineering-pressure": dict(tag="ENGINEERING · PRESSURE", hook="teacher",
    q="A force of 600 N presses evenly on an area of 2 m². Find the pressure.",
    lines=["P = F ÷ A", "= 600 × 2", "= 1200 Pa"], wrong=1,
    hint="Divide by the area: 600 ÷ 2", fix="= 600 ÷ 2", final="= 300 Pa",
    why="Force gets divided by area, not multiplied.", why_show="Force gets divided by area, not multiplied.",
    fix_say="Fix it, and it's three hundred pascals.", fix_show="Fix it, and it's 300 Pa.",
    result=["*300 Pa*,", "not 1200."],
    hook_caption="Your teacher takes marks here. Can you see where in 3 seconds?", hashtags="#engineering #engineeringstudent #physics #stem"),
 # Order 250 mg, syrup 125 mg in 5 mL: 250 ÷ 125 × 5 = 10 mL. Wrong: 125 ÷ 250 × 5 = 2.5 mL (dose and stock swapped).
 "nursing-syrup-volume": dict(tag="NURSING · LIQUID DOSE", hook="one-slip",
    q="The order is 250 mg. The syrup holds 125 mg in every 5 mL. Find the volume to give.",
    lines=["vol = dose ÷ stock × 5", "= 125 ÷ 250 × 5", "= 2.5 mL"], wrong=1,
    hint="Dose goes on top: 250 ÷ 125", fix="= 250 ÷ 125 × 5", final="= 10 mL",
    why="The dose goes on top, not the stock.", why_show="The dose goes on top, not the stock.",
    fix_say="Fix it, and it's ten millilitres.", fix_show="Fix it, and it's 10 mL.",
    result=["*10 mL*,", "not 2.5."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#nursing #nursingstudent #nursingschool #dosagecalculations"),
 # MPC = 0.8: multiplier k = 1 ÷ (1 − 0.8) = 1 ÷ 0.2 = 5. Wrong: 1 ÷ 0.8 = 1.25 (the MPC not taken away from 1).
 "economics-multiplier": dict(tag="ECONOMICS · MULTIPLIER", hook="one-line",
    q="The marginal propensity to consume (MPC) is 0.8. Find the multiplier.",
    lines=["k = 1 ÷ (1 − MPC)", "= 1 ÷ 0.8", "= 1.25"], wrong=1,
    hint="1 − 0.8 is 0.2, not 0.8", fix="= 1 ÷ 0.2", final="= 5",
    why="You divide by what's left: zero point two.", why_show="You divide by what's left: 0.2.",
    fix_say="Fix it, and the multiplier is five.", fix_show="Fix it, and the multiplier is 5.",
    result=["*5*,", "not 1.25."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#economics #economicsstudent #macroeconomics #commerce"),
 # 40 cm = 0.4 m; work = F x d = 25 x 0.4 = 10 J. Wrong: 25 x 40 = 1000 J (centimetres used as metres).
 "physics-work-cm": dict(tag="PHYSICS · WORK DONE", hook="looks-right",
    q="A 25 N force pushes a box 40 cm along a bench. Find the work done in joules.",
    lines=["W = F × d", "= 25 × 40", "= 1000 J"], wrong=1,
    hint="40 cm is 0.4 m, not 40 m", fix="= 25 × 0.4", final="= 10 J",
    why="The distance is in centimetres, not metres.", why_show="The distance is in centimetres, not metres.",
    fix_say="Fix it, and it's ten joules.", fix_show="Fix it, and it's 10 joules.",
    result=["*10 J*,", "not 1000."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#physics #physicsstudent #science #stem"),
 # z = (x - mean) / sd = (80 - 65) / 5 = 15 / 5 = 3. Wrong: 80 / 5 = 16 (the mean not taken off first).
 "statistics-z-score": dict(tag="STATISTICS · Z-SCORE", hook="teacher",
    q="A test has a mean of 65 and a standard deviation of 5. Find the z-score for a mark of 80.",
    lines=["z = (x − mean) ÷ sd", "= 80 ÷ 5", "= 16"], wrong=1,
    hint="Take off the mean first: 80 − 65", fix="= 15 ÷ 5", final="= 3",
    why="The mean wasn't taken off first.", why_show="The mean wasn't taken off first.",
    fix_say="Fix it, and the z-score is three.", fix_show="Fix it, and the z-score is 3.",
    result=["*3*,", "not 16."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#statistics #statisticsstudent #maths #datascience"),
 # Current ratio = current assets ÷ current liabilities = 50,000 ÷ 20,000 = 2.5. Wrong: 20,000 ÷ 50,000 = 0.4 (the two swapped).
 "accounting-current-ratio": dict(tag="ACCOUNTING · CURRENT RATIO", hook="one-slip",
    q="Current assets are $50,000 and current liabilities are $20,000. Find the current ratio.",
    lines=["ratio = assets ÷ liabilities", "= 20,000 ÷ 50,000", "= 0.4"], wrong=1,
    hint="Assets go on top: 50,000 ÷ 20,000", fix="= 50,000 ÷ 20,000", final="= 2.5",
    why="You divide the assets by the liabilities.", why_show="You divide the assets by the liabilities.",
    fix_say="Fix it, and the ratio is two point five.", fix_show="Fix it, and the ratio is 2.5.",
    result=["*2.5*,", "not 0.4."],
    hook_caption="One slip, and the marks are gone. Can you spot it in 3 seconds?", hashtags="#accounting #accountingstudent #business #commerce"),
 # Gradient = rise ÷ run = (11 − 3) ÷ (4 − 2) = 8 ÷ 2 = 4. Wrong: 2 ÷ 8 = 0.25 (the rise and the run swapped).
 "maths-gradient": dict(tag="MATHS · GRADIENT", hook="one-line",
    q="A line passes through (2, 3) and (4, 11). Find its gradient.",
    lines=["m = rise ÷ run", "= 2 ÷ 8", "= 0.25"], wrong=1,
    hint="Rise is 11 − 3 = 8, run is 4 − 2 = 2", fix="= 8 ÷ 2", final="= 4",
    why="The rise goes on top, not the run.", why_show="The rise goes on top, not the run.",
    fix_say="Fix it, and the gradient is four.", fix_show="Fix it, and the gradient is 4.",
    result=["*4*,", "not 0.25."],
    hook_caption="Only one line is wrong. Can you find it in 3 seconds?", hashtags="#maths #mathsstudent #algebra #stem"),
 # Percent yield = actual ÷ theoretical = 16 ÷ 20 = 0.8 = 80%. Wrong: 20 ÷ 16 = 1.25 = 125% (actual and theoretical swapped; a yield cannot pass 100%).
 "chemistry-percent-yield": dict(tag="CHEMISTRY · PERCENT YIELD", hook="looks-right",
    q="A reaction should make 20 g of product. Only 16 g is collected. Find the percent yield.",
    lines=["yield = actual ÷ theoretical", "= 20 ÷ 16", "= 125%"], wrong=1,
    hint="Actual is the 16 g collected, not the 20 g", fix="= 16 ÷ 20", final="= 80%",
    why="The actual yield goes on top.", why_show="The actual yield goes on top.",
    fix_say="Fix it, and the yield is eighty percent.", fix_show="Fix it, and the yield is 80%.",
    result=["*80%*,", "not 125%."],
    hook_caption="This looks right. It isn't. Can you find the slip in 3 seconds?", hashtags="#chemistry #chemistrystudent #science #stem"),
 # Rule of 72: years to double = 72 ÷ rate in percent = 72 ÷ 8 = 9 years. Wrong: 72 ÷ 0.08 = 900 years (8% used as 0.08; the rule takes the rate as a whole number).
 "finance-rule-of-72": dict(tag="FINANCE · RULE OF 72", hook="teacher",
    q="Savings earn 8% a year. Use the rule of 72 to find how long they take to double.",
    lines=["years = 72 ÷ rate", "= 72 ÷ 0.08", "= 900 years"], wrong=1,
    hint="The rule uses the rate as 8, not 0.08", fix="= 72 ÷ 8", final="= 9 years",
    why="The rule uses eight, not zero point zero eight.", why_show="The rule uses 8, not 0.08.",
    fix_say="Fix it, and it's nine years.", fix_show="Fix it, and it's 9 years.",
    result=["*9 years*,", "not 900."],
    hook_caption="Your teacher would take marks here. Where?", hashtags="#finance #financestudent #business #commerce"),
}

def say_count(n): return ["zero", "one", "two", "three", "four", "five"][n]

def script(S):
    n = S["wrong"] + 1; hs, hsay = HOOKS[S["hook"]]
    return [(hsay, "hook", "hook", hsay),
            ("Three seconds. Go!", "hook", "go", "3 seconds. Go!"),
            (f"Time's up! It's line {say_count(n)}.", "reveal", "rev", f"Time's up! It's line {n}."),
            (S["why"], "explain", "why", S["why_show"]),
            (S["fix_say"], "explain", "fix", S["fix_show"]),
            ("Comment below. Did you get it before StudyCrest?", "offer", "cta", "Comment below. Did you get it before StudyCrest?"),
            ("Try StudyCrest free. Link in bio.", "offer", "end", "Try StudyCrest free. Link in bio.")]

# ---------------------------------------------------------------- audio
_tl = {}
def timeline(key):
    if key not in _tl:
        p = f"{BASE}/timings/ch-{key}.json"
        if not os.path.exists(p): sys.exit(f"run: python3 challenge.py audio {key}")
        _tl[key] = json.load(open(p))
    return _tl[key]

def build_audio(key):
    import voice
    from soundlib import SR, place, whoosh, hit, chime, tickfx, music_bed
    from scipy import signal
    S = CH[key]; sc = script(S); lines = [(e[0], e[1]) for e in sc]
    for e in sc:
        if len(caprows(e[3])) > 2: sys.exit(f"too long for two caption rows, shorten: {e[3]!r}")
    os.makedirs(BASE + "/wav", exist_ok=True); os.makedirs(BASE + "/timings", exist_ok=True)
    _, t1 = voice.speak_lines(lines, out=f"{BASE}/wav/ch-{key}-voice.wav", lead=0.12)          # first pass: line lengths (cached)
    c0 = t1[1][1] + 0.15; at = [None, None, round(c0 + COUNT + 0.25, 3)] + [None] * (len(sc) - 3)
    path, times = voice.speak_lines(lines, out=f"{BASE}/wav/ch-{key}-voice.wav", lead=0.12, at=at)
    tot = round(times[-1][1] + 1.1, 3); n = int(tot * SR); vo = np.zeros(n); v = voice.load(path)[:n]; vo[:len(v)] = v
    T = {e[2]: times[i][0] for i, e in enumerate(sc)}; fx = np.zeros((n, 2))
    bed = music_bed(tot, bpm=118, lvl=0.06, lift_at=T["fix"])
    for k in range(int(COUNT)): place(fx, tickfx(1318 if k < COUNT - 1 else 1760, 0.075), c0 + k)              # the countdown ticks, the last one higher
    place(fx, whoosh(0.5, 0.11), T["rev"] - 0.3); place(fx, hit(0.36), T["rev"] + 0.75)      # time's up, then the flag lands
    place(fx, tickfx(1568, 0.05), T["rev"] + 0.35)
    place(fx, chime(), T["fix"] + 0.3); place(fx, chime(("A5", "C#6", "E6"), 0.08), T["fix"] + 1.0)
    place(fx, whoosh(0.4, 0.08), T["end"] - 0.5); place(fx, tickfx(2093, 0.05), T["end"] + 0.4)
    env = np.sqrt(signal.sosfilt(signal.butter(1, 6, "lowpass", fs=SR, output="sos"), vo ** 2).clip(0)); duck = 1 - 0.75 * np.clip(env / 0.05, 0, 1)
    fade = np.ones(n); fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    m = np.tanh(((bed + fx) * duck[:, None] * 0.9 + vo[:, None] * 0.9) * fade[:, None]); m = m / np.max(np.abs(m)) * 0.85
    with wave.open(f"{BASE}/wav/ch-{key}.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
    json.dump(dict(total=tot, count0=round(c0, 3), engine="+".join(voice.engines_used()),
                   lines=[[times[i][0], times[i][1], e[0], e[3], e[2]] for i, e in enumerate(sc)]), open(f"{BASE}/timings/ch-{key}.json", "w"), indent=0)
    _tl.pop(key, None); ok = 13 <= tot <= 22
    print(f"ch-{key}", "all lines fit" if ok else f"LENGTH {tot}s is outside 13 to 22 s", f"| total {tot}s | voice {'+'.join(voice.engines_used())}", flush=True); return ok

# ---------------------------------------------------------------- drawing helpers
_bg = None
def background():
    global _bg
    if _bg is None:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
        g = np.exp(-(((x - 0.45) / 0.55) ** 2 + ((y - 0.48) / 0.32) ** 2))               # soft blue glow behind the card
        img = np.zeros((H, W, 3))
        for c in range(3): img[..., c] = BG[c] + (BG2[c] - BG[c]) * g * 0.85
        img += np.random.default_rng(3).normal(0, 2.2, (H, W, 1))                             # fine grain, no banding
        _bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return _bg

def badge(im, d):
    """StudyCrest from the first frame: logo, name and a FREE tag, top left inside the safe area."""
    lg = logo(60); im.paste(lg, (60, 168), lg); f = font("ExtraBold", 40); d.text((136, 176), "StudyCrest", font=f, fill=WHITE)
    x = 136 + d.textlength("StudyCrest", font=f) + 18; d.rounded_rectangle((x, 180, x + 104, 222), 12, fill=GRN); d.text((x + 15, 184), "FREE", font=font("Black", 30), fill=WHITE)

def headline(d, parts, t, y=262, size=104, hi=YEL, anim=True):
    """Big two-line headline; *word* is drawn in the highlight colour. Lines pop up one after the other."""
    f = font("Black", size)
    while size > 60 and max(d.textlength(p.replace("*", ""), font=f) for p in parts) > 860: size -= 4; f = font("Black", size)
    for i, p in enumerate(parts):
        a = ease((t - 0.09 * i) / 0.28) if anim else 1.0
        if a <= 0: continue
        yy = y + i * int(size * 1.08) + (1 - a) * 34; x = CX - d.textlength(p.replace("*", ""), font=f) / 2
        for k, seg in enumerate(p.split("*")):
            if not seg: continue
            col = hi if k % 2 else WHITE
            d.text((x, yy), seg, font=f, fill=mix(BG, col, a)); x += d.textlength(seg, font=f)

def caprows(text, d=None):
    d = d or ImageDraw.Draw(Image.new("RGB", (8, 8))); f = font("ExtraBold", 50); rows, row, rw = [], [], 0
    for i, w in enumerate(text.split()):
        ww = d.textlength(w, font=f)
        if row and rw + 14 + ww > 860: rows.append((row, rw)); row, rw = [], 0
        rw += (14 if row else 0) + ww; row.append((i, w, ww))
    rows.append((row, rw)); return rows

def captions(im, tl, t):
    L = tl["lines"]
    for k, (st, en, _, text, cue) in enumerate(L):
        nxt = L[k + 1][0] if k + 1 < len(L) else tl["total"]
        if st - 0.04 <= t < min(en + 0.35, nxt - 0.04): break
    else: return
    if cue == "end": return                                       # the end sheet says it in big type
    d = ImageDraw.Draw(im); f = font("ExtraBold", 50); words = text.split(); wts = [len(w) + 2 for w in words]; tot = float(sum(wts)); acc = 0; cur = len(words) - 1
    for i, wg in enumerate(wts):
        if (t - st) < (en - st) * (acc + wg) / tot: cur = i; break
        acc += wg
    rows = caprows(text, d); y = CAP_Y if len(rows) > 1 else CAP_Y + 28
    for row, rw in rows[:2]:
        x = CX - rw / 2
        for i, w, ww in row:
            if i == cur: d.rounded_rectangle((x - 11, y - 4, x + ww + 11, y + 62), 14, fill=YEL)
            d.text((x, y), w, font=f, fill=INK if i == cur else (WHITE if i < cur else (128, 136, 172))); x += ww + 14
        y += 66

_cb = {}
def card_layer(S):
    """The paper card with the question and the student's working, as a transparent full-frame layer (cached)."""
    k = S["tag"]
    if k in _cb: return _cb[k]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cw, chh = X1 - X0, CARD_Y1 - CARD_Y0
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rounded_rectangle((X0 - 6, CARD_Y0 - 6, X1 + 6, CARD_Y1 + 6), 50, fill=(90, 130, 255, 120))
    lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28)))
    card = Image.new("RGB", (cw, chh), (255, 255, 255)); cd = ImageDraw.Draw(card)
    for gy in range(240, chh, 53): cd.line((0, gy, cw, gy), fill=(232, 236, 248), width=2)
    tf = font("Bold", 26); tw = cd.textlength(S["tag"], font=tf) + 36
    cd.rounded_rectangle((40, 30, 40 + tw, 76), 12, fill=(232, 238, 255)); cd.text((58, 38), S["tag"], font=tf, fill=(46, 84, 214))
    qf = font("SemiBold", 37); y = 96; ql = wrap(cd, S["q"], qf, cw - 84)
    assert len(ql) <= 3, "question too long for the card: shorten it"
    for l in ql: cd.text((40, y), l, font=qf, fill=INK); y += 47
    c = rounded(card, 44); lay.alpha_composite(c, (X0, CARD_Y0)); _cb[k] = lay; return lay

def numdot(d, i, cx, cy, col, a=1.0, pulse=0.0):
    r = 27 + 5 * pulse; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix((255, 255, 255), col, a))
    f = font("Black", 32); s = str(i + 1); d.text((cx - d.textlength(s, font=f) / 2, cy - 21), s, font=f, fill=WHITE)

def card_frame(S, tl, t):
    """Card at time t (RGBA layer), plus the y the camera should push in on and how far."""
    T = {l[4]: l[0] for l in tl["lines"]}; c0 = tl["count0"]; nw = S["wrong"]
    lay = card_layer(S).copy(); d = ImageDraw.Draw(lay)
    trev = T["rev"]; tscan = trev + 0.15; tflag = trev + 0.75; tfix = T["fix"] + 0.05; tfinal = T["fix"] + 0.75
    # scan bar sweeping down to the wrong line, then the red band on it
    if tscan <= t < tflag + 0.1:
        k = min(nw, int((t - tscan) / 0.6 * (nw + 1)))
        d.rounded_rectangle((X0 + 20, LY[k] - 8, X1 - 20, LY[k] + 92), 20, fill=(236, 242, 255), outline=(180, 200, 255), width=3)
    if t >= tflag:
        a = ease((t - tflag) / 0.25); d.rounded_rectangle((X0 + 20, LY[nw] - 8, X1 - 20, LY[nw] + 92), 20, fill=mix((255, 255, 255), (255, 232, 226), a), outline=mix((255, 255, 255), RED, a), width=4)
    shake = 9 * math.sin((t - tflag) * 70) * math.exp(-(t - tflag) * 9) if t >= tflag else 0
    for i, text in enumerate(S["lines"]):
        col = HANDINK; x = X0 + 112 + (shake if i == nw else 0)
        if i == nw and t >= tflag: col = mix(HANDINK, RED, (t - tflag) / 0.25)
        if i > nw and t >= tfix: col = mix(HANDINK, (176, 180, 196), (t - tfix) / 0.4)
        w = P.hand(lay, text, (int(x), LY[i] - 8), 90, col, 1.0, maxw=640)
        if i >= nw and t >= tfix:
            pp = ease((t - tfix) / 0.35); d.line((x - 8, LY[i] + 50, x - 8 + (w + 16) * pp, LY[i] + 46), fill=RED if i == nw else (176, 180, 196), width=6)
        # number dots while the viewer is hunting; they light up one by one with the countdown
        if t < tscan + 0.1:
            pulse = 0.0
            if c0 <= t < c0 + COUNT: ph = (t - c0) % 1.5; pulse = max(0.0, 1 - abs(ph - 0.5 * i) / 0.25) if ph < 1.5 else 0
            numdot(d, i, X0 + 62, LY[i] + 44, (46, 84, 214) if pulse < 0.5 else (232, 160, 0), 1.0, pulse)
    # ticks on the right lines, the flag on the wrong one (as in the app)
    for i in range(nw + 1):
        ti = tscan + 0.3 * i if i < nw else tflag
        if t < ti: continue
        a = ease((t - ti) / 0.22); cx, cy = X1 - 72, LY[i] + 44
        if i == nw: P.flag(d, cx, cy, a)
        else: P.tick(d, cx, cy, a, col=GRN)
    if t >= T["why"]:
        a = ease((t - T["why"]) / 0.3); hf = fit(d, S["hint"], "Bold", 36, X1 - X0 - 170)
        d.rounded_rectangle((X0 + 36, HINT_Y, X1 - 36, HINT_Y + 70), 20, fill=mix((255, 255, 255), PEACH, a))
        d.ellipse((X0 + 58, HINT_Y + 19, X0 + 90, HINT_Y + 51), outline=mix(PEACH, HINTC, a), width=5)
        d.text((X0 + 108, HINT_Y + 35 - hf.size * 0.62), S["hint"], font=hf, fill=mix(PEACH, HINTC, a))
    if t >= tfix:
        P.hand(lay, S["fix"], (X0 + 112, FIX_Y), 76, GRN, (t - tfix) / 0.55, maxw=640)
        if t >= tfix + 0.55: P.tick(d, X1 - 72, FIX_Y + 42, ease((t - tfix - 0.55) / 0.2), col=GRN)
    if t >= tfinal:
        P.hand(lay, S["final"], (X0 + 112, FINAL_Y), 84, GRN, (t - tfinal) / 0.5, maxw=640)
        if t >= tfinal + 0.5:
            a = ease((t - tfinal - 0.5) / 0.25); fw = d.textlength(S["final"], font=font("HandBold", 84))
            d.rounded_rectangle((X0 + 96, FINAL_Y + 8, X0 + 128 + fw, FINAL_Y + 91), 16, outline=mix((255, 255, 255), GRN, a), width=5)
            P.tick(d, X1 - 72, FINAL_Y + 46, a, col=GRN)
    # camera: push in on the slip after the flag, ease back out for the fix
    z = 0.0      # small push-in, finished before the hint appears so nothing is pushed over the captions
    if t >= tflag: z = 0.06 * ease((t - tflag) / 0.4)
    if t >= T["why"] - 0.35: z = 0.06 * (1 - ease((t - T["why"] + 0.35) / 0.35))
    return lay, LY[nw] + 44, z

def zoom(lay, cy, z):
    if z <= 0.001: return lay
    s = 1 + z; cx = CX       # scale about (cx, cy)
    return lay.transform((W, H), Image.AFFINE, (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s), resample=Image.BICUBIC)

def countdown(im, d, tl, t):
    c0 = tl["count0"]
    if not (c0 - 0.1 <= t < c0 + COUNT + 0.15): return
    rem = c0 + COUNT - t; n = max(1, math.ceil(rem)); frac = (rem % 1.0) if rem > 0 else 0
    r = 60; cx = 222; cy = CAP_Y + 58
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(30, 40, 86))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (rem / COUNT), fill=YEL, width=10)
    pop = 1 + 0.25 * max(0, frac - 0.75) / 0.25; f = font("Black", int(64 * pop)); s = str(n)
    d.text((cx - d.textlength(s, font=f) / 2, cy - f.size * 0.6), s, font=f, fill=WHITE)
    f2 = font("ExtraBold", 44); d.text((cx + r + 28, cy - 54), "Comment the", font=f2, fill=WHITE); d.text((cx + r + 28, cy + 2), "line number", font=f2, fill=YEL)

def end_sheet(im, tl, t):
    T = {l[4]: l[0] for l in tl["lines"]}; t0 = T["end"] - 0.1
    if t < t0: return
    a = ease((t - t0) / 0.4); top = int(H - (H - 860) * a)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((0, top, W, H + 60), 56, fill=(36, 62, 196, 255)); im.alpha_composite(sh)
    d = ImageDraw.Draw(im); y = top + 56
    lg = logo(92); im.paste(lg, (CX - 46, y), lg); y += 116
    f = fit(d, "Try StudyCrest free", "Black", 88, 860); d.text((CX - d.textlength("Try StudyCrest free", font=f) / 2, y), "Try StudyCrest free", font=f, fill=WHITE); y += 112
    f3 = font("SemiBold", 38); s = "Free study app · iPad, iPhone, Mac, web"; d.text((CX - d.textlength(s, font=f3) / 2, y), s, font=f3, fill=(214, 224, 255)); y += 56
    s = f"AI checks free for 30 days · code {CODE}"; f4 = fit(d, s, "Bold", 38, 860); d.text((CX - d.textlength(s, font=f4) / 2, y), s, font=f4, fill=YEL); y += 84
    pf = font("Black", 50); s = "Link in bio"; bw = d.textlength(s, font=pf) + 110
    if y + 100 < 1540: d.rounded_rectangle((CX - bw / 2, y, CX + bw / 2, y + 96), 48, fill=YEL); d.text((CX - d.textlength(s, font=pf) / 2, y + 18), s, font=pf, fill=INK)

def frame(key, t):
    S = CH[key]; tl = timeline(key); T = {l[4]: l[0] for l in tl["lines"]}; n = S["wrong"] + 1
    im = background().copy().convert("RGBA")
    lay, cy, z = card_frame(S, tl, t); im.alpha_composite(zoom(lay, cy, z))
    d = ImageDraw.Draw(im); badge(im, d)
    hs = HOOKS[S["hook"]][0]
    if t < tl["count0"]: headline(d, hs, t, anim=False)      # the hook is complete on the very first frame
    elif t < T["rev"] - 0.05: headline(d, ["Find it.", f"*{int(COUNT)} seconds.*"], t - tl["count0"])
    elif t < T["fix"] + 0.6: headline(d, ["Time's up.", f"It's *line {n}*."], t - T["rev"], hi=(255, 112, 96))
    elif t < T["cta"] - 0.05: headline(d, S["result"], t - T["fix"] - 0.6, hi=(80, 220, 150))
    else: headline(d, ["Faster than", "*StudyCrest?*"], t - T["cta"])
    countdown(im, d, tl, t); captions(im, tl, t); end_sheet(im, tl, t)
    if T["rev"] - 0.05 <= t < T["rev"] + 0.2:                   # time's-up flash
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - (t - T["rev"] + 0.05) / 0.25)))); im.alpha_composite(fl)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 8), fill=(30, 36, 70)); d.rectangle((0, 0, int(W * min(1.0, t / tl["total"])), 8), fill=YEL)
    return im.convert("RGB")

def cover(key):
    """Cover: FIND THE MISTAKE over the working, kept inside the centre square so the profile grid shows it."""
    S = CH[key]; im = background().copy().convert("RGBA"); d = ImageDraw.Draw(im)
    lg = logo(72); f = font("ExtraBold", 50); w = d.textlength("StudyCrest", font=f); x = int((W - w - 72 - 20) / 2)
    im.paste(lg, (x, 430), lg); d.text((x + 92, 438), "StudyCrest", font=f, fill=WHITE)
    for i, (s, c) in enumerate((("FIND THE", WHITE), ("MISTAKE", YEL))):
        f = fit(d, s, "Black", 190, 940); d.text(((W - d.textlength(s, font=f)) / 2, 530 + i * 190), s, font=f, fill=c)
    y = 950; cw = 900; card = Image.new("RGB", (cw, 400), (255, 255, 255)); cd = ImageDraw.Draw(card)
    for i, text in enumerate(S["lines"]):
        numdot(cd, i, 62, 66 + i * 120, (46, 84, 214)); P.hand(card, text, (116, 22 + i * 120), 80, HANDINK, 1.0, maxw=720)
    c = rounded(card, 40); im.alpha_composite(c, ((W - cw) // 2, y))
    tag = "3-SECOND CHALLENGE · " + S["tag"].split(" · ")[0]; tf = font("Bold", 36); tw = d.textlength(tag, font=tf) + 60
    d.rounded_rectangle(((W - tw) / 2, 1380, (W + tw) / 2, 1446), 16, fill=YEL); d.text(((W - tw) / 2 + 30, 1392), tag, font=tf, fill=INK)
    return im.convert("RGB")

def caption(key):
    S = CH[key]
    return (f"{S['hook_caption']} 👀 Comment the line number before you check.\n\n"
            "StudyCrest checks every line of your working as you write and flags the exact step that's wrong, with a hint to fix it.\n\n"
            "StudyCrest is free to use: notes, documents, grade calculator and timer, on iPad, iPhone, Mac and the web. "
            f"AI checks are free for your first 30 days with the code {CODE}: $0 for 30 days, and if you cancel before day 30 you're never charged.\n\n"
            f"🔗 Link in bio\n\n#studytok #studytips #studentlife #examprep {S['hashtags']}")

if __name__ == "__main__":
    mode, key = sys.argv[1], sys.argv[2]
    if mode == "audio": sys.exit(0 if build_audio(key) else 1)
    elif mode == "caption": print(caption(key))
    elif mode == "cover": cover(key).save(sys.argv[3], quality=92); print("cover", sys.argv[3])
    elif mode == "stills":
        tl = timeline(key); T = {l[4]: l[0] for l in tl["lines"]}
        ts = [float(x) for x in sys.argv[3:]] or [0.0, 1.0, tl["count0"] + 0.6, tl["count0"] + 2.3, T["rev"] + 0.08, T["rev"] + 1.2, T["why"] + 0.9, T["fix"] + 1.6, T["cta"] + 0.6, T["end"] + 0.6, tl["total"] - 0.1]
        cols = 6; rows = (len(ts) + 1 + cols - 1) // cols; sheet = Image.new("RGB", (cols * 324, rows * 576), (40, 40, 40))
        for i, im in enumerate([frame(key, t) for t in ts] + [cover(key)]):
            th = im.resize((324, 576), Image.LANCZOS); dd = ImageDraw.Draw(th)
            if i < len(ts): dd.line((0, 45, 324, 45), fill=(255, 0, 255)); dd.line((0, 462, 324, 462), fill=(255, 0, 255)); dd.line((279, 0, 279, 576), fill=(255, 0, 255))
            sheet.paste(th, ((i % cols) * 324, (i // cols) * 576))
        sheet.save(f"{BASE}/ch-{key}.jpg", quality=88); print("stills", [round(x, 2) for x in ts])
    elif mode == "render":
        tl = timeline(key); os.makedirs(BASE + "/silent", exist_ok=True); os.makedirs(BASE + "/out", exist_ok=True); sil = f"{BASE}/silent/ch-{key}.mp4"; out = f"{BASE}/out/ch-{key}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-profile:v", "high", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sil], stdin=subprocess.PIPE)
        for i in range(int(tl["total"] * FPS)): p.stdin.write(frame(key, i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sil, "-i", f"{BASE}/wav/ch-{key}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        import voice
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", out, "-ac", "1", "-ar", "48000", "-f", "f64le", "-"], capture_output=True, check=True); a = np.frombuffer(r.stdout, dtype="<f8")
        heard = " | ".join(voice.transcribe(a[max(0, int(s * 48000) - 4800): int(e * 48000) + 7200]) for s, e, *_ in tl["lines"])
        print("rendered", out, "\ntranscript of the finished audio:", heard)
