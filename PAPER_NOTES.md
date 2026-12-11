# Paper reading and proposed extension

Read the complete 17-page ACL PDF and its extracted text through EOF. Source: https://aclanthology.org/2024.emnlp-main.850/ . PDF SHA256 dedf16e31309af8307741d3c9c67c8cfa5db647e9431efd257d7450ea74466ae.

Li, Wang, Meng, Chang and Peng, *Control Large Language Models via Divide and Conquer* (EMNLP 2024), study lexical generation failures and iterative repair. Algorithm 1 maintains missing words after generating a new fragment and merging it with existing text. The reported evaluations cover constraint counts, word order, compound words and downstream generation. The limitations include imperfect automatic evaluation, added model calls and possible coherence loss from merging.

Our question is narrower: does satisfaction tracked across intermediate fragments survive in the final text? We will compare fragment bookkeeping against final-text rechecking at the same maximum call budget. This is our operationalization of an underspecified merge boundary; it does not establish an error in the authors' implementation.

Provenance discrepancy: the author bibliography page uses an alternate title and its full-text link resolves to arXiv2511.17561, a different paper. The ACL title, author list and 2024 PDF are authoritative for this project.

Source-reading gaps: extracted text cannot establish the numerical values of every plotted point or heatmap. No figure digitization is claimed. No upstream code or dataset has yet been verified. The paper's position-effect prose and figure discussion warrant caution; we do not reuse that claim as a new finding.

Application to build: a writing-constraint inspector showing initial, patch and merged text, preserved/lost words, separate ledger and final-text verdicts, paired results, and a local text sandbox. The sandbox will verify words only, not factual correctness or prose quality.
