from django.core.management.base import BaseCommand
from django.utils.text import slugify
from career_roadmap.models import ITRole, RoleSkill, LearningResource

# ─────────────────────────────────────────
# COMPREHENSIVE SKILL DETAIL DICTIONARY
# Used across all roles — same skill, same detail
# ─────────────────────────────────────────

SKILL_DETAIL = {
    'Python': {
        'why_important': 'Python is the most in-demand language in Pakistan IT market. Used in backend, AI/ML, automation and data science. Every employer expects it.',
        'key_concepts': [
            'Variables, data types, operators, type casting',
            'Control flow: if/elif/else, for/while loops, break/continue',
            'Functions: args, kwargs, default params, lambda',
            'Object-Oriented Programming: classes, inheritance, encapsulation, polymorphism',
            'File handling: open(), read, write, with statement',
            'Exception handling: try/except/finally, custom exceptions',
            'Modules and packages: import, pip, virtual environments',
            'List/dict/set comprehensions and generators',
            'Decorators and context managers',
            'Type hints (Python 3.9+)',
        ],
        'tools_to_install': [
            'Python 3.11+ → python.org/downloads',
            'VS Code → code.visualstudio.com (install Python extension)',
            'pip → comes with Python (upgrade: python -m pip install --upgrade pip)',
            'virtualenv → pip install virtualenv',
        ],
        'mini_project': 'CLI Contact Book: Build a command-line contact manager that saves contacts to a JSON file. Must have: add, search, delete, list contacts. Use OOP with a Contact class and ContactBook class.',
        'books': [
            {'title': 'Automate the Boring Stuff with Python', 'author': 'Al Sweigart', 'is_free': True, 'url': 'https://automatetheboringstuff.com/'},
            {'title': 'Python Crash Course (3rd Ed)', 'author': 'Eric Matthes', 'is_free': False},
            {'title': 'Fluent Python', 'author': 'Luciano Ramalho', 'is_free': False},
        ],
        'pro_tips': [
            'After basics, solve 20 LeetCode Easy problems in Python to build logic',
            'Read PEP 8 style guide — Pakistani employers check code style in interviews',
            'Learn virtual environments before anything else to keep projects clean',
        ],
    },
    'Django': {
        'why_important': 'Django is the most popular Python web framework. 80% of backend Python jobs in Pakistan specifically mention Django. Essential for web development.',
        'key_concepts': [
            'Project vs App structure',
            'Models, ORM, QuerySets, migrations',
            'Views: function-based vs class-based',
            'URL routing and namespacing',
            'Templates and template inheritance',
            'Django Admin customisation',
            'Forms and model forms',
            'Authentication system (users, sessions)',
            'Middleware and signals',
            'Django REST Framework for APIs',
            'Settings management (dev vs production)',
        ],
        'tools_to_install': [
            'Django → pip install django',
            'Django REST Framework → pip install djangorestframework',
            'Postman → postman.com (test your APIs)',
            'DB Browser for SQLite → sqlitebrowser.org',
        ],
        'mini_project': 'Blog API: Build a full REST API for a blog system with: User registration/login (JWT), Post CRUD, Comment system, Like feature. Use Django REST Framework.',
        'books': [
            {'title': 'Django for Beginners (free chapters)', 'author': 'William Vincent', 'is_free': True, 'url': 'https://djangoforbeginners.com/'},
            {'title': 'Two Scoops of Django', 'author': 'Audrey & Daniel Roy Greenfeld', 'is_free': False},
        ],
        'pro_tips': [
            'Always start with the official Django tutorial at docs.djangoproject.com',
            'Learn DRF (Django REST Framework) immediately after basic Django',
            'Practice building 3 different projects to solidify understanding',
        ],
    },
    'React': {
        'why_important': 'React is the #1 frontend library used by Pakistani IT companies. Used at Systems Limited, Arbisoft, 10Pearls and virtually every tech company.',
        'key_concepts': [
            'JSX syntax and components (functional)',
            'Props and state management',
            'useState, useEffect, useContext hooks',
            'Event handling and forms',
            'Component lifecycle (via hooks)',
            'React Router for navigation',
            'Fetching data with fetch/axios',
            'Context API for global state',
            'Custom hooks',
            'React Query / TanStack Query for data fetching',
            'Error boundaries and Suspense',
        ],
        'tools_to_install': [
            'Node.js 18+ → nodejs.org',
            'Vite → npm create vite@latest',
            'React DevTools → browser extension',
            'VS Code Extensions: ES7+ React Snippets, Prettier',
        ],
        'mini_project': 'Task Manager App: Build a Trello-like task board with: Multiple columns (Todo/In Progress/Done), Drag and drop tasks, Add/delete tasks, Local storage persistence, Dark/light mode.',
        'books': [
            {'title': 'React Docs (Official - Best Resource)', 'author': 'React Team', 'is_free': True, 'url': 'https://react.dev/learn'},
            {'title': 'Full Stack Open', 'author': 'University of Helsinki', 'is_free': True, 'url': 'https://fullstackopen.com/'},
        ],
        'pro_tips': [
            'Start with the official React docs (react.dev/learn) — it is outstanding',
            'Build 5+ projects before considering yourself ready for jobs',
            'Learn TypeScript with React — all serious companies use it',
        ],
    },
    'JavaScript': {
        'why_important': 'JavaScript is the only language that runs in the browser. Essential for any frontend or full stack role. You cannot build modern web apps without it.',
        'key_concepts': [
            'Variables: var, let, const — scope and hoisting',
            'Data types, type coercion, equality (==/===)',
            'Functions: declarations, expressions, arrow functions',
            'Arrays and objects: destructuring, spread operator',
            'Asynchronous JS: callbacks, Promises, async/await',
            'DOM manipulation and event listeners',
            'Fetch API and HTTP requests',
            'ES6+ features: modules, classes, optional chaining',
            'Error handling with try/catch',
            'LocalStorage and SessionStorage',
        ],
        'tools_to_install': [
            'Node.js → nodejs.org (also gives you npm)',
            'Browser DevTools → built into Chrome/Firefox',
            'VS Code with Prettier extension',
        ],
        'mini_project': 'Weather App: Build a weather app that fetches data from a free weather API (wttr.in or OpenWeatherMap free tier). Show current weather, 5-day forecast, search by city.',
        'books': [
            {'title': 'Eloquent JavaScript (Free)', 'author': 'Marijn Haverbeke', 'is_free': True, 'url': 'https://eloquentjavascript.net/'},
            {'title': 'You Don\'t Know JS (Free on GitHub)', 'author': 'Kyle Simpson', 'is_free': True, 'url': 'https://github.com/getify/You-Dont-Know-JS'},
        ],
        'pro_tips': [
            'Master async/await before touching React or Node.js',
            'Use console.log() everywhere while learning — debugging is a skill',
            'JavaScript.info is the best free reference site (better than MDN for beginners)',
        ],
    },
    'TypeScript': {
        'why_important': 'TypeScript catches bugs before they reach production. All serious React/Node projects use it. Employers see TypeScript knowledge as a sign of professional maturity.',
        'key_concepts': [
            'Type annotations: string, number, boolean, array, object',
            'Interfaces and type aliases',
            'Union types, intersection types, literal types',
            'Generics',
            'Enums',
            'Type narrowing and type guards',
            'Utility types: Partial, Required, Pick, Omit, Record',
            'tsconfig.json configuration',
            'TypeScript with React (FC, useState<T>, events)',
        ],
        'tools_to_install': [
            'TypeScript → npm install -g typescript',
            'ts-node → npm install -g ts-node (run TS files directly)',
            'VS Code (has excellent TS support built-in)',
        ],
        'mini_project': 'Type-safe To-Do List: Rewrite a plain JS project in TypeScript. Define interfaces for all data structures. Use strict mode in tsconfig.',
        'books': [
            {'title': 'TypeScript Handbook (Official)', 'author': 'Microsoft', 'is_free': True, 'url': 'https://www.typescriptlang.org/docs/handbook/intro.html'},
            {'title': 'Total TypeScript (Free Tutorials)', 'author': 'Matt Pocock', 'is_free': True, 'url': 'https://www.totaltypescript.com/tutorials'},
        ],
        'pro_tips': [
            'Enable strict mode in tsconfig.json from day one',
            'Do not use "any" type — it defeats the purpose',
            'TypeScript errors in VS Code are your best learning tool',
        ],
    },
    'Docker': {
        'why_important': 'Docker is now required in almost every tech job. It solves "it works on my machine" problems. Critical for DevOps, backend, and modern deployment.',
        'key_concepts': [
            'Images vs Containers — what is the difference',
            'Dockerfile: FROM, RUN, COPY, WORKDIR, EXPOSE, CMD',
            'docker build, docker run, docker ps, docker logs',
            'Docker Compose: multi-container apps (web + db + redis)',
            'Volumes: persisting data between container restarts',
            'Networks: how containers communicate',
            'Docker Hub: pushing and pulling images',
            'Environment variables in containers',
            '.dockerignore file',
        ],
        'tools_to_install': [
            'Docker Desktop → docs.docker.com/get-docker/',
            'Docker Compose → included in Docker Desktop',
            'VS Code Docker extension',
        ],
        'mini_project': 'Dockerise Your Django App: Take any Django project and fully containerise it. Create: Dockerfile for Django, docker-compose.yml with Django + MySQL + Redis. Add .dockerignore and environment variables.',
        'books': [
            {'title': 'Docker Getting Started (Official)', 'author': 'Docker Team', 'is_free': True, 'url': 'https://docs.docker.com/get-started/'},
            {'title': 'Docker Deep Dive', 'author': 'Nigel Poulton', 'is_free': False},
        ],
        'pro_tips': [
            'Start with a simple Dockerfile, then add docker-compose',
            'Use Alpine Linux base images for smaller image sizes',
            'Learn Docker before Kubernetes — K8s builds on Docker concepts',
        ],
    },
    'MySQL': {
        'why_important': 'MySQL is the most widely used relational database in Pakistani IT companies. Every backend developer must know SQL and database design.',
        'key_concepts': [
            'Database, tables, rows, columns — basic concepts',
            'Data types: VARCHAR, INT, TEXT, DATETIME, BOOL',
            'CRUD: SELECT, INSERT, UPDATE, DELETE',
            'WHERE, ORDER BY, LIMIT, OFFSET',
            'JOINs: INNER, LEFT, RIGHT, FULL OUTER',
            'Aggregate functions: COUNT, SUM, AVG, MAX, MIN',
            'GROUP BY and HAVING',
            'Indexes and performance optimization',
            'Foreign keys and referential integrity',
            'Transactions: COMMIT, ROLLBACK',
            'Database design and normalisation (1NF, 2NF, 3NF)',
        ],
        'tools_to_install': [
            'MySQL 8.0 → dev.mysql.com/downloads/mysql/',
            'MySQL Workbench → dev.mysql.com/downloads/workbench/',
            'TablePlus (alternative GUI) → tableplus.com (free tier)',
        ],
        'mini_project': 'University Database: Design and build a complete university DB with: Students, Courses, Enrollments, Grades, Professors. Write 20 different SQL queries covering all JOIN types and aggregations.',
        'books': [
            {'title': 'MySQL Tutorial (W3Schools)', 'author': 'W3Schools', 'is_free': True, 'url': 'https://www.w3schools.com/mysql/'},
            {'title': 'Learning MySQL', 'author': 'Seyed Tahaghoghi', 'is_free': False},
        ],
        'pro_tips': [
            'Practice SQL on SQLZoo.net — best free interactive SQL practice',
            'Always design your schema on paper before coding',
            'Learn EXPLAIN ANALYZE to understand query performance',
        ],
    },
    'Git': {
        'why_important': 'Git is non-negotiable. Every company uses it. If you don\'t know Git, you cannot collaborate with a team. It is the first thing you should learn.',
        'key_concepts': [
            'git init, git clone, git status',
            'git add, git commit, git push, git pull',
            'Branching: git branch, git checkout, git merge',
            'git diff, git log, git stash',
            'Resolving merge conflicts',
            'GitHub: Pull Requests, Issues, Fork workflow',
            'git rebase (interactive)',
            '.gitignore file',
            'Git flow branching strategy',
        ],
        'tools_to_install': [
            'Git → git-scm.com/downloads',
            'GitHub account → github.com (free)',
            'VS Code Git integration (built-in)',
            'GitLens VS Code extension',
        ],
        'mini_project': 'Open Source Contribution: Find a beginner-friendly GitHub repo (look for "good first issue" label), fork it, make a fix, and submit a Pull Request.',
        'books': [
            {'title': 'Pro Git (Free)', 'author': 'Scott Chacon', 'is_free': True, 'url': 'https://git-scm.com/book/en/v2'},
            {'title': 'Oh My Git! (Interactive Game)', 'author': 'Mystery Team', 'is_free': True, 'url': 'https://ohmygit.org/'},
        ],
        'pro_tips': [
            'Use the terminal for Git, not GUIs — you learn it properly this way',
            'Commit often with clear messages: "feat: add user login" not "fix stuff"',
            'Learn git stash — it saves you when you need to switch branches quickly',
        ],
    },
    'REST APIs': {
        'why_important': 'APIs are how modern software communicates. Frontend talks to backend via APIs. Mobile apps use APIs. Microservices communicate via APIs. Every developer needs this.',
        'key_concepts': [
            'HTTP methods: GET, POST, PUT, PATCH, DELETE',
            'Status codes: 200, 201, 400, 401, 403, 404, 500',
            'Request headers and response headers',
            'JSON data format',
            'URL design and REST conventions',
            'Authentication: JWT tokens, API keys, OAuth 2.0',
            'Rate limiting and pagination',
            'API versioning (/api/v1/)',
            'CORS (Cross-Origin Resource Sharing)',
            'API documentation with Swagger/OpenAPI',
        ],
        'tools_to_install': [
            'Postman → postman.com (test APIs)',
            'Thunder Client → VS Code extension (lightweight Postman)',
            'httpie → pip install httpie (CLI API testing)',
        ],
        'mini_project': 'E-Commerce API: Build a complete REST API for a basic e-shop: Products CRUD, User auth with JWT, Cart management, Order placement. Document it with Swagger.',
        'books': [
            {'title': 'REST API Design Rulebook', 'author': 'Mark Masse', 'is_free': False},
            {'title': 'HTTP: The Definitive Guide', 'author': 'David Gourley', 'is_free': False},
        ],
        'pro_tips': [
            'Study existing public APIs (GitHub API, JSONPlaceholder) to see best practices',
            'Always version your APIs from day one',
            'Use Postman collections to document and test your APIs',
        ],
    },
    'Machine Learning': {
        'why_important': 'ML is transforming every industry. Pakistan has a growing demand for ML engineers especially in fintech, health tech and agriculture tech.',
        'key_concepts': [
            'Supervised vs Unsupervised vs Reinforcement learning',
            'Regression: Linear, Polynomial, Ridge, Lasso',
            'Classification: Logistic Regression, Decision Trees, Random Forest, SVM',
            'Model evaluation: accuracy, precision, recall, F1, AUC-ROC',
            'Train/validation/test split and cross-validation',
            'Overfitting, underfitting, bias-variance tradeoff',
            'Feature engineering and selection',
            'Dimensionality reduction: PCA',
            'Clustering: K-Means, DBSCAN',
            'Hyperparameter tuning: Grid Search, Random Search',
        ],
        'tools_to_install': [
            'Python with Anaconda → anaconda.com/download (includes everything)',
            'Jupyter Notebook → pip install jupyter',
            'Scikit-learn → pip install scikit-learn',
            'Kaggle account → kaggle.com (free GPU for notebooks)',
        ],
        'mini_project': 'House Price Predictor: Use the classic Boston Housing / Ames Housing dataset. Try 5 different models, evaluate each, tune hyperparameters, deploy with a simple Flask API.',
        'books': [
            {'title': 'Hands-On ML with Scikit-Learn (free preview)', 'author': 'Aurélien Géron', 'is_free': False},
            {'title': 'Machine Learning Yearning (Free)', 'author': 'Andrew Ng', 'is_free': True, 'url': 'https://info.deeplearning.ai/machine-learning-yearning-book'},
        ],
        'pro_tips': [
            'Start with Andrew Ng\'s ML course — it is the gold standard',
            'Practice on Kaggle competitions to get real experience',
            'Master linear/logistic regression before jumping to neural networks',
        ],
    },
    'Deep Learning': {
        'why_important': 'Deep Learning powers face recognition, speech recognition, NLP and recommendation systems. Essential for serious AI/ML roles.',
        'key_concepts': [
            'Neural network architecture: neurons, layers, activation functions',
            'Forward and backpropagation',
            'Gradient descent variants: SGD, Adam, RMSProp',
            'Regularisation: Dropout, Batch Norm, L1/L2',
            'CNN for image processing',
            'RNN, LSTM, GRU for sequences',
            'Transformers and attention mechanism',
            'Transfer learning and fine-tuning',
            'Loss functions: MSE, Cross-entropy, etc.',
        ],
        'tools_to_install': [
            'TensorFlow → pip install tensorflow',
            'PyTorch → pip install torch',
            'CUDA (for GPU) → developer.nvidia.com/cuda-downloads',
            'Google Colab → colab.research.google.com (free GPU)',
        ],
        'mini_project': 'Image Classifier: Build a CNN that classifies images (use CIFAR-10 or Dogs vs Cats dataset). Train from scratch then use transfer learning with ResNet/VGG.',
        'books': [
            {'title': 'Deep Learning (free online)', 'author': 'Goodfellow, Bengio, Courville', 'is_free': True, 'url': 'https://www.deeplearningbook.org/'},
            {'title': 'Neural Networks and Deep Learning (free)', 'author': 'Michael Nielsen', 'is_free': True, 'url': 'http://neuralnetworksanddeeplearning.com/'},
        ],
        'pro_tips': [
            'Use Google Colab for free GPU — no need to buy hardware initially',
            'Fast.ai course is practical and better than most paid courses for DL',
            'Implement algorithms from scratch once before using libraries',
        ],
    },
    'Docker': {
        'why_important': 'Docker is now required in almost every tech job. Solves deployment issues and is the foundation of modern DevOps.',
        'key_concepts': [
            'Images vs Containers',
            'Dockerfile syntax: FROM, RUN, COPY, WORKDIR, EXPOSE, CMD',
            'docker build, run, ps, logs, exec, stop, rm',
            'Docker Compose for multi-container apps',
            'Volumes for data persistence',
            'Docker networking',
            'Docker Hub and private registries',
        ],
        'tools_to_install': [
            'Docker Desktop → docs.docker.com/get-docker/',
            'VS Code Docker extension',
        ],
        'mini_project': 'Containerise a Django+MySQL+Redis app with Docker Compose. Include environment variables and health checks.',
        'books': [
            {'title': 'Docker Official Docs', 'author': 'Docker', 'is_free': True, 'url': 'https://docs.docker.com/get-started/'},
        ],
        'pro_tips': [
            'Use Alpine base images to keep containers small',
            'Never run as root inside containers in production',
        ],
    },
    'Kubernetes': {
        'why_important': 'Kubernetes is the industry standard for container orchestration. Required for senior DevOps and cloud engineering roles.',
        'key_concepts': [
            'Pods, Deployments, Services, Ingress',
            'ConfigMaps and Secrets',
            'Namespaces and RBAC',
            'Persistent Volumes and Claims',
            'Helm charts',
            'Horizontal Pod Autoscaler',
            'kubectl commands',
        ],
        'tools_to_install': [
            'Minikube → minikube.sigs.k8s.io (local K8s)',
            'kubectl → kubernetes.io/docs/tasks/tools/',
            'Lens (K8s IDE) → k8slens.dev',
        ],
        'mini_project': 'Deploy a microservices app (frontend + backend + database) on Minikube with proper services, configmaps and ingress.',
        'books': [
            {'title': 'Kubernetes Docs Tutorial', 'author': 'CNCF', 'is_free': True, 'url': 'https://kubernetes.io/docs/tutorials/'},
        ],
        'pro_tips': [
            'Learn Docker thoroughly before Kubernetes',
            'CKA certification is highly valued in Pakistan',
        ],
    },
    'AWS': {
        'why_important': 'AWS has 33% of the global cloud market. Most Pakistani outsourcing companies deploy on AWS. AWS certification doubles your salary.',
        'key_concepts': [
            'EC2: virtual machines, instance types, security groups',
            'S3: object storage, buckets, permissions',
            'RDS: managed databases',
            'Lambda: serverless functions',
            'IAM: users, roles, policies',
            'VPC: networking, subnets, route tables',
            'CloudWatch: monitoring and logs',
            'Elastic Beanstalk: easy deployment',
            'Route 53: DNS management',
        ],
        'tools_to_install': [
            'AWS Free Tier account → aws.amazon.com/free',
            'AWS CLI → aws.amazon.com/cli',
            'AWS Toolkit for VS Code',
        ],
        'mini_project': 'Deploy a Django app on AWS: EC2 instance + RDS MySQL + S3 for media files + Route 53 domain + HTTPS with Let\'s Encrypt.',
        'books': [
            {'title': 'AWS Free Tier Labs', 'author': 'AWS', 'is_free': True, 'url': 'https://aws.amazon.com/getting-started/hands-on/'},
        ],
        'pro_tips': [
            'Use the free tier for 12 months to practice everything',
            'AWS Solutions Architect Associate cert is worth the investment',
            'Set billing alerts to avoid surprise charges',
        ],
    },
    'Linux': {
        'why_important': '90% of servers run Linux. Every backend developer and DevOps engineer must be comfortable in a Linux terminal.',
        'key_concepts': [
            'File system hierarchy: /, /etc, /var, /home, /usr',
            'Navigation: ls, cd, pwd, mkdir, rm, cp, mv',
            'File permissions: chmod, chown, rwx',
            'Process management: ps, top, kill, systemctl',
            'Networking: ping, curl, wget, netstat, ss',
            'Package management: apt (Ubuntu), yum (CentOS)',
            'Text editing: vim basics (i, :wq, :q!)',
            'Shell scripting: bash scripts',
            'Cron jobs for scheduling',
            'SSH: connecting to remote servers',
        ],
        'tools_to_install': [
            'WSL2 (Windows Subsystem for Linux) → Install Ubuntu from Microsoft Store',
            'OR VirtualBox with Ubuntu ISO → virtualbox.org',
            'OR use a cheap VPS ($5/month on DigitalOcean)',
        ],
        'mini_project': 'Server Setup: Get a free Oracle Cloud VM (always free tier), SSH into it, install Nginx, deploy a Django app manually without Docker.',
        'books': [
            {'title': 'The Linux Command Line (Free)', 'author': 'William Shotts', 'is_free': True, 'url': 'https://linuxcommand.org/tlcl.php'},
            {'title': 'Linux Pocket Guide', 'author': 'Daniel Barrett', 'is_free': False},
        ],
        'pro_tips': [
            'Use Linux as your daily OS or at minimum WSL2',
            'overthewire.org/wargames/bandit is a fun way to learn Linux terminal',
            'Learn vim basics — you will need it on remote servers',
        ],
    },
    'Pandas': {
        'why_important': 'Pandas is the foundation of data science in Python. Every data analysis starts with Pandas. Employers test it in data science interviews.',
        'key_concepts': [
            'Series and DataFrame — creation and indexing',
            'Reading data: read_csv, read_excel, read_json',
            'Data cleaning: dropna, fillna, duplicated, astype',
            'Filtering and selection: loc, iloc, boolean indexing',
            'GroupBy and aggregation',
            'Merge, join, concat DataFrames',
            'Apply, map, applymap',
            'Time series handling',
            'Exporting: to_csv, to_excel',
        ],
        'tools_to_install': [
            'Pandas → pip install pandas',
            'Jupyter Notebook → pip install jupyter',
            'Kaggle account for practice datasets',
        ],
        'mini_project': 'COVID-19 Data Analysis: Download the Our World in Data COVID dataset, clean it with Pandas, answer 10 specific questions, create 5 visualisations.',
        'books': [
            {'title': 'Pandas Docs User Guide', 'author': 'Pandas Team', 'is_free': True, 'url': 'https://pandas.pydata.org/docs/user_guide/'},
        ],
        'pro_tips': [
            'Practice on Kaggle datasets — they are messy and realistic',
            'Learn method chaining to write clean Pandas code',
            'Pandas Tutor (pythontutor.com) helps visualise DataFrame operations',
        ],
    },
    'Flutter': {
        'why_important': 'Flutter lets you build iOS, Android, web and desktop from one codebase. Google-backed and growing rapidly. High demand with fewer available developers in Pakistan.',
        'key_concepts': [
            'Dart language basics',
            'Widgets: Stateless vs Stateful',
            'Layout: Column, Row, Stack, Container, Expanded',
            'Navigation and routing',
            'State management: setState, Provider, Riverpod, Bloc',
            'HTTP requests with dio package',
            'Local storage: SharedPreferences, SQLite (sqflite)',
            'Firebase integration',
            'Platform channels (accessing native features)',
        ],
        'tools_to_install': [
            'Flutter SDK → flutter.dev/docs/get-started/install',
            'Android Studio → developer.android.com/studio',
            'VS Code with Flutter extension',
            'Android emulator (comes with Android Studio)',
        ],
        'mini_project': 'Shopping App: Build a complete e-commerce mobile app with: Product listing, Product detail, Cart, Checkout screen, Local storage for cart persistence.',
        'books': [
            {'title': 'Flutter Official Docs & Codelabs', 'author': 'Google', 'is_free': True, 'url': 'https://docs.flutter.dev/codelabs'},
        ],
        'pro_tips': [
            'Learn Dart first — spend 2 days on dart.dev/guides',
            'Flutter Apprentice book from raywenderlich is excellent',
            'Pub.dev is the Flutter package registry — explore it early',
        ],
    },
}

# ─────────────────────────────────────────
# COMPREHENSIVE RESOURCES PER SKILL
# (free_resources, paid_resources)
# ─────────────────────────────────────────

RESOURCES = {
    'Python': {
        'free': [
            ('Python Full Course for Beginners - freeCodeCamp', 'youtube', 'https://www.youtube.com/watch?v=rfscVS0vtbw', '4.5 hrs', 'Beau Carnes'),
            ('CS50P: Python (Harvard - Free)', 'edx', 'https://cs50.harvard.edu/python/', '10 wks', 'David Malan'),
            ('Automate the Boring Stuff (Free Book)', 'book', 'https://automatetheboringstuff.com/', '15 hrs', 'Al Sweigart'),
            ('Python Official Tutorial', 'docs', 'https://docs.python.org/3/tutorial/', '5 hrs', 'Python.org'),
            ('Real Python - Beginner Tutorials', 'docs', 'https://realpython.com/start-here/', '8 hrs', 'Real Python'),
            ('Python for Everybody (Audit Free)', 'coursera', 'https://www.coursera.org/specializations/python', '8 months', 'Dr. Chuck Severance'),
        ],
        'paid': [
            ('100 Days of Code: Complete Python Bootcamp', 'udemy', 'https://www.udemy.com/course/100-days-of-code/', '$15-20', 4.7, '60 hrs', 'Dr. Angela Yu'),
            ('Python Bootcamp: Zero to Hero', 'udemy', 'https://www.udemy.com/course/complete-python-bootcamp/', '$15-20', 4.6, '22 hrs', 'Jose Portilla'),
            ('Python 3 Programming Specialization', 'coursera', 'https://www.coursera.org/specializations/python-3-programming', '$49/mo', 4.5, '5 months', 'University of Michigan'),
        ],
    },
    'Django': {
        'free': [
            ('Django Full Course - freeCodeCamp', 'youtube', 'https://www.youtube.com/watch?v=F5mRW0jo-U4', '4 hrs', 'Sanjeev Thiyagarajan'),
            ('Django Official Tutorial', 'docs', 'https://docs.djangoproject.com/en/stable/intro/tutorial01/', '4 hrs', 'Django Project'),
            ('Django REST Framework Docs', 'docs', 'https://www.django-rest-framework.org/tutorial/quickstart/', '3 hrs', 'Tom Christie'),
            ('Full Stack Open (Django chapter)', 'docs', 'https://fullstackopen.com/', '5 hrs', 'Uni Helsinki'),
            ('CS50W: Web Programming with Python (Harvard)', 'edx', 'https://cs50.harvard.edu/web/', '12 wks', 'David Malan'),
        ],
        'paid': [
            ('Python Django - The Practical Guide', 'udemy', 'https://www.udemy.com/course/python-django-the-practical-guide/', '$15-20', 4.7, '23 hrs', 'Maximilian Schwarzmüller'),
            ('Django with React: An E-Commerce Website', 'udemy', 'https://www.udemy.com/course/django-with-react-an-ecommerce-website/', '$15-20', 4.5, '17 hrs', 'Dennis Ivy'),
            ('Build a Backend REST API with Django', 'udemy', 'https://www.udemy.com/course/django-python-advanced/', '$15-20', 4.6, '10 hrs', 'Mark Winterbottom'),
        ],
    },
    'React': {
        'free': [
            ('React Docs Official Tutorial', 'docs', 'https://react.dev/learn', '8 hrs', 'React Team'),
            ('Full Stack Open (React)', 'docs', 'https://fullstackopen.com/en/part1', '10 hrs', 'Uni Helsinki'),
            ('React Course - freeCodeCamp', 'youtube', 'https://www.youtube.com/watch?v=bMknfKXIFA8', '12 hrs', 'Bob Ziroll'),
            ('React Hooks Tutorial', 'youtube', 'https://www.youtube.com/watch?v=cF2lQ_gZeA8', '4 hrs', 'Codevolution'),
        ],
        'paid': [
            ('React - The Complete Guide (incl Hooks, Router)', 'udemy', 'https://www.udemy.com/course/react-the-complete-guide-incl-redux/', '$15-20', 4.6, '68 hrs', 'Maximilian Schwarzmüller'),
            ('The Ultimate React Course', 'udemy', 'https://www.udemy.com/course/the-ultimate-react-course/', '$15-20', 4.8, '84 hrs', 'Jonas Schmedtmann'),
            ('React Nanodegree', 'udacity', 'https://www.udacity.com/course/react-nanodegree--nd019', '$399/mo', 4.4, '4 months', 'Udacity'),
        ],
    },
    'JavaScript': {
        'free': [
            ('JavaScript Full Course - freeCodeCamp', 'youtube', 'https://www.youtube.com/watch?v=jS4aFq5-91M', '7 hrs', 'Beau Carnes'),
            ('Eloquent JavaScript (Free Book)', 'book', 'https://eloquentjavascript.net/', '15 hrs', 'Marijn Haverbeke'),
            ('JavaScript.info - Modern Tutorial', 'docs', 'https://javascript.info/', '10 hrs', 'javascript.info'),
            ('You Don\'t Know JS (Free GitHub)', 'book', 'https://github.com/getify/You-Dont-Know-JS', '20 hrs', 'Kyle Simpson'),
            ('FreeCodeCamp JavaScript Curriculum', 'docs', 'https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/', '300 hrs', 'fCC'),
        ],
        'paid': [
            ('The Complete JavaScript Course 2024', 'udemy', 'https://www.udemy.com/course/the-complete-javascript-course/', '$15-20', 4.7, '69 hrs', 'Jonas Schmedtmann'),
            ('JavaScript: The Advanced Concepts', 'udemy', 'https://www.udemy.com/course/advanced-javascript-concepts/', '$15-20', 4.7, '25 hrs', 'Andrei Neagoie'),
        ],
    },
    'Machine Learning': {
        'free': [
            ('ML Course by Andrew Ng (Audit Free)', 'coursera', 'https://www.coursera.org/specializations/machine-learning-introduction', '3 months', 'Andrew Ng'),
            ('Fast.ai Practical ML (Free)', 'docs', 'https://course.fast.ai/', '7 wks', 'Jeremy Howard'),
            ('Google Machine Learning Crash Course', 'docs', 'https://developers.google.com/machine-learning/crash-course', '15 hrs', 'Google'),
            ('Kaggle ML Micro-Courses (Free)', 'docs', 'https://www.kaggle.com/learn', '10 hrs', 'Kaggle'),
            ('StatQuest with Josh Starmer (YouTube)', 'youtube', 'https://www.youtube.com/@statquest', '50 hrs', 'Josh Starmer'),
        ],
        'paid': [
            ('Machine Learning A-Z: AI, Python & R', 'udemy', 'https://www.udemy.com/course/machinelearning/', '$15-20', 4.5, '44 hrs', 'Kirill Eremenko'),
            ('Machine Learning Specialization (DeepLearning.AI)', 'coursera', 'https://www.coursera.org/specializations/machine-learning-introduction', '$49/mo', 4.9, '3 months', 'Andrew Ng'),
            ('Hands-On ML with Scikit-Learn, Keras, TensorFlow', 'book', 'https://www.oreilly.com/library/view/hands-on-machine-learning/', '$60', 4.9, '600 pages', 'Aurélien Géron'),
        ],
    },
    'Docker': {
        'free': [
            ('Docker Tutorial for Beginners', 'youtube', 'https://www.youtube.com/watch?v=3c-iBn73dDE', '3 hrs', 'TechWorld with Nana'),
            ('Docker Official Get Started', 'docs', 'https://docs.docker.com/get-started/', '2 hrs', 'Docker'),
            ('Docker Compose Tutorial', 'youtube', 'https://www.youtube.com/watch?v=HG6yIjZapSA', '1 hr', 'TechWorld with Nana'),
            ('Play with Docker (Free Browser Labs)', 'docs', 'https://labs.play-with-docker.com/', '3 hrs', 'Docker'),
        ],
        'paid': [
            ('Docker & Kubernetes: The Practical Guide', 'udemy', 'https://www.udemy.com/course/docker-kubernetes-the-practical-guide/', '$15-20', 4.7, '24 hrs', 'Maximilian Schwarzmüller'),
            ('Docker Deep Dive', 'book', 'https://www.amazon.com/Docker-Deep-Dive-Nigel-Poulton/dp/1521822808', '$20', 4.5, '200 pages', 'Nigel Poulton'),
        ],
    },
    'Git': {
        'free': [
            ('Git & GitHub Tutorial for Beginners', 'youtube', 'https://www.youtube.com/watch?v=RGOj5yH7evk', '1 hr', 'freeCodeCamp'),
            ('Pro Git Book (Free)', 'book', 'https://git-scm.com/book/en/v2', '8 hrs', 'Scott Chacon'),
            ('GitHub Skills Interactive Courses', 'docs', 'https://skills.github.com/', '5 hrs', 'GitHub'),
            ('Oh My Git! Interactive Game', 'docs', 'https://ohmygit.org/', '3 hrs', 'Mystery Team'),
            ('Learn Git Branching (Visual)', 'docs', 'https://learngitbranching.js.org/', '2 hrs', 'pcottle'),
        ],
        'paid': [
            ('Git Complete: The Definitive Guide', 'udemy', 'https://www.udemy.com/course/git-complete/', '$15-20', 4.5, '12 hrs', 'Jason Taylor'),
        ],
    },
    'MySQL': {
        'free': [
            ('MySQL Full Course for Beginners', 'youtube', 'https://www.youtube.com/watch?v=ER8oKX5myE0', '3 hrs', 'Mosh Hamedani'),
            ('SQLZoo Interactive Practice', 'docs', 'https://sqlzoo.net/', '10 hrs', 'SQLZoo'),
            ('Mode Analytics SQL Tutorial', 'docs', 'https://mode.com/sql-tutorial/', '5 hrs', 'Mode'),
            ('MySQL W3Schools Tutorial', 'docs', 'https://www.w3schools.com/mysql/', '4 hrs', 'W3Schools'),
        ],
        'paid': [
            ('The Ultimate MySQL Bootcamp', 'udemy', 'https://www.udemy.com/course/the-ultimate-mysql-bootcamp-go-from-sql-beginner-to-expert/', '$15-20', 4.6, '20 hrs', 'Colt Steele'),
            ('Database Design & SQL for Beginners', 'udemy', 'https://www.udemy.com/course/database-design-and-management/', '$15-20', 4.5, '8 hrs', 'Jon Avis'),
        ],
    },
    'Kubernetes': {
        'free': [
            ('Kubernetes Tutorial for Beginners', 'youtube', 'https://www.youtube.com/watch?v=X48VuDVv0do', '4 hrs', 'TechWorld with Nana'),
            ('Kubernetes Official Tutorial', 'docs', 'https://kubernetes.io/docs/tutorials/', '3 hrs', 'CNCF'),
            ('Play with Kubernetes (Free)', 'docs', 'https://labs.play-with-k8s.com/', '2 hrs', 'Docker'),
        ],
        'paid': [
            ('Kubernetes for the Absolute Beginners', 'udemy', 'https://www.udemy.com/course/learn-kubernetes/', '$15-20', 4.6, '6 hrs', 'Mumshad Mannambeth'),
            ('Certified Kubernetes Admin (CKA) Course', 'udemy', 'https://www.udemy.com/course/certified-kubernetes-administrator-with-practice-tests/', '$15-20', 4.7, '15 hrs', 'Mumshad Mannambeth'),
        ],
    },
    'AWS': {
        'free': [
            ('AWS Free Tier Hands-On Labs', 'docs', 'https://aws.amazon.com/getting-started/hands-on/', '10 hrs', 'AWS'),
            ('AWS Cloud Practitioner (free prep)', 'youtube', 'https://www.youtube.com/watch?v=SOTamWNgDKc', '13 hrs', 'freeCodeCamp'),
            ('AWS Skill Builder (Free courses)', 'docs', 'https://skillbuilder.aws/', '20 hrs', 'AWS'),
        ],
        'paid': [
            ('Ultimate AWS Certified Solutions Architect', 'udemy', 'https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/', '$15-20', 4.7, '27 hrs', 'Stephane Maarek'),
            ('AWS Certified Developer - Associate', 'udemy', 'https://www.udemy.com/course/aws-certified-developer-associate-dva-c01/', '$15-20', 4.6, '32 hrs', 'Stephane Maarek'),
        ],
    },
    'Linux': {
        'free': [
            ('Linux Command Line Full Course', 'youtube', 'https://www.youtube.com/watch?v=ZtqBQ68cfJc', '5 hrs', 'freeCodeCamp'),
            ('The Linux Command Line (Free Book)', 'book', 'https://linuxcommand.org/tlcl.php', '10 hrs', 'William Shotts'),
            ('OverTheWire Bandit (Learn by Hacking)', 'docs', 'https://overthewire.org/wargames/bandit/', '5 hrs', 'OverTheWire'),
            ('Linux Foundation Free Courses', 'edx', 'https://training.linuxfoundation.org/resources/?_sft_content_type=free-course', '20 hrs', 'Linux Foundation'),
        ],
        'paid': [
            ('The Linux Command Line Bootcamp', 'udemy', 'https://www.udemy.com/course/the-linux-command-line-bootcamp/', '$15-20', 4.8, '22 hrs', 'Colt Steele'),
            ('Linux Administration Bootcamp', 'udemy', 'https://www.udemy.com/course/linux-administration-bootcamp/', '$15-20', 4.5, '12 hrs', 'Jason Cannon'),
        ],
    },
    'Flutter': {
        'free': [
            ('Flutter Course for Beginners', 'youtube', 'https://www.youtube.com/watch?v=VPvVD8t02U8', '10 hrs', 'Academind'),
            ('Flutter Official Codelabs', 'docs', 'https://docs.flutter.dev/codelabs', '5 hrs', 'Google'),
            ('Flutter Docs - Get Started', 'docs', 'https://docs.flutter.dev/get-started', '2 hrs', 'Flutter Team'),
        ],
        'paid': [
            ('Flutter & Dart - The Complete Guide', 'udemy', 'https://www.udemy.com/course/learn-flutter-dart-to-build-ios-android-apps/', '$15-20', 4.6, '42 hrs', 'Maximilian Schwarzmüller'),
            ('The Complete Flutter Development Bootcamp', 'udemy', 'https://www.udemy.com/course/flutter-bootcamp-with-dart/', '$15-20', 4.7, '28 hrs', 'Dr. Angela Yu'),
        ],
    },
    'Deep Learning': {
        'free': [
            ('Deep Learning Specialization (Audit Free)', 'coursera', 'https://www.coursera.org/specializations/deep-learning', '5 months', 'Andrew Ng'),
            ('Fast.ai Deep Learning Course (Free)', 'docs', 'https://course.fast.ai/', '7 wks', 'Jeremy Howard'),
            ('Deep Learning Book (Free)', 'book', 'https://www.deeplearningbook.org/', '800 pages', 'Goodfellow et al.'),
            ('3Blue1Brown Neural Networks', 'youtube', 'https://www.youtube.com/watch?v=aircAruvnKk', '4 hrs', '3Blue1Brown'),
        ],
        'paid': [
            ('PyTorch for Deep Learning Bootcamp', 'udemy', 'https://www.udemy.com/course/pytorch-for-deep-learning-in-python-bootcamp/', '$15-20', 4.5, '17 hrs', 'Jose Portilla'),
            ('TensorFlow Developer Certificate Bootcamp', 'udemy', 'https://www.udemy.com/course/tensorflow-developer-certificate-machine-learning-zero-to-mastery/', '$15-20', 4.7, '63 hrs', 'Daniel Bourke'),
        ],
    },
    'Pandas': {
        'free': [
            ('Pandas Tutorial - freeCodeCamp', 'youtube', 'https://www.youtube.com/watch?v=vmEHCJofslg', '4 hrs', 'Keith Galli'),
            ('Kaggle Pandas Micro-Course (Free)', 'docs', 'https://www.kaggle.com/learn/pandas', '4 hrs', 'Kaggle'),
            ('Pandas Official User Guide', 'docs', 'https://pandas.pydata.org/docs/user_guide/', '5 hrs', 'Pandas Team'),
        ],
        'paid': [
            ('Data Analysis with Pandas and Python', 'udemy', 'https://www.udemy.com/course/data-analysis-with-pandas/', '$15-20', 4.6, '19 hrs', 'Boris Paskhaver'),
        ],
    },
    'REST APIs': {
        'free': [
            ('REST API Design Best Practices', 'youtube', 'https://www.youtube.com/watch?v=7nm1pYuKAhY', '1 hr', 'freeCodeCamp'),
            ('HTTP Documentation (MDN)', 'docs', 'https://developer.mozilla.org/en-US/docs/Web/HTTP', '3 hrs', 'Mozilla'),
            ('Postman Learning Center', 'docs', 'https://learning.postman.com/', '4 hrs', 'Postman'),
        ],
        'paid': [
            ('REST API Design, Development & Management', 'udemy', 'https://www.udemy.com/course/rest-api/', '$15-20', 4.4, '11 hrs', 'Rajeev Sakhuja'),
        ],
    },
}

# ─────────────────────────────────────────
# ROADMAP PHASES PER ROLE
# ─────────────────────────────────────────

ROLE_PHASES = {
    'Full Stack Developer': {
        'overview': 'Full Stack Development requires mastering both frontend and backend. Start with fundamentals, build the backend first, then tackle frontend, then connect them. Expect 6-9 months to become job-ready.',
        'phases': [
            {
                'phase': 1,
                'name': 'Foundations',
                'weeks': '1-6',
                'goal': 'Learn programming basics and web fundamentals',
                'skills': ['Python', 'JavaScript', 'HTML', 'CSS', 'Git'],
                'projects': ['Personal portfolio website', 'CLI calculator in Python', 'Static landing page'],
                'milestone': 'You can write basic programs and style simple web pages',
                'estimated_weeks': 6,
            },
            {
                'phase': 2,
                'name': 'Backend Development',
                'weeks': '7-16',
                'goal': 'Build REST APIs and work with databases',
                'skills': ['Django', 'REST APIs', 'MySQL', 'PostgreSQL'],
                'projects': ['Blog REST API with JWT auth', 'E-commerce backend API', 'Task management API'],
                'milestone': 'You can build and deploy a complete REST API',
                'estimated_weeks': 10,
            },
            {
                'phase': 3,
                'name': 'Frontend Development',
                'weeks': '17-26',
                'goal': 'Build interactive UIs with React and TypeScript',
                'skills': ['React', 'TypeScript', 'Tailwind CSS'],
                'projects': ['Dashboard UI consuming your own API', 'E-commerce frontend', 'Real-time chat UI'],
                'milestone': 'You can build professional UIs that connect to APIs',
                'estimated_weeks': 10,
            },
            {
                'phase': 4,
                'name': 'DevOps & Deployment',
                'weeks': '27-34',
                'goal': 'Containerise and deploy your applications',
                'skills': ['Docker', 'CI/CD', 'Linux', 'AWS'],
                'projects': ['Dockerise your full stack app', 'Deploy on AWS or DigitalOcean', 'Set up CI/CD with GitHub Actions'],
                'milestone': 'You can ship a production-ready full stack application',
                'estimated_weeks': 8,
            },
        ],
    },
    'Data Scientist': {
        'overview': 'Data Science requires strong maths, programming, and domain expertise. Master Python and statistics first, then ML algorithms, then deep learning. Plan for 8-12 months.',
        'phases': [
            {
                'phase': 1,
                'name': 'Python & Statistics',
                'weeks': '1-8',
                'goal': 'Build programming and statistical foundations',
                'skills': ['Python', 'Pandas', 'NumPy', 'Statistics'],
                'projects': ['EDA on 3 Kaggle datasets', 'Statistical analysis report', 'Data visualisation dashboard'],
                'milestone': 'You can clean, analyse and visualise data',
                'estimated_weeks': 8,
            },
            {
                'phase': 2,
                'name': 'Machine Learning',
                'weeks': '9-20',
                'goal': 'Master classical ML algorithms and evaluation',
                'skills': ['Machine Learning', 'Scikit-learn', 'Feature Engineering'],
                'projects': ['House price predictor', 'Customer churn classifier', 'Recommendation system'],
                'milestone': 'You can build, evaluate and tune ML models',
                'estimated_weeks': 12,
            },
            {
                'phase': 3,
                'name': 'Advanced & Deployment',
                'weeks': '21-32',
                'goal': 'Deep learning and model deployment',
                'skills': ['Deep Learning', 'TensorFlow', 'Model Deployment'],
                'projects': ['Image classifier with CNN', 'NLP sentiment analysis', 'Deploy model as API'],
                'milestone': 'You can build deep learning models and deploy them',
                'estimated_weeks': 12,
            },
        ],
    },
    'DevOps Engineer': {
        'overview': 'DevOps bridges development and operations. Start with Linux and scripting, then containerisation, then CI/CD and cloud. Strong demand and high salaries in Pakistan. Plan 9-12 months.',
        'phases': [
            {
                'phase': 1,
                'name': 'Linux & Scripting',
                'weeks': '1-6',
                'goal': 'Master the command line and automation',
                'skills': ['Linux', 'Bash', 'Python', 'Git'],
                'projects': ['Write 10 bash automation scripts', 'Set up a Linux VPS', 'Automate log monitoring script'],
                'milestone': 'You are comfortable on the Linux terminal',
                'estimated_weeks': 6,
            },
            {
                'phase': 2,
                'name': 'Containers & CI/CD',
                'weeks': '7-16',
                'goal': 'Containerise apps and automate deployment',
                'skills': ['Docker', 'Kubernetes', 'CI/CD', 'Jenkins'],
                'projects': ['Containerise a 3-tier app', 'Deploy on Kubernetes cluster', 'GitHub Actions CI/CD pipeline'],
                'milestone': 'You can automate the full deployment pipeline',
                'estimated_weeks': 10,
            },
            {
                'phase': 3,
                'name': 'Cloud & Infrastructure',
                'weeks': '17-28',
                'goal': 'Infrastructure as code and cloud platforms',
                'skills': ['AWS', 'Terraform', 'Ansible', 'Monitoring'],
                'projects': ['AWS architecture for a production app', 'Infrastructure with Terraform', 'Monitoring with Prometheus + Grafana'],
                'milestone': 'You can manage production cloud infrastructure',
                'estimated_weeks': 12,
            },
        ],
    },
}

# Default phases for roles without specific phase data
DEFAULT_PHASES = [
    {
        'phase': 1, 'name': 'Foundations', 'weeks': '1-6',
        'goal': 'Learn the core fundamentals of the role',
        'skills': [], 'projects': ['Build 2-3 small practice projects'],
        'milestone': 'Understand the basic concepts', 'estimated_weeks': 6,
    },
    {
        'phase': 2, 'name': 'Core Skills', 'weeks': '7-18',
        'goal': 'Master the primary skills needed for the role',
        'skills': [], 'projects': ['Build a portfolio-worthy project'],
        'milestone': 'Can build real-world applications', 'estimated_weeks': 12,
    },
    {
        'phase': 3, 'name': 'Advanced', 'weeks': '19-26',
        'goal': 'Learn advanced patterns and best practices',
        'skills': [], 'projects': ['Build a complex system or product'],
        'milestone': 'Ready for professional roles', 'estimated_weeks': 8,
    },
]

# ─────────────────────────────────────────
# ROLES DATA
# ─────────────────────────────────────────

ROLES_DATA = [
    {
        'name': 'Full Stack Developer',  'category': 'development', 'icon': '🌐', 'order': 1,
        'description': 'Builds both frontend (React) and backend (Django/Node.js) of web applications.',
        'skills': [
            {'skill': 'JavaScript',  'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations',  'hours': 40},
            {'skill': 'Python',      'level': 'core',      'importance': 0.90, 'phase': 1, 'phase_name': 'Foundations',  'hours': 40},
            {'skill': 'HTML',        'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations',  'hours': 15},
            {'skill': 'CSS',         'level': 'core',      'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations',  'hours': 20},
            {'skill': 'Git',         'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations',  'hours': 10},
            {'skill': 'Django',      'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Backend',      'hours': 35},
            {'skill': 'REST APIs',   'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Backend',      'hours': 20},
            {'skill': 'MySQL',       'level': 'core',      'importance': 0.80, 'phase': 2, 'phase_name': 'Backend',      'hours': 25},
            {'skill': 'PostgreSQL',  'level': 'important', 'importance': 0.70, 'phase': 2, 'phase_name': 'Backend',      'hours': 15},
            {'skill': 'React',       'level': 'core',      'importance': 0.90, 'phase': 3, 'phase_name': 'Frontend',     'hours': 40},
            {'skill': 'TypeScript',  'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Frontend',     'hours': 20},
            {'skill': 'Tailwind CSS','level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Frontend',     'hours': 10},
            {'skill': 'Docker',      'level': 'important', 'importance': 0.70, 'phase': 4, 'phase_name': 'DevOps',       'hours': 15},
        ],
    },
    {
        'name': 'Backend Developer', 'category': 'development', 'icon': '⚙️', 'order': 2,
        'description': 'Designs and builds server-side logic, REST APIs and databases.',
        'skills': [
            {'skill': 'Python',        'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Git',           'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Django',        'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core Backend','hours': 35},
            {'skill': 'REST APIs',     'level': 'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Core Backend','hours': 20},
            {'skill': 'MySQL',         'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core Backend','hours': 25},
            {'skill': 'PostgreSQL',    'level': 'important', 'importance': 0.80, 'phase': 2, 'phase_name': 'Core Backend','hours': 15},
            {'skill': 'Redis',         'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Advanced',   'hours': 12},
            {'skill': 'Docker',        'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',   'hours': 15},
            {'skill': 'Linux',         'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Advanced',   'hours': 20},
            {'skill': 'FastAPI',       'level': 'useful',    'importance': 0.60, 'phase': 3, 'phase_name': 'Advanced',   'hours': 12},
            {'skill': 'Microservices', 'level': 'useful',    'importance': 0.60, 'phase': 3, 'phase_name': 'Advanced',   'hours': 15},
        ],
    },
    {
        'name': 'Frontend Developer', 'category': 'development', 'icon': '🎨', 'order': 3,
        'description': 'Creates user interfaces and interactive web experiences.',
        'skills': [
            {'skill': 'HTML',         'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 15},
            {'skill': 'CSS',          'level': 'core',      'importance': 0.90, 'phase': 1, 'phase_name': 'Foundations', 'hours': 20},
            {'skill': 'JavaScript',   'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Git',          'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'TypeScript',   'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core Skills', 'hours': 20},
            {'skill': 'React',        'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core Skills', 'hours': 40},
            {'skill': 'Tailwind CSS', 'level': 'important', 'importance': 0.75, 'phase': 2, 'phase_name': 'Core Skills', 'hours': 10},
            {'skill': 'REST APIs',    'level': 'important', 'importance': 0.80, 'phase': 2, 'phase_name': 'Core Skills', 'hours': 15},
            {'skill': 'Next.js',      'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Advanced',   'hours': 20},
            {'skill': 'Figma',        'level': 'important', 'importance': 0.65, 'phase': 3, 'phase_name': 'Advanced',   'hours': 12},
        ],
    },
    {
        'name': 'Data Scientist', 'category': 'data', 'icon': '📊', 'order': 4,
        'description': 'Analyses data to extract insights and build predictive ML models.',
        'skills': [
            {'skill': 'Python',           'level': 'core',      'importance': 0.98, 'phase': 1, 'phase_name': 'Foundations',  'hours': 40},
            {'skill': 'Pandas',           'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations',  'hours': 20},
            {'skill': 'NumPy',            'level': 'core',      'importance': 0.90, 'phase': 1, 'phase_name': 'Foundations',  'hours': 15},
            {'skill': 'MySQL',            'level': 'important', 'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations',  'hours': 20},
            {'skill': 'Machine Learning', 'level': 'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Core ML',      'hours': 50},
            {'skill': 'Scikit-learn',     'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core ML',      'hours': 25},
            {'skill': 'Data Visualization','level':'core',      'importance': 0.80, 'phase': 2, 'phase_name': 'Core ML',      'hours': 15},
            {'skill': 'Deep Learning',    'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced AI',  'hours': 40},
            {'skill': 'TensorFlow',       'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced AI',  'hours': 25},
        ],
    },
    {
        'name': 'Machine Learning Engineer', 'category': 'data', 'icon': '🤖', 'order': 5,
        'description': 'Builds, trains, and deploys ML models at scale in production.',
        'skills': [
            {'skill': 'Python',           'level': 'core',      'importance': 0.98, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Pandas',           'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 20},
            {'skill': 'NumPy',            'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 15},
            {'skill': 'Machine Learning', 'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Core ML',    'hours': 50},
            {'skill': 'Deep Learning',    'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core ML',    'hours': 40},
            {'skill': 'TensorFlow',       'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core ML',    'hours': 25},
            {'skill': 'PyTorch',          'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core ML',    'hours': 25},
            {'skill': 'Scikit-learn',     'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core ML',    'hours': 20},
            {'skill': 'Docker',           'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'MLOps',      'hours': 15},
            {'skill': 'REST APIs',        'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'MLOps',      'hours': 15},
            {'skill': 'Git',              'level': 'core',      'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
        ],
    },
    {
        'name': 'DevOps Engineer', 'category': 'devops', 'icon': '🔧', 'order': 6,
        'description': 'Automates software delivery pipelines and manages infrastructure.',
        'skills': [
            {'skill': 'Linux',       'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 25},
            {'skill': 'Git',         'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Python',      'level': 'important', 'importance': 0.75, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Docker',      'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Containers',  'hours': 20},
            {'skill': 'Kubernetes',  'level': 'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Containers',  'hours': 30},
            {'skill': 'CI/CD',       'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Containers',  'hours': 20},
            {'skill': 'Jenkins',     'level': 'important', 'importance': 0.80, 'phase': 2, 'phase_name': 'Containers',  'hours': 15},
            {'skill': 'AWS',         'level': 'core',      'importance': 0.85, 'phase': 3, 'phase_name': 'Cloud',       'hours': 35},
            {'skill': 'Terraform',   'level': 'important', 'importance': 0.80, 'phase': 3, 'phase_name': 'Cloud',       'hours': 20},
            {'skill': 'Ansible',     'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Cloud',       'hours': 15},
        ],
    },
    {
        'name': 'Cloud Engineer', 'category': 'devops', 'icon': '☁️', 'order': 7,
        'description': 'Designs and manages cloud infrastructure on AWS, Azure, or GCP.',
        'skills': [
            {'skill': 'Linux',     'level': 'core',      'importance': 0.90, 'phase': 1, 'phase_name': 'Foundations', 'hours': 25},
            {'skill': 'Python',    'level': 'important', 'importance': 0.70, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Git',       'level': 'core',      'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Docker',    'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core Cloud',  'hours': 20},
            {'skill': 'AWS',       'level': 'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Core Cloud',  'hours': 40},
            {'skill': 'Terraform', 'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core Cloud',  'hours': 20},
            {'skill': 'Kubernetes','level': 'core',      'importance': 0.85, 'phase': 3, 'phase_name': 'Advanced',   'hours': 30},
            {'skill': 'CI/CD',     'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',   'hours': 20},
        ],
    },
    {
        'name': 'Android Developer', 'category': 'mobile', 'icon': '📱', 'order': 8,
        'description': 'Builds native Android applications using Kotlin and Jetpack.',
        'skills': [
            {'skill': 'Java',    'level': 'important', 'importance': 0.70, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Git',     'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Kotlin',  'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Android Core','hours': 40},
            {'skill': 'Android', 'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Android Core','hours': 50},
            {'skill': 'REST APIs','level':'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Android Core','hours': 20},
            {'skill': 'Firebase','level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',   'hours': 15},
            {'skill': 'SQLite',  'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Advanced',   'hours': 12},
        ],
    },
    {
        'name': 'React Native Developer', 'category': 'mobile', 'icon': '⚛️', 'order': 9,
        'description': 'Builds cross-platform mobile apps with React Native and JavaScript.',
        'skills': [
            {'skill': 'JavaScript',   'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'React',        'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Git',          'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'TypeScript',   'level': 'important', 'importance': 0.80, 'phase': 2, 'phase_name': 'Core RN',    'hours': 20},
            {'skill': 'React Native', 'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Core RN',    'hours': 40},
            {'skill': 'REST APIs',    'level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core RN',    'hours': 15},
            {'skill': 'Firebase',     'level': 'important', 'importance': 0.70, 'phase': 3, 'phase_name': 'Advanced',   'hours': 15},
        ],
    },
    {
        'name': 'Flutter Developer', 'category': 'mobile', 'icon': '🦋', 'order': 10,
        'description': 'Builds beautiful cross-platform apps with Flutter and Dart.',
        'skills': [
            {'skill': 'Git',      'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Flutter',  'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Core Flutter','hours': 50},
            {'skill': 'REST APIs','level': 'core',      'importance': 0.85, 'phase': 2, 'phase_name': 'Core Flutter','hours': 15},
            {'skill': 'Firebase', 'level': 'important', 'importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',   'hours': 15},
            {'skill': 'SQLite',   'level': 'important', 'importance': 0.65, 'phase': 3, 'phase_name': 'Advanced',   'hours': 12},
        ],
    },
    {
        'name': 'Cybersecurity Engineer', 'category': 'security', 'icon': '🔒', 'order': 11,
        'description': 'Protects systems from attacks and vulnerabilities.',
        'skills': [
            {'skill': 'Linux',               'level': 'core',      'importance': 0.90, 'phase': 1, 'phase_name': 'Foundations', 'hours': 25},
            {'skill': 'Python',              'level': 'important', 'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Networking',          'level': 'core',      'importance': 0.95, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Cybersecurity',       'level': 'core',      'importance': 0.98, 'phase': 2, 'phase_name': 'Core Security','hours': 40},
            {'skill': 'Network Security',    'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core Security','hours': 25},
            {'skill': 'Penetration Testing', 'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Core Security','hours': 40},
            {'skill': 'OWASP',               'level': 'important', 'importance': 0.80, 'phase': 3, 'phase_name': 'Advanced',   'hours': 20},
            {'skill': 'Ethical Hacking',     'level': 'important', 'importance': 0.80, 'phase': 3, 'phase_name': 'Advanced',   'hours': 30},
        ],
    },
    {
        'name': 'Database Administrator', 'category': 'development', 'icon': '🗄️', 'order': 12,
        'description': 'Manages, optimises and secures database systems.',
        'skills': [
            {'skill': 'MySQL',      'level': 'core', 'importance': 0.95, 'phase': 1, 'phase_name': 'Core SQL',    'hours': 30},
            {'skill': 'PostgreSQL', 'level': 'core', 'importance': 0.90, 'phase': 1, 'phase_name': 'Core SQL',    'hours': 25},
            {'skill': 'MongoDB',    'level': 'important','importance': 0.70, 'phase': 2, 'phase_name': 'NoSQL',    'hours': 20},
            {'skill': 'Redis',      'level': 'important','importance': 0.70, 'phase': 2, 'phase_name': 'NoSQL',    'hours': 12},
            {'skill': 'Linux',      'level': 'important','importance': 0.75, 'phase': 2, 'phase_name': 'NoSQL',    'hours': 20},
            {'skill': 'Python',     'level': 'useful',  'importance': 0.60, 'phase': 3, 'phase_name': 'Advanced', 'hours': 25},
        ],
    },
    {
        'name': 'QA Engineer', 'category': 'development', 'icon': '✅', 'order': 13,
        'description': 'Ensures software quality through manual and automated testing.',
        'skills': [
            {'skill': 'Python',     'level': 'important','importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Git',        'level': 'core',     'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Selenium',   'level': 'core',     'importance': 0.90, 'phase': 2, 'phase_name': 'Automation',  'hours': 25},
            {'skill': 'Pytest',     'level': 'core',     'importance': 0.85, 'phase': 2, 'phase_name': 'Automation',  'hours': 20},
            {'skill': 'REST APIs',  'level': 'core',     'importance': 0.85, 'phase': 2, 'phase_name': 'Automation',  'hours': 15},
            {'skill': 'Postman',    'level': 'important','importance': 0.75, 'phase': 2, 'phase_name': 'Automation',  'hours': 10},
            {'skill': 'Jira',       'level': 'important','importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',    'hours': 8},
            {'skill': 'Cypress',    'level': 'important','importance': 0.75, 'phase': 3, 'phase_name': 'Advanced',    'hours': 20},
        ],
    },
    {
        'name': 'Blockchain Developer', 'category': 'development', 'icon': '⛓️', 'order': 14,
        'description': 'Builds decentralised applications and smart contracts.',
        'skills': [
            {'skill': 'JavaScript',    'level': 'core',      'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Python',        'level': 'important', 'importance': 0.70, 'phase': 1, 'phase_name': 'Foundations', 'hours': 30},
            {'skill': 'Git',           'level': 'core',      'importance': 0.80, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'Solidity',      'level': 'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Blockchain',  'hours': 40},
            {'skill': 'Web3',          'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Blockchain',  'hours': 25},
            {'skill': 'Ethereum',      'level': 'core',      'importance': 0.90, 'phase': 2, 'phase_name': 'Blockchain',  'hours': 20},
            {'skill': 'Smart Contracts','level':'core',      'importance': 0.95, 'phase': 2, 'phase_name': 'Blockchain',  'hours': 30},
        ],
    },
    {
        'name': 'Software Architect', 'category': 'management', 'icon': '🏛️', 'order': 15,
        'description': 'Designs high-level software structure and technical strategy.',
        'skills': [
            {'skill': 'Python',         'level': 'important','importance': 0.75, 'phase': 1, 'phase_name': 'Foundations', 'hours': 40},
            {'skill': 'Git',            'level': 'core',     'importance': 0.85, 'phase': 1, 'phase_name': 'Foundations', 'hours': 10},
            {'skill': 'REST APIs',      'level': 'core',     'importance': 0.85, 'phase': 2, 'phase_name': 'Core Design', 'hours': 20},
            {'skill': 'Microservices',  'level': 'core',     'importance': 0.90, 'phase': 2, 'phase_name': 'Core Design', 'hours': 30},
            {'skill': 'System Design',  'level': 'core',     'importance': 0.98, 'phase': 2, 'phase_name': 'Core Design', 'hours': 50},
            {'skill': 'Design Patterns','level': 'core',     'importance': 0.90, 'phase': 2, 'phase_name': 'Core Design', 'hours': 30},
            {'skill': 'Docker',         'level': 'important','importance': 0.80, 'phase': 3, 'phase_name': 'Cloud Scale', 'hours': 15},
            {'skill': 'AWS',            'level': 'important','importance': 0.80, 'phase': 3, 'phase_name': 'Cloud Scale', 'hours': 35},
            {'skill': 'Kubernetes',     'level': 'important','importance': 0.75, 'phase': 3, 'phase_name': 'Cloud Scale', 'hours': 25},
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed Career Roadmap with comprehensive data including resources, detail and timelines'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Clear existing data before seeding')

    def handle(self, *args, **options):
        if options['clear']:
            LearningResource.objects.all().delete()
            RoleSkill.objects.all().delete()
            ITRole.objects.all().delete()
            self.stdout.write('Cleared existing roadmap data.')

        total_roles = total_skills = total_resources = 0

        for role_data in ROLES_DATA:
            role_name = role_data['name']
            phase_info = ROLE_PHASES.get(role_name, {})

            role, created = ITRole.objects.update_or_create(
                slug=slugify(role_name),
                defaults={
                    'name':             role_name,
                    'description':      role_data['description'],
                    'category':         role_data['category'],
                    'icon':             role_data['icon'],
                    'display_order':    role_data['order'],
                    'is_active':        True,
                    'roadmap_overview': phase_info.get('overview', ''),
                    'roadmap_phases':   phase_info.get('phases', DEFAULT_PHASES),
                },
            )
            if created:
                total_roles += 1

            for i, skill_entry in enumerate(role_data['skills']):
                skill_name = skill_entry['skill']
                detail     = SKILL_DETAIL.get(skill_name, {})
                search_terms = []
                if detail:
                    search_terms = [
                        f"{skill_name} tutorial for beginners 2024",
                        f"{skill_name} full course freeCodeCamp",
                        f"learn {skill_name} from scratch",
                        f"{skill_name} crash course",
                    ]

                rs, _ = RoleSkill.objects.update_or_create(
                    role=role,
                    canonical_name=skill_name,
                    defaults={
                        'skill_name':      skill_name,
                        'skill_level':     skill_entry['level'],
                        'importance_score':skill_entry['importance'],
                        'tfidf_score':     skill_entry['importance'] * 0.6,
                        'semantic_score':  skill_entry['importance'] * 0.4,
                        'learning_phase':  skill_entry.get('phase', 2),
                        'phase_name':      skill_entry.get('phase_name', 'Core Skills'),
                        'estimated_hours': skill_entry.get('hours', 15.0),
                        'search_terms':    search_terms,
                        'skill_detail':    detail,
                        'display_order':   i,
                    },
                )
                total_skills += 1

                # Add resources for this skill
                skill_resources = RESOURCES.get(skill_name, {})
                order = 0

                for res in skill_resources.get('free', []):
                    title, platform, url, duration, instructor = res
                    LearningResource.objects.get_or_create(
                        role_skill=rs, url=url,
                        defaults={
                            'title':             title,
                            'platform':          platform,
                            'duration_estimate': duration,
                            'is_free':           True,
                            'instructor':        instructor or '',
                            'display_order':     order,
                        },
                    )
                    order += 1
                    total_resources += 1

                for res in skill_resources.get('paid', []):
                    title, platform, url, price, rating, duration, instructor = res
                    LearningResource.objects.get_or_create(
                        role_skill=rs, url=url,
                        defaults={
                            'title':             title,
                            'platform':          platform,
                            'duration_estimate': duration,
                            'is_free':           False,
                            'rating':            rating,
                            'price_usd':         price,
                            'instructor':        instructor or '',
                            'display_order':     order,
                        },
                    )
                    order += 1
                    total_resources += 1

                # Generic resources if none specific
                if not skill_resources:
                    LearningResource.objects.get_or_create(
                        role_skill=rs,
                        url=f"https://www.youtube.com/results?search_query={skill_name.replace(' ', '+')}+tutorial",
                        defaults={
                            'title':    f"Search: {skill_name} tutorial on YouTube",
                            'platform': 'youtube',
                            'is_free':  True,
                        },
                    )
                    total_resources += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nSeeding complete!\n'
            f'  Roles created/updated: {len(ROLES_DATA)}\n'
            f'  Skills:    {total_skills}\n'
            f'  Resources: {total_resources}\n'
        ))