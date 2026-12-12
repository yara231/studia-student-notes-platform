"""Demo data, inserted once when the database is empty.

The point is that nobody sees an empty product: every page already has
realistic content, a review queue, a rejection with a reason, favorites and
unread notifications.
"""
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from config import Config

STUDENT_PASSWORD = "Student@123"
ADMIN_PASSWORD = "Admin@123"

USERS = [
    # name, email, password, role, is_active
    ("Dr. Salma Kamel", "admin@ecu.edu.eg", ADMIN_PASSWORD, "Admin", 1),
    ("Malak Hossam", "malak.hossam@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Sama Mohamed", "sama.mohamed@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Yara Ragab", "yara.ragab@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Hana Diaa Eldeen", "hana.diaa@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Mariam Farid", "mariam.farid@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Omar Khaled", "omar.khaled@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Nour Ibrahim", "nour.ibrahim@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 1),
    ("Kareem Adel", "kareem.adel@student.ecu.edu.eg", STUDENT_PASSWORD, "Student", 0),
]

SUBJECTS = [
    "Software Engineering",
    "Databases",
    "Operating Systems",
    "Computer Networks",
    "Data Structures & Algorithms",
    "Machine Learning",
    "Web Programming",
    "Discrete Mathematics",
    "Cyber Security",
    "Computer Architecture",
]

# Each resource: title, description, type, subject, author, body, status, age
RESOURCES = []

RESOURCES += [
    dict(
        title="SOLID principles in five lines each",
        description="The five object-oriented design principles with a one-line example for each, plus how our own project applies the S in the resource service.",
        type="text_note", subject="Software Engineering", by="sama", days=24,
        note="""S - Single responsibility: one class, one reason to change. In our project StudyResource only validates and changes status; the SQL lives in the repository.

O - Open/closed: add a new resource type by extending, not by editing every if. Our resource_type switch is the first place this matters.

L - Liskov: a Student must be usable anywhere a User is expected. We rely on this in the login flow.

I - Interface segregation: small interfaces. The admin never needs student methods, so the classes are separate.

D - Dependency inversion: controllers talk to services, services talk to repositories. Nobody in the UI layer writes SQL.""",
    ),
    dict(
        title="Sequence diagrams: alt frames and nested numbering",
        description="How to draw the message numbers the doctor expects (1, 1.1, 1.1.1), when to use an alt frame, and where activation bars start and end.",
        type="text_note", subject="Software Engineering", by="yara", days=19,
        note="""Numbering
The first message from the actor is 1. A message sent inside the handling of message 1 is 1.1, and so on. Never restart numbering in the same diagram.

alt frames
Use alt when the flow splits on a condition, for example valid vs invalid input. Each branch gets a guard in square brackets: [valid] and [invalid]. Both branches must end at the same point.

Activation bars
The actor's bar starts at the top of the diagram. Every other bar starts at the arrow that reaches the lifeline and ends when that step is finished, before the return arrow.""",
    ),
    dict(
        title="Layered architecture vs MVC: what goes where",
        description="A short map of the four layers we use in the project (controller, service, repository, model) and why the controller must stay thin.",
        type="text_note", subject="Software Engineering", by="malak", days=12,
        note="""Controller: reads the request, calls one service method, chooses a template or a redirect. No business rules, no SQL.

Service: the use case. Validates input, decides what happens, calls repositories.

Repository: SQL only, one table family per repository, always parameterised.

Model: the domain object. It knows its own rules (a title of 100 characters, a rejection needs a reason) but not the database.

If a rule lives in a template, it is not a rule, it is a suggestion. Put it in the model.""",
    ),
    dict(
        title="Writing an SRS that survives review",
        description="The IEEE 830 section order we used, plus the three habits that got our first draft rejected: vague verbs, missing traceability, and requirements that describe the UI.",
        type="text_note", subject="Software Engineering", by="malak", days=9,
        note="""Order: purpose, scope, overall description, external interfaces, system features, non-functional requirements, use cases, data dictionary, class design, discussion.

Habit 1: start every functional requirement with "The system shall" and one verb. "The system shall allow administrators to approve a submitted resource" is testable. "The admin handles content" is not.

Habit 2: give every requirement an ID (FR1, NFR7) and trace it to a user requirement and a user story. When the doctor asks "where is this implemented?" you answer with the ID.

Habit 3: describe what the system does, not which button is where. Screen details belong in the interface section.""",
    ),
]

RESOURCES += [
    dict(
        title="Normalisation from 1NF to 3NF with one worked example",
        description="Starts from a messy Students-Courses sheet and normalises it step by step until it is in third normal form, with the reason for every split.",
        type="text_note", subject="Databases", by="hana", days=27,
        note="""Start: one table (student_id, student_name, course_id, course_name, instructor, instructor_office, grade).

1NF - remove repeating groups
A student takes several courses. One row per (student, course) pair, and every cell holds a single value.

2NF - remove partial dependencies
student_name depends only on student_id, course_name and instructor only on course_id. Split into Students(student_id, student_name), Courses(course_id, course_name, instructor), Enrollments(student_id, course_id, grade).

3NF - remove transitive dependencies
instructor_office depends on instructor, not on the course. Split Instructors(instructor, office) and keep instructor as a foreign key in Courses.

Test: every non-key attribute depends on the key, the whole key, and nothing but the key.""",
    ),
    dict(
        title="ACID in one page, with what breaks without each letter",
        description="Atomicity, consistency, isolation and durability explained through a bank transfer, plus which isolation problem each level allows.",
        type="text_note", subject="Databases", by="omar", days=17,
        note="""Atomicity: the transfer either takes 100 from A and gives it to B, or nothing happens. Without it a crash between the two updates loses money.

Consistency: the sum of both balances is unchanged before and after. Constraints enforce this.

Isolation: another transaction never sees the half-finished state. Read uncommitted allows dirty reads; read committed stops them; repeatable read stops non-repeatable reads; serialisable stops phantoms too.

Durability: once committed, the change survives a power cut. This is what the write-ahead log is for.

Exam trap: a transaction can be atomic and still not isolated. They are different promises.""",
    ),
    dict(
        title="Why an index makes this query 40x faster",
        description="Walkthrough of a slow search on a 100k row table, the query plan before and after adding an index, and the case where the index is ignored.",
        type="text_note", subject="Databases", by="mariam", days=14,
        note="""Query: SELECT * FROM study_resources WHERE status = 'approved' AND subject_id = 7;

Before: SCAN study_resources. 100,000 rows read, 640 ms.

Add: CREATE INDEX ix_status_subject ON study_resources (status, subject_id);
After: SEARCH study_resources USING INDEX ix_status_subject (status=? AND subject_id=?). 12 rows read, 15 ms.

Why the column order matters: the index is sorted by status first, so an equality on status can use it. Reverse the order and a query filtering only on status cannot.

When it is ignored: if you wrap the column in a function (WHERE lower(title) = ...) the index on title is useless unless you index the expression.""",
    ),
    dict(
        title="SQLite joins, visualised",
        description="A one-page visual reference for inner, left, right and full joins with the row counts each one returns on two small tables.",
        type="link", subject="Databases", by="nour", days=11,
        link="https://en.wikipedia.org/wiki/Join_(SQL)",
    ),
    dict(
        title="Transactions and locking: the exam questions that repeat",
        description="Six past-exam questions on schedules, two-phase locking and deadlock, each with the answer in three lines.",
        type="text_note", subject="Databases", by="sama", days=6,
        note="""Q: Is this schedule serialisable?
Draw the precedence graph: an edge from T1 to T2 whenever T1 reads or writes before T2 touches the same item and one of them is a write. If the graph has no cycle, the schedule is conflict serialisable.

Q: What is two-phase locking?
A transaction acquires all its locks before releasing any (growing phase, then shrinking phase). It guarantees conflict serialisability but can deadlock.

Q: How do you detect deadlock?
Build a wait-for graph; a cycle is a deadlock. Resolve by aborting the youngest transaction.""",
    ),
]

RESOURCES += [
    dict(
        title="CPU scheduling: four algorithms worked on the same process table",
        description="FCFS, SJF, Round Robin and priority scheduling computed on one table of five processes, with waiting and turnaround times in a comparison table at the end.",
        type="text_note", subject="Operating Systems", by="nour", days=22,
        note="""Processes: P1 burst 8, P2 burst 4, P3 burst 9, P4 burst 5, all arriving at time 0. Quantum for RR = 3.

FCFS: P1 waits 0, P2 waits 8, P3 waits 12, P4 waits 21. Average waiting 10.25.
SJF: order P2, P4, P1, P3. Waits 0, 4, 9, 17. Average 7.5. Provably the minimum for a fixed batch.
RR: each process gets 3 units in turn; P3 finishes last. Average waiting is higher than SJF but the maximum wait is bounded, which is what interactive systems need.
Priority: identical arithmetic to SJF, only the key changes. Starvation is the risk, so ageing is added.

Remember: turnaround = completion - arrival, waiting = turnaround - burst.""",
    ),
    dict(
        title="Deadlock: the four conditions and how each algorithm breaks one",
        description="Mutual exclusion, hold and wait, no preemption, circular wait, then prevention, avoidance (banker's), detection and recovery compared.",
        type="text_note", subject="Operating Systems", by="sama", days=16,
        note="""The four necessary conditions: mutual exclusion, hold and wait, no preemption, circular wait. All four must hold for a deadlock, so breaking any one prevents it.

Prevention: request all resources at once (breaks hold and wait), or impose an ordering on resource types (breaks circular wait).

Avoidance: the banker's algorithm only grants a request if the system stays in a safe state, i.e. there is an order in which every process can still finish.

Detection and recovery: build the resource allocation graph, find a cycle, then kill a victim or roll it back.

Exams love the difference between avoidance (never enters an unsafe state) and detection (lets it happen, then cleans up).""",
    ),
]

RESOURCES += [
    dict(
        title="Virtual memory and page replacement, with a Belady example",
        description="Page tables, TLB, thrashing, and a reference string run through FIFO, LRU and Optimal side by side so the difference in page faults is visible.",
        type="text_note", subject="Operating Systems", by="mariam", days=8,
        note="""Reference string: 7 0 1 2 0 3 0 4 2 3 with 3 frames.

FIFO gives 9 faults and can suffer Belady's anomaly (more frames, more faults).
LRU gives 8 faults: evict the page whose last use is furthest in the past.
Optimal gives 7 faults: evict the page used furthest in the future. It needs the future, so it is only a benchmark.

TLB: every access checks the TLB first. A hit costs one cycle, a miss costs the page-table walk. That is why locality of reference matters more than the replacement policy in practice.""",
    ),
    dict(
        title="Process vs thread: the answer template that fits any exam",
        description="A four-row comparison (memory, communication, creation cost, failure impact) plus one sentence of context that earns the extra mark.",
        type="text_note", subject="Operating Systems", by="malak", days=5,
        note="""Memory: a process has its own address space; threads of a process share code, data and open files, and keep only their own stack and registers.

Communication: processes need IPC (pipes, shared memory, sockets); threads share memory directly, which is faster but needs synchronisation.

Cost: creating a process means a new page table and address space; a thread is a stack and a register set. Context switching between threads is cheaper.

Failure: one crashing process cannot corrupt another; one crashing thread can take the whole process with it.

Context sentence: use processes for isolation between unrelated tasks, threads for concurrency inside one task.""",
    ),
]

RESOURCES += [
    dict(
        title="OSI vs TCP/IP: the comparison table I actually memorised",
        description="Seven layers next to four, with the protocol, the device and the one sentence that explains what the layer is for.",
        type="text_note", subject="Computer Networks", by="yara", days=18,
        note="""Physical - bits on the wire - hub. How a 1 becomes a voltage.
Data link - frames, MAC addresses - switch. Delivery on one local network.
Network - packets, IP addresses - router. Delivery across networks.
Transport - segments, ports - TCP/UDP. Which program, and with what guarantees.
Session, presentation, application - in TCP/IP these collapse into one application layer.

TCP/IP merges the top three OSI layers, because encryption and formatting are handled by the application itself. The four layers are: network access, internet, transport, application.

Exam phrasing that scores: "OSI is a reference model, TCP/IP is the implementation that the internet actually uses.\"""",
    ),
    dict(
        title="Subnetting drills with /26 and /27",
        description="Eight practice networks with the host range, broadcast address and usable hosts worked out, plus the shortcut for finding the block size.",
        type="text_note", subject="Computer Networks", by="hana", days=13,
        note="""Shortcut: block size = 256 - the interesting octet of the mask. /26 = 255.255.255.192, so the block size is 64. Subnets start at 0, 64, 128, 192.

192.168.10.0/26 -> hosts .1 to .62, broadcast .63, 62 usable.
192.168.10.64/26 -> hosts .65 to .126, broadcast .127.
/27 gives a block size of 32: 0, 32, 64, 96... with 30 usable hosts each.

Usable hosts = 2^(host bits) - 2. The two removed addresses are the network address and the broadcast address.

Trap: the gateway can be any usable address in the subnet, not necessarily the first one.""",
    ),
    dict(
        title="TCP three-way handshake, drawn",
        description="SYN, SYN-ACK, ACK with the sequence numbers labelled, plus what happens on the close and why the handshake needs three messages and not two.",
        type="link", subject="Computer Networks", by="omar", days=4,
        link="https://developer.mozilla.org/en-US/docs/Glossary/TCP",
    ),
]

RESOURCES += [
    dict(
        title="Big-O for the structures we actually use",
        description="One table: array, linked list, hash table, balanced tree, heap, with average and worst case for access, search, insert and delete.",
        type="text_note", subject="Data Structures & Algorithms", by="omar", days=20,
        note="""Array: access O(1), search O(n), insert/delete O(n) because everything shifts.
Linked list: access O(n), search O(n), insert/delete O(1) once you hold the node.
Hash table: average O(1) for everything, worst O(n) when every key collides.
Balanced BST: O(log n) for everything, and it keeps the order, which the hash table does not.
Heap: find min O(1), insert O(log n), extract min O(log n). Perfect for a priority queue, useless for search.

Rule of thumb for the exam: state the case. "O(1) average, O(n) worst" is a better answer than "O(1)".""",
    ),
    dict(
        title="BFS vs DFS: when the answer is a shortest path and when it is not",
        description="Side-by-side trace on the same graph, the queue versus stack difference, and the three problems where choosing wrong changes the answer.",
        type="text_note", subject="Data Structures & Algorithms", by="mariam", days=10,
        note="""BFS uses a queue, visits level by level, and on an unweighted graph the first time you reach a node is the shortest path to it.

DFS uses a stack (or recursion), goes deep first, and gives you a topological order or a cycle detection almost for free. It does not give shortest paths.

Where it matters: unweighted shortest path (BFS), maze with equal step costs (BFS), connected components or topological sort (DFS), and any graph with weights (neither: use Dijkstra).

Complexity is the same for both: O(V + E) with an adjacency list, O(V^2) with a matrix.""",
    ),
]

RESOURCES += [
    dict(
        title="Six dynamic programming problems that repeat every year",
        description="Knapsack, LCS, edit distance, coin change, LIS and matrix chain: the state, the transition and the base case for each, written as three lines.",
        type="text_note", subject="Data Structures & Algorithms", by="nour", days=7,
        note="""For each one, write three lines before coding: state, transition, base case.

0/1 Knapsack: dp[i][w] = best value using the first i items with capacity w. Transition max(skip, take). Base 0 when i = 0 or w = 0.

Longest common subsequence: dp[i][j] over prefixes; equal characters extend the diagonal, otherwise the max of the two neighbours.

Edit distance: same shape plus one for insert, delete or replace. Coin change: dp[amount] = min coins, dp[0] = 0, rest infinity.

LIS: dp[i] = longest ending at i, O(n^2), or patience sorting in O(n log n). Matrix chain: dp[i][j] over every split point k.

If you can state these six, you can answer any DP question on the sheet.""",
    ),
    dict(
        title="Sorting algorithms, animated",
        description="Visualgo's sorting page: step through bubble, insertion, selection, merge, quick and heap sort on the same array and compare the number of comparisons.",
        type="link", subject="Data Structures & Algorithms", by="yara", days=3,
        link="https://visualgo.net/en/sorting",
    ),
]

RESOURCES += [
    dict(
        title="Bias-variance, explained the way the doctor asked it",
        description="What high bias looks like on the training curve, what high variance looks like on the validation curve, and the three fixes for each.",
        type="text_note", subject="Machine Learning", by="sama", days=23,
        note="""High bias (underfitting): training error is high and validation error is almost the same. The model is too simple.
Fixes: more features, a more flexible model, less regularisation, train longer.

High variance (overfitting): training error is low, validation error is much higher. The model memorised the training set.
Fixes: more data, stronger regularisation, fewer features, early stopping, simpler model.

The gap between the two curves is the variance. Their height is the bias. The exam question usually shows both curves and asks which side of the trade-off you are on.""",
    ),
    dict(
        title="Confusion matrix to precision and recall, with one worked example",
        description="A 100-sample binary classifier worked all the way from the matrix to F1, plus the sentence that explains which metric the doctor's scenario actually cares about.",
        type="text_note", subject="Machine Learning", by="malak", days=15,
        note="""Matrix: TP = 40, FP = 10, FN = 20, TN = 30.

Accuracy = (40 + 30) / 100 = 0.70.
Precision = TP / (TP + FP) = 40 / 50 = 0.80. Of everything we flagged, 80% was right.
Recall = TP / (TP + FN) = 40 / 60 = 0.67. Of everything we should have found, we found 67%.
F1 = 2PR / (P + R) = 0.727.

Which one matters: for a spam filter, precision (never lose a real email). For a cancer screening test, recall (never miss a case).

The trap: with 90 negatives and 10 positives, a model that always says "negative" scores 0.90 accuracy and zero recall.""",
    ),
]

RESOURCES += [
    dict(
        title="Gradient descent, step by step on one variable",
        description="The update rule, a worked iteration on f(x) = x^2 with a learning rate of 0.1, and the two failure modes: too large and too small a step.",
        type="text_note", subject="Machine Learning", by="yara", days=6,
        note="""Rule: x_new = x - alpha * f'(x).

f(x) = x^2, so f'(x) = 2x. Start at x = 4, alpha = 0.1.
x1 = 4 - 0.1 * 8 = 3.2
x2 = 3.2 - 0.1 * 6.4 = 2.56
x3 = 2.048 ... it keeps shrinking towards the minimum at 0.

Alpha too large: the steps overshoot and the value diverges. Alpha too small: it converges, but you run out of epochs first.

Stochastic gradient descent does the same update on one sample at a time, which is noisier but far cheaper per step.""",
    ),
    dict(
        title="Scikit-learn's official algorithm cheat sheet",
        description="The flowchart that answers 'which estimator should I try for this problem', from the maintainers themselves.",
        type="link", subject="Machine Learning", by="nour", days=2,
        link="https://scikit-learn.org/stable/tutorial/machine_learning_map.html",
    ),
]

RESOURCES += [
    dict(
        title="Flexbox vs Grid: which one for this layout",
        description="One rule to choose between them, the three flexbox properties that solve 90% of cases, and a card grid written in eight lines of CSS.",
        type="text_note", subject="Web Programming", by="hana", days=21,
        note="""Choose Grid when you know the shape of the layout in two dimensions (a page, a dashboard, a card grid). Choose Flexbox when the content decides the size and you only care about one axis (a navbar, a row of tags, a form field with a button).

Flexbox essentials: display flex, gap for spacing instead of margins, align-items for the cross axis, justify-content for the main axis, flex-wrap for small screens.

Card grid in eight lines:
.grid { display: grid; gap: 20px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }

auto-fill plus minmax is the whole responsive card layout. No media queries needed until the cards get too narrow to read.""",
    ),
    dict(
        title="HTTP status codes you must recognise on sight",
        description="MDN's reference for the status codes, grouped by what the client should do next.",
        type="link", subject="Web Programming", by="omar", days=5,
        link="https://developer.mozilla.org/en-US/docs/Web/HTTP/Status",
    ),
    dict(
        title="The Flask request lifecycle in ten lines",
        description="What happens between typing a URL and seeing HTML: routing, before_request, the view, the response, and where sessions and templates fit.",
        type="text_note", subject="Web Programming", by="mariam", days=1,
        note="""1. The server receives the request and Flask creates a request context.
2. The URL is matched against the route map. No match gives a 404.
3. Every before_request function runs in registration order. This is where the signed-in user is loaded and the CSRF token is checked.
4. The view function runs, calls a service, and returns a string, a template render, or a redirect.
5. after_request functions run, then the response goes back and the context is torn down.

The session is a signed cookie: Flask reads it before the view and writes it back with the response. Nothing secret belongs in it.""",
    ),
]

RESOURCES += [
    dict(
        title="Truth tables and the five equivalences worth memorising",
        description="De Morgan, distribution, implication, contrapositive and double negation, each proved with a truth table in four rows.",
        type="text_note", subject="Discrete Mathematics", by="nour", days=16,
        note="""De Morgan: not (p and q) = (not p) or (not q). And the mirror image for or.
Implication: p -> q = (not p) or q. This single line answers half the simplification questions.
Contrapositive: p -> q = (not q) -> (not p). The converse is NOT equivalent, which is the classic trap.
Distribution: p and (q or r) = (p and q) or (p and r).
Double negation: not not p = p.

Method that never fails: build the truth table with one column per sub-expression, left to right. Four rows for two variables, eight for three.""",
    ),
    dict(
        title="Graph theory definitions for the midterm",
        description="Simple, connected, complete, bipartite, planar, tree: the definitions as one line each, plus the two theorems the doctor always asks for.",
        type="text_note", subject="Discrete Mathematics", by="mariam", days=12,
        note="""Simple: no loops, no multiple edges. Connected: a path between every pair of vertices. Complete (Kn): every pair joined, with n(n-1)/2 edges.

Bipartite: the vertices split into two sets with edges only between them. A graph is bipartite if and only if it has no odd cycle.

Tree: connected and acyclic. A tree on n vertices has exactly n-1 edges.

Handshaking lemma: the sum of all degrees is twice the number of edges, so the number of odd-degree vertices is even.

Euler: a connected graph has an Euler circuit if and only if every vertex has even degree.""",
    ),
]

RESOURCES += [
    dict(
        title="How parameterised queries stop SQL injection",
        description="The same login query written three ways: string concatenation, a broken escape attempt, and a parameterised statement, with the injection payload and what the database sees.",
        type="text_note", subject="Cyber Security", by="sama", days=19,
        note="""Vulnerable: "SELECT * FROM users WHERE email = '" + email + "'". Submit ' OR 1=1 -- and the WHERE clause becomes always true.

Broken fix: escaping quotes by hand. It misses numeric contexts, LIKE wildcards and every database quirk.

The fix: a parameterised statement. The SQL text is compiled first and the value is sent separately, so the database never parses the input as SQL. Submit ' OR 1=1 -- and it searches for a user whose email is literally that string, finds nobody, and returns zero rows.

The rule: input is data, never code. The same applies to LIKE patterns, where % and _ must be escaped too.""",
    ),
    dict(
        title="OWASP Top 10 at a glance",
        description="The official list: broken access control, cryptographic failures, injection, insecure design, misconfiguration and the rest, one page each.",
        type="link", subject="Cyber Security", by="nour", days=9,
        link="https://owasp.org/www-project-top-ten/",
    ),
    dict(
        title="Cache memory: direct mapped vs set associative",
        description="Address breakdown into tag, index and offset for both designs, a hit/miss trace on a small example, and the sentence that explains the trade-off.",
        type="text_note", subject="Computer Architecture", by="yara", days=14,
        note="""Direct mapped: each block has exactly one place to live. Address = tag | index | offset. Cheap and fast, but two blocks that map to the same line evict each other constantly.

Set associative (n-way): each block can live in one of n lines in its set. Address = tag | set | offset. Fewer conflict misses, slightly more logic to search the ways.

Fully associative: one set, any line. The best hit rate, the most expensive comparison.

Trace, 8-line direct mapped cache: addresses 0, 8, 0, 8 all map to line 0, so every access misses. The same trace in a 2-way cache hits after the first two.

Trade-off sentence: associativity buys hit rate with access time and complexity.""",
    ),
]

# Waiting for review when the professor opens the site.
RESOURCES += [
    dict(
        title="Database exam 2024, solved with my own notes", status="pending",
        description="Every question from the 2024 database final, with the answer I wrote in the exam and the correction the doctor gave in the revision session.",
        type="text_note", subject="Databases", by="omar", days=2,
        note="""Q1 (normalisation): I normalised to 2NF and stopped. Correction: the instructor office was still transitively dependent on the course, so 3NF was required. Full marks need the split.

Q2 (indexes): I said the index speeds up every query. Correction: only the queries that filter or sort on the indexed columns.

Q3 (transactions): wrote the schedule as serialisable without drawing the precedence graph. Correction: always draw the graph, it is worth two marks on its own.

Q4 (SQL): the join was right, the GROUP BY was missing a column.

Q5 (ERD): the weak entity needed the double rectangle and the identifying relationship.""",
    ),
    dict(
        title="Networks lecture 9: transport layer summary", status="pending",
        description="My notes from lecture 9, typed up: ports, UDP vs TCP, flow control and the congestion window, with the diagrams redrawn.",
        type="text_note", subject="Computer Networks", by="hana", days=1,
        note="""Ports: 0-1023 well known, 1024-49151 registered, above that ephemeral. A socket is the pair (IP, port).

UDP: no connection, no ordering, no retransmission, 8-byte header. Used by DNS, streaming, games.

TCP: connection oriented, ordered, reliable, 20-byte header, flow control with the receive window, congestion control with slow start, congestion avoidance, fast recovery.

Flow control protects the receiver; congestion control protects the network. Different problems, different windows.

The lecture ended with the throughput formula and a warning that the exam will ask for the window size at which throughput saturates.""",
    ),
]

RESOURCES += [
    dict(
        title="SQL joins cheat sheet v2", status="pending",
        description="Every join type with the row count it returns on two sample tables, plus the three mistakes I made on the sheet last week.",
        type="text_note", subject="Databases", by="malak", days=0,
        note="""INNER JOIN: only matching rows on both sides.
LEFT JOIN: every row of the left table, NULLs where the right has no match.
RIGHT JOIN: the mirror image. In SQLite, rewrite it as a LEFT JOIN, it is easier to read.
FULL OUTER JOIN: everything from both sides. SQLite does not support it directly; use a UNION of two left joins.
CROSS JOIN: every combination. The row count is the product, and it is usually a bug when it appears by accident.

Mistake 1: putting the filter in WHERE instead of ON turns a LEFT JOIN into an INNER JOIN.
Mistake 2: joining on a nullable column and losing rows silently.
Mistake 3: forgetting that COUNT(*) counts NULL rows and COUNT(column) does not.""",
    ),
    dict(
        title="OS final cheat sheet", status="pending",
        description="Two pages: scheduling formulas, the four deadlock conditions, page replacement tables and the syscall list the doctor said would appear.",
        type="text_note", subject="Operating Systems", by="nour", days=1,
        note="""Scheduling: waiting = turnaround - burst. Average waiting is the usual exam answer, so show the per-process table first.

Deadlock: mutual exclusion, hold and wait, no preemption, circular wait. Break one, prevent it all.

Paging: faults depend on the reference string. FIFO can show Belady's anomaly; LRU cannot. Optimal is the benchmark only.

Processes: fork returns 0 in the child and the child pid in the parent. exec replaces the image but keeps the pid. wait blocks until a child exits.

Syscalls to know: fork, exec, wait, exit, open, read, write, close, mmap.""",
    ),
    dict(
        title="Free textbook PDF collection, 30 books", status="pending",
        description="A folder with 30 computer science books as PDFs, everything from CLRS to the Dragon Book.",
        type="link", subject="Software Engineering", by="kareem", days=1,
        link="https://drive.example.com/folders/30-cs-books",
    ),
]

# Already reviewed and rejected, with the reason the student saw.
RESOURCES += [
    dict(
        title="Exam answers for sale, 2023 and 2024",
        description="Message me on WhatsApp for the full answers of last year's finals, 50 EGP per subject.",
        type="text_note", subject="Software Engineering", by="kareem", days=8,
        status="rejected",
        reason="This offers to sell exam answers, which is academic dishonesty and is not allowed on the platform. Please share study material you wrote yourself instead.",
        note="""Full answers for the 2023 and 2024 finals for every subject.

Price: 50 EGP per subject, 200 EGP for the whole semester.

Send a message to the number in my profile and I will send the PDF within an hour.""",
    ),
    dict(
        title="ML midterm summary, half done",
        description="My summary of the machine learning midterm chapters, roughly the first half of the material.",
        type="text_note", subject="Machine Learning", by="malak", days=6,
        status="rejected",
        reason="This overlaps almost completely with the approved note 'Confusion matrix to precision and recall', and it stops halfway through the second topic. Please extend it with your own worked example and resubmit.",
        note="""Chapter 1: what machine learning is, supervised vs unsupervised, the train/test split.

Chapter 2: linear regression, the cost function, gradient descent. I have not written the part about regularisation yet.

Chapter 3: classification. I only wrote the definition of the confusion matrix so far.""",
    ),
]

FAVORITES = {
    "malak": [
        "SOLID principles in five lines each",
        "Big-O for the structures we actually use",
        "BFS vs DFS: when the answer is a shortest path and when it is not",
        "Process vs thread: the answer template that fits any exam",
    ],
    "sama": [
        "Normalisation from 1NF to 3NF with one worked example",
        "Deadlock: the four conditions and how each algorithm breaks one",
        "Confusion matrix to precision and recall, with one worked example",
    ],
    "yara": [
        "Sequence diagrams: alt frames and nested numbering",
        "OSI vs TCP/IP: the comparison table I actually memorised",
    ],
    "hana": [
        "Flexbox vs Grid: which one for this layout",
        "Subnetting drills with /26 and /27",
    ],
}


def seed_database(conn):
    now = datetime.now()

    def ts(days=0, hours=0):
        return (now - timedelta(days=days, hours=hours)).strftime("%Y-%m-%d %H:%M:%S")

    def hashed(password):
        return generate_password_hash(password, method=Config.PASSWORD_HASH_METHOD)

    user_ids = {}
    for name, email, password, role, active in USERS:
        key = email.split("@")[0].split(".")[0]
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, role, is_active, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, hashed(password), role, active, ts(90)),
        )
        user_ids[key] = cur.lastrowid

    subject_ids = {}
    for name in SUBJECTS:
        cur = conn.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
        subject_ids[name] = cur.lastrowid

    admin_id = user_ids["admin"]
    resource_ids = {}

    for item in RESOURCES:
        status = item.get("status", "approved")
        reviewed = status in ("approved", "rejected")
        age = item.get("days", 3)
        cur = conn.execute(
            "INSERT INTO study_resources (title, description, resource_type, content, url,"
            " status, rejection_reason, submitted_at, reviewed_at, submitted_by,"
            " reviewed_by, subject_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                item["title"],
                item["description"],
                item["type"],
                item.get("note"),
                item.get("link"),
                status,
                item.get("reason"),
                ts(age),
                ts(max(age - 1, 0)) if reviewed else None,
                user_ids[item["by"]],
                admin_id if reviewed else None,
                subject_ids[item["subject"]],
            ),
        )
        resource_ids[item["title"]] = cur.lastrowid

        if reviewed:
            if status == "approved":
                message = 'Your resource "%s" was approved and is now visible to all students.' % item["title"]
            else:
                message = 'Your resource "%s" was rejected. Reason: %s' % (item["title"], item["reason"])
            conn.execute(
                "INSERT INTO notifications (user_id, resource_id, message, is_read, created_at)"
                " VALUES (?, ?, ?, 1, ?)",
                (user_ids[item["by"]], cur.lastrowid, message[:500], ts(max(age - 1, 0))),
            )

    for key, titles in FAVORITES.items():
        for offset, title in enumerate(titles):
            conn.execute(
                "INSERT OR IGNORE INTO favorites (user_id, resource_id, added_at) VALUES (?, ?, ?)",
                (user_ids[key], resource_ids[title], ts(offset + 1, hours=2)),
            )

    # The demo student starts with two unread notifications: one approval and
    # one rejection with a reason.
    conn.execute(
        "UPDATE notifications SET is_read = 0 WHERE notification_id IN ("
        "SELECT notification_id FROM notifications WHERE user_id = ?"
        " ORDER BY created_at DESC LIMIT 2)",
        (user_ids["malak"],),
    )
