"""CareerBridge Desktop - built-in learning roadmaps and level-quiz questions (works offline).

Roadmap outlines are short, original summaries of the usual learning order for each path.
Every roadmap links to the matching page on https://roadmap.sh for full details.
"""

_ROADMAP_TEXT = """
@frontend|Frontend Developer|🎨|Software Development|Beginner|6-9 months|frontend|Build the parts of websites that users see and click.
## Web Basics
How the internet works; HTTP and HTTPS; Browsers and DevTools; Domain names and hosting
## HTML
HTML structure; Semantic HTML; Forms and validation; Accessibility basics; SEO basics
## CSS
Selectors and specificity; Box model; Flexbox; Grid; Responsive design; CSS variables
## JavaScript
Variables and data types; Functions and scope; DOM manipulation; Events; Fetch and Promises; ES6 modules; Async and await
## Tooling
Git and GitHub; npm and package managers; Vite and build tools; Linting and formatting
## Frameworks
React basics; Components and props; State and hooks; Routing; Data fetching
## Quality and Deploy
Testing basics; Web performance; Browser security basics; Deploy to a static host

@backend|Backend Developer|⚙️|Software Development|Intermediate|8-12 months|backend|Build servers, APIs and databases that power applications.
## Internet Basics
How the internet works; HTTP; DNS and hosting; Command line basics
## A Programming Language
Pick a language (Python or JavaScript or Java); Syntax and data structures; OOP basics; Error handling; Package managers
## Databases
Relational databases; SQL queries; Joins and indexes; Transactions; NoSQL basics
## APIs
REST principles; JSON; Authentication and sessions; JWT and OAuth basics; API documentation; Rate limiting
## Frameworks
A web framework (Django or Express); ORM; Validation; Middleware
## Quality
Unit testing; Integration testing; Logging; Git and GitHub; Code review
## Deployment
Linux basics; Docker basics; CI/CD basics; Cloud basics; Monitoring
## Architecture
Caching; Message queues; Scalability basics; Security best practices

@full-stack|Full Stack Developer|🧩|Software Development|Intermediate|9-12 months|full-stack|Combine frontend, backend and databases to ship complete apps.
## Foundations
HTML and CSS; JavaScript fundamentals; Git and GitHub; Command line
## Frontend
React basics; State management; Routing; Forms and validation
## Backend
Node.js and Express; REST APIs; Authentication; Middleware and error handling
## Data
SQL and PostgreSQL; ORM basics; MongoDB basics; Data modeling
## Ship It
Testing; Docker basics; CI/CD basics; Deploy to the cloud; Environment variables and secrets
## Projects
Build a CRUD app; Build an app with login; Deploy a portfolio project

@python|Python|🐍|Software Development|Beginner|3-5 months|python|A friendly first language for automation, web and data.
## Basics
Install Python and use the REPL; Variables and data types; Conditionals; Loops; Functions; Input and output
## Data Structures
Lists and tuples; Dictionaries; Sets; Comprehensions; Strings and formatting
## Core
Modules and packages; File handling; Exceptions; Virtual environments and pip; Standard library tour
## OOP
Classes and objects; Inheritance; Dunder methods; Dataclasses
## Intermediate
Decorators; Generators and iterators; Type hints; Testing with pytest; Regular expressions; Async basics
## Applications
Web with Flask or Django; Data with pandas; Automation scripts; Working with APIs; Build a project

@javascript|JavaScript|🟨|Software Development|Beginner|3-5 months|javascript|The language of the web, in the browser and on servers.
## Basics
Variables and types; Operators; Control flow; Functions; Arrays and objects
## Core
Scope and closures; The this keyword; Prototypes and classes; Modules; Error handling
## Browser
DOM manipulation; Events; Web storage; Fetch API
## Async
Callbacks; Promises; Async and await; The event loop
## Modern JS
ES6 features; Destructuring and spread; Iterators and generators; Intro to TypeScript
## Practice
Testing with Jest; Tooling with npm and Vite; Build a small app

@sql|SQL and Databases|🗄️|Data & AI|Beginner|1-2 months|sql|Ask questions of data and design tables the right way.
## Basics
What is a database; Tables rows and columns; SELECT and FROM; WHERE filtering; ORDER BY and LIMIT
## Aggregation
COUNT SUM and AVG; GROUP BY; HAVING; DISTINCT
## Joining Data
INNER JOIN; LEFT JOIN; Subqueries; UNION
## Modifying Data
INSERT; UPDATE; DELETE; Transactions
## Design
Primary and foreign keys; Normalization; Constraints; Indexes
## Advanced
Views; Window functions; CTEs; Stored procedures; Query optimization

@git-github|Git and GitHub|🌿|Software Development|Beginner|2-4 weeks|git-github|Track changes and collaborate on code with others.
## Basics
What is version control; Install and configure Git; git init and clone; Stage and commit; Status and log
## Branching
Create and switch branches; Merge; Resolve merge conflicts; Rebase basics
## Remote
GitHub account and SSH keys; Push and pull; Forks; Pull requests; Issues
## Good Habits
Write good commit messages; The gitignore file; Tags and releases; Undo changes safely
## Teamwork
Code review; Branching strategies; GitHub Actions basics

@linux|Linux|🐧|Cloud & DevOps|Beginner|1-3 months|linux|Get comfortable with the terminal and the system underneath most servers.
## Basics
What is Linux and distributions; Install or use WSL; Terminal basics; Files and directories
## Commands
ls cd cp mv rm; cat less and grep; Pipes and redirection; find and locate; Text editors nano and vim
## Users
Users and groups; File permissions; sudo
## System
Processes with ps and top; Package managers; Services with systemd; Disk and memory usage; Logs
## Networking
ip and ping; SSH; curl and wget; Firewall basics
## Scripting
Bash variables; Conditionals and loops; Write a backup script; Cron jobs

@computer-science|Computer Science|💻|Software Development|Intermediate|12+ months|computer-science|The theory behind how programs and computers work.
## Foundations
Number systems and binary; Boolean logic; How computers work; Operating systems basics
## Programming
Pick a language; Control flow and functions; Recursion; Memory and pointers basics
## Data Structures
Arrays and linked lists; Stacks and queues; Hash tables; Trees; Graphs; Heaps
## Algorithms
Big O notation; Searching; Sorting; Backtracking; Dynamic programming basics; Graph traversal
## Systems
Processes and threads; Memory management; File systems; Computer networks; Database basics
## Software
Version control; Testing; Design patterns; Software development lifecycle

@devops|DevOps|♾️|Cloud & DevOps|Advanced|9-12 months|devops|Automate building, shipping and running software.
## Foundations
Linux basics; Networking basics; A language like Python or Go; Git and GitHub
## Servers
Web servers like Nginx; SSH; Shell scripting; Process management
## Containers
Docker basics; Dockerfiles; Docker Compose; Registries
## CI/CD
CI concepts; GitHub Actions or GitLab CI; Automated testing; Deployment strategies
## Infrastructure
Cloud basics (AWS or Azure); Infrastructure as Code; Terraform basics; Ansible basics
## Orchestration
Kubernetes basics; Pods and Deployments; Services and Ingress; Helm
## Observability
Logging; Metrics and Prometheus; Dashboards with Grafana; Alerting; Incident response

@data-analyst|Data Analyst|📊|Data & AI|Beginner|5-8 months|data-analyst|Turn raw data into answers and clear stories.
## Foundations
Statistics basics; Data types and sources; Excel or Google Sheets; Data cleaning
## SQL
SELECT queries; Joins; Aggregations; Window functions
## Python
Python basics; pandas; NumPy; Reading CSV and Excel files
## Visualization
Choosing the right chart; Matplotlib and seaborn; Power BI or Tableau; Dashboards and storytelling
## Analysis
Exploratory data analysis; Descriptive statistics; Hypothesis testing basics; A/B testing
## Career
Build a portfolio project; Communicate findings; Business metrics and KPIs

@ai-data-scientist|AI and Data Scientist|🤖|Data & AI|Advanced|12+ months|ai-data-scientist|Build models that learn from data.
## Math
Statistics and probability; Linear algebra; Calculus basics
## Programming
Python; NumPy and pandas; Data visualization; SQL
## Machine Learning
Supervised learning; Unsupervised learning; Model evaluation; Feature engineering; scikit-learn
## Deep Learning
Neural networks; PyTorch or TensorFlow; CNNs for images; NLP basics; Transformers overview
## Production
Model deployment; APIs for models; Experiment tracking; Monitoring models
## Practice
Kaggle projects; An end-to-end project; Share work on GitHub

@cyber-security|Cyber Security|🛡️|Cybersecurity|Intermediate|9-12 months|cyber-security|Protect systems and find weaknesses before attackers do.
## Foundations
Networking basics; Linux and Windows basics; Scripting with Python or Bash; Security principles (CIA triad)
## Core Security
Cryptography basics; Authentication and access control; Common attacks; Web security (OWASP Top 10); Malware basics
## Defensive
Firewalls and IDS; Logging and SIEM; Incident response; Vulnerability management
## Offensive
Reconnaissance; Vulnerability scanning; Exploitation basics; Password attacks; Reporting
## Practice
Capture the Flag; Build a home lab; Security certifications overview; Responsible disclosure

@android|Android Developer|📱|Software Development|Intermediate|6-9 months|android|Build apps for the most used mobile platform.
## Basics
Java or Kotlin fundamentals; Android Studio; App structure
## UI
Layouts and views; Jetpack Compose basics; Navigation; Material design
## Core
Activities and lifecycle; Intents; State and ViewModel; Fragments
## Data
SharedPreferences and DataStore; Room database; Networking with Retrofit; JSON parsing
## Quality
Debugging; Unit and UI testing; Dependency injection basics
## Publish
App signing; Google Play Console; Performance and permissions
@ai-engineer|AI Engineer|🧠|Data & AI|Intermediate|6-9 months|ai-engineer|Build products on top of large language models.
## Foundations
Python basics; APIs and JSON; Git and GitHub; How LLMs work
## Working with LLMs
Prompt engineering; Structured outputs; Embeddings; Vector databases; Retrieval augmented generation
## Building
Chat applications; Tool use and function calling; Agents basics; Streaming responses
## Quality
Evaluating outputs; Guardrails and safety; Cost and latency; Observability
## Ship It
Deploy an AI API; Authentication and rate limits; Build a full AI project

@machine-learning|Machine Learning|📈|Data & AI|Advanced|9-12 months|machine-learning|Teach computers to find patterns and make predictions.
## Math and Python
Statistics and probability; Linear algebra; Python and NumPy; pandas
## Core ML
Regression; Classification; Clustering; Decision trees and ensembles; Cross validation; Feature engineering
## Deep Learning
Neural networks; Backpropagation; PyTorch; CNNs; Sequence models
## Practice
Kaggle competitions; Model tuning; Model deployment; Monitoring and drift

@data-engineer|Data Engineer|🏗️|Data & AI|Intermediate|8-12 months|data-engineer|Build the pipelines that move and store data.
## Foundations
Python; SQL; Linux basics; Git and GitHub
## Data Storage
Relational databases; Data warehouses; Data lakes; NoSQL basics
## Pipelines
ETL and ELT; Batch processing; Workflow tools like Airflow; Streaming basics; Kafka basics
## Cloud and Quality
Cloud basics; Data modeling; Data quality checks; Docker basics; Monitoring pipelines

@network-engineer|Network Engineer|🌐|Cloud & DevOps|Intermediate|6-9 months|network-engineer|Design, run and troubleshoot computer networks.
## Basics
OSI and TCP/IP models; IP addressing and subnetting; Ethernet and switching; Wi-Fi basics
## Core
Routing basics; VLANs; DNS and DHCP; NAT and firewalls; VPNs
## Operations
Network monitoring; Troubleshooting tools; Network automation basics; Documentation
## Security and Cloud
Network security basics; Load balancers; Cloud networking

@qa|QA Engineer|🧪|Software Development|Beginner|4-6 months|qa|Make sure software works before users find the bugs.
## Basics
Testing fundamentals; Test cases and test plans; Bug reporting; Software development lifecycle
## Manual Testing
Exploratory testing; Regression testing; API testing with Postman; Cross browser testing
## Automation
A language like Python or JavaScript; Selenium or Playwright; Unit testing basics; CI/CD basics
## Advanced
Performance testing; Security testing basics; Test strategy

@software-architect|Software Architect|🏛️|Software Development|Advanced|12+ months|software-architect|Make the big design decisions for software systems.
## Foundations
Strong programming skills; Design patterns; Clean code and SOLID; Version control
## Architecture
Monolith vs microservices; Event driven design; Domain driven design; API design
## Systems
Databases and trade offs; Caching; Message queues; Scalability and reliability
## Leadership
Documenting decisions; Cloud architecture; Security by design; Communicating with teams

@game-developer|Game Developer|🎮|Software Development|Intermediate|9-12 months|game-developer|Create games from simple 2D to full 3D worlds.
## Basics
C# or C++ basics; Game loop and structure; Math for games; Git and GitHub
## Engine
Unity or Unreal or Godot; Scenes and objects; Physics and collisions; Input and animation
## Design
Game design basics; Level design; Audio; User interface
## Finish
Build a small 2D game; Optimize performance; Publish your game

@ux-design|UX Design|🖌️|Design & UX|Beginner|4-6 months|ux-design|Design products that are easy and pleasant to use.
## Basics
What is UX; Design thinking; Users and personas; Accessibility basics
## Research
User interviews; Surveys; Competitor analysis; Usability testing
## Design
User flows; Wireframes; Visual design basics; Figma; Design systems
## Deliver
Prototyping; Handoff to developers; Measuring success; Build a case study

@devsecops|DevSecOps|🔐|Cybersecurity|Advanced|9-12 months|devsecops|Build security into every step of delivery.
## Foundations
Linux basics; Networking basics; Git and GitHub; Scripting
## Pipeline Security
CI/CD basics; Secret management; Dependency scanning; Static code analysis
## Containers and Cloud
Docker security; Kubernetes security; Cloud security basics; Infrastructure as Code scanning
## Operations
Logging and monitoring; Vulnerability management; Incident response; Compliance basics

@ios|iOS Developer|🍎|Software Development|Intermediate|6-9 months|ios|Build apps for iPhone and iPad.
## Basics
Swift fundamentals; Xcode; App structure
## UI
SwiftUI basics; Navigation; Lists and forms; Animations
## Core
App lifecycle; State management; Networking with URLSession; Core Data or SwiftData
## Publish
Testing; App Store requirements; TestFlight and release

@java|Java|☕|Software Development|Intermediate|4-6 months|java|A popular language for enterprise and Android back ends.
## Basics
Syntax and types; Control flow; Methods; Arrays and strings
## OOP
Classes and objects; Inheritance and interfaces; Generics; Exceptions
## Core
Collections; Streams and lambdas; File I/O; Concurrency basics
## Ecosystem
Maven or Gradle; JUnit testing; Spring Boot basics; JDBC and databases

@react|React|⚛️|Software Development|Intermediate|2-4 months|react|Build interactive user interfaces from components.
## Basics
JSX; Components and props; State; Events; Lists and keys
## Hooks
useState and useEffect; useRef; useContext; Custom hooks
## App Building
Routing; Forms; Data fetching; Global state; Styling
## Quality
Testing components; Performance; Deploy a React app

@nodejs|Node.js|🟩|Software Development|Intermediate|3-5 months|nodejs|Run JavaScript on the server and build APIs.
## Basics
Node runtime and modules; npm; File system; Environment variables
## Web
Express basics; Routing; Middleware; REST APIs; Authentication
## Data
SQL with Node; MongoDB basics; ORMs; Validation
## Quality
Testing; Logging; Error handling; Deploy a Node app

@typescript|TypeScript|🔷|Software Development|Intermediate|1-2 months|typescript|JavaScript with types for safer code.
## Basics
Why TypeScript; Basic types; Interfaces and type aliases; Functions and generics
## Core
Union and intersection types; Narrowing; Classes; Modules
## Advanced
Utility types; Mapped types; Type guards; tsconfig options
## Practice
TypeScript with React or Node; Migrate a JavaScript project

@docker|Docker|🐳|Cloud & DevOps|Beginner|3-4 weeks|docker|Package apps so they run the same everywhere.
## Basics
What are containers; Install Docker; Images and containers; Docker CLI
## Building
Writing a Dockerfile; Layers and caching; Environment variables; Volumes
## Running Apps
Networking; Docker Compose; Multi container apps
## Production
Registries; Image security; Deploy containers

@kubernetes|Kubernetes|☸️|Cloud & DevOps|Advanced|2-4 months|kubernetes|Run and scale containers across many machines.
## Basics
Containers recap; Cluster architecture; kubectl basics; Pods
## Workloads
Deployments; ReplicaSets; Jobs and CronJobs; ConfigMaps and Secrets
## Networking and Storage
Services; Ingress; Persistent volumes; Namespaces
## Operations
Helm; Autoscaling; Monitoring; Security basics

@aws|AWS|☁️|Cloud & DevOps|Intermediate|3-5 months|aws|Use Amazon cloud services to host and scale apps.
## Basics
Cloud concepts; AWS account and IAM; Regions and zones; Billing and cost
## Core Services
EC2; S3; VPC; RDS; Lambda
## Operations
CloudWatch; Load balancing and autoscaling; Infrastructure as Code; CI/CD on AWS
## Security
IAM best practices; Encryption; Well architected overview

@system-design|System Design|🧱|Software Development|Advanced|3-6 months|system-design|Design systems that serve millions of users.
## Basics
Client server model; APIs; Latency and throughput; Back of the envelope estimates
## Building Blocks
Load balancers; Caching; Databases and sharding; Message queues; CDNs
## Reliability
Replication; Consistency models; Rate limiting; Monitoring
## Practice
Design a URL shortener; Design a chat system; Design a news feed

@datastructures-and-algorithms|Data Structures & Algorithms|🧮|Software Development|Intermediate|4-8 months|datastructures-and-algorithms|Core problem solving skills for interviews and real code.
## Basics
Big O notation; Arrays and strings; Recursion
## Data Structures
Linked lists; Stacks and queues; Hash maps; Trees; Heaps; Graphs
## Algorithms
Binary search; Sorting; Two pointers and sliding window; BFS and DFS; Dynamic programming; Greedy algorithms
## Practice
Solve easy problems; Solve medium problems; Mock interviews

@cpp|C++|⚡|Software Development|Advanced|6-9 months|cpp|A fast language for systems, games and performance work.
## Basics
Syntax and types; Control flow; Functions; Arrays and strings
## Core
Pointers and references; Memory management; Classes and OOP; Templates
## Modern C++
STL containers; Smart pointers; Lambdas; Move semantics
## Practice
Build tools like CMake; Debugging; Build a small project
"""


def _parse(text):
    out, cur = [], None
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("@"):
            key, title, icon, cat, diff, dur, slug, desc = line[1:].split("|")
            cur = dict(key=key, title=title, icon=icon, category=cat, difficulty=diff, duration=dur,
                       slug=slug, desc=desc, stages=[])
            out.append(cur)
        elif line.startswith("## "):
            cur["stages"].append([line[3:], []])
        else:
            cur["stages"][-1][1] = [s.strip() for s in line.split(";") if s.strip()]
    for r in out:
        r["total"] = sum(len(s) for _, s in r["stages"])
        r["url"] = "https://roadmap.sh/" + r["slug"]
    return out


ROADMAPS = _parse(_ROADMAP_TEXT)
BY_KEY = {r["key"]: r for r in ROADMAPS}
BY_TITLE = {r["title"].lower(): r for r in ROADMAPS}
STEP_INDEX = {}
for _r in ROADMAPS:
    for _stage, _steps in _r["stages"]:
        for _s in _steps:
            STEP_INDEX.setdefault(_s.lower(), (_s, _r))
SKILL_NAMES = sorted({v[0] for v in STEP_INDEX.values()})


def path_autofill(title):
    r = BY_TITLE.get(title.strip().lower())
    if not r:
        return None
    return dict(category=r["category"], difficulty=r["difficulty"], duration=r["duration"],
                required_skills=", ".join(s for s, _ in r["stages"][:6]), description=r["desc"])


def skill_autofill(name):
    hit = STEP_INDEX.get(name.strip().lower())
    if not hit:
        return None
    return dict(category=hit[1]["category"], level="Beginner", career_path=hit[1]["title"])


def roadmap_autofill(title):
    r = BY_TITLE.get(title.strip().lower())
    return dict(career_path=r["title"]) if r else None


# ------------------------------------------------------------------ quiz
# Q|question|A|B|C|D|correct letter|short explanation
_QUIZ_TEXT = {
"python": """
Q|What does print(type([])) show?|<class 'list'>|<class 'tuple'>|<class 'dict'>|list|A|[] creates a list, so its type is list.
Q|Which keyword defines a function in Python?|func|def|function|lambda|B|Functions are defined with def.
Q|What is len("CareerBridge")?|10|11|12|13|C|CareerBridge has 6 + 6 = 12 characters.
Q|What does [x * 2 for x in range(3)] produce?|[0, 1, 2]|[0, 2, 4]|[2, 4, 6]|[1, 2, 3]|B|range(3) gives 0, 1, 2 and each value is doubled.
Q|Which of these types is immutable?|list|dict|set|tuple|D|Tuples cannot be changed after creation.
Q|What does "a,b,c".split(",") return?|['a', 'b', 'c']|"abc"|('a', 'b', 'c')|['a,b,c']|A|split cuts the string at each comma and returns a list.
Q|Which statements are used to handle errors?|if / else|for / while|try / except|def / return|C|Exceptions are caught with try and except.
Q|What is the result of 10 // 3?|3.33|3|4|1|B|// is floor division, so 10 // 3 is 3.
Q|How do you read a dictionary key safely with a default value?|d["k"]|d.get("k", 0)|d.find("k")|d.key("k")|B|get returns the default instead of raising KeyError.
Q|What is __init__ used for in a class?|To delete an object|To import a module|To initialize a new object|To define a loop|C|__init__ runs when an object is created and sets it up.
""",
"web": """
Q|What does HTML stand for?|HyperText Markup Language|High Text Machine Language|HyperTool Multi Language|Home Text Markup Level|A|HTML is the HyperText Markup Language.
Q|Which tag creates a hyperlink?|<link>|<href>|<a>|<url>|C|The anchor tag <a> creates links.
Q|Which CSS property changes the text color?|font-color|text-style|color|foreground|C|Use the color property.
Q|Which CSS selector targets elements with class "btn"?|#btn|.btn|btn|*btn|B|A dot selects by class, a hash selects by id.
Q|Which JavaScript keyword declares a block-scoped variable you can reassign?|var|let|const|static|B|let is block-scoped and reassignable; const cannot be reassigned.
Q|What does === check in JavaScript?|Value only|Type only|Value and type|Memory address|C|Strict equality compares both value and type.
Q|What does document.querySelector("#x") return?|All elements named x|The first element with id x|A new element|The page title|B|It returns the first element that matches the selector.
Q|Which Flexbox property centers items along the main axis?|align-text|justify-content|float|position|B|justify-content: center centers on the main axis.
Q|What does HTTP status 404 mean?|Server error|Success|Not found|Unauthorized|C|404 means the requested resource was not found.
Q|What does fetch() do in JavaScript?|Reads a local file|Makes a network request and returns a Promise|Creates an HTML element|Stores data in a cookie|B|fetch sends HTTP requests and returns a Promise.
""",
"sql": """
Q|Which statement reads data from a table?|GET|SELECT|READ|OPEN|B|SELECT retrieves rows.
Q|Which clause filters rows?|WHERE|ORDER BY|GROUP BY|LIMIT|A|WHERE keeps only the rows that match a condition.
Q|What is a primary key for?|Sorting rows|Encrypting data|Uniquely identifying each row|Joining databases|C|It uniquely identifies every row in a table.
Q|Which JOIN returns only rows that match in both tables?|LEFT JOIN|INNER JOIN|FULL JOIN|CROSS JOIN|B|INNER JOIN keeps matching rows only.
Q|What does COUNT(*) return?|The sum of a column|The largest value|The number of rows|The first row|C|COUNT(*) counts rows.
Q|Which clause sorts the result?|SORT|GROUP BY|ORDER BY|ARRANGE|C|ORDER BY sorts results.
Q|What is GROUP BY used for?|Deleting duplicates|Grouping rows to use aggregate functions|Joining tables|Creating indexes|B|It groups rows so functions like SUM or COUNT work per group.
Q|Which command removes all rows but keeps the table?|DROP TABLE t|DELETE FROM t|ALTER TABLE t|UPDATE t|B|DELETE FROM t without WHERE empties the table; DROP removes the table itself.
Q|How do you test for a missing value?|= NULL|== NULL|IS NULL|EMPTY()|C|NULL is checked with IS NULL, not =.
Q|What does a foreign key do?|Encrypts a column|Links a column to a key in another table|Speeds up inserts|Sorts the table|B|A foreign key references a primary key in another table.
""",
"cs": """
Q|What is the decimal number 5 in binary?|110|101|011|111|B|5 = 4 + 1, which is 101.
Q|What is the time complexity of binary search?|O(n)|O(n log n)|O(log n)|O(1)|C|Each step halves the search space, giving O(log n).
Q|Which order does a stack follow?|FIFO|LIFO|Random|Sorted|B|A stack is last in, first out (LIFO).
Q|Which structure follows FIFO?|Stack|Queue|Tree|Set|B|A queue is first in, first out.
Q|What is RAM mainly used for?|Permanent storage|Temporary working memory|Network access|Cooling|B|RAM holds data and programs that are currently in use.
Q|Which language is typically compiled?|HTML|C|Markdown|JSON|B|C is normally compiled to machine code.
Q|Which sort repeatedly swaps adjacent elements that are out of order?|Merge sort|Quick sort|Bubble sort|Heap sort|C|That is bubble sort.
Q|What is an IP address?|A website password|An identifier for a device on a network|A type of cable|A file format|B|IP addresses identify devices on a network.
Q|What does an operating system do?|Only runs games|Manages hardware and software resources|Only connects to the internet|Only stores files|B|It manages hardware, memory, processes and files.
Q|What is the average lookup time of a hash table?|O(1)|O(n)|O(log n)|O(n squared)|A|Hash tables give constant time lookups on average.
""",
"git": """
Q|What does git init do?|Uploads code|Creates a new repository|Deletes history|Merges branches|B|git init starts a new Git repository.
Q|What does git add . do?|Commits all changes|Stages all changes|Pushes changes|Creates a branch|B|It adds changes to the staging area.
Q|What does git commit -m "msg" do?|Saves a snapshot of staged changes with a message|Downloads a repo|Deletes a branch|Shows the log|A|A commit records the staged snapshot.
Q|What does git clone do?|Copies a remote repository to your machine|Creates a branch|Reverts a commit|Lists files|A|clone downloads a full copy of a repository.
Q|What does git status show?|The remote URL|The state of your working directory and staging area|The commit author|The list of branches|B|status shows changed, staged and untracked files.
Q|How do you create a new branch named dev?|git branch dev|git new dev|git make dev|git fork dev|A|git branch dev (or git switch -c dev) creates it.
Q|What does git pull do?|Only uploads commits|Fetches and merges changes from the remote|Deletes local files|Creates a tag|B|pull = fetch + merge.
Q|What is a .gitignore file for?|Listing files Git should not track|Storing passwords|Listing contributors|Saving backups|A|It lists files and folders Git should ignore.
Q|When does a merge conflict happen?|When the same lines were changed in both branches|When you commit too often|When the repo is public|When a branch is old|A|Git cannot decide between two changes to the same lines.
Q|What does git push do?|Uploads local commits to the remote|Downloads commits|Deletes a branch|Resets files|A|push sends your commits to the remote repository.
""",
}

TRACK_INFO = [
    ("python", "Python", "🐍", "Software Development", "python", "Syntax, data types, functions and classes."),
    ("web", "Web Basics", "🌐", "Software Development", "frontend", "HTML, CSS, JavaScript and HTTP."),
    ("sql", "SQL & Databases", "🗄️", "Data & AI", "sql", "Queries, joins, keys and grouping."),
    ("cs", "Computer Science Basics", "💻", "Software Development", "computer-science", "Binary, data structures and algorithms."),
    ("git", "Git & GitHub", "🌿", "Software Development", "git-github", "Commits, branches and collaboration."),
]


def _quiz(text):
    qs = []
    for line in text.strip().splitlines():
        _, q, a, b, c, d, ans, expl = line.split("|")
        qs.append((q, [a, b, c, d], "ABCD".index(ans), expl))
    return qs


TRACKS = [dict(key=k, title=t, icon=i, category=c, roadmap=rm, desc=d, questions=_quiz(_QUIZ_TEXT[k]))
          for k, t, i, c, rm, d in TRACK_INFO]


def level_for(score):
    """score out of 10 -> level name."""
    return "Advanced" if score >= 8 else "Intermediate" if score >= 5 else "Beginner"


# ===================================================== all paths (like roadmap.sh)
ROLE_KEYS = {"frontend", "backend", "full-stack", "devops", "data-analyst", "ai-data-scientist", "cyber-security",
             "android", "ai-engineer", "machine-learning", "data-engineer", "network-engineer", "qa",
             "software-architect", "game-developer", "ux-design", "devsecops", "ios"}

# slug|Title|group|category   (outline lives on roadmap.sh)
_LINK_ONLY = """
forward-deployed-engineer|Forward Deployed Engineer|role|Cloud & DevOps
product-manager|Product Manager|role|Other
product-design|Product Design|role|Design & UX
bi-analyst|BI Analyst|role|Data & AI
postgresql-dba|PostgreSQL DBA|role|Data & AI
mlops|MLOps|role|Data & AI
seo|SEO|role|Other
blockchain|Blockchain|role|Software Development
engineering-manager|Engineering Manager|role|Other
inference-engineering|Inference Engineering|role|Data & AI
technical-writer|Technical Writer|role|Other
server-side-game-developer|Server Side Game Developer|role|Software Development
devrel|Developer Relations|role|Other
claude-code|Claude Code|skill|Data & AI
ai-agents|AI Agents|skill|Data & AI
vibe-coding|Vibe Coding|skill|Data & AI
python-data-analysis|Python for Data Analysis|skill|Data & AI
html|HTML|skill|Software Development
leetcode|LeetCode|skill|Software Development
prompt-engineering|Prompt & Context Engineering|skill|Data & AI
c|C Programming|skill|Software Development
power-bi|Power BI|skill|Data & AI
golang|Go|skill|Software Development
aspnet-core|ASP.NET Core|skill|Software Development
software-design-architecture|Design and Architecture|skill|Software Development
api-design|API Design|skill|Software Development
spring-boot|Spring Boot|skill|Software Development
flutter|Flutter|skill|Software Development
design-system|Design System|skill|Design & UX
css|CSS|skill|Software Development
shell-bash|Shell / Bash|skill|Cloud & DevOps
rust|Rust|skill|Software Development
php|PHP|skill|Software Development
r-programming|R Programming|skill|Data & AI
ai-red-teaming|AI Red Teaming|skill|Cybersecurity
django|Django|skill|Software Development
angular|Angular|skill|Software Development
react-native|React Native|skill|Software Development
openclaw|OpenClaw|skill|Data & AI
nextjs|Next.js|skill|Software Development
terraform|Terraform|skill|Cloud & DevOps
wordpress|WordPress|skill|Software Development
laravel|Laravel|skill|Software Development
kotlin|Kotlin|skill|Software Development
mongodb|MongoDB|skill|Data & AI
redis|Redis|skill|Data & AI
cloudflare|Cloudflare|skill|Cloud & DevOps
vue|Vue|skill|Software Development
swift-ui|Swift & Swift UI|skill|Software Development
graphql|GraphQL|skill|Software Development
elasticsearch|Elasticsearch|skill|Data & AI
code-review|Code Review|skill|Software Development
ruby|Ruby|skill|Software Development
ruby-on-rails|Ruby on Rails|skill|Software Development
scala|Scala|skill|Software Development
cloud-computing|Cloud Computing|skill|Cloud & DevOps
codex|Codex|skill|Data & AI
cursor|Cursor|skill|Data & AI
ai-product-builder|AI Product Builders|skill|Data & AI
"""

CAT_ICON = {"Software Development": "💻", "Data & AI": "🤖", "Cybersecurity": "🛡️", "Networking": "🌐",
            "Design & UX": "🎨", "Cloud & DevOps": "☁️", "Other": "📌"}

ALL_PATHS = []
for _r in ROADMAPS:
    _r["group"] = "role" if _r["key"] in ROLE_KEYS else "skill"
    _r["detailed"] = True
    ALL_PATHS.append(_r)
for _line in _LINK_ONLY.strip().splitlines():
    _slug, _title, _grp, _cat = _line.split("|")
    _e = dict(key=_slug, title=_title, icon=CAT_ICON.get(_cat, "📌"), category=_cat, difficulty="", duration="",
              slug=_slug, desc="Full roadmap available on roadmap.sh.", stages=[], total=0, group=_grp,
              detailed=False, url="https://roadmap.sh/" + _slug)
    ALL_PATHS.append(_e)
ALL_BY_KEY = {r["key"]: r for r in ALL_PATHS}
ALL_BY_TITLE = {r["title"].lower(): r for r in ALL_PATHS}

# ---- profiles: $key|typical US mid-level salary (USD/year, 0 = skill with no own salary)|roles|tools|demand|project ideas
_PROFILE_TEXT = """
$frontend|105000|Frontend Developer; UI Engineer; Web Developer|HTML; CSS; JavaScript; React; Vite; Figma|High|Personal portfolio site - responsive pages with a contact form; Weather app - fetch data from a public API; Task board - drag and drop with saved state
$backend|120000|Backend Developer; API Engineer; Software Engineer|Python or Node.js or Java; PostgreSQL; Docker; Redis; Postman|Very high|REST API for a blog - with login and roles; URL shortener - with click statistics; Booking system API - with validation and tests
$full-stack|118000|Full Stack Developer; Web Engineer; Product Engineer|React; Node.js; PostgreSQL; Git; Docker|Very high|Notes app with login; E-commerce mini store; Job tracker web app
$python|110000|Python Developer; Automation Engineer; Backend Developer|Python; pip; pytest; Flask or Django; pandas|Very high|File organizer script; Expense tracker with SQLite; Web scraper with a report
$javascript|105000|JavaScript Developer; Frontend Developer; Full Stack Developer|JavaScript; Node.js; npm; Jest; Browser DevTools|Very high|To-do list app; Quiz game in the browser; Currency converter with an API
$sql|90000|Data Analyst; Database Developer; Backend Developer|SQL; PostgreSQL or MySQL; DBeaver; SQLite|Very high|Library database design; Sales report queries; Student grades database
$git-github|0|Used by every developer role|Git; GitHub; GitHub Actions|Very high|Open a pull request to an open source repo; Maintain a README-first portfolio repo; Set up a CI workflow
$linux|95000|Linux Administrator; DevOps Engineer; Support Engineer|Bash; SSH; systemd; vim; grep|High|Backup script with cron; Set up a small web server; Log analyzer script
$computer-science|115000|Software Engineer; Systems Developer; Researcher|C or Python; Data structures; Algorithms; Linux|High|Implement a hash table; Build a maze solver; Write a tiny shell
$devops|130000|DevOps Engineer; Site Reliability Engineer; Platform Engineer|Docker; Kubernetes; Terraform; GitHub Actions; Prometheus|Very high|CI/CD pipeline for a web app; Dockerize a multi-service app; Monitoring dashboard with alerts
$data-analyst|85000|Data Analyst; BI Analyst; Reporting Analyst|SQL; Excel; Python; Power BI or Tableau; pandas|High|Sales dashboard; Customer churn analysis; Survey results report
$ai-data-scientist|130000|Data Scientist; ML Engineer; Research Scientist|Python; pandas; scikit-learn; PyTorch; Jupyter|High|House price prediction; Spam classifier; Movie recommender
$cyber-security|115000|Security Analyst; Penetration Tester; SOC Analyst|Wireshark; Nmap; Burp Suite; Linux; SIEM tools|Very high|Home lab network; Vulnerability scan report; Password strength checker
$android|115000|Android Developer; Mobile Engineer; Kotlin Developer|Kotlin; Android Studio; Jetpack Compose; Room; Retrofit|High|Notes app with Room; Weather app with Retrofit; Habit tracker
$ai-engineer|150000|AI Engineer; LLM Engineer; Applied AI Developer|Python; LLM APIs; Vector databases; LangChain-style tools; Docker|Very high|Chat with your documents; Customer support bot; AI study helper
$machine-learning|145000|Machine Learning Engineer; Data Scientist; Research Engineer|Python; PyTorch; scikit-learn; MLflow; Docker|High|Image classifier; Fraud detection model; Text sentiment analyzer
$data-engineer|135000|Data Engineer; Analytics Engineer; ETL Developer|Python; SQL; Airflow; Spark; Kafka|Very high|ETL pipeline from CSV to a database; Daily data refresh with Airflow; Streaming demo with Kafka
$network-engineer|100000|Network Engineer; Network Administrator; NOC Engineer|Cisco tools; Wireshark; Packet Tracer; Linux; Python|Steady|Office network design in Packet Tracer; Subnetting calculator; Network monitoring script
$qa|90000|QA Engineer; Test Automation Engineer; SDET|Postman; Selenium or Playwright; pytest; Jira; CI tools|High|Test plan for a website; Automated login tests; API test collection
$software-architect|165000|Software Architect; Principal Engineer; Solutions Architect|UML tools; Cloud platforms; Docker; Kafka; Databases|High|Architecture document for an app; Break a monolith into services; Design review write-up
$game-developer|95000|Game Developer; Gameplay Programmer; Technical Artist|Unity or Unreal or Godot; C# or C++; Blender; Git|Steady|Pong clone; 2D platformer; Puzzle game with levels
$ux-design|100000|UX Designer; UX Researcher; Product Designer|Figma; Miro; Maze; Notion; Accessibility checkers|High|Redesign an app screen; Full case study; Usability test report
$devsecops|140000|DevSecOps Engineer; Cloud Security Engineer; Security Automation Engineer|Docker; Kubernetes; Trivy; SonarQube; Vault|Very high|Secure CI pipeline; Container image scanning; Secrets management demo
$ios|120000|iOS Developer; Mobile Engineer; Swift Developer|Swift; SwiftUI; Xcode; Core Data; TestFlight|High|Habit tracker; Weather app; Notes app
$java|115000|Java Developer; Backend Engineer; Android Developer|Java; Maven or Gradle; Spring Boot; JUnit; IntelliJ|High|Library management app; REST API with Spring Boot; Bank account simulator
$react|110000|React Developer; Frontend Engineer; Full Stack Developer|React; TypeScript; Vite; React Router; Testing Library|Very high|Movie search app; Dashboard with charts; Shopping cart
$nodejs|115000|Node.js Developer; Backend Engineer; Full Stack Developer|Node.js; Express; PostgreSQL or MongoDB; Jest; Docker|High|REST API with auth; Chat app with sockets; CLI tool
$typescript|115000|TypeScript Developer; Frontend Engineer; Full Stack Developer|TypeScript; tsc; ESLint; React or Node.js; Vite|Very high|Typed to-do app; Migrate a JS project; Type-safe API client
$docker|120000|DevOps Engineer; Backend Developer; Platform Engineer|Docker; Docker Compose; Docker Hub; Linux|Very high|Dockerize a web app; Compose with app and database; Publish an image
$kubernetes|135000|Platform Engineer; SRE; DevOps Engineer|kubectl; Helm; Minikube; Prometheus; Docker|High|Deploy an app on Minikube; Autoscaling demo; Helm chart for your app
$aws|130000|Cloud Engineer; Solutions Architect; DevOps Engineer|EC2; S3; Lambda; IAM; CloudFormation or Terraform|Very high|Static site on S3; Serverless API with Lambda; VPC design
$system-design|150000|Senior Software Engineer; Architect; Tech Lead|Diagrams; Load balancers; Caches; Queues; Databases|High|Design a URL shortener; Design a chat system; Design a news feed
$datastructures-and-algorithms|0|Prepares you for software engineering interviews|Python or Java or C++; LeetCode style practice|High|Solve 50 easy problems; Implement core data structures; Mock interview log
$cpp|115000|C++ Developer; Systems Programmer; Game Programmer|C++; CMake; GDB; STL; Visual Studio|Steady|Console game; Memory pool allocator; Simple text editor
"""
PROFILES = {}
for _line in _PROFILE_TEXT.strip().splitlines():
    _k, _base, _roles, _tools, _dem, _ideas = _line[1:].split("|")
    PROFILES[_k] = dict(base=int(_base), roles=[x.strip() for x in _roles.split(";")],
                        tools=[x.strip() for x in _tools.split(";")], demand=_dem,
                        ideas=[tuple(i.strip().split(" - ", 1)) if " - " in i else (i.strip(), "") for i in _ideas.split(";")])

REGIONS = [("United States", 1.0), ("Western Europe", 0.65), ("Gulf (UAE / KSA)", 0.6), ("Egypt", 0.12),
           ("Remote (global)", 0.5)]
LEVELS_MULT = [("Entry", 0.6), ("Mid", 1.0), ("Senior", 1.5)]


def salary_rows(key, region):
    """-> [(level, min, avg, max)] in USD per year (rough estimates), or [] if the path has no own salary."""
    prof = PROFILES.get(key)
    if not prof or not prof["base"]:
        return []
    mult = dict(REGIONS)[region]
    rows = []
    for lvl, m in LEVELS_MULT:
        avg = prof["base"] * mult * m
        rows.append((lvl, round(avg * 0.8, -2), round(avg, -2), round(avg * 1.25, -2)))
    return rows


def search_paths(text):
    text = text.strip().lower()
    return [r for r in ALL_PATHS if text in r["title"].lower() or text in r["slug"]]


def job_links(query):
    from urllib.parse import quote_plus
    q = quote_plus(query)
    return [("LinkedIn", f"https://www.linkedin.com/jobs/search/?keywords={q}"),
            ("Indeed", f"https://www.indeed.com/jobs?q={q}"),
            ("Wuzzuf", f"https://wuzzuf.net/search/jobs/?q={q}")]
