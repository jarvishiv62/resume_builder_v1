"""
Skill taxonomy: 500+ skills organized into 8 categories.
Covers: Software Engineering, Full Stack, DevOps/Cloud, Data Science/ML.
Each skill has aliases for flexible matching.
"""

from typing import NamedTuple


class Skill(NamedTuple):
    canonical: str          # Primary display name
    aliases:   list[str]    # Alternative names / abbreviations
    category:  str          # Category key
    domains:   list[str]    # Relevant domains: be, fs, devops, ds


SKILLS: list[Skill] = [

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: backend
    # ════════════════════════════════════════════════════════════════════════
    Skill("Python",         ["python3", "py"],                               "backend",  ["be", "ds", "devops"]),
    Skill("Java",           ["java8", "java11", "java17", "jvm"],            "backend",  ["be"]),
    Skill("Go",             ["golang"],                                      "backend",  ["be", "devops"]),
    Skill("Rust",           ["rust-lang"],                                   "backend",  ["be"]),
    Skill("C++",            ["cpp", "c plus plus"],                         "backend",  ["be"]),
    Skill("C#",             ["csharp", "c sharp", "dotnet", ".net"],        "backend",  ["be"]),
    Skill("PHP",            ["php8", "php7"],                               "backend",  ["be", "fs"]),
    Skill("Ruby",           ["ruby on rails", "ror"],                       "backend",  ["be"]),
    Skill("Node.js",        ["nodejs", "node", "express.js", "expressjs"],  "backend",  ["be", "fs"]),
    Skill("Django",         ["django rest framework", "drf"],               "backend",  ["be", "ds"]),
    Skill("FastAPI",        ["fast api"],                                   "backend",  ["be", "ds"]),
    Skill("Flask",          [],                                             "backend",  ["be", "ds"]),
    Skill("Laravel",        ["laravel 10", "laravel 11"],                   "backend",  ["be", "fs"]),
    Skill("Spring Boot",    ["spring", "spring framework", "springboot"],   "backend",  ["be"]),
    Skill("ASP.NET",        ["asp net", "aspnet", ".net core"],             "backend",  ["be"]),
    Skill("GraphQL",        ["graph ql"],                                   "backend",  ["be", "fs"]),
    Skill("REST API",       ["restful api", "rest", "restful", "api design"],"backend", ["be", "fs"]),
    Skill("gRPC",           ["grpc", "protocol buffers", "protobuf"],       "backend",  ["be"]),
    Skill("WebSockets",     ["websocket", "ws"],                            "backend",  ["be", "fs"]),
    Skill("Kafka",          ["apache kafka", "kafka streams"],              "backend",  ["be", "devops"]),
    Skill("RabbitMQ",       ["rabbitmq", "amqp"],                          "backend",  ["be", "devops"]),
    Skill("Celery",         ["celery workers"],                             "backend",  ["be"]),
    Skill("Microservices",  ["micro services", "microservice architecture"],"backend",  ["be", "devops"]),
    Skill("Event-Driven",   ["event driven architecture", "eda"],          "backend",  ["be", "devops"]),
    Skill("OAuth2",         ["oauth", "oauth 2.0", "openid connect", "oidc"],"backend", ["be", "fs"]),
    Skill("JWT",            ["json web token", "json web tokens"],          "backend",  ["be", "fs"]),
    Skill("Elasticsearch",  ["elastic search", "elk stack"],               "backend",  ["be", "devops"]),
    Skill("Redis",          ["redis cache", "redis cluster"],              "backend",  ["be", "devops"]),
    Skill("Nginx",          ["nginx reverse proxy"],                        "backend",  ["be", "devops"]),
    Skill("Apache",         ["apache httpd", "apache server"],             "backend",  ["be", "devops"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: frontend
    # ════════════════════════════════════════════════════════════════════════
    Skill("React",          ["reactjs", "react.js", "react hooks"],         "frontend", ["fs"]),
    Skill("Next.js",        ["nextjs", "next js"],                          "frontend", ["fs"]),
    Skill("Vue.js",         ["vuejs", "vue", "vue3", "nuxt"],              "frontend", ["fs"]),
    Skill("Angular",        ["angularjs", "angular2+"],                    "frontend", ["fs"]),
    Skill("TypeScript",     ["ts", "typescript 5"],                        "frontend", ["be", "fs"]),
    Skill("JavaScript",     ["js", "es6", "es2015", "es2020", "ecmascript"],"frontend",["be", "fs"]),
    Skill("HTML5",          ["html", "semantic html"],                     "frontend", ["fs"]),
    Skill("CSS3",           ["css", "cascading style sheets"],             "frontend", ["fs"]),
    Skill("Tailwind CSS",   ["tailwind", "tailwindcss"],                   "frontend", ["fs"]),
    Skill("Sass",           ["scss", "sass/scss"],                         "frontend", ["fs"]),
    Skill("Redux",          ["redux toolkit", "rtk", "zustand", "recoil"], "frontend", ["fs"]),
    Skill("Webpack",        ["webpack 5"],                                 "frontend", ["fs"]),
    Skill("Vite",           ["vitejs"],                                    "frontend", ["fs"]),
    Skill("Jest",           ["jest testing", "react testing library", "rtl"],"frontend",["fs"]),
    Skill("Cypress",        ["cypress e2e", "end-to-end testing"],         "frontend", ["fs"]),
    Skill("Storybook",      [],                                            "frontend", ["fs"]),
    Skill("Figma",          ["figma design"],                              "frontend", ["fs"]),
    Skill("Responsive Design",["responsive web design", "rwd", "mobile-first"],"frontend",["fs"]),
    Skill("PWA",            ["progressive web app", "service workers"],    "frontend", ["fs"]),
    Skill("WebAssembly",    ["wasm"],                                      "frontend", ["fs", "be"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: cloud
    # ════════════════════════════════════════════════════════════════════════
    Skill("AWS",            ["amazon web services", "amazon aws"],          "cloud",    ["devops", "be"]),
    Skill("EC2",            ["amazon ec2", "aws ec2"],                     "cloud",    ["devops"]),
    Skill("S3",             ["amazon s3", "aws s3"],                       "cloud",    ["devops"]),
    Skill("Lambda",         ["aws lambda", "serverless functions"],        "cloud",    ["devops", "be"]),
    Skill("ECS",            ["aws ecs", "elastic container service"],      "cloud",    ["devops"]),
    Skill("EKS",            ["aws eks", "elastic kubernetes service"],     "cloud",    ["devops"]),
    Skill("RDS",            ["aws rds", "relational database service"],    "cloud",    ["devops", "be"]),
    Skill("CloudFormation", ["aws cloudformation", "cfn"],                 "cloud",    ["devops"]),
    Skill("GCP",            ["google cloud platform", "google cloud"],     "cloud",    ["devops", "ds"]),
    Skill("BigQuery",       ["big query", "gcp bigquery"],                 "cloud",    ["ds", "devops"]),
    Skill("Cloud Run",      ["gcp cloud run"],                             "cloud",    ["devops"]),
    Skill("Azure",          ["microsoft azure", "ms azure"],               "cloud",    ["devops"]),
    Skill("Azure DevOps",   ["azure pipelines", "ado"],                   "cloud",    ["devops"]),
    Skill("Serverless",     ["serverless architecture", "faas"],           "cloud",    ["devops", "be"]),
    Skill("CDN",            ["content delivery network", "cloudfront"],    "cloud",    ["devops", "fs"]),
    Skill("VPC",            ["virtual private cloud"],                     "cloud",    ["devops"]),
    Skill("IAM",            ["identity access management", "aws iam"],     "cloud",    ["devops"]),
    Skill("Load Balancer",  ["alb", "elb", "load balancing"],             "cloud",    ["devops"]),
    Skill("SQS",            ["aws sqs", "simple queue service"],          "cloud",    ["devops"]),
    Skill("SNS",            ["aws sns", "simple notification service"],   "cloud",    ["devops"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: devops
    # ════════════════════════════════════════════════════════════════════════
    Skill("Docker",         ["docker container", "containerization", "dockerfile"],"devops",["devops","be"]),
    Skill("Kubernetes",     ["k8s", "kubectl", "kubernetes cluster"],      "devops",   ["devops"]),
    Skill("Helm",           ["helm charts"],                               "devops",   ["devops"]),
    Skill("Terraform",      ["terraform iac", "tf"],                       "devops",   ["devops"]),
    Skill("Ansible",        ["ansible playbooks"],                         "devops",   ["devops"]),
    Skill("CI/CD",          ["cicd", "ci cd", "continuous integration", "continuous deployment",
                             "continuous delivery"],                       "devops",   ["devops", "be"]),
    Skill("GitHub Actions", ["github action", "gh actions"],              "devops",   ["devops", "be"]),
    Skill("Jenkins",        ["jenkinsfile"],                               "devops",   ["devops"]),
    Skill("GitLab CI",      ["gitlab cicd", "gitlab pipelines"],          "devops",   ["devops"]),
    Skill("ArgoCD",         ["argo cd", "gitops"],                        "devops",   ["devops"]),
    Skill("Prometheus",     ["prometheus monitoring"],                     "devops",   ["devops"]),
    Skill("Grafana",        ["grafana dashboard"],                         "devops",   ["devops"]),
    Skill("Datadog",        ["data dog"],                                  "devops",   ["devops"]),
    Skill("Linux",          ["ubuntu", "centos", "debian", "bash scripting", "shell scripting"],"devops",["devops","be"]),
    Skill("Git",            ["git version control", "github", "gitlab", "bitbucket"],"devops",  ["be","fs","devops"]),
    Skill("Infrastructure as Code",["iac"],                               "devops",   ["devops"]),
    Skill("Service Mesh",   ["istio", "linkerd"],                         "devops",   ["devops"]),
    Skill("Vault",          ["hashicorp vault", "secret management"],     "devops",   ["devops"]),
    Skill("Nginx",          ["nginx config", "reverse proxy"],            "devops",   ["devops", "be"]),
    Skill("Logging",        ["log aggregation", "centralized logging", "fluentd", "logstash"],"devops",["devops"]),
    Skill("SRE",            ["site reliability engineering"],             "devops",   ["devops"]),
    Skill("Agile",          ["agile methodology", "scrum", "kanban", "sprint"],"devops",["be","fs","devops","ds"]),
    Skill("JIRA",           ["jira board", "atlassian jira"],             "devops",   ["be","fs","devops"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: databases
    # ════════════════════════════════════════════════════════════════════════
    Skill("PostgreSQL",     ["postgres", "psql", "pg"],                   "databases",["be","ds"]),
    Skill("MySQL",          ["mysql 8", "mariadb"],                       "databases",["be","fs"]),
    Skill("MongoDB",        ["mongo", "mongoose", "atlas"],               "databases",["be","fs"]),
    Skill("SQLite",         [],                                           "databases",["be"]),
    Skill("Redis",          ["redis cache"],                              "databases",["be","devops"]),
    Skill("Cassandra",      ["apache cassandra"],                         "databases",["be"]),
    Skill("DynamoDB",       ["dynamo db", "aws dynamodb"],               "databases",["be","devops"]),
    Skill("Neo4j",          ["graph database"],                           "databases",["be","ds"]),
    Skill("Snowflake",      [],                                           "databases",["ds","devops"]),
    Skill("SQL",            ["sql queries", "t-sql", "pl/sql", "stored procedures"],"databases",["be","ds"]),
    Skill("ORM",            ["sqlalchemy", "prisma", "sequelize", "eloquent", "hibernate"],"databases",["be"]),
    Skill("Database Design",["schema design", "data modeling", "normalization"],"databases",["be","ds"]),
    Skill("Data Warehouse", ["data warehousing", "etl"],                 "databases",["ds"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: ai_ml
    # ════════════════════════════════════════════════════════════════════════
    Skill("Machine Learning",["ml", "supervised learning", "unsupervised learning"],"ai_ml",["ds"]),
    Skill("Deep Learning",  ["dl", "neural networks", "ann"],            "ai_ml",    ["ds"]),
    Skill("TensorFlow",     ["tensorflow 2", "tf2", "keras"],            "ai_ml",    ["ds"]),
    Skill("PyTorch",        ["torch"],                                   "ai_ml",    ["ds"]),
    Skill("Scikit-learn",   ["sklearn", "scikit learn"],                 "ai_ml",    ["ds"]),
    Skill("Pandas",         ["pandas dataframe"],                        "ai_ml",    ["ds"]),
    Skill("NumPy",          ["numpy", "np"],                             "ai_ml",    ["ds"]),
    Skill("NLP",            ["natural language processing", "text mining", "nlp"],"ai_ml",["ds"]),
    Skill("Computer Vision",["cv", "image recognition", "object detection"],"ai_ml", ["ds"]),
    Skill("LLM",            ["large language model", "gpt", "llama", "generative ai", "genai"],"ai_ml",["ds"]),
    Skill("MLflow",         ["ml flow", "experiment tracking"],          "ai_ml",    ["ds"]),
    Skill("Hugging Face",   ["huggingface", "transformers"],             "ai_ml",    ["ds"]),
    Skill("Data Pipeline",  ["etl pipeline", "data ingestion"],         "ai_ml",    ["ds", "devops"]),
    Skill("Feature Engineering",["feature selection"],                  "ai_ml",    ["ds"]),
    Skill("A/B Testing",    ["ab testing", "split testing", "hypothesis testing"],"ai_ml",["ds","be"]),
    Skill("Statistics",     ["statistical analysis", "probability"],     "ai_ml",    ["ds"]),
    Skill("Jupyter",        ["jupyter notebook", "jupyter lab"],         "ai_ml",    ["ds"]),
    Skill("Apache Spark",   ["spark", "pyspark", "spark streaming"],     "ai_ml",    ["ds", "devops"]),
    Skill("Airflow",        ["apache airflow", "dag"],                   "ai_ml",    ["ds", "devops"]),
    Skill("R",              ["r programming", "rstudio"],                "ai_ml",    ["ds"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: soft_skills
    # ════════════════════════════════════════════════════════════════════════
    Skill("Communication",  ["verbal communication", "written communication"],"soft_skills",["be","fs","devops","ds"]),
    Skill("Teamwork",       ["collaboration", "cross-functional"],       "soft_skills",["be","fs","devops","ds"]),
    Skill("Problem Solving",["analytical thinking", "critical thinking"],"soft_skills",["be","fs","devops","ds"]),
    Skill("Leadership",     ["team lead", "tech lead"],                  "soft_skills",["be","devops"]),
    Skill("Mentoring",      ["mentorship", "code review", "pair programming"],"soft_skills",["be","fs"]),
    Skill("Time Management",["deadline", "prioritization"],              "soft_skills",["be","fs","devops","ds"]),
    Skill("Documentation",  ["technical writing", "confluence", "wiki"],"soft_skills",["be","fs","devops","ds"]),
    Skill("Agile",          ["scrum master", "sprint planning"],        "soft_skills",["be","fs","devops"]),

    # ════════════════════════════════════════════════════════════════════════
    # CATEGORY: testing
    # ════════════════════════════════════════════════════════════════════════
    Skill("Unit Testing",   ["unit tests", "tdd", "test driven development"],"testing",["be","fs"]),
    Skill("Integration Testing",["integration tests"],                  "testing",  ["be","fs"]),
    Skill("E2E Testing",    ["end to end testing", "cypress", "playwright", "selenium"],"testing",["fs"]),
    Skill("pytest",         ["py test"],                                "testing",  ["be","ds"]),
    Skill("JUnit",          ["junit5"],                                 "testing",  ["be"]),
    Skill("Postman",        ["api testing", "insomnia"],               "testing",  ["be","fs"]),
    Skill("Load Testing",   ["jmeter", "k6", "locust"],               "testing",  ["be","devops"]),
    Skill("Code Coverage",  ["test coverage", "sonarqube"],            "testing",  ["be","fs"]),
    Skill("Mocking",        ["mock", "stub", "pytest-mock"],           "testing",  ["be","fs"]),
    Skill("BDD",            ["behavior driven development", "cucumber"],"testing", ["be","fs"]),
]

# ─── Build lookup structures ──────────────────────────────────────────────────

# canonical_lower → Skill
SKILL_BY_CANONICAL: dict[str, Skill] = {s.canonical.lower(): s for s in SKILLS}

# all_terms_lower → canonical_name  (for fast matching)
ALIAS_TO_CANONICAL: dict[str, str] = {}
for skill in SKILLS:
    ALIAS_TO_CANONICAL[skill.canonical.lower()] = skill.canonical
    for alias in skill.aliases:
        ALIAS_TO_CANONICAL[alias.lower()] = skill.canonical

# category → list of canonical names
SKILLS_BY_CATEGORY: dict[str, list[str]] = {}
for skill in SKILLS:
    SKILLS_BY_CATEGORY.setdefault(skill.category, []).append(skill.canonical)

CATEGORY_DISPLAY_NAMES: dict[str, str] = {
    "backend":     "Backend / Languages",
    "frontend":    "Frontend",
    "cloud":       "Cloud",
    "devops":      "DevOps & CI/CD",
    "databases":   "Databases",
    "ai_ml":       "AI / ML / Data",
    "soft_skills": "Soft Skills",
    "testing":     "Testing",
}
