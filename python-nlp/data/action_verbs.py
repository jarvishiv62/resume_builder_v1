"""
Action verb database for resume bullet point optimization.
Covers: Software Engineering, Full Stack, DevOps/Cloud, Data Science/ML
Organized as: weak_verb → strong_replacement with domain tags.
"""

# ─── Weak verb → Strong verb mapping ─────────────────────────────────────────
# Key   : lowercase weak verb (or phrase start)
# Value : dict with 'default' replacement + optional domain-specific overrides

VERB_REPLACEMENTS: dict[str, dict] = {
    # ── Generic weak verbs ─────────────────────────────────────────────────
    "helped":        {"default": "Accelerated",   "devops": "Streamlined",   "ds": "Enhanced"},
    "help":          {"default": "Accelerate",    "devops": "Streamline",    "ds": "Enhance"},
    "worked":        {"default": "Engineered",    "devops": "Deployed",      "ds": "Developed"},
    "work":          {"default": "Engineer",      "devops": "Deploy",        "ds": "Develop"},
    "worked on":     {"default": "Engineered",    "devops": "Architected",   "ds": "Constructed"},
    "did":           {"default": "Delivered",     "devops": "Executed",      "ds": "Produced"},
    "made":          {"default": "Developed",     "devops": "Provisioned",   "ds": "Constructed"},
    "created":       {"default": "Architected",   "devops": "Provisioned",   "ds": "Designed"},
    "wrote":         {"default": "Engineered",    "devops": "Authored",      "ds": "Developed"},
    "write":         {"default": "Engineer",      "devops": "Author",        "ds": "Develop"},
    "used":          {"default": "Leveraged",     "devops": "Integrated",    "ds": "Applied"},
    "use":           {"default": "Leverage",      "devops": "Integrate",     "ds": "Apply"},
    "using":         {"default": "Leveraging",    "devops": "Integrating",   "ds": "Applying"},
    "know":          {"default": "Proficient in", "devops": "Certified in",  "ds": "Expert in"},
    "learned":       {"default": "Mastered",      "devops": "Adopted",       "ds": "Acquired expertise in"},
    "understand":    {"default": "Architect",     "devops": "Administer",    "ds": "Analyze"},
    "got":           {"default": "Achieved",      "devops": "Attained",      "ds": "Obtained"},
    "tried":         {"default": "Prototyped",    "devops": "Piloted",       "ds": "Experimented with"},
    "fixed":         {"default": "Resolved",      "devops": "Remediated",    "ds": "Corrected"},
    "fix":           {"default": "Resolve",       "devops": "Remediate",     "ds": "Correct"},
    "tested":        {"default": "Validated",     "devops": "Verified",      "ds": "Evaluated"},
    "test":          {"default": "Validate",      "devops": "Verify",        "ds": "Evaluate"},
    "showed":        {"default": "Demonstrated",  "devops": "Validated",     "ds": "Proved"},
    "gave":          {"default": "Delivered",     "devops": "Provided",      "ds": "Presented"},
    "run":           {"default": "Orchestrated",  "devops": "Operated",      "ds": "Executed"},
    "ran":           {"default": "Orchestrated",  "devops": "Operated",      "ds": "Executed"},
    "started":       {"default": "Initiated",     "devops": "Bootstrapped",  "ds": "Pioneered"},
    "support":       {"default": "Champion",      "devops": "Maintain",      "ds": "Facilitate"},
    "supported":     {"default": "Championed",    "devops": "Maintained",    "ds": "Facilitated"},
    "looked at":     {"default": "Analyzed",      "devops": "Monitored",     "ds": "Investigated"},
    "looked into":   {"default": "Investigated",  "devops": "Diagnosed",     "ds": "Researched"},
    "changed":       {"default": "Refactored",    "devops": "Reconfigured",  "ds": "Transformed"},
    "updated":       {"default": "Enhanced",      "devops": "Upgraded",      "ds": "Improved"},
    "added":         {"default": "Implemented",   "devops": "Integrated",    "ds": "Incorporated"},
    "put":           {"default": "Implemented",   "devops": "Deployed",      "ds": "Introduced"},
    "set up":        {"default": "Architected",   "devops": "Provisioned",   "ds": "Configured"},
    "worked with":   {"default": "Collaborated",  "devops": "Integrated",    "ds": "Partnered"},
    "responsible for": {"default": "Spearheaded", "devops": "Owned",         "ds": "Led"},
    "participated":  {"default": "Contributed",   "devops": "Collaborated",  "ds": "Engaged"},
    "involved in":   {"default": "Drove",         "devops": "Operated",      "ds": "Advanced"},
    "assigned":      {"default": "Tasked with",   "devops": "Delegated",     "ds": "Allocated"},
    "assisted":      {"default": "Accelerated",   "devops": "Supported",     "ds": "Facilitated"},
    "assist":        {"default": "Accelerate",    "devops": "Support",       "ds": "Facilitate"},

    # ── Software Engineering / Backend specific ────────────────────────────
    "coded":         {"default": "Engineered",    "be": "Developed",         "fs": "Implemented"},
    "code":          {"default": "Engineer",      "be": "Develop",           "fs": "Implement"},
    "programmed":    {"default": "Engineered",    "be": "Architected",       "fs": "Built"},
    "built":         {"default": "Architected",   "be": "Engineered",        "fs": "Constructed"},
    "build":         {"default": "Architect",     "be": "Engineer",          "fs": "Construct"},
    "developed":     {"default": "Architected",   "be": "Engineered",        "fs": "Delivered"},
    "develop":       {"default": "Architect",     "be": "Engineer",          "fs": "Deliver"},
    "implemented":   {"default": "Engineered",    "be": "Architected",       "fs": "Delivered"},
    "implement":     {"default": "Engineer",      "be": "Architect",         "fs": "Deliver"},
    "designed":      {"default": "Architected",   "be": "Engineered",        "fs": "Crafted"},
    "design":        {"default": "Architect",     "be": "Engineer",          "fs": "Craft"},
    "deployed":      {"default": "Shipped",       "be": "Released",          "devops": "Provisioned"},
    "deploy":        {"default": "Ship",          "be": "Release",           "devops": "Provision"},
    "maintained":    {"default": "Sustained",     "be": "Owned",             "devops": "Operated"},
    "maintain":      {"default": "Sustain",       "be": "Own",               "devops": "Operate"},
    "refactored":    {"default": "Optimized",     "be": "Modernized",        "fs": "Restructured"},
    "optimized":     {"default": "Accelerated",   "be": "Tuned",             "ds": "Enhanced"},
    "debugged":      {"default": "Diagnosed",     "be": "Resolved",          "fs": "Traced"},
    "reviewed":      {"default": "Evaluated",     "be": "Audited",           "fs": "Assessed"},
    "automated":     {"default": "Streamlined",   "devops": "Orchestrated",  "be": "Engineered"},

    # ── DevOps / Cloud specific ────────────────────────────────────────────
    "monitored":     {"default": "Observed",      "devops": "Instrumented",  "be": "Tracked"},
    "configured":    {"default": "Architected",   "devops": "Provisioned",   "be": "Engineered"},
    "managed":       {"default": "Orchestrated",  "devops": "Administered",  "be": "Governed"},
    "installed":     {"default": "Provisioned",   "devops": "Deployed",      "be": "Integrated"},
    "migrated":      {"default": "Transitioned",  "devops": "Re-architected","be": "Ported"},
    "scaled":        {"default": "Expanded",      "devops": "Auto-scaled",   "be": "Horizontally scaled"},
    "containerized": {"default": "Dockerized",    "devops": "Orchestrated",  "be": "Packaged"},
    "integrated":    {"default": "Unified",       "devops": "Wired",         "be": "Connected"},
    "set":           {"default": "Configured",    "devops": "Provisioned",   "be": "Established"},

    # ── Data Science / ML specific ────────────────────────────────────────
    "analyzed":      {"default": "Synthesized",   "ds": "Investigated",      "be": "Evaluated"},
    "built model":   {"default": "Engineered",    "ds": "Trained",           "be": "Developed"},
    "trained":       {"default": "Optimized",     "ds": "Fine-tuned",        "be": "Calibrated"},
    "predicted":     {"default": "Forecasted",    "ds": "Modeled",           "be": "Projected"},
    "cleaned":       {"default": "Transformed",   "ds": "Preprocessed",      "be": "Normalized"},
    "visualized":    {"default": "Presented",     "ds": "Communicated",      "be": "Rendered"},
    "collected":     {"default": "Aggregated",    "ds": "Ingested",          "be": "Harvested"},
    "researched":    {"default": "Investigated",  "ds": "Explored",          "be": "Examined"},
    "processed":     {"default": "Transformed",   "ds": "Engineered",        "be": "Handled"},
    "generated":     {"default": "Produced",      "ds": "Synthesized",       "be": "Constructed"},
    "evaluated":     {"default": "Benchmarked",   "ds": "Validated",         "be": "Assessed"},
    "computed":      {"default": "Calculated",    "ds": "Derived",           "be": "Processed"},

    # ── Full Stack specific ───────────────────────────────────────────────
    "created api":   {"default": "Engineered RESTful API", "fs": "Architected API", "be": "Built API"},
    "styled":        {"default": "Crafted",        "fs": "Designed",          "default2": "Developed"},
    "rendered":      {"default": "Delivered",      "fs": "Served",            "be": "Generated"},
    "fetched":       {"default": "Retrieved",      "fs": "Consumed",          "be": "Queried"},
    "displayed":     {"default": "Presented",      "fs": "Rendered",          "be": "Surfaced"},
}

# ─── Weak verbs as a flat set for quick lookup ────────────────────────────────
WEAK_VERBS: set[str] = set(VERB_REPLACEMENTS.keys()) | {
    "handle", "handles", "handling", "handled",
    "perform", "performs", "performing", "performed",
    "do", "does", "doing",
    "make", "makes", "making",
    "take", "takes", "taking", "took",
    "give", "gives", "giving",
    "provide", "provides", "providing", "provided",
    "ensure", "ensures", "ensuring", "ensured",
    "follow", "follows", "following", "followed",
    "check", "checks", "checking", "checked",
    "look", "looks", "looking",
    "think", "thinks", "thinking", "thought",
    "try", "tries", "trying",
    "apply", "applies", "applying", "applied",
    "utilize", "utilizes", "utilizing", "utilized",
    "employ", "employs", "employing", "employed",
    "contribute", "contributes", "contributing", "contributed",
    "participate", "participates", "participating",
    "interact", "interacts", "interacting", "interacted",
    "communicate", "communicates", "communicating", "communicated",
    "coordinate", "coordinates", "coordinating", "coordinated",
}

# ─── Strong impact verbs pool for suggestions ─────────────────────────────────
STRONG_VERBS_BY_DOMAIN: dict[str, list[str]] = {
    "be": [
        "Architected", "Engineered", "Developed", "Implemented", "Optimized",
        "Delivered", "Designed", "Refactored", "Resolved", "Diagnosed",
        "Spearheaded", "Pioneered", "Authored", "Launched", "Scaled",
        "Modernized", "Migrated", "Accelerated", "Automated", "Integrated",
    ],
    "fs": [
        "Built", "Crafted", "Shipped", "Delivered", "Architected",
        "Engineered", "Implemented", "Designed", "Developed", "Launched",
        "Integrated", "Optimized", "Deployed", "Automated", "Transformed",
    ],
    "devops": [
        "Provisioned", "Orchestrated", "Deployed", "Automated", "Streamlined",
        "Instrumented", "Administered", "Secured", "Optimized", "Containerized",
        "Migrated", "Scaled", "Configured", "Monitored", "Hardened",
        "Bootstrapped", "Re-architected", "Integrated", "Maintained", "Governed",
    ],
    "ds": [
        "Developed", "Trained", "Engineered", "Analyzed", "Modeled",
        "Optimized", "Predicted", "Synthesized", "Researched", "Validated",
        "Fine-tuned", "Deployed", "Designed", "Built", "Investigated",
        "Benchmarked", "Preprocessed", "Automated", "Visualized", "Produced",
    ],
    "default": [
        "Architected", "Engineered", "Delivered", "Spearheaded", "Accelerated",
        "Launched", "Transformed", "Automated", "Optimized", "Pioneered",
        "Designed", "Built", "Developed", "Led", "Implemented",
    ],
}

# ─── Passive voice patterns to detect ────────────────────────────────────────
PASSIVE_PATTERNS: list[str] = [
    r"\bwas responsible for\b",
    r"\bwere responsible for\b",
    r"\bwas tasked with\b",
    r"\bwere tasked with\b",
    r"\bwas assigned\b",
    r"\bwere assigned\b",
    r"\bwas involved in\b",
    r"\bwere involved in\b",
    r"\bwas asked to\b",
    r"\bwere asked to\b",
    r"\bwas part of\b",
    r"\bwere part of\b",
    r"\bhas been\b",
    r"\bhave been\b",
    r"\bwas able to\b",
    r"\bwere able to\b",
    r"\bwas used\b",
    r"\bwere used\b",
]

# ─── Quantification indicators (if present, bullet is already quantified) ─────
QUANTIFICATION_INDICATORS: list[str] = [
    r"\d+%",          # percentages
    r"\d+x\b",        # multipliers (2x, 10x)
    r"\$\d+",         # dollar amounts
    r"\d+[kKmMbB]\b", # 10k, 5M, 2B
    r"\d+\+",         # 100+ users
    r"\d+\s*users",
    r"\d+\s*requests",
    r"\d+\s*ms\b",
    r"\d+\s*seconds",
    r"\d+\s*hours",
    r"\d+\s*days",
    r"\d+\s*weeks",
    r"\d+\s*team",
    r"\d+\s*engineer",
    r"\d+\s*service",
    r"\d+\s*endpoint",
    r"\d+\s*test",
    r"\d+\s*component",
    r"\d+\s*feature",
    r"reduced\s+by\s+\d+",
    r"increased\s+by\s+\d+",
    r"improved\s+by\s+\d+",
    r"cut\s+.{0,20}\s+by\s+\d+",
    r"saving\s+\d+",
]
