"""Curated skill taxonomy with aliases. Deterministic and explainable:
a skill is reported only when its name/alias literally appears in the text."""
import re

# canonical name -> aliases (lowercase)
SKILLS: dict[str, list[str]] = {
    "Python": ["python"], "Java": ["java"], "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"], "SQL": ["sql"], "Go": ["golang"],
    "Spring Boot": ["spring boot"], "Spring Security": ["spring security"],
    "Django": ["django"], "Django REST Framework": ["django rest framework", "drf"],
    "FastAPI": ["fastapi"], "Flask": ["flask"], "NestJS": ["nestjs", "nest.js"],
    "Node.js": ["node.js", "nodejs", "node"], "React": ["react", "react.js"],
    "Vue.js": ["vue.js", "vuejs", "vue"], "Angular": ["angular"],
    "PostgreSQL": ["postgresql", "postgres"], "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"], "Redis": ["redis"],
    "Kafka": ["kafka", "apache kafka"], "RabbitMQ": ["rabbitmq"],
    "Docker": ["docker"], "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"], "Azure": ["azure"], "GCP": ["gcp", "google cloud"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous delivery"],
    "Git": ["git", "github", "gitlab"], "REST APIs": ["rest api", "rest apis", "restful"],
    "GraphQL": ["graphql"], "Microservices": ["microservice", "microservices"],
    "JWT": ["jwt", "json web token"], "OAuth": ["oauth", "oauth2"],
    "Hibernate": ["hibernate"], "JPA": ["jpa", "spring data jpa"],
    "JUnit": ["junit"], "Mockito": ["mockito"], "pytest": ["pytest"],
    "Jest": ["jest"], "Celery": ["celery"], "Terraform": ["terraform"],
    "Machine Learning": ["machine learning", "ml"], "NLP": ["nlp", "natural language processing"],
    "scikit-learn": ["scikit-learn", "sklearn"], "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"], "LLM": ["llm", "large language model", "large language models"],
    "RAG": ["rag", "retrieval-augmented generation", "retrieval augmented generation"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "Tailwind CSS": ["tailwind", "tailwind css"],
    "HTML": ["html"], "CSS": ["css"], "Linux": ["linux"],
    "Agile": ["agile", "scrum"], "System Design": ["system design"],
}

_PATTERNS = {
    name: re.compile(r"(?<![a-z0-9+#.])(" + "|".join(re.escape(a) for a in sorted(aliases, key=len, reverse=True)) + r")(?![a-z0-9+#])")
    for name, aliases in SKILLS.items()
}


def extract_skills(text: str) -> list[str]:
    """Return canonical skills found in text, in taxonomy order."""
    lowered = text.lower()
    return [name for name, pat in _PATTERNS.items() if pat.search(lowered)]
