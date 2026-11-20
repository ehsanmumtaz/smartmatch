# ─────────────────────────────────────────────────────────────
# SmartMatch IT Skill Taxonomy — 500+ skills
# Keys:   lowercase keyword/alias to match in resume text
# Values: canonical display name stored in database
# ─────────────────────────────────────────────────────────────

SKILL_TAXONOMY = {

    # ── Programming Languages ─────────────────────────────────
    "python":           "Python",
    "java":             "Java",
    "javascript":       "JavaScript",
    "js":               "JavaScript",
    "typescript":       "TypeScript",
    "ts":               "TypeScript",
    "c++":              "C++",
    "cpp":              "C++",
    "c#":               "C#",
    "csharp":           "C#",
    "c programming":    "C",
    "ruby":             "Ruby",
    "php":              "PHP",
    "swift":            "Swift",
    "kotlin":           "Kotlin",
    "go":               "Go",
    "golang":           "Go",
    "rust":             "Rust",
    "scala":            "Scala",
    "r programming":    "R",
    "r language":       "R",
    "rstudio":          "R",
    "r studio":         "R",
    "matlab":           "MATLAB",
    "perl":             "Perl",
    "dart":             "Dart",
    "lua":              "Lua",
    "haskell":          "Haskell",
    "elixir":           "Elixir",
    "clojure":          "Clojure",
    "groovy":           "Groovy",
    "vba":              "VBA",
    "cobol":            "COBOL",
    "fortran":          "Fortran",
    "assembly":         "Assembly",
    "bash":             "Bash",
    "shell scripting":  "Shell Scripting",
    "powershell":       "PowerShell",
    "batch scripting":  "Batch Scripting",

    # ── Web Frameworks ────────────────────────────────────────
    "django":               "Django",
    "flask":                "Flask",
    "fastapi":              "FastAPI",
    "express":              "Express.js",
    "expressjs":            "Express.js",
    "express.js":           "Express.js",
    "node.js":              "Node.js",
    "nodejs":               "Node.js",
    "node":                 "Node.js",
    "react":                "React",
    "reactjs":              "React",
    "react.js":             "React",
    "vue":                  "Vue.js",
    "vuejs":                "Vue.js",
    "vue.js":               "Vue.js",
    "angular":              "Angular",
    "angularjs":            "Angular",
    "next.js":              "Next.js",
    "nextjs":               "Next.js",
    "nuxt":                 "Nuxt.js",
    "nuxtjs":               "Nuxt.js",
    "svelte":               "Svelte",
    "sveltekit":            "SvelteKit",
    "remix":                "Remix",
    "gatsby":               "Gatsby",
    "spring":               "Spring",
    "spring boot":          "Spring Boot",
    "springboot":           "Spring Boot",
    "laravel":              "Laravel",
    "symfony":              "Symfony",
    "codeigniter":          "CodeIgniter",
    "rails":                "Ruby on Rails",
    "ruby on rails":        "Ruby on Rails",
    "asp.net":              "ASP.NET",
    "asp.net core":         "ASP.NET Core",
    "aspnet":               "ASP.NET",
    ".net":                 ".NET",
    "dotnet":               ".NET",
    "django rest framework":"Django REST Framework",
    "drf":                  "Django REST Framework",
    "aiohttp":              "aiohttp",
    "tornado":              "Tornado",
    "celery":               "Celery",
    "starlette":            "Starlette",

    # ── Frontend Technologies ──────────────────────────────────
    "html":             "HTML",
    "html5":            "HTML5",
    "css":              "CSS",
    "css3":             "CSS3",
    "sass":             "Sass",
    "scss":             "Sass",
    "less":             "Less",
    "tailwind":         "Tailwind CSS",
    "tailwind css":     "Tailwind CSS",
    "bootstrap":        "Bootstrap",
    "material ui":      "Material UI",
    "mui":              "Material UI",
    "chakra ui":        "Chakra UI",
    "ant design":       "Ant Design",
    "jquery":           "jQuery",
    "webpack":          "Webpack",
    "vite":             "Vite",
    "babel":            "Babel",
    "redux":            "Redux",
    "zustand":          "Zustand",
    "react query":      "React Query",
    "graphql":          "GraphQL",
    "apollo":           "Apollo GraphQL",
    "socket.io":        "Socket.IO",
    "websocket":        "WebSocket",
    "pwa":              "PWA",

    # ── Databases ─────────────────────────────────────────────
    "mysql":            "MySQL",
    "postgresql":       "PostgreSQL",
    "postgres":         "PostgreSQL",
    "sqlite":           "SQLite",
    "mongodb":          "MongoDB",
    "mongo":            "MongoDB",
    "redis":            "Redis",
    "elasticsearch":    "Elasticsearch",
    "oracle":           "Oracle DB",
    "oracle db":        "Oracle DB",
    "sql server":       "MS SQL Server",
    "mssql":            "MS SQL Server",
    "cassandra":        "Cassandra",
    "firebase":         "Firebase",
    "firestore":        "Firestore",
    "dynamodb":         "DynamoDB",
    "mariadb":          "MariaDB",
    "neo4j":            "Neo4j",
    "couchdb":          "CouchDB",
    "influxdb":         "InfluxDB",
    "supabase":         "Supabase",
    "planetscale":      "PlanetScale",
    "cockroachdb":      "CockroachDB",

    # ── Cloud & DevOps ────────────────────────────────────────
    "aws":              "AWS",
    "amazon web services": "AWS",
    "ec2":              "AWS EC2",
    "s3":               "AWS S3",
    "lambda":           "AWS Lambda",
    "azure":            "Microsoft Azure",
    "microsoft azure":  "Microsoft Azure",
    "gcp":              "Google Cloud",
    "google cloud":     "Google Cloud",
    "google cloud platform": "Google Cloud",
    "docker":           "Docker",
    "kubernetes":       "Kubernetes",
    "k8s":              "Kubernetes",
    "jenkins":          "Jenkins",
    "gitlab ci":        "GitLab CI/CD",
    "gitlab ci/cd":     "GitLab CI/CD",
    "github actions":   "GitHub Actions",
    "ci/cd":            "CI/CD",
    "terraform":        "Terraform",
    "ansible":          "Ansible",
    "helm":             "Helm",
    "prometheus":       "Prometheus",
    "grafana":          "Grafana",
    "nginx":            "Nginx",
    "apache":           "Apache",
    "linux":            "Linux",
    "ubuntu":           "Ubuntu",
    "centos":           "CentOS",
    "vagrant":          "Vagrant",
    "heroku":           "Heroku",
    "vercel":           "Vercel",
    "netlify":          "Netlify",
    "digitalocean":     "DigitalOcean",
    "cloudflare":       "Cloudflare",
    "rabbitmq":         "RabbitMQ",
    "apache kafka":     "Apache Kafka",
    "kafka":            "Apache Kafka",

    # ── AI / Machine Learning ─────────────────────────────────
    "machine learning":         "Machine Learning",
    "ml":                       "Machine Learning",
    "deep learning":            "Deep Learning",
    "dl":                       "Deep Learning",
    "artificial intelligence":  "Artificial Intelligence",
    "ai":                       "Artificial Intelligence",
    "neural network":           "Neural Networks",
    "neural networks":          "Neural Networks",
    "natural language processing": "NLP",
    "nlp":                      "NLP",
    "computer vision":          "Computer Vision",
    "cv":                       "Computer Vision",
    "tensorflow":               "TensorFlow",
    "pytorch":                  "PyTorch",
    "keras":                    "Keras",
    "scikit-learn":             "Scikit-learn",
    "scikit learn":             "Scikit-learn",
    "sklearn":                  "Scikit-learn",
    "pandas":                   "Pandas",
    "panda":                    "Pandas",        # singular alias — e.g. "Python Panda Course"
    "python pandas":            "Pandas",        # e.g. "Python Pandas Course"
    "numpy":                    "NumPy",
    "matplotlib":               "Matplotlib",
    "seaborn":                  "Seaborn",
    "plotly":                   "Plotly",
    "scipy":                    "SciPy",
    "opencv":                   "OpenCV",
    "hugging face":             "Hugging Face",
    "transformers":             "Transformers",
    "bert":                     "BERT",
    "gpt":                      "GPT",
    "llm":                      "LLMs",
    "large language model":     "LLMs",
    "langchain":                "LangChain",
    "data science":             "Data Science",
    "data analysis":            "Data Analysis",
    "data analytics":           "Data Analysis",
    "data visualization":       "Data Visualization",
    "data visualisation":       "Data Visualization",
    "data engineering":         "Data Engineering",
    "feature engineering":      "Feature Engineering",
    "data preprocessing":       "Data Preprocessing",   # NEW
    "data pre-processing":      "Data Preprocessing",   # NEW
    "data cleaning":            "Data Cleaning",         # NEW
    "data wrangling":           "Data Wrangling",        # NEW
    "exploratory data analysis":"Exploratory Data Analysis",  # NEW
    "eda":                      "Exploratory Data Analysis",  # NEW
    "model deployment":         "Model Deployment",
    "mlops":                    "MLOps",
    "power bi":                 "Power BI",
    "tableau":                  "Tableau",
    "apache spark":             "Apache Spark",
    "spark":                    "Apache Spark",
    "hadoop":                   "Hadoop",
    "apache airflow":           "Apache Airflow",
    "airflow":                  "Apache Airflow",
    "dbt":                      "dbt",
    "snowflake":                "Snowflake",
    "databricks":               "Databricks",
    "xgboost":                  "XGBoost",
    "lightgbm":                 "LightGBM",
    "catboost":                 "CatBoost",
    "reinforcement learning":   "Reinforcement Learning",
    "rl":                       "Reinforcement Learning",
    "generative ai":            "Generative AI",
    "stable diffusion":         "Stable Diffusion",
    "yolo":                     "YOLO",
    "rapidminer":               "RapidMiner",            # NEW
    "rapid miner":              "RapidMiner",            # NEW
    "business intelligence":    "Business Intelligence", # NEW
    "bi reporting":             "Business Intelligence", # NEW

    # ── Version Control ────────────────────────────────────────
    "git":              "Git",
    "github":           "GitHub",
    "gitlab":           "GitLab",
    "bitbucket":        "Bitbucket",
    "svn":              "SVN",
    "mercurial":        "Mercurial",

    # ── API & Architecture ─────────────────────────────────────
    "rest api":         "REST APIs",
    "rest apis":        "REST APIs",
    "restful":          "REST APIs",
    "restful api":      "REST APIs",
    "api development":  "API Development",
    "grpc":             "gRPC",
    "soap":             "SOAP",
    "microservices":    "Microservices",
    "monolith":         "Monolithic Architecture",
    "event driven":     "Event-Driven Architecture",
    "mvc":              "MVC",
    "mvvm":             "MVVM",
    "solid":            "SOLID Principles",
    "design patterns":  "Design Patterns",
    "system design":    "System Design",
    "api gateway":      "API Gateway",
    "oauth":            "OAuth",
    "oauth2":           "OAuth 2.0",
    "jwt":              "JWT",
    "openapi":          "OpenAPI",
    "swagger":          "Swagger",
    "postman":          "Postman",
    "oop":                       "OOP",                        # NEW
    "object oriented programming":"OOP",                      # NEW
    "object-oriented programming":"OOP",                      # NEW
    "object oriented":           "OOP",                       # NEW

    # ── Testing ────────────────────────────────────────────────
    "unit testing":     "Unit Testing",
    "integration testing": "Integration Testing",
    "pytest":           "Pytest",
    "unittest":         "Unittest",
    "jest":             "Jest",
    "mocha":            "Mocha",
    "chai":             "Chai",
    "selenium":         "Selenium",
    "cypress":          "Cypress",
    "playwright":       "Playwright",
    "tdd":              "TDD",
    "bdd":              "BDD",
    "test driven development": "TDD",

    # ── Mobile Development ─────────────────────────────────────
    "android":          "Android",
    "android development": "Android",
    "ios":              "iOS",
    "ios development":  "iOS",
    "react native":     "React Native",
    "flutter":          "Flutter",
    "xamarin":          "Xamarin",
    "ionic":            "Ionic",
    "expo":             "Expo",

    # ── Security ──────────────────────────────────────────────
    "cybersecurity":    "Cybersecurity",
    "penetration testing": "Penetration Testing",
    "ethical hacking":  "Ethical Hacking",
    "network security": "Network Security",
    "siem":             "SIEM",
    "vulnerability assessment": "Vulnerability Assessment",
    "owasp":            "OWASP",
    "ssl":              "SSL/TLS",
    "tls":              "SSL/TLS",
    "encryption":       "Encryption",
    "pki":              "PKI",
    "iam":              "IAM",
    "soc":              "SOC",

    # ── Project Management & Tools ────────────────────────────
    "jira":             "Jira",
    "confluence":       "Confluence",
    "trello":           "Trello",
    "notion":           "Notion",
    "slack":            "Slack",
    "agile":            "Agile",
    "scrum":            "Scrum",
    "kanban":           "Kanban",
    "devops":           "DevOps",
    "devsecops":        "DevSecOps",
    "waterfall":        "Waterfall",
    "figma":            "Figma",
    "adobe xd":         "Adobe XD",
    "sketch":           "Sketch",

    # ── Data Formats & Protocols ──────────────────────────────
    "sql":              "SQL",
    "nosql":            "NoSQL",
    "xml":              "XML",
    "json":             "JSON",
    "yaml":             "YAML",
    "csv":              "CSV",
    "parquet":          "Parquet",
    "avro":             "Avro",
    "protobuf":         "Protocol Buffers",

    # ── Blockchain ─────────────────────────────────────────────
    "blockchain":       "Blockchain",
    "solidity":         "Solidity",
    "web3":             "Web3",
    "ethereum":         "Ethereum",
    "smart contracts":  "Smart Contracts",
    "nft":              "NFTs",
    "defi":             "DeFi",

    # ── Other Tools ────────────────────────────────────────────
    "excel":                    "Microsoft Excel",
    "microsoft excel":          "Microsoft Excel",
    "powerpoint":               "Microsoft PowerPoint",   # NEW
    "microsoft powerpoint":     "Microsoft PowerPoint",   # NEW
    "ms powerpoint":            "Microsoft PowerPoint",   # NEW
    "ppt":                      "Microsoft PowerPoint",   # NEW
    "jupyter":                  "Jupyter Notebook",       # NEW
    "jupyter notebook":         "Jupyter Notebook",       # NEW
    "jupyter lab":              "Jupyter Notebook",       # NEW
    "jupyterlab":               "Jupyter Notebook",       # NEW
    "ipynb":                    "Jupyter Notebook",       # NEW
    "photoshop":        "Adobe Photoshop",
    "illustrator":      "Adobe Illustrator",
    "unity":            "Unity",
    "unreal":           "Unreal Engine",
    "unreal engine":    "Unreal Engine",
    "opengl":           "OpenGL",
    "vulkan":           "Vulkan",
    "cuda":             "CUDA",
    "linux administration": "Linux Administration",
    "networking":       "Computer Networking",
    "tcp/ip":           "TCP/IP",
    "http":             "HTTP/HTTPS",
    "https":            "HTTP/HTTPS",
    "dns":              "DNS",
    "load balancing":   "Load Balancing",
    "caching":          "Caching",
    "seo":              "SEO",
    "cms":              "CMS",
    "wordpress":        "WordPress",
    "shopify":          "Shopify",
}

# ─────────────────────────────────────────────────────────────
# SECTION HEADINGS
# Keywords that indicate the start of a resume section
# ─────────────────────────────────────────────────────────────

SECTION_HEADINGS = {
    'skills': [
        'skills', 'technical skills', 'core competencies',
        'technologies', 'tech stack', 'tools', 'expertise',
        'competencies', 'proficiencies', 'technical expertise',
        'programming languages', 'frameworks', 'languages and frameworks',
        'technical proficiencies', 'skills & technologies',
        'skills & tools', 'tools & technologies',
        'skills and technologies', 'key skills',
        'technical knowledge', 'areas of expertise',
    ],
    'experience': [
        'experience', 'work experience', 'professional experience',
        'employment history', 'work history', 'career history',
        'positions held', 'professional background', 'internship',
        'internships', 'job experience', 'career experience',
        'relevant experience', 'work', 'employment',
        'professional history', 'industry experience',
    ],
    'education': [
        'education', 'academic background', 'qualifications',
        'academic qualifications', 'degrees', 'academic history',
        'studies', 'training', 'educational background',
        'academic credentials', 'university', 'college',
        'schooling', 'coursework', 'education and training',
    ],
    'projects': [
        'projects', 'personal projects', 'academic projects',
        'portfolio', 'project experience', 'key projects',
        'notable projects', 'side projects', 'open source',
        'github projects', 'personal work', 'project work',
        'development projects', 'final year project', 'fyp',
    ],
    'summary': [
        'summary', 'objective', 'career objective', 'profile',
        'about me', 'professional summary', 'overview',
        'career summary', 'introduction', 'bio',
        'about', 'personal statement', 'executive summary',
        'professional profile',
    ],
    'certifications': [
        'certifications', 'certificates', 'awards',
        'achievements', 'accomplishments', 'licenses',
        'professional certifications', 'credentials',
    ],
}

# ─────────────────────────────────────────────────────────────
# SKIP SECTION HEADINGS
# Content under these sections is NEVER processed for skills.
#
# Why: Personal hobbies/interests (e.g. "Blockchain Technology"
# listed as a hobby) would otherwise create false skill matches.
# References and language skills are also not technical skills.
# ─────────────────────────────────────────────────────────────

SKIP_SECTION_HEADINGS = {
    'hobbies': [
        'hobbies', 'interests', 'hobbies and interests',
        'hobbies & interests', 'personal interests',
        'activities', 'extracurricular', 'extra-curricular',
        'leisure', 'pastimes',
    ],
    'references': [
        'references', 'recommendations', 'referees',
        'reference', 'testimonials', 'recommendors',
    ],
    'languages': [
        'language skills', 'spoken languages',
        'mother tongue', 'language proficiency',
        'linguistic skills',
    ],
    'personal': [
        'personal details', 'personal information',
        'contact information', 'contact details',
    ],
}

# ─────────────────────────────────────────────────────────────
# EDUCATION KEYWORDS
# ─────────────────────────────────────────────────────────────

EDUCATION_KEYWORDS = {
    'phd':          'PhD',
    'ph.d':         'PhD',
    'ph.d.':        'PhD',
    'doctorate':    'PhD',
    'doctor of':    'PhD',
    'masters':      'Masters',
    'master of':    'Masters',
    'msc':          'Masters',
    'm.sc':         'Masters',
    'm.sc.':        'Masters',
    'ms':           'Masters',
    'm.s.':         'Masters',
    'mba':          'MBA',
    'm.b.a':        'MBA',
    'bachelors':    'Bachelors',
    'bachelor of':  'Bachelors',
    'bsc':          'Bachelors',
    'b.sc':         'Bachelors',
    'b.sc.':        'Bachelors',
    'bs':           'Bachelors',
    'b.s.':         'Bachelors',
    'be':           'Bachelors',
    'b.e':          'Bachelors',
    'b.e.':         'Bachelors',
    'bcs':          'Bachelors',
    'b.cs':         'Bachelors',
    'bscs':         'Bachelors',
    'b.s.c.s':      'Bachelors',
    'bsit':         'Bachelors',
    'bsee':         'Bachelors',
    'bsme':         'Bachelors',
    'undergraduate':'Bachelors',
    'associate':    'Associate',
    'diploma':      'Diploma',
    'certificate':  'Certificate',
    'hnd':          'HND',
}

# ─────────────────────────────────────────────────────────────
# EXPERIENCE LEVEL KEYWORDS
# ─────────────────────────────────────────────────────────────

EXPERIENCE_LEVEL_PATTERNS = {
    'senior': [
        'senior', 'lead', 'principal', 'architect',
        'staff engineer', 'manager', 'director', 'head of',
    ],
    'mid': [
        'mid-level', 'mid level', 'intermediate',
        'associate', 'software engineer ii',
    ],
    'junior': [
        'junior', 'entry level', 'entry-level', 'fresher',
        'graduate', 'intern', 'trainee', 'beginner',
        'student', 'fresh graduate',
    ],
}