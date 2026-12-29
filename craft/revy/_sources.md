# revy: where the knowledge comes from
All open in a browser without login, December 2026. Chapters read as text; sample programs only in part.

1. **Engineering Practices: Code Review**, Google. https://google.github.io/eng-practices/ (text: https://github.com/google/eng-practices). CC BY 3.0.
   Read: all 13 pages. Good for: order of reading, size, how to write remarks, pushback, emergencies. Unread: nothing.
2. **Software Engineering at Google**, Winters, Manshreck, Wright (editors), O'Reilly 2020. https://abseil.io/resources/swe-book . CC BY-NC-ND 4.0: cite, copy no text.
   Read: 8 Style Guides, 9 Code Review, 10 Documentation, 11 Testing Overview, 12 Unit Testing, 13 Test Doubles, 14 Larger Testing. Good for: kinds of change, tests that last, stand-ins, rules that earn their place.
   Not downloaded, worth reading later from the link: 15 Deprecation (taking old commands out), 20 Static Analysis (before lint grows), 22 Large-Scale Changes (one change over all scripts). Rest: company and servers.
3. **The Debugging Book**, Andreas Zeller, CISPA. https://www.debuggingbook.org . CC BY-NC-SA 4.0, code MIT.
   Read: Introduction to Debugging, Asserting Expectations, Isolating Failure-Inducing Changes, Tracking Bugs, Reducing Failure-Inducing Inputs, Where the Bugs are, Statistical Debugging, performance part. Good for: proof of a cause, small inputs, bisect, the bug report survey (Bettenburg and others, 2008, told in Tracking Bugs).
   Unread: tracers, slicers, automatic repair, class diagrams (tool building). Third pass: Mining Function Specifications (first half: types and limits taken from good runs show what a bad run breaks), Repairer (beginning: a repair that only makes the failing input pass is none).
4. **The Fuzzing Book**, Zeller, Gopinath, Böhme, Fraser, Holler. https://www.fuzzingbook.org . CC BY-NC-SA 4.0, code MIT.
   Read: Mutation Analysis, Code Coverage, Introduction to Software Testing. Good for: is a test worth anything. Later: Mutation-Based Fuzzing, to feed broken edit.json and shot files to the readers of these files. Rest too heavy for our scripts.
5. **Federal Plain Language Guidelines**, PLAIN, US government. https://github.com/GSA/plainlanguage.gov . CC0.
   Read: the whole guide. Good for: instructions, conditions, tables, retelling test. Unread: nothing of use.
6. **Secure Coding Guide for Python**, OpenSSF. https://best.openssf.org/Secure-Coding-Guide-for-Python/ . CC BY 4.0, code MIT.
   Read: the text of all rules in parts 01 to 09, introduction to threads. Good for: silent Python, paths, archives, rights. Each rule has a bad and a good small program: open them when a rule is in doubt.
7. **Code Review Guide 2.0**, OWASP, 2017. https://owasp.org/www-project-code-review-guide/ (PDF there, 220 pages). CC BY-SA 4.0.
   Read: 5 and 6 (method, risk, threat model, metrics), input validation, function level access, known weak components, logging, error handling, race conditions, attack surface, checklist. Skipped: web logins, databases, browsers, .NET, Java, C. Third pass: cross-site request forgery: any open web page can send orders to a page on this PC; what helps is a key in the page itself, not "POST only". `dash.py` has such a key and checks the host.
8. **Site Reliability Engineering**, Beyer, Jones, Petoff, Murphy (editors), Google and O'Reilly 2016. https://sre.google/sre-book/table-of-contents/ . CC BY-NC-ND 4.0: cite, copy no text. Shared with kitty.
   Read here: 7 Automation, 13 Emergency Response, 26 Data Integrity. Good for: deleting, recovery.
9. **Best practices for peer code review**, SmartBear, toolmaker's page on a review study at Cisco. https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/ . All rights reserved. Read: the page. Good for: length of a sitting, lists. An advert too: take its numbers as advice.

Not opened: "Expectations, Outcomes, and Challenges of Modern Code Review", Bacchelli and Bird, ICSE 2013 (what reviews at Microsoft really find). Worth a try later.
Open but no use for Python on Windows: SEI CERT standards for C and Java.
Our own best source: the kit's review record, 59 entries, 45 with faults; its patterns stand in `revy/bad-inputs` and `revy/bypass`. Read it again after each 50 new reviews.
