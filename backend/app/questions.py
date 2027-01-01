# Three things measured separately: interest, reasoning and readiness. Not a validated psychometric test.
STREAMS = ["PCM", "PCB"]
DIFFICULTY = {}  # item position -> judged difficulty; recalibrate with pilot data
_ITEMS = []  # (kind, block, text, [(label, points)], interest tags)

def interest(kind, activity, *tags):
    levels = [f"{n} of 7 on a scale from less likely (1) to most likely (7)" for n in range(1, 8)]
    _ITEMS.append((kind, 1, f"How likely are you to enjoy this: {activity}?", [(t, i) for i, t in enumerate(levels)], list(tags)))

def task(kind, difficulty, text, options, answer):  # difficulty: -1 easy, 0 medium, 1+ hard
    choices = [(t, int(i == answer)) for i, t in enumerate(options)] + [("I’m not sure", 0)]
    DIFFICULTY[len(_ITEMS)] = difficulty
    _ITEMS.append((kind, 2, text, choices, []))

def habit(kind, text, *options):  # listed from most to least ready
    points = [3, 2, 1, 0]
    _ITEMS.append((kind, 3, text, list(zip(options, points)), []))

interest("pcm", "building a small robot or circuit and fixing it until it works", "building")
interest("pcb", "finding out how a disease affects the body and how a medicine stops it", "clinical", "research")
interest("pcm", "working out why a maths rule is always true", "data", "research")
interest("pcb", "looking after someone unwell and noticing changes in their condition", "clinical")
interest("pcm", "writing code to do a boring task automatically", "data", "building")
interest("pcb", "tracking how plants or microbes change over several weeks", "research")
interest("other", "planning the money and marketing for a small business")
interest("pcm", "figuring out how an engine, bridge or solar power system works", "systems", "building")
interest("pcb", "studying how genes, the brain or an ecosystem work together", "systems", "research")
interest("other", "debating social issues, or writing about law, history or people")

task("quant", .8, "20 kg of fresh mango slices are 90% water by weight. They are dried until they are 80% water. What do they weigh now?",
     ["18 kg", "17.8 kg", "16 kg", "10 kg"], 3)
task("bio", 0, "Before testing whether leaves need light to make starch, a potted plant is kept in the dark for two days. Why?",
     ["To stop the plant respiring", "To use up the starch already in its leaves", "To help it make more chlorophyll", "To keep its stomata open"], 1)
task("phys", .4, "A ball is thrown straight up. Ignoring air resistance, what is true at its highest point?",
     ["Velocity and acceleration are both zero", "Velocity is zero but acceleration is not", "Acceleration is zero but velocity is not", "Acceleration points upwards"], 1)
task("logic", 1.5, "Claim: “Every seed that was soaked sprouted.” Each card shows soaking on one side and the result on the other. You see: Soaked, Not soaked, Sprouted, Did not sprout. Which must you turn over to test the claim?",
     ["Soaked only", "Soaked and Sprouted", "Soaked and Did not sprout", "All four cards"], 2)
task("bio", -.3, "A man loses a finger in an accident. Why will his children not be born with a missing finger?",
     ["The change did not alter the DNA in his sperm", "Only the mother’s traits are inherited", "A missing finger is a recessive trait", "His DNA repairs itself before he has children"], 0)
task("quant", 0, "A pipe fills an empty tank in 6 hours. With a leak at the bottom, it takes 8 hours. How long would the leak alone take to empty a full tank?",
     ["14 hours", "24 hours", "2 hours", "48 hours"], 1)
task("phys", .2, "A loaded truck and a small car collide head-on. During the collision, which experiences the larger force?",
     ["The truck", "The car", "Both experience equal force", "Whichever was moving slower"], 2)
task("bio", .5, "Why can misusing antibiotics make them stop working?",
     ["The human body becomes immune to the medicine", "Bacteria that survive because they resist it go on to multiply", "Viruses learn to digest the antibiotic", "The medicine weakens with each use"], 1)
task("phys", .9, "The lower half of a convex lens is covered with black paper. What happens to the image of a distant object?",
     ["Only the top half is seen", "Only the bottom half is seen", "No image forms", "The whole image is seen, but dimmer"], 3)
task("bio", .3, "A young shoot normally bends towards light from one side. With its tip covered in foil, it grows straight. What does this best show?",
     ["The tip is needed to detect the direction of light", "Only the tip can carry out photosynthesis", "Foil stops water reaching the tip", "Shoots grow only when the tip is in light"], 0)
task("quant", .2, "A painted wooden cube is cut into 125 equal small cubes. How many of them have paint on exactly one face?",
     ["36", "27", "54", "98"], 2)
task("logic", .8, "The students with the lowest marks on a test were given a new study app. Their average rose on the next test. Why is this weak evidence that the app works?",
     ["It isn’t weak: the marks rose", "Very low scorers often do better next time anyway, so a comparison group is needed",
      "The second test should have been in another subject", "Averages from two tests can never be compared"], 1)

habit("maths", "A Maths problem looks unfamiliar. What do you usually do?",
      "Try a few approaches of my own", "Solve it after seeing a similar example", "Get stuck unless someone walks me through it", "Skip it")
habit("theory", "You have a long Biology chapter full of new terms and diagrams.",
      "I enjoy organising it in my head", "I manage with regular revision", "I struggle to remember it", "I avoid it")
habit("grit", "You studied hard for a test and scored 45%.",
      "Find exactly what went wrong and change how I study", "Ask for help and try again", "Study longer in the same way", "Lose confidence for a long while")
habit("grit", "Classes 11–12 with entrance preparation can mean hours of study after school. How does that sound?",
      "I can plan for it", "Fine if I like the subjects", "Very hard for me", "I don’t think I can do it")

QUESTIONS = [(block, text, options) for _, block, text, options, _ in _ITEMS]
KINDS = [item[0] for item in _ITEMS]
INTEREST_TAGS = {f"q{i}": item[4] for i, item in enumerate(_ITEMS, 1) if item[4]}


# subjects (CBSE codes), exams, AI automates, human edge / roles, summer experiments
def r(subjects, exams, automates, roles, plan):
    return dict(subjects=subjects, exams=exams, ai_automates=automates, roles_2032=roles, summer_plan=plan)

ROADMAPS = {
 "PCM": r("English Core 301, Physics 042, Chemistry 043, Maths 041, CS 083 or AI 843", "JEE Main, JEE Advanced, BITSAT, IAT", "Routine coding and calculations", "AI systems, robotics, energy engineering", ["Build a small Python project","Try one JEE-level problem set","Interview an engineer"]),
 "PCB": r("English Core 301, Physics 042, Chemistry 043, Biology 044, Psychology 037 or Maths 041", "NEET, IAT", "Image triage and record keeping", "Clinician, biotech, health data", ["Shadow or interview a doctor","Try a NEET mock section","Run a safe home biology log"]),
}
