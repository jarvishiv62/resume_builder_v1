"""
Synonym groups for keyword expansion.
Each group: all terms are considered equivalent for ATS matching.
"""

SYNONYM_GROUPS: list[list[str]] = [
    # Leadership
    ["led", "managed", "directed", "headed", "oversaw", "supervised", "owned"],
    # Building
    ["built", "developed", "created", "engineered", "implemented", "constructed", "designed"],
    # Improving
    ["improved", "enhanced", "optimized", "upgraded", "accelerated", "boosted", "increased"],
    # Collaboration
    ["collaborated", "partnered", "coordinated", "worked with", "liaised"],
    # Delivery
    ["delivered", "shipped", "launched", "released", "deployed", "published"],
    # Analysis
    ["analyzed", "investigated", "researched", "examined", "evaluated", "assessed"],
    # Automation
    ["automated", "streamlined", "scripted", "orchestrated"],
    # Architecture
    ["architected", "designed", "structured", "modeled", "planned"],
    # REST synonyms
    ["rest api", "restful api", "restful", "rest", "http api", "web api"],
    # CI/CD synonyms
    ["ci/cd", "cicd", "continuous integration", "continuous deployment", "continuous delivery", "pipeline"],
    # Cloud synonyms
    ["aws", "amazon web services"],
    ["gcp", "google cloud", "google cloud platform"],
    ["azure", "microsoft azure"],
    # Container synonyms
    ["docker", "containerization", "container"],
    ["kubernetes", "k8s", "container orchestration"],
    # Frontend frameworks
    ["react", "reactjs", "react.js"],
    ["vue", "vuejs", "vue.js"],
    ["angular", "angularjs"],
    ["next.js", "nextjs"],
    # DB synonyms
    ["postgresql", "postgres"],
    ["mongodb", "mongo"],
    ["mysql", "mariadb"],
    # Language synonyms
    ["javascript", "js", "ecmascript"],
    ["typescript", "ts"],
    ["python", "python3"],
    ["golang", "go"],
    # Testing
    ["unit testing", "unit tests", "tdd", "test driven development"],
    ["integration testing", "integration tests"],
    # Agile
    ["agile", "scrum", "kanban", "sprint planning"],
    # ML synonyms
    ["machine learning", "ml"],
    ["deep learning", "dl", "neural networks"],
    ["natural language processing", "nlp"],
    # Soft skills
    ["problem solving", "analytical thinking", "critical thinking"],
    ["communication", "verbal communication", "written communication"],
    # Version control
    ["git", "github", "version control", "source control"],
    # Microservices
    ["microservices", "micro services", "service-oriented architecture", "soa"],
    # ORM
    ["orm", "sqlalchemy", "sequelize", "prisma", "eloquent", "hibernate"],
]

# Build fast lookup: term → group_index
SYNONYM_INDEX: dict[str, int] = {}
for idx, group in enumerate(SYNONYM_GROUPS):
    for term in group:
        SYNONYM_INDEX[term.lower()] = idx

def are_synonyms(term_a: str, term_b: str) -> bool:
    """Return True if two terms belong to the same synonym group."""
    a = term_a.lower().strip()
    b = term_b.lower().strip()
    if a == b:
        return True
    idx_a = SYNONYM_INDEX.get(a)
    idx_b = SYNONYM_INDEX.get(b)
    return idx_a is not None and idx_a == idx_b
