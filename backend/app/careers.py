from app.questions import INTEREST_TAGS
"""Static 2032+ career tracks. No AI calls. Forecasts are judgement, so review them yearly."""

# Interest signals come from activities rated 5, 6 or 7 out of 7 (stored as 4, 5, 6).
OPTION_TAGS = {qid: {4: tags, 5: tags, 6: tags} for qid, tags in INTEREST_TAGS.items()}
TAG_LABELS = {"systems": "systems thinking", "building": "building things", "clinical": "working with patients",
              "research": "research", "data": "data and numbers"}

def t(name, tagline, tags, degrees, exams, automates, edge, roles, experiment):
    return dict(track_name=name, tagline=tagline, interest_tags=tags, target_degrees=degrees,
                entrance_exams=exams, what_ai_automates=automates, human_edge_2032=edge,
                emerging_roles=roles, weekend_micro_experiment=experiment)

CAREER_TRACKS = {
 "PCM": [
  t("AI & Compute Systems", "As AI spreads, people who can design and check these systems are likely to matter more.",
    ["data", "systems"],
    ["B.Tech AI & Data Science (IITs, NITs, BITS and others)", "BS Data Science and Applications (IIT Madras, own qualifier)", "Global: BS Artificial Intelligence (Carnegie Mellon), BSc AI (Edinburgh)"],
    ["JEE Main", "JEE Advanced", "BITSAT"],
    "Routine coding, standard tests and basic dashboards.",
    "Framing the right problem, designing system architecture, and catching confident wrong answers.",
    ["AI systems architect", "AI safety evaluator", "Compute infrastructure engineer"],
    "Make a 20-row dataset of your study hours and scores. Ask an AI tool for the pattern, then find one way its answer could be wrong."),
  t("Robotics & Hardware Engineering", "AI needs chips, sensors and machines that work in the physical world.",
    ["building", "systems"],
    ["B.Tech Mechatronics, Electrical or Mechanical", "B.E. Electronics (BITS)", "B.Des product design", "Global: BASc Engineering Science (Toronto)"],
    ["JEE Main", "JEE Advanced", "BITSAT", "UCEED"],
    "First-pass CAD designs, simulations and standard circuit layouts.",
    "Physical debugging, safety judgement and making designs work outside the lab.",
    ["Robotics integration engineer", "Edge AI hardware designer"],
    "Build a paper bridge that holds as many coins as possible. Change one design choice at a time and record the result."),
  t("Quantitative & Energy Systems", "Clean energy and risk problems need people who can model uncertainty.",
    ["research", "data"],
    ["BS-MS (IISER) or BS Research (IISc)", "B.Stat (ISI)", "B.Tech Energy Engineering", "Global: BSc Mathematics and Statistics"],
    ["IAT", "JEE Advanced", "ISI Admission Test"],
    "Standard calculations, report drafting and routine forecasting.",
    "Choosing assumptions, judging model limits and weighing real-world trade-offs.",
    ["Energy grid modeller", "Climate risk analyst", "Quantitative researcher"],
    "Log your home's appliances, estimate daily electricity use, and compare it with your bill. Explain the gap."),
 ],
 "PCB": [
  t("Clinical Medicine & Surgery", "AI may support diagnosis, but patients still need someone accountable for their care.",
    ["clinical"],
    ["MBBS", "BDS", "BPT (physiotherapy)", "Global: medicine abroad (check NMC rules first)"],
    ["NEET"],
    "Clinical notes, first-pass scan reading and routine triage suggestions.",
    "Physical examination, consent, ethical judgement and earning a patient's trust.",
    ["AI-assisted surgeon", "Geriatric care specialist", "Clinical AI safety lead"],
    "Ask an adult to describe a past, everyday health visit. Practise listening, then list what a computer would have missed."),
  t("Computational Biotech & Drug Discovery", "Biology is becoming data-rich, and predictions still have to be tested.",
    ["data", "research"],
    ["BS-MS Biological Sciences (IISER)", "B.Pharm", "B.Tech Biotechnology (usually needs Maths)", "Global: BSc Computational Biology"],
    ["IAT", "BITSAT (B.Pharm)", "CUET", "JEE Main (needs Maths)"],
    "Screening candidate molecules, routine sequence analysis and literature summaries.",
    "Designing experiments, doubting predictions and interpreting results that do not fit.",
    ["Computational drug discovery scientist", "Genomics data interpreter"],
    "Put bread slices in two sealed bags, one damp and one dry. Write a prediction first, watch for a week without opening them, then discard."),
  t("Neuroscience & Health-Tech", "Ageing and mental wellbeing need tools built around how people actually behave.",
    ["systems", "research"],
    ["BS-MS Biology (IISER)", "BSc Psychology or Cognitive Science", "B.Des interaction design", "B.Tech Biomedical Engineering (needs Maths)", "Global: BSc Neuroscience"],
    ["IAT", "CUET", "UCEED"],
    "Routine signal analysis, symptom tracking and standard reports.",
    "Understanding people, protecting privacy and designing safe, usable health tools.",
    ["Neurotechnology researcher", "Health product designer", "Health data ethics specialist"],
    "Test your reaction time with a falling ruler, 10 tries with and without distraction. Explain the difference and one flaw in your test."),
 ],
}
