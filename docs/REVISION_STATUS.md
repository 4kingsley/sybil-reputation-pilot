# Version 2 revision status

**Paper:** *Measuring Reputation Inflation and False Positives with Graph-Based Sybil Detection*
**Scope:** focused synthetic, off-chain course simulation. The results do not establish effectiveness on real platforms or blockchain security.

## Addressed in the working Version 2

- Replaced the title with the registered course title and aligned the abstract, research question, and conclusion around inflation reduction and honest-account FPR. Precision and recall are supporting measures.
- Identified the 30% reduction and 5% FPR limits as course-project criteria, not general standards.
- Explained ordinary mean ratings as the no-screening baseline and applied the same network's frozen flag set to paired attacked and clean records.
- Reported the original and harder synthetic conditions side by side, with means, 95% Student-t intervals, and counts meeting both criteria.
- Explained the distinction between the fraction of honest accounts flagged (FPR) and the fraction of all flags that were honest.
- Replaced the non-converged custom 100-step estimator with a converged scikit-learn LBFGS model for Version 2. The independent comparison used the same training, validation, and test splits and documents meaningful differences.
- Independently recalculated the paired outcome for seed 24 at 5% attacker share from archived event records. It exactly matches the saved result. Targets with no remaining ratings receive score zero; none in this network had zero before or after filtering.
- Updated the Zotero-compatible RIS export, selected-literature table, search log, scripts, summaries, figures, and paper draft.

## Still required before sending Version 2

1. **Student's university database searches:** Public indexed scholarly searches are documented in search_log.md. Direct searches in subscription databases were not completed. Use university access to search relevant databases and record the actual search date, exact query, screening counts, and kept studies in `search_log.md`.
2. **Read and verify sources:** Open and read the papers used in the literature review and check their details against publisher or conference records. Import the verified RIS records into the student's Zotero collection. An RIS export alone is not proof of reading or a complete manager library.
3. **Check the paper file:** Confirm the Word draft opens and that tables, figures, citations, affiliation, and UDC display correctly. UDC 004.056 is a provisional information-security classification; ask the instructor or library if the course requires an officially assigned code.
4. **Public repository:** The V2 paper is included at `paper/Stage5_Okeke_v2.docx` with a permanent link to the code and results commit.
5. **Email submission:** Attach the Version 2 `.docx`, include the updated repository link, and attach/export the reference-manager library as requested by the lecturer. Do not mark the sheet as sent until the email is actually sent.

The requested deadline in the lecturer's message is **25 December 2026**.
