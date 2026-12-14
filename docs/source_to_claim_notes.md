# Source-to-claim notes

These notes map sources to claims in the draft. They are not a substitute for the student's own reading. The instructor's earlier feedback asks students to open/read sources and keep them in a reference manager; confirm that step before saying it is complete.

| Source | Claim/design decision supported in the draft | How it differs from this pilot |
|---|---|---|
| Douceur [1] | Pseudonymous multiple identities undermine one-identity/one-vote assumptions without trusted authority or strong resource assumptions. | The pilot assumes simulated attacker labels; it does not solve identity or prove personhood. |
| Yu et al. [2, 3] | Social-graph Sybil defenses use trust graph structure, with assumptions about scarce trust edges and graph mixing. | The pilot has directed ratings, not human-established undirected trust edges, and tests no SybilGuard/SybilLimit algorithm. |
| Hoffman et al. [4] | Reputation systems have multiple attack surfaces and defenses; rating manipulation should be distinguished from identity resistance. | The pilot focuses on positive rating manipulation under a specific generator. |
| Alvisi et al. [5] | Social-network Sybil defenses depend on graph structure and assumptions; a graph defense is not automatically portable across graphs. | The pilot uses a small synthetic directed rating graph, not a social trust network. |
| Kamvar et al. [6] | EigenTrust aggregates local trust through global transitive weighting in P2P systems and studies malicious collectives. | The pilot is a simple arithmetic-mean reputation baseline and does not implement distributed aggregation. |
| Hasan et al. [7] | Blockchain reputation designs have joint privacy, security, and trust-model considerations. | The pilot stores no ledger data and makes no privacy-preserving computation claim. |
| Platt & McBurney [8] | Their review surveys blockchain consensus mechanisms and Sybil resistance; reputation approaches do not automatically give strong permissionless resistance. | The pilot does not evaluate consensus or permissionless participation. |
| Almasoud et al. [9] | Systematic review of smart-contract-based blockchain reputation design and limitations. | No smart contract is implemented here. |
| Zheng et al. [10] | Elite Sybil attacks can use established accounts and realistic, dispersed reviews, making simple campaign signatures less dependable. | The pilot's hand-coded attackers are more constrained and do not reproduce that real review dataset. |
| Cárdenas-Haro et al. [11] | Machine-learning methods have been evaluated for Sybil detection using online social-network connection data. | Its dataset and measures are not directly comparable to this synthetic rating-inflation experiment. |
| NIST [12] | Trustworthy AI should consider validity/reliability, transparency, accountability, privacy and impacts through lifecycle risk management. | The pilot measures no human-review process, appeal, governance, or real deployment risk. |
| Hastie et al. [13] | Background for logistic regression as a statistical classification model. | The project uses a custom minimal gradient-descent implementation, not the book's software or a validated package. |

