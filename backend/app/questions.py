# Add streams here (plus schemas.Stream and the frontend STREAMS) to expand.
STREAMS = ["PCM", "PCB"]
BLOCK_WEIGHTS = {1: 0.30, 2: 0.25, 3: 0.25, 4: 0.20}

# Option = (label, [PCM points, PCB points], reason)
def o(label, pcm, pcb, reason=""):
    return (label, [pcm, pcb], reason)

def felt(block, subject, pcm):
    levels = [("I enjoyed it and want more", 3), ("It was okay", 1), ("I didn't enjoy it", 0)]
    return (block, f"How did that {subject} problem feel?",
            [o(t, v if pcm else 0, 0 if pcm else v, f"Enjoyed a {subject} sample" if v == 3 else "") for t, v in levels])

QUESTIONS = [
    # --- BLOCK 1: ACADEMIC BASELINE & CLASS 11 REALITY (0.30) ---
    (1, "How do you handle multi-step word problems in Class 10 Maths?", [
        o("I enjoy figuring out the setup myself", 3, 1, "Strong abstract problem-solving"),
        o("I can solve them once I see a similar example", 2, 2, "Solid procedural maths base"),
        o("I freeze up or hate them", 0, 0, "High risk for Class 11 Physics & Maths"),
    ]),
    (1, "PCB still requires solving tough Physics numericals for NEET. How do you feel about that?", [
        o("Fine—I'm okay with Physics numericals", 2, 3, "Ready for NEET-level Physics"),
        o("I'll tolerate it if I get to study Biology", 1, 2, "Willing to push through Physics for Bio"),
        o("I want to avoid Physics and Maths completely", 0, 0, "Needs non-science stream check"),
    ]),
    (1, "When reading a dense NCERT Biology or History chapter, what happens?", [
        o("I easily absorb details and build mental maps", 1, 3, "High retention for heavy theory"),
        o("I get bored unless there is a formula or logic to test", 3, 0, "Prefers conceptual rules over memorization"),
        o("I struggle to stay focused on long text", 1, 0),
    ]),

    # --- BLOCK 2: COGNITIVE STYLE & AI-ERA FIT (0.25) ---
    (2, "You are given a broken gadget or a buggy app. What is your instinct?", [
        o("Test inputs systematically to find the exact logic flaw", 3, 0, "Diagnostic engineering mindset"),
        o("Look up how all the internal parts connect as a system", 1, 3, "Systems-biology diagnostic style"),
        o("Ask someone else to fix it", 0, 0),
    ]),
    (2, "In 2032, AI will do routine coding and basic lab analysis. Which human role excites you more?", [
        o("Designing the algorithms, hardware, or energy systems behind AI", 3, 0, "Drawn to building core tech"),
        o("Making high-stakes clinical decisions or leading wet-lab research", 0, 3, "Drawn to human-centric science"),
        o("Managing teams, markets, or policy around these tools", 0, 0, "Signals Commerce/Humanities inclination"),
    ]),
    (2, "How do you feel about open-ended problems with no single formula?", [
        o("Excited—I like deriving an approach from scratch", 3, 1, "Comfortable with JEE-style ambiguity"),
        o("I prefer clear protocols, classifications, and known cases", 1, 3, "Suited to structured clinical/lab work"),
    ]),

    # --- BLOCK 3: ENTRANCE EXAM & ROI REALITY CHECK (0.25) ---
    (3, "Class 11 jumps sharply in difficulty. How do you react when you score 45% on a tough test?", [
        o("I analyze my mistakes and treat it as a puzzle", 3, 3, "Resilient under competitive pressure"),
        o("I feel stressed, but I'll grind harder", 2, 2, "Workable grit with guidance"),
        o("It destroys my confidence for weeks", 0, 0, "High burnout risk in JEE/NEET coaching"),
    ]),
    (3, "Look at the timeline: Engineering takes 4 years to first job; Medicine takes 5.5 years MBBS + 3 years PG.", [
        o("I want to build skills and enter industry/research in 4 years", 3, 0, "Aligned with B.Tech/BS timeline"),
        o("I am patient enough for an 8-10 year medical training arc", 0, 3, "Committed to long medical runway"),
        o("Both timelines sound exhausting", 0, 0),
    ]),
    (3, "What is your backup if you miss a top government seat (IIT/NIT or Govt Medical College)?", [
        o("Private tech college, skill-based portfolio, or abroad/research", 3, 0, "Flexible PCM career options"),
        o("Allied health (biotech, pharma, psychology) or abroad", 0, 3, "Realistic PCB backup awareness"),
        o("I haven't thought past a top rank", 1, 1),
    ]),

    # --- BLOCK 4: SUBJECT TASTE-TESTS (0.20) ---
    # Average speed trap: equal distances, so the answer is below the midpoint.
    (4, "Try it: A car drives up a hill at 40 km/h and returns down the exact same road at 60 km/h. What is its average speed for the whole trip?", [
        o("50 km/h (exact midpoint)", 0, 0, "Fell for arithmetic mean trap"),
        o("52 km/h (more than 50)", 0, 0),
        o("48 km/h (less than 50)", 3, 1, "Beat the average-speed intuition trap"),
        o("Depends on the length of the hill", 0, 0),
        o("I'm not sure", 0, 0),
    ]),
    felt(4, "physics", True),
    # Missing comparison group trap.
    (4, "Try it: Hospital data shows 90% of cyclists who survived a major crash were wearing helmets. What does this prove?", [
        o("Helmets give a 90% chance of surviving a crash", 0, 0, "Fell for base-rate fallacy"),
        o("Nothing on its own—we don't know the helmet rate among those who didn't survive", 1, 3, "Spotted missing control-group data"),
        o("10% of survivors didn't need helmets, so helmets aren't necessary", 0, 0),
        o("Helmets reduce crash injuries by 90%", 0, 0),
        o("I'm not sure", 0, 0),
    ]),
    felt(4, "biology", False),
]


# subjects (CBSE codes), exams, AI automates, human edge / roles, summer experiments
def r(subjects, exams, automates, roles, plan):
    return dict(subjects=subjects, exams=exams, ai_automates=automates, roles_2032=roles, summer_plan=plan)

ROADMAPS = {
 "PCM": r("English Core 301, Physics 042, Chemistry 043, Maths 041, CS 083 or AI 843", "JEE Main, JEE Advanced, BITSAT, IAT", "Routine coding and calculations", "AI systems, robotics, energy engineering", ["Build a small Python project","Try one JEE-level problem set","Interview an engineer"]),
 "PCB": r("English Core 301, Physics 042, Chemistry 043, Biology 044, Psychology 037 or Maths 041", "NEET, IAT", "Image triage and record keeping", "Clinician, biotech, health data", ["Shadow or interview a doctor","Try a NEET mock section","Run a safe home biology log"]),
}
