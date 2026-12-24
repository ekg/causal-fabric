"""Data assembly for the Round-19 R19AUD prior-art/adversarial audit lane.

All literals here are exact strings/ints/bools.  Quote hashes are SHA-256 over
declared ASCII transcriptions; record hashes are over canonical JSON fields.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

LANE = "round19_prior_art"
OWNER = "round19-prior-art"
ROUND = 19
PREFIX = "R19AUD-"
COMMAND = "python3 -m experiments.round19_prior_art.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round19_prior_art.py"


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------
# startup searches and fetches (executed before lane files were written)
# ---------------------------------------------------------------------------

STARTUP_SEARCHES = [
    {"response_id": "my1izyejk70sn1",
     "queries": ["deterministic one-way communication complexity row equivalence classes partition Kushilevitz Nisan",
                 "network coding for function computation cut-set bound insufficiency deterministic network"],
     "note": "one-way partition/footprint and network computing cut-set bounds"},
    {"response_id": "my1j03ds05beve",
     "queries": ["Armstrong 1974 dependency structures of data base relationships functional dependencies",
                 "partition lattice equivalence relations non-distributive non-modular Birkhoff Ore"],
     "note": "database functional dependencies and partition-lattice structure"},
    {"response_id": "my1izvij51w62a",
     "queries": ["Dougherty Freiling Zeger insufficiency of linear coding in network information flow",
                 "Zhang Yeung 1998 non-Shannon information inequalities entropy function",
                 "Ahlswede Cai Li Yeung network information flow 2000 Li Yeung Cai linear network coding 2003"],
     "note": "linear coding insufficiency, non-Shannon inequalities, network coding foundations"},
    {"response_id": "my1izxfialskcz",
     "queries": ["Korner graph entropy coding ambiguous alphabet 1973",
                 "Lovasz 1979 Shannon capacity of a graph",
                 "Gacs Korner common information far less than mutual information Wyner common information"],
     "note": "graph entropy, Shannon capacity, common information"},
    {"response_id": "my1izvjwt8gxbs",
     "queries": ["Willems 2007 behavioral approach open and interconnected systems",
                 "Rutten 2000 universal coalgebra theory of systems",
                 "categorical systems theory operads decorated cospans network composition"],
     "note": "behavioral systems, coalgebra, categorical/operadic network composition"},
    {"response_id": "my1izxkdur5af1",
     "queries": ["Ashby 1958 requisite variety implications control complex systems",
                 "Conant Ashby 1970 every good regulator must be a model of that system",
                 "Christandl Vrana Zuiddam restriction tensors asymptotic spectrum Hastad tensor rank NP-complete"],
     "note": "cybernetics and tensor restriction/rank complexity"},
    {"response_id": "my1j1sf9qc3aos",
     "queries": ["Witsenhausen zero-error side information problem chromatic numbers 1976 characteristic graph equivalence relation",
                 "Dougherty Freiling Zeger insufficiency linear coding network information flow pdf",
                 "Moore 1956 Gedanken-experiments on sequential machines Nerode 1958 linear automaton transformations"],
     "note": "Witsenhausen, DFE alternative URL, Moore/Nerode metadata"},
    {"response_id": "my1j1q985xel3o",
     "queries": ["Denning 1976 lattice model of secure information flow CACM",
                 "Fagin Kolaitis Miller Popa 2005 data exchange semantics and query answering",
                 "Bulatov 2017 dichotomy theorem nonuniform CSPs Zhuk"],
     "note": "information-flow lattice, data exchange, CSP dichotomy"},
    {"response_id": "my1j1r4gvn97ki",
     "queries": ["categorical systems theory Myers polynomial functors lenses 2022",
                 "Fong decorated cospans 2015 Theory and Applications of Categories",
                 "May operads definition 1972 Leinster operads book"],
     "note": "categorical systems theory and operads"},
]

FETCH_RECORDS = [
    {"response_id": "my1j17frqea8ws", "status": "fetched_primary_pdf", "url": "https://apollo.inf.upol.cz/~urbanec/teaching/2021/data2/files/armstrong.pdf", "note": "Armstrong 1974 full text"},
    {"response_id": "my1j16mc24va79", "status": "fetched_primary_pdf", "url": "https://www.cs.cornell.edu/courses/cs783/2007fa/papers/ZYnonShannon.pdf", "note": "Zhang-Yeung 1998 full text"},
    {"response_id": "my1j176fox56ee", "status": "fetched_primary_pdf", "url": "https://web.eng.ucsd.edu/~massimo/Papers_files/networkcodingforcomp2001.pdf", "note": "Appuswamy et al. 2011 full text"},
    {"response_id": "my1j1bby1g7227", "status": "fetched_primary_pdf", "url": "https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf", "note": "Ashby 1958 full text"},
    {"response_id": "my1j1af7q7lj7f", "status": "fetched_primary_pdf", "url": "https://firstlaw.wordpress.com/wp-content/uploads/2011/10/goodregulator.pdf", "note": "Conant-Ashby 1970 full text"},
    {"response_id": "my1j1aj67isegv", "status": "fetched_primary_pdf", "url": "https://people.orie.cornell.edu/miketodd/orie6327/lovshannon.pdf", "note": "Lovasz 1979 full text"},
    {"response_id": "my1j1b2afb9r54", "status": "fetched_pdf_empty_text", "url": "https://cs-web.bu.edu/faculty/gacs/papers/commoninf.pdf", "note": "Gacs-Korner 1973 PDF extracted with no text"},
    {"response_id": "my1j1bp9hsugen", "status": "fetched_primary_pdf", "url": "https://www.cs.cornell.edu/courses/cs6241/2019sp/readings/Hastad-1990-rank.pdf", "note": "Hastad 1990 full text"},
    {"response_id": "my1j1bgntrmqp3", "status": "fetched_primary_abs", "url": "https://arxiv.org/abs/1501.01084", "note": "Yang 2017 arXiv v3 abstract"},
    {"response_id": "my1j1k376m9au2", "status": "fetched_primary_pdf", "url": "https://homes.esat.kuleuven.be/~sistawww/smc/jwillems/Articles/JournalArticles/2007.1.pdf", "note": "Willems 2007 full text"},
    {"response_id": "my1j1j1rul1lcv", "status": "fetched_primary_pdf", "url": "https://fldit-www.cs.tu-dortmund.de/~peter/Rutten/UniversalCoalgebra.pdf", "note": "Rutten 2000 full text"},
    {"response_id": "my1j2h6inb875h", "status": "fetched_primary_pdf", "url": "https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf", "note": "Moore 1956 chapter text"},
    {"response_id": "my1j2hycrjok96", "status": "fetched_primary_pdf", "url": "https://courses.cs.vt.edu/cs5204/fall11-kafura/Papers/Security/Lattice-Model-Denning.pdf", "note": "Denning 1976 full text"},
    {"response_id": "my1j2ih6iba41g", "status": "fetched_primary_pdf", "url": "https://www.cs.ucdavis.edu/~green/courses/ecs289f-w10/p174-fagin.pdf", "note": "Fagin-Kolaitis-Popa TODS 2005 full text"},
    {"response_id": "my1j38l4lzdksi", "status": "fetched_primary_pdf", "url": "https://web.mit.edu/~6.962/www/www_fall_2000/wsyoon/netflow.pdf", "note": "Ahlswede et al. 2000 full text"},
    {"response_id": "my1j38y48e8amg", "status": "fetched_primary_pdf", "url": "https://pdos.csail.mit.edu/archive/decouto/papers/li03.pdf", "note": "Li-Yeung-Cai 2003 full text"},
    {"response_id": "my1j391f2gq89f", "status": "fetched_primary_pdf", "url": "https://scl.ece.ucsb.edu/sites/default/files/publications/d03_3_0.pdf", "note": "Koulgi et al. 2003 full text"},
    {"response_id": "my1j39d8jlaxkv", "status": "fetched_primary_abs", "url": "https://arxiv.org/abs/1709.07851", "note": "Christandl-Vrana-Zuiddam arXiv v3 abstract"},
    {"response_id": "my1j39gfccd97q", "status": "fetched_primary_abs", "url": "https://arxiv.org/abs/2202.00534", "note": "Spivak Poly reference abstract"},
    {"response_id": "my1j3akr6nw907", "status": "fetched_primary_html", "url": "https://ncatlab.org/nlab/show/partition", "note": "nLab partition page"},
    {"response_id": "my1j431alq9xay", "status": "fetched_primary_abs", "url": "https://arxiv.org/abs/1502.00872", "note": "Fong decorated cospans abstract"},
    {"response_id": "my1j434omecqu3", "status": "fetched_primary_abs", "url": "https://arxiv.org/abs/1704.01914", "note": "Zhuk CSP dichotomy abstract"},
    {"response_id": "my1izvijg0cnrm", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches; primary fetches above used for quotes"},
    {"response_id": "my1j03dsdp8vz8", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches"},
    {"response_id": "my1izxkdygf00d", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches"},
    {"response_id": "my1j1sf9xm0vyw", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches"},
    {"response_id": "my1j1q98ojjxzs", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches"},
    {"response_id": "my1j1r4gon6xd3", "status": "background_batch_partial", "url": "multiple", "note": "search-background fetches"},
    {"response_id": "failed_citeseerx_dfe", "status": "failed_http_404", "url": "https://citeseerx.ist.psu.edu/document?doi=3ef457417c3e3d659b23f6635fd506b6f3c0a8bb&repid=rep1&type=pdf", "note": "Dougherty-Freiling-Zeger PDF fetch failed"},
    {"response_id": "failed_tac_fong", "status": "fetch_failed", "url": "https://www.tac.mta.ca/tac/volumes/30/33/30-33abs.html", "note": "TAC abstract page fetch failed; arXiv abstract used"},
    {"response_id": "failed_bulatov", "status": "fetch_aborted", "url": "https://www.cs.sfu.ca/~abulatov/papers/focs17.pdf", "note": "Bulatov PDF fetch aborted; metadata only"},
]


# ---------------------------------------------------------------------------
# primary-source ledger (declared ASCII quotes; hashes computed below)
# ---------------------------------------------------------------------------

SOURCE_SPECS = [
    {
        "id": "ARMSTRONG74",
        "authors": ["William W. Armstrong"],
        "title": "Dependency Structures of Data Base Relationships",
        "venue": "Information Processing 74 (IFIP Congress), North-Holland, pp. 580-583",
        "year": 1974,
        "version": "IFIP 1974 proceedings text (4-page PDF)",
        "url": "https://apollo.inf.upol.cz/~urbanec/teaching/2021/data2/files/armstrong.pdf",
        "doi": "none-reported (IFIP proceedings 1974)",
        "response_ids": ["my1j17frqea8ws"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Section 3 dependency definition", "Section 4 axioms (S1)-(S4)",
                           "Theorem 1", "Theorem 3", "Theorem 5"],
        "quotes": [
            {"key": "dependency_definition",
             "text": "If R is a relationship, we say that the dependency (A,B) holds in R iff for all f1,f2 in R f1|A=f2|A implies f1|B=f2|B."},
            {"key": "theorem1",
             "text": "Theorem 1: The dependency structure of any relationship R is a full family of dependencies."},
            {"key": "theorem5",
             "text": "Theorem 5: Let F be any full family of dependencies over alpha. Then there exists a relationship R over alpha with integer domains such that F is equal to the dependency structure F_R of R."},
        ],
        "caveats": "OCR transcription; set symbols transliterated to ASCII.",
    },
    {
        "id": "NLAB_PARTITION",
        "authors": ["nLab contributors (citing Garrett Birkhoff, Lattice Theory, AMS)"],
        "title": "Partition",
        "venue": "nLab online encyclopedia",
        "year": 2026,
        "version": "last revised 2026-02-09",
        "url": "https://ncatlab.org/nlab/show/partition",
        "doi": "none (web encyclopedia)",
        "response_ids": ["my1j3akr6nw907"],
        "fetch_status": "fetched_primary_html",
        "theorem_labels": ["lattice of partitions of a finite set", "refinement definition",
                           "surjection factorization preorder"],
        "quotes": [
            {"key": "bijection",
             "text": "Partitions of S are in bijective correspondence with equivalence relations on S; a partition is precisely a collection of equivalence classes. Refinement corresponds to implication between relations."},
            {"key": "factorization",
             "text": "there is a natural preorder on surjections defined by taking f <= g just in case there exists a (necessarily unique) h such that g = h o f."},
            {"key": "lattice",
             "text": "the meet of two equivalence relations pi and rho on S is the equivalence relation pi meet rho defined by x (pi meet rho) y iff x pi y and x rho y; the join of two equivalence relations pi and rho on S is the meet of all equivalence relations sigma such that pi subseteq sigma and rho subseteq sigma"},
        ],
        "caveats": "Secondary/encyclopedic statement of Birkhoff lattice facts; our own finite check verifies M_3 and N_5.",
    },
    {
        "id": "MOORE56",
        "authors": ["Edward F. Moore"],
        "title": "Gedanken-experiments on Sequential Machines",
        "venue": "Automata Studies (AM-34), Princeton University Press, pp. 129-154",
        "year": 1956,
        "version": "JSTOR stable PDF of Automata Studies chapter",
        "url": "https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf",
        "doi": "10.1515/9781400882618-006",
        "response_ids": ["my1j2h6inb875h"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["indistinguishability definition", "isomorphism definition",
                           "Theorem 1", "Theorem 2"],
        "quotes": [
            {"key": "indistinguishable",
             "text": "A state q_i of a machine S will be said to be indistinguishable from a state q_j of S if and only if every experiment performed on S starting in state q_i produces the same outcome as it would starting in state q_j."},
            {"key": "isomorphic",
             "text": "Two machines, S and T, will be said to be isomorphic if the table describing S can be obtained from the table describing T by substituting new names for the states wherever they occur as either the arguments or the entries of the table."},
        ],
        "caveats": "Fetched OCR slice covers Theorems 1-2 and definitions; later theorem numbers not cited from this fetch.",
    },
    {
        "id": "NERODE58",
        "authors": ["Anil Nerode"],
        "title": "Linear Automaton Transformations",
        "venue": "Proceedings of the American Mathematical Society 9(4):541-544",
        "year": 1958,
        "version": "bibliographic metadata via search; original PDF not fetched",
        "url": "https://doi.org/10.1090/S0002-9939-1958-0135681-9",
        "doi": "10.1090/S0002-9939-1958-0135681-9",
        "response_ids": ["my1j1sf9qc3aos"],
        "fetch_status": "search_metadata_only",
        "theorem_labels": ["bibliographic record only; residual equivalence theorem not fetched"],
        "quotes": [
            {"key": "bib",
             "text": "Anil Nerode, Linear Automaton Transformations, Proceedings of the American Mathematical Society 9, no. 4 (1958): 541-544.",
             "basis": "bibliographic metadata transcription"},
        ],
        "caveats": "Only metadata fetched; standard Myhill-Nerode content not quoted as primary text.",
    },
    {
        "id": "WILLEMS07",
        "authors": ["Jan C. Willems"],
        "title": "The Behavioral Approach to Open and Interconnected Systems",
        "venue": "IEEE Control Systems Magazine 27(6):46-99",
        "year": 2007,
        "version": "author-hosted PDF, December 2007",
        "url": "https://homes.esat.kuleuven.be/~sistawww/smc/jwillems/Articles/JournalArticles/2007.1.pdf",
        "doi": "10.1109/MCS.2007.906923",
        "response_ids": ["my1j1k376m9au2"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["definition of behavior", "tearing-zooming-linking", "variable sharing"],
        "quotes": [
            {"key": "behavior",
             "text": "The notion of a behavior as a model treats all of the system variables on an equal footing."},
            {"key": "variable_sharing",
             "text": "Interconnection, as we shall see, results in variable sharing, not in output-to-input assignment."},
            {"key": "tearing",
             "text": "Tearing refers to viewing a system as an interconnection of subsystems. Zooming refers to modeling the subsystems. Linking refers to modeling the interconnections among the subsystems."},
        ],
        "caveats": "OCR transcription.",
    },
    {
        "id": "RUTTEN00",
        "authors": ["Jan J. M. M. Rutten"],
        "title": "Universal coalgebra: a theory of systems",
        "venue": "Theoretical Computer Science 249(1):3-80",
        "year": 2000,
        "version": "author-hosted PDF, PII S0304-3975(00)00056-6",
        "url": "https://fldit-www.cs.tu-dortmund.de/~peter/Rutten/UniversalCoalgebra.pdf",
        "doi": "10.1016/S0304-3975(00)00056-6",
        "response_ids": ["my1j1j1rul1lcv"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Section 1 correspondence table", "Section 2 definitions",
                           "Theorem 2.5"],
        "quotes": [
            {"key": "coalgebra_automata",
             "text": "Coalgebras are also suitable for the description of the dynamics of systems such as deterministic automata"},
            {"key": "correspondence",
             "text": "the three basic notions of universal algebra: algebra, homomorphism of algebras, and congruence, turn out to correspond to coalgebra, homomorphism of coalgebras, and bisimulation, respectively."},
            {"key": "homomorphism",
             "text": "A function f : S -> T is a homomorphism of F-systems, or F-homomorphism, if F(f) o sigma_S = sigma_T o f"},
        ],
        "caveats": "OCR transcription; Greek letters ASCII transliterated.",
    },
    {
        "id": "ASHBY58",
        "authors": ["W. Ross Ashby"],
        "title": "Requisite variety and its implications for the control of complex systems",
        "venue": "Cybernetica 1(2):83-99",
        "year": 1958,
        "version": "Principia Cybernetica web reprint PDF",
        "url": "https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf",
        "doi": "none-reported (1958 journal)",
        "response_ids": ["my1j1bby1g7227"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["law of requisite variety", "Eq. (2)"],
        "quotes": [
            {"key": "requisite",
             "text": "If the varieties are measured logarithmically, this means that if the varieties of D, R, and actual outcomes are respectively Vd, Vr, and Vo then the minimal value of Vo is Vd - Vr. If now Vd is given, Vo's minimum can be lessened only by a corresponding increase in Vr. This is the law of requisite variety."},
            {"key": "eq2",
             "text": "H(E) >= H(D) + Hd(R) - H(R)"},
        ],
        "caveats": "Web reprint transcription of 1958 article.",
    },
    {
        "id": "CONANT_ASHBY70",
        "authors": ["Roger C. Conant", "W. Ross Ashby"],
        "title": "Every good regulator of a system must be a model of that system",
        "venue": "International Journal of Systems Science 1(2):89-97",
        "year": 1970,
        "version": "author-hosted PDF, received 3 June 1970",
        "url": "https://firstlaw.wordpress.com/wp-content/uploads/2011/10/goodregulator.pdf",
        "doi": "10.1080/00207727008920220",
        "response_ids": ["my1j1af7q7lj7f"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Theorem", "Lemma"],
        "quotes": [
            {"key": "theorem",
             "text": "Theorem: The simplest optimal regulator R of a reguland S produces events R which are related to the events S by a mapping h : S -> R."},
            {"key": "lemma",
             "text": "for every s_j in S, p(R | s_j) is such that all r_i with positive probability map, with s_j under psi to the same z_k in Z."},
        ],
        "caveats": "OCR transcription; math symbols ASCII transliterated.",
    },
    {
        "id": "AHLSWEDE00",
        "authors": ["Rudolf Ahlswede", "Ning Cai", "Shuo-Yen Robert Li", "Raymond W. Yeung"],
        "title": "Network Information Flow",
        "venue": "IEEE Transactions on Information Theory 46(4):1204-1216",
        "year": 2000,
        "version": "author-hosted PDF, July 2000",
        "url": "https://web.mit.edu/~6.962/www/www_fall_2000/wsyoon/netflow.pdf",
        "doi": "10.1109/18.850663",
        "response_ids": ["my1j38l4lzdksi"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Abstract", "Theorem 1", "Section III"],
        "quotes": [
            {"key": "abstract",
             "text": "Contrary to one's intuition, our work reveals that it is in general not optimal to regard the information to be multicast as a fluid which can simply be routed or replicated. Rather, by employing coding at the nodes, which we refer to as network coding, bandwidth can in general be saved."},
            {"key": "theorem1",
             "text": "Theorem 1: C = C_bar."},
        ],
        "caveats": "DOI from standard bibliographic record; PDF text OCR may omit symbols in Theorem 1.",
    },
    {
        "id": "LI_YEUNG_CAI03",
        "authors": ["Shuo-Yen Robert Li", "Raymond W. Yeung", "Ning Cai"],
        "title": "Linear Network Coding",
        "venue": "IEEE Transactions on Information Theory 49(2):371-381",
        "year": 2003,
        "version": "author-hosted PDF, February 2003",
        "url": "https://pdos.csail.mit.edu/archive/decouto/papers/li03.pdf",
        "doi": "10.1109/TIT.2002.807285",
        "response_ids": ["my1j38y48e8amg"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Abstract", "law of information flow", "Proposition 2.3", "Theorem 3.3"],
        "quotes": [
            {"key": "abstract",
             "text": "We formulate this multicast problem and prove that linear coding suffices to achieve the optimum, which is the max-flow from the source to each receiving node."},
            {"key": "law",
             "text": "The law of information flow: The content of any information flowing out of a set of nonsource nodes can be derived from the accumulated information that has flown into the set of nodes."},
        ],
        "caveats": "OCR transcription.",
    },
    {
        "id": "APPUSWAMY11",
        "authors": ["Rathinakumar Appuswamy", "Massimo Franceschetti",
                    "Nikhil Karamchandani", "Kenneth Zeger"],
        "title": "Network Coding for Computing: Cut-Set Bounds",
        "venue": "IEEE Transactions on Information Theory 57(2):1015-1030",
        "year": 2011,
        "version": "author-hosted PDF, February 2011",
        "url": "https://web.eng.ucsd.edu/~massimo/Papers_files/networkcodingforcomp2001.pdf",
        "doi": "10.1109/TIT.2010.2095070",
        "response_ids": ["my1j176fox56ee"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Definition I.4", "Definition I.5", "Remark I.6",
                           "Theorem II.1", "Theorem III.2", "Theorem III.3", "Theorem IV.7"],
        "quotes": [
            {"key": "abstract",
             "text": "We extend the definition of min-cut to the network computing problem and show that the min-cut is still an upper bound on the maximum achievable rate and is tight for computing (using coding) any target function in multi-edge tree networks. It is also tight for computing linear target functions in any network. We also show that for certain networks and target functions, the computing capacity can be less than an arbitrarily small fraction of the min-cut bound."},
            {"key": "footprint",
             "text": "We call the footprint size of f with respect to A."},
            {"key": "remark16",
             "text": "Suppose a network has two nodes, X and Y, and both are sources. A single directed edge connects X to Y. Let X generate x and Y generate y. X communicates a function of its input, m(x), to Y so that Y can compute f(x,y). Then for any x, x' such that f(x,y) = f(x',y) for all y, we need m(x)=m(x')."},
        ],
        "caveats": "OCR symbols lost; remark quote is ASCII transcription of Remark I.6 with math transliterated.",
    },
    {
        "id": "YANG17_CUTSET",
        "authors": ["Shenghao Yang"],
        "title": "Comments on Cut-Set Bounds on Network Function Computation",
        "venue": "arXiv:1501.01084v3 [cs.IT], 16 pages",
        "year": 2017,
        "version": "arXiv:1501.01084v3 (28 Mar 2017)",
        "url": "https://arxiv.org/abs/1501.01084",
        "doi": "10.48550/arXiv.1501.01084",
        "response_ids": ["my1j1bgntrmqp3"],
        "fetch_status": "fetched_primary_abs",
        "theorem_labels": ["Abstract (corrected cut-set bound and new input equivalence relation)"],
        "quotes": [
            {"key": "abstract",
             "text": "In the papers [1], [2], two cut-set bounds were proposed on the computing rate. However, we show in this paper that these bounds are not valid for general network function computation problems. We analyze the arguments that lead to the invalidity of these bounds and fix the issue with a new cut-set bound, where a new equivalence relation associated with the inputs of the target function is used."},
        ],
        "caveats": "Abstract fetched; full theorem numbers not fetched.",
    },
    {
        "id": "ZHANG_YEUNG98",
        "authors": ["Zhen Zhang", "Raymond W. Yeung"],
        "title": "On Characterization of Entropy Function via Information Inequalities",
        "venue": "IEEE Transactions on Information Theory 44(4):1440-1452",
        "year": 1998,
        "version": "author-hosted PDF, July 1998",
        "url": "https://www.cs.cornell.edu/courses/cs783/2007fa/papers/ZYnonShannon.pdf",
        "doi": "10.1109/18.681318",
        "response_ids": ["my1j16mc24va79"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Theorem 3", "Theorem 4", "Theorem 5", "Theorem 6"],
        "quotes": [
            {"key": "abstract",
             "text": "Do these properties fully characterize the entropy function? ... Based on intuition, one may tend to believe that the answer should be yes for any n. The main discovery of this paper is a new information-theoretic inequality involving four discrete random variables which gives a negative answer to this fundamental problem in information theory: Gamma*_n is strictly smaller than Gamma_n whenever n > 3."},
            {"key": "theorem3",
             "text": "Theorem 3: For any four discrete random variables X1, X2, X3, X4 ... Theorem 3 says that ..."},
        ],
        "caveats": "OCR strips formulas; only qualitative statements quoted; DOI from standard bibliographic record.",
    },
    {
        "id": "DOUGHERTY_FREILING_ZEGER05",
        "authors": ["Randall Dougherty", "Christopher Freiling", "Kenneth Zeger"],
        "title": "Insufficiency of Linear Coding in Network Information Flow",
        "venue": "IEEE Transactions on Information Theory 51(8):2745-2759",
        "year": 2005,
        "version": "bibliographic and abstract snippet via search; CiteseerX PDF returned HTTP 404",
        "url": "https://doi.org/10.1109/TIT.2005.851744",
        "doi": "10.1109/TIT.2005.851744",
        "response_ids": ["my1izvij51w62a"],
        "fetch_status": "fetch_failed_404_search_only",
        "theorem_labels": ["abstract claim only (primary theorem numbers not fetched)"],
        "quotes": [
            {"key": "secondary_snippet",
             "text": "Their 2005 paper constructs a solvable network that has no linear solution over any finite field, for any vector dimension, and shows the network coding capacity is 10 percent greater than its maximum linear coding capacity.",
             "basis": "search-provider summary; not primary text; primary PDF fetch failed"},
        ],
        "caveats": "Do not cite theorem numbers or exact constants from this record until PDF is re-fetched.",
    },
    {
        "id": "KOULGI03",
        "authors": ["Prashant Koulgi", "Ertem Tuncel", "Shankar L. Regunathan", "Kenneth Rose"],
        "title": "On Zero-Error Source Coding With Decoder Side Information",
        "venue": "IEEE Transactions on Information Theory 49(1):99-115",
        "year": 2003,
        "version": "author-hosted PDF, January 2003",
        "url": "https://scl.ece.ucsb.edu/sites/default/files/publications/d03_3_0.pdf",
        "doi": "10.1109/TIT.2002.806154",
        "response_ids": ["my1j391f2gq89f"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Introduction (Witsenhausen/Korner attribution)", "Definition 1",
                           "Definition 2", "Definition 5", "Theorem 1"],
        "quotes": [
            {"key": "confusable",
             "text": "Distinct x, x' are confusable if there is a y such that p(x,y)>0 and p(x',y)>0. Two confusable letters may not be assigned the same codeword in any valid code. Thus, confusability defines a binary-symmetric relation on the letters of X."},
            {"key": "witsenhausen",
             "text": "Witsenhausen initiated the investigation of the zero-error side-information problem in [27], where he characterized the side-information structure as a confusability graph defined on the source alphabet."},
            {"key": "korner",
             "text": "the minimum asymptotic variable-length coding rate for the side-information problem is the complementary graph entropy of the associated graph."},
        ],
        "caveats": "OCR symbols transliterated.",
    },
    {
        "id": "WITSENHAUSEN76",
        "authors": ["Hans S. Witsenhausen"],
        "title": "The zero-error side information problem and chromatic numbers",
        "venue": "IEEE Transactions on Information Theory 22(5):592-593",
        "year": 1976,
        "version": "metadata via search; original PDF not fetched",
        "url": "https://cir.nii.ac.jp/crid/1360011145655997184",
        "doi": "not_retrieved",
        "response_ids": ["my1izxfialskcz"],
        "fetch_status": "search_metadata_only",
        "theorem_labels": ["characteristic graph / confusability (secondary attribution)"],
        "quotes": [
            {"key": "secondary",
             "text": "Witsenhausen [27] captured this confusability relation of the source pair in the characteristic graph G_x.",
             "basis": "secondary quote from fetched Koulgi et al. 2003; original not fetched"},
        ],
        "caveats": "Original article not fetched; DOI not verified.",
    },
    {
        "id": "KORNER73",
        "authors": ["Janos Korner"],
        "title": "Coding of an information source having ambiguous alphabet and the entropy of graphs",
        "venue": "Proceedings of the 6th Prague Conference on Information Theory, pp. 411-425",
        "year": 1973,
        "version": "metadata via search; proceedings PDF not fetched",
        "url": "https://iris.uniroma1.it/handle/11573/189670",
        "doi": "not_retrieved",
        "response_ids": ["my1izxfialskcz"],
        "fetch_status": "search_metadata_only",
        "theorem_labels": ["graph entropy (secondary attribution)"],
        "quotes": [
            {"key": "secondary",
             "text": "Korner derived a formula for the graph entropy in [18], and no formula is currently known for the complementary graph entropy.",
             "basis": "secondary quote from fetched Koulgi et al. 2003; original not fetched"},
        ],
        "caveats": "Original proceedings not fetched; DOI not verified.",
    },
    {
        "id": "LOVASZ79",
        "authors": ["Laszlo Lovasz"],
        "title": "On the Shannon Capacity of a Graph",
        "venue": "IEEE Transactions on Information Theory 25(1):1-7",
        "year": 1979,
        "version": "author-hosted PDF, January 1979",
        "url": "https://people.orie.cornell.edu/miketodd/orie6327/lovshannon.pdf",
        "doi": "10.1109/TIT.1979.1055985",
        "response_ids": ["my1j1aj67isegv"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Abstract", "Theorem 1", "Theorem 2", "Theorem 4", "Theorem 7"],
        "quotes": [
            {"key": "abstract",
             "text": "It is proved that the Shannon zero-error capacity of the pentagon is sqrt(5). The method is then generalized to obtain upper bounds on the capacity of an arbitrary graph."},
            {"key": "definition",
             "text": "Let there be a graph G, whose vertices are letters in an alphabet and in which adjacency means that the letters can be confused. Then the maximum number of one-letter messages which can be sent without danger of confusion is clearly alpha(G), the maximum number of independent points in the graph G."},
        ],
        "caveats": "OCR transcription; DOI from standard bibliographic record.",
    },
    {
        "id": "GACS_KORNER73",
        "authors": ["Peter Gacs", "Janos Korner"],
        "title": "Common information is far less than mutual information",
        "venue": "Problems of Control and Information Theory 2(2):149-162",
        "year": 1973,
        "version": "metadata via search; PDF fetched but extracted text empty",
        "url": "https://cs-web.bu.edu/faculty/gacs/papers/commoninf.pdf",
        "doi": "not_retrieved",
        "response_ids": ["my1j1b2afb9r54", "my1izxfialskcz"],
        "fetch_status": "fetched_pdf_empty_text",
        "theorem_labels": ["common information definition (secondary attribution)"],
        "quotes": [
            {"key": "secondary",
             "text": "GK common information C_GK(X;Y)=H(U), where U is the largest variable that can be computed exactly from either X or Y.",
             "basis": "search-provider summary; original PDF text extraction empty"},
        ],
        "caveats": "Only secondary summary available; do not cite exact theorem numbering.",
    },
    {
        "id": "CVZ18",
        "authors": ["Matthias Christandl", "Peter Vrana", "Jeroen Zuiddam"],
        "title": "Universal points in the asymptotic spectrum of tensors",
        "venue": "J. Amer. Math. Soc. 36(1):31-79 (2023)",
        "year": 2023,
        "version": "arXiv:1709.07851v3 (26 May 2018)",
        "url": "https://arxiv.org/abs/1709.07851",
        "doi": "10.1090/jams/996",
        "response_ids": ["my1j39d8jlaxkv"],
        "fetch_status": "fetched_primary_abs",
        "theorem_labels": ["Abstract", "Theorem 1.1", "Proposition 1.6", "Theorem 3.24"],
        "quotes": [
            {"key": "abstract",
             "text": "The asymptotic restriction problem for tensors is to decide, given tensors s and t, whether the nth tensor power of s can be obtained from the (n+o(n))th tensor power of t by applying linear maps to the tensor legs (this we call restriction), when n goes to infinity."},
            {"key": "spectral",
             "text": "Essentially, the asymptotic restriction problem for a family of tensors X, closed under direct sum and tensor product, reduces to finding all maps from X to the reals that are monotone under restriction, normalised on diagonal tensors, additive under direct sum and multiplicative under tensor product, which Strassen named spectral points."},
        ],
        "caveats": "Abstract fetched; theorem labels from full-text provenance in committed Round-18 source ledger (read as text).",
    },
    {
        "id": "HASTAD90",
        "authors": ["Johan Hastad"],
        "title": "Tensor Rank Is NP-Complete",
        "venue": "Journal of Algorithms 11(4):644-654",
        "year": 1990,
        "version": "author-hosted PDF, received 22 Nov 1988, accepted 15 Nov 1989",
        "url": "https://www.cs.cornell.edu/courses/cs6241/2019sp/readings/Hastad-1990-rank.pdf",
        "doi": "10.1016/0196-6774(90)90014-6",
        "response_ids": ["my1j1bp9hsugen"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Theorem 1", "Lemma 2"],
        "quotes": [
            {"key": "abstract",
             "text": "We prove that computing the rank of a three-dimensional tensor over any finite field is NP-complete. Over the rational numbers the problem is NP-hard."},
            {"key": "theorem1",
             "text": "THEOREM 1. Tensor rank is NP-complete for any finite field and NP-hard for the rational numbers."},
        ],
        "caveats": "OCR transcription.",
    },
    {
        "id": "ZHUK17",
        "authors": ["Dmitriy Zhuk"],
        "title": "A Proof of the CSP Dichotomy Conjecture",
        "venue": "arXiv:1704.01914v11 (final version); FOCS 2017",
        "year": 2020,
        "version": "arXiv:1704.01914v11 (2 Oct 2020)",
        "url": "https://arxiv.org/abs/1704.01914",
        "doi": "10.1109/FOCS.2017.38",
        "response_ids": ["my1j434omecqu3"],
        "fetch_status": "fetched_primary_abs",
        "theorem_labels": ["Abstract"],
        "quotes": [
            {"key": "abstract",
             "text": "It was conjectured that if a constraint language has a weak near unanimity polymorphism then the corresponding constraint satisfaction problem is tractable, otherwise it is NP-complete. In the paper we present an algorithm that solves Constraint Satisfaction Problem in polynomial time for constraint languages having a weak near unanimity polymorphism, which proves the remaining part of the conjecture."},
        ],
        "caveats": "Abstract fetched; FOCS DOI from standard bibliographic record.",
    },
    {
        "id": "BULATOV17",
        "authors": ["Andrei A. Bulatov"],
        "title": "A Dichotomy Theorem for Nonuniform CSPs",
        "venue": "FOCS 2017, pp. 319-330",
        "year": 2017,
        "version": "metadata via search; PDF fetch aborted",
        "url": "https://www.cs.sfu.ca/~abulatov/papers/focs17.pdf",
        "doi": "10.1109/FOCS.2017.37",
        "response_ids": ["my1j1q985xel3o"],
        "fetch_status": "fetch_aborted_search_metadata_only",
        "theorem_labels": ["dichotomy statement (secondary)"],
        "quotes": [
            {"key": "secondary",
             "text": "For every finite constraint language Gamma, CSP(Gamma) is either solvable in polynomial time or NP-complete.",
             "basis": "search-provider summary; PDF fetch aborted"},
        ],
        "caveats": "Independent companion to Zhuk 2017; exact theorem numbers not fetched.",
    },
    {
        "id": "FAGIN_KOLAITIS_POPA05",
        "authors": ["Ronald Fagin", "Phokion G. Kolaitis", "Lucian Popa"],
        "title": "Data Exchange: Getting to the Core",
        "venue": "ACM Transactions on Database Systems 30(1):174-210",
        "year": 2005,
        "version": "author-hosted PDF, March 2005",
        "url": "https://www.cs.ucdavis.edu/~green/courses/ecs289f-w10/p174-fagin.pdf",
        "doi": "not_retrieved",
        "response_ids": ["my1j2ih6iba41g"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Abstract", "Definition 2.1", "Section 1.2 core definition"],
        "quotes": [
            {"key": "abstract",
             "text": "A universal solution has homomorphisms into every possible solution, and hence is a most general possible solution."},
            {"key": "core",
             "text": "The core of a structure is the smallest substructure that is also a homomorphic image of the structure."},
        ],
        "caveats": "Fetched paper is TODS 2005 Getting to the Core, not TCS 2005 Semantics and Query Answering; DOI not printed in PDF.",
    },
    {
        "id": "DENNING76",
        "authors": ["Dorothy E. Denning"],
        "title": "A Lattice Model of Secure Information Flow",
        "venue": "Communications of the ACM 19(5):236-243",
        "year": 1976,
        "version": "course-hosted PDF, May 1976",
        "url": "https://courses.cs.vt.edu/cs5204/fall11-kafura/Papers/Security/Lattice-Model-Denning.pdf",
        "doi": "10.1145/360051.360056",
        "response_ids": ["my1j2hycrjok96"],
        "fetch_status": "fetched_primary_pdf",
        "theorem_labels": ["Abstract", "Section 2.2 derivation of lattice structure"],
        "quotes": [
            {"key": "abstract",
             "text": "The central component of the model is a lattice structure derived from the security classes and justified by the semantics of information flow."},
            {"key": "lattice",
             "text": "A universally bounded lattice is a structure consisting of a finite partially ordered set together with least upper and greatest lower bound operators on the set."},
        ],
        "caveats": "OCR transcription.",
    },
    {
        "id": "FONG15",
        "authors": ["Brendan Fong"],
        "title": "Decorated Cospans",
        "venue": "Theory and Applications of Categories 30(33):1096-1120",
        "year": 2015,
        "version": "arXiv:1502.00872v3 (11 Aug 2015)",
        "url": "https://arxiv.org/abs/1502.00872",
        "doi": "10.48550/arXiv.1502.00872",
        "response_ids": ["my1j431alq9xay"],
        "fetch_status": "fetched_primary_abs",
        "theorem_labels": ["Abstract"],
        "quotes": [
            {"key": "abstract",
             "text": "The objects of these categories, our so-called decorated cospan categories, are simply the objects of C, while the morphisms are pairs comprising a cospan X -> N <- Y in C together with an element 1 -> FN in D."},
        ],
        "caveats": "Abstract fetched; TAC landing page fetch failed.",
    },
    {
        "id": "SPIVAK_POLY22",
        "authors": ["David I. Spivak"],
        "title": "A reference for categorical structures on Poly",
        "venue": "arXiv:2202.00534v14 [math.CT]",
        "year": 2025,
        "version": "arXiv:2202.00534v14 (26 Sep 2025)",
        "url": "https://arxiv.org/abs/2202.00534",
        "doi": "10.48550/arXiv.2202.00534",
        "response_ids": ["my1j39gfccd97q"],
        "fetch_status": "fetched_primary_abs",
        "theorem_labels": ["Abstract"],
        "quotes": [
            {"key": "abstract",
             "text": "In this document, we collect a list of categorical structures on the category Poly of polynomial functors. There is no implied claim that this list is in any way complete."},
        ],
        "caveats": "Abstract fetched; full list not audited.",
    },
]


# ---------------------------------------------------------------------------
# adversarial critique of the Round-19 BRIEF
# ---------------------------------------------------------------------------

CRITIQUE = {
    "verdict": (
        "The BRIEF's local kernel-compatibility construction is a classical finite "
        "quotient-factorization/partition-implication model (Armstrong functional "
        "dependencies; surjection factorization preorder; Witsenhausen/Appuswamy "
        "one-way footprint; deterministic zero-error side information). Its global "
        "realization is a monotone constraint problem over the partition lattice "
        "Pi(X) coupled to cardinality capacities, i.e. deterministic zero-error "
        "network coding for function computation with arbitrary local gates. The "
        "organization gap is the known relaxation gap between scalar cut/Shannon "
        "bounds and exact network computing capacity (can be unbounded). No theorem "
        "in the BRIEF unifies network coding, tensor restriction, cybernetics or "
        "behavioral systems; those overlaps are analogies/instances requiring "
        "extra hypotheses, not consequences of the base model."
    ),
    "classical_or_trivial": [
        "Internal vertex condition: existence of g with m_e = g((m_i)_i) iff ker((m_i)_i) subset ker(m_e); ker((m_i)_i) = intersection_i ker(m_i) = meet in Pi(X). This is the universal property of quotient sets / factorization through an equivalence relation (nLab partition preorder; Armstrong 1974 dependency definition; our checks factorization_through_kernel and kernel_tuple_is_meet).",
        "Source boundary condition with legs S(e) is the same quotient factorization with joint kernel equal to meet of leg kernels; multi-leg check exact.",
        "For a single edge and unrestricted gates, feasibility is exactly ker(I) subset ker(F) and the minimum alphabet is |image(F)|; no organization gap is possible without multiple sources, branching or capacity constraints (check single_edge_exact).",
        "Deterministic one-way two-party communication with Alice knowing x and Bob knowing y has minimum alphabet equal to the number of row-equivalence classes of the communication matrix (Witsenhausen characteristic graph; Appuswamy Definition I.4/Remark I.6 footprint size; our exhaustive 16-function check).",
        "Functional dependency A -> B means ker(A) subset ker(B); Armstrong's full families, saturated sets and integer-domain realization theorem are exactly finite partition-implication structures. Data exchange universal solutions/cores add homomorphism minimality, not a new partition algebra.",
        "Moore state indistinguishability and Nerode residual equivalence are partition equivalences of a sequential state space; behavioral variable sharing (Willems) and coalgebraic bisimulation quotients (Rutten) are the established system-theoretic counterparts for stateful/feedback systems.",
        "Ashby's requisite variety (V_o >= V_d - V_r; H(E) >= H(D) + H_d(R) - H(R)) is already a deterministic variety/capacity inequality; Conant-Ashby is a deterministic mapping theorem under entropy minimization.",
        "Class count is monotone nonincreasing along every directed path of deterministic factors (check chain_monotone); chain networks are trivial.",
    ],
    "genuinely_nontrivial": [
        "Simultaneous global consistency of partitions on all edges with capacities, source leg restrictions, fanout and output decoding is a finite constraint-satisfaction/optimization problem over Pi(X); its minimum cost and realization counts are nontrivial for |X| large.",
        "The gap between local scalar relaxations (vertex-wise decoupling, cut/Shannon inequalities, class-count bounds) and exact global partition realizability is real, can be strict on small explicit networks (local_relaxation_gap witness), and can be unbounded for network function computation (Appuswamy Theorem IV.7); Shannon inequalities are incomplete from 4 variables (Zhang-Yeung) and some published cut-set bounds needed correction (Yang 2017).",
        "Exact complexity classification of minimum-cost partition-lattice CSP for declared topology/capacity families is open in the BRIEF; finite enumeration for small X is bounded-certificate research, not a general theorem.",
        "A clean exact finite-horizon/bounded-X atlas linking deterministic zero-error partition realization to known cut/footprint bounds (with explicit optimality/separations) could be a usable narrow contribution if it goes beyond special cases of prior art.",
    ],
    "missing_literature": [
        "Network coding/linear solvability: Ahlswede-Cai-Li-Yeung 2000; Li-Yeung-Cai 2003; Dougherty-Freiling-Zeger 2005 (linear insufficiency); Appuswamy et al. 2011 (network computing cut-set bounds, footprint size, unbounded min-cut looseness); Yang 2017 (invalid cut-set bounds and corrected input equivalence relation); Zhang-Yeung 1998 (non-Shannon inequalities).",
        "Distributed function computation/communication complexity: deterministic one-way protocol = row/rectangle partition; Witsenhausen 1976 characteristic graph; Koulgi et al. 2003 complementary graph entropy; Lovasz 1979 Shannon capacity; Korner 1973 graph entropy; Gacs-Korner 1973 common information.",
        "Partition bounds/equivalent relations: Birkhoff lattice theory (via nLab); Pi_3 = M_3 non-distributive and Pi_4 contains N_5 non-modular (our exact check); entropy/polymatroid relaxations of partition profiles are incomplete.",
        "Database dependencies/data exchange: Armstrong 1974 full families/saturated sets/integer realization; Fagin-Kolaitis-Popa 2005 universal solutions and cores (homomorphic minimality, NP-hard core/join minimization).",
        "Finite-state realization/automata minimization: Moore 1956 indistinguishability/isomorphism; Nerode 1958 residual quotient; coalgebraic bisimulation quotients (Rutten 2000).",
        "Behavioral systems theory: Willems 2007 behavior = set of trajectories, interconnection = variable sharing, tearing-zooming-linking; latent variables and elimination.",
        "Categorical systems theory/operads: Fong 2015 decorated cospans; Spivak 2022/2025 Poly structures; operads as arity/composition patterns (May 1972; Leinster 2004) - compositional syntax, not a solution theorem for partition constraints.",
        "Cybernetics: Ashby 1956/1958 law of requisite variety; Conant-Ashby 1970 good regulator theorem; concepts of constraint and variety as logarithmic class counts.",
        "Circuit complexity/CSP: Zhuk 2017 and Bulatov 2017 CSP dichotomy for fixed finite templates; Hastad 1990 tensor rank NP-completeness over finite fields/NP-hard over Q; note Pi(X) template grows with |X| so dichotomy theorems do not automatically yield tractability for the BRIEF's varying template.",
        "Tensor networks/restriction: Christandl-Vrana-Zuiddam asymptotic restriction/spectral points (JAMS 2023); graph tensors/tensor network contraction are linear/algebraic leg maps, not arbitrary finite deterministic edge maps; overlap is only 'factorization with resource bounds' at high abstraction.",
        "Information-flow lattices: Denning 1976 lattice model of secure information flow (security classes with join/meet); similar lattice vocabulary, different semantics (permission relation, not realizability of edge partitions).",
    ],
    "counterexamples_and_hidden_assumptions": [
        "Empty incoming set: BRIEF says a vertex with no incoming edges is a boundary source, but for an internal/non-boundary vertex the intersection over In(v)=empty is undefined. If empty intersection is taken as the universal relation (top), only constant messages are legal; if taken as identity (bottom), every map is legal (exact witness: 2 constant binary maps vs 4 binary maps on |X|=2). Must declare universal-relation convention.",
        "Decoupled tail/head relaxation accounting: if capacities are charged per edge copy, the relaxed minimum can exceed the true minimum and Delta can be negative; if shared, decoupling can give feasibility while global realization is impossible (exact |X|=2 witness, cap 2). Must state copies and cost accounting.",
        "Scalar class-count/rank inequality is strictly weaker than kernel containment: joint partition 012|3 and outgoing 01|23 have |out|=2<=|joint|=3 but no factorization (check scalar_rank_relaxation_unsound); individual class counts (2,2) determine neither meet size (4 or 2) nor realizability.",
        "Partition lattice is non-distributive on 3 points (M_3) and non-modular on 4 points (N_5); therefore scalar identities mimicking modular/distributive reasoning can fail; Shannon entropy inequalities are incomplete from 4 variables (Zhang-Yeung).",
        "Bit cost: log2 |image(m_e)| is not an integer for class counts 3,5,6,7,...; literal fixed-length binary edges cost ceil(log2 |image|). Mixing exact integer capacities with fractional bit sums is ambiguous.",
        "Fanout/copying: 'fanout is free copying of an outgoing message' does not say whether each copied outgoing edge still pays its own capacity cost; in standard network coding each edge carries its own symbols, a vertex does not get unlimited free copies across cut edges. Clarify local copying vs edge capacity.",
        "Topology optimization: for fixed G, the problem is finite partition CSP; if topology/universe U also allows a direct source-to-sink edge, many questions trivialize to |image(F)|. State whether G is fixed or optimized and whether direct edges are permitted.",
        "Boundary outputs/sources and decoding are uncharged; a boundary source with identity leg can emit F directly on one edge. No novelty in single-source/no-capacity cases.",
        "No time/state semantics: 'spacetime network' is a finite acyclic combinational DAG of functions m_e: X -> A_e; it has no sequential state, clock, feedback, or observation equivalence. Calling it spacetime invites confusion with CA spacetime/automata/behavioral systems; DAG depth is circuit depth, not physical time.",
        "Unrestricted local gates are essential: under linear, monotone, bounded-fan-in or circuit-size restricted gates the kernel condition is necessary but not sufficient; the BRIEF must keep this restriction explicit in every theorem.",
        "Local independence: if each vertex's local function g_{v,e} exists on the image tuples, global realization on a DAG follows by induction; cycles/feedback would need fixed-point semantics not provided.",
        "Cost scalarization: C_realizable depends on declared C (sum bits, max edge, depth, edge count); organization gap Delta is only meaningful after fixing C, G, capacities, alphabets, relaxation and copy accounting. The BRIEF's two-sentence definition is not yet a well-defined scalar.",
    ],
    "improved_hypotheses_scope": [
        "Rename the base object 'finite deterministic acyclic message network' (combinational finite-alphabet circuit/network code) unless explicit sequential time, state and causality are added.",
        "State the quotient-factorization lemma as a cited classical lemma (Armstrong / quotient universal property / Witsenhausen footprint), not as a discovery.",
        "Formalize global realizability as a monotone constraint satisfaction problem over Pi(X): for each vertex v, meet_{i in In(v)} pi_i <= pi_e (refinement order), sources constrain pi_I <= pi_e, outputs constrain meet_{i in In(j)} pi_i <= pi_Fj, capacities |pi_e| <= cap_e. Declare Pi(empty)=top universal relation.",
        "Declare the local relaxation explicitly as a separate object with copies of edge variables, exact cost functional counted once, and a proved map from every global realization to a relaxed object of the same cost; otherwise Delta sign is not guaranteed.",
        "Separate three regimes: (a) single-source or unlimited capacities (trivial); (b) finite fixed topology and finite X with bounded enumeration (finite certificates); (c) parameterized families as |X|, capacities or topology grow (requires analytic proofs; no finite check promotion).",
        "State the exact relation to deterministic zero-error network function computation and one-way/multiparty deterministic communication complexity; a two-party single-edge instance is Witsenhausen/Appuswamy footprint size.",
        "Distinguish exact partition realizability from scalar relaxations (class-count, cut, Shannon entropy, LP/polymatroid) and cite non-Shannon/invalid-cut-bound caveats; do not present the organization gap as a new phenomenon without separating it from known integrality/min-cut gaps.",
        "Keep tensor restriction/network coding linear theory and cybernetics/behavioral systems as contextual literature, not as special cases unless explicit functors/reductions and hypotheses are given.",
        "No 'unification' or completed-theory claim; scope as a finite exact deterministic specialization with at most bounded-X classification plus complexity/open problems.",
    ],
    "first_theorems": [
        "T1 (classical, cite): local quotient-factorization lemma for finite sets and joint kernels = meet; one-way footprint = row-equivalence classes.",
        "T2 (folklore, prove): global realizability on a finite DAG equivalently monotone Pi(X)-constraint system with declared capacities; exact equivalence to deterministic zero-error network code with arbitrary local gates.",
        "T3 (validity hypothesis): any scalar relaxation used for C_local_bounds must be a proved lower bound on every realization; cut-set entropy bounds require message/kernel equivalence assumptions and may be invalid for general function computation (Yang 2017 correction); Shannon-type inequalities are incomplete from 4 variables (Zhang-Yeung).",
        "T4 (unbounded gap transfer): via Appuswamy et al. Theorem IV.7, the min-cut/entropy lower bound can be arbitrarily loose for network computing; translate to the declared deterministic finite-alphabet setting only with explicit rate/block/finite-X hypotheses.",
        "T5 (bounded exact certificate): exhaustive enumeration for declared caps (e.g. |X|<=4 or <=5) computing exact C_realizable and C_local_bounds, with reproducible integer certificates; no asymptotic claim.",
        "T6 (complexity, open/conjecture): hardness of exact minimum-cost partition-lattice realization for declared fixed-topology/capacity families; compare Hastad tensor-rank NP-hardness and fixed-template CSP dichotomy without claiming direct implication.",
        "T7 (strictness/witness theorem): explicit finite network family where local decoupled or scalar relaxation is feasible but global realization is not, and where Delta>0; classify minimal witnesses.",
    ],
}

NOVELTY_VERDICTS = [
    {"id": "NV-01", "target": "BRIEF local vertex condition ker(intersection) subset ker(out)",
     "verdict": "classical_restatement", "basis": ["ARMSTRONG74", "NLAB_PARTITION", "APPUSWAMY11", "checks factorization_through_kernel/kernel_tuple_is_meet"]},
    {"id": "NV-02", "target": "BRIEF source/output kernel constraints", "verdict": "classical_restatement",
     "basis": ["quotient factorization", "APPUSWAMY11 Remark I.6", "check source_multi_leg_meet"]},
    {"id": "NV-03", "target": "two-party single-edge realization = deterministic one-way complexity / footprint",
     "verdict": "prior", "basis": ["WITSENHAUSEN76", "KOULGI03", "APPUSWAMY11", "check one_way_communication_rows"]},
    {"id": "NV-04", "target": "BRIEF global realization and capacities", "verdict": "prior_framework_special_case",
     "basis": ["APPUSWAMY11 Definitions I.1-I.5", "AHLSWEDE00", "LI_YEUNG_CAI03", "deterministic special case of network coding for computing"]},
    {"id": "NV-05", "target": "BRIEF organization gap as new phenomenon", "verdict": "prior_phenomenon",
     "basis": ["APPUSWAMY11 Theorem IV.7 (unbounded min-cut looseness)", "DOUGHERTY_FREILING_ZEGER05", "YANG17_CUTSET", "ZHANG_YEUNG98"]},
    {"id": "NV-06", "target": "partition lattice / class-count relaxation structure", "verdict": "classical_mathematics",
     "basis": ["NLAB_PARTITION/Birkhoff", "checks partition_lattice_m3_n5/class_counts_not_sufficient/scalar_rank_relaxation_unsound"]},
    {"id": "NV-07", "target": "database dependency overlap", "verdict": "prior",
     "basis": ["ARMSTRONG74", "FAGIN_KOLAITIS_POPA05"]},
    {"id": "NV-08", "target": "finite-state/behavioral/categorical overlap", "verdict": "qualified_analogy_only",
     "basis": ["MOORE56", "NERODE58", "WILLEMS07", "RUTTEN00", "FONG15", "SPIVAK_POLY22"]},
    {"id": "NV-09", "target": "cybernetic requisite variety/good regulator overlap", "verdict": "prior_analogy_not_instance",
     "basis": ["ASHBY58", "CONANT_ASHBY70"]},
    {"id": "NV-10", "target": "tensor restriction/rank overlap", "verdict": "qualified_analogy_only",
     "basis": ["CVZ18", "HASTAD90"]},
    {"id": "NV-11", "target": "CSP/complexity overlap", "verdict": "qualified_scope",
     "basis": ["ZHUK17", "BULATOV17", "HASTAD90"]},
    {"id": "NV-12", "target": "narrow possible contribution of programme", "verdict": "bounded_no_prior_match_in_executed_searches",
     "basis": ["exact finite partition-lattice optimization atlas with declared caps/relaxations/witnesses; no broad priority claim"]},
]

CLASH_REGISTER = [
    {"id": "R19AUD-C01", "severity": "major",
     "finding": "BRIEF foundational local equivalence and global partition formulation duplicate classical quotient factorization/FD/one-way footprint/network-computing models; BRIEF cites no prior art.",
     "required_revision": "Cite and align with Armstrong 1974, Witsenhausen 1976, Appuswamy et al. 2011, Ahlswede et al. 2000, Li-Yeung-Cai 2003; state classical lemmas as cited lemmas."},
    {"id": "R19AUD-C02", "severity": "major",
     "finding": "BRIEF organization gap is a special/analogous instance of known cut-set/entropy relaxation gap; min-cut bound can be arbitrarily loose (Appuswamy Thm IV.7), linear coding can be insufficient (DFE 2005), and some cut-set bounds are invalid (Yang 2017).",
     "required_revision": "Do not claim the gap phenomenon as new; define relaxation/cost precisely and cite prior gap results with exact theorem numbers/conditions."},
    {"id": "R19AUD-C03", "severity": "major",
     "finding": "Empty intersection of incoming kernels is undefined; universal-relation vs identity convention changes allowed messages (exact |X|=2 witness: 2 vs 4 binary maps).",
     "required_revision": "Declare intersection over empty family = universal relation (top) in ROUND19_BRIEF and all lanes."},
    {"id": "R19AUD-C04", "severity": "major",
     "finding": "Decoupled tail/head local relaxation has unspecified capacity/cost copy accounting; Delta can change sign or become negative unless every global realization maps to relaxed object of equal declared cost.",
     "required_revision": "Adopt an explicit restriction-map definition of relaxation with shared global cost and prove lower-bound property."},
    {"id": "R19AUD-C05", "severity": "moderate",
     "finding": "Partition lattice Pi(X) is non-distributive (Pi_3=M_3) and non-modular (Pi_4 contains N_5); scalar class-count/entropy cuts cannot characterize exact kernel containment; non-Shannon inequalities incomplete from 4 variables.",
     "required_revision": "Separate exact partition containment from scalar relaxations; never call scalar condition equivalent."},
    {"id": "R19AUD-C06", "severity": "moderate",
     "finding": "'Spacetime network' is an acyclic combinational DAG over one global input; no sequential state, clock or feedback. Behavioral/coalgebraic/automata literatures are not special cases without explicit time unrolling.",
     "required_revision": "Rename object or add explicit time/state/feedback semantics and hypotheses; state relation to CA spacetime and automata separately."},
    {"id": "R19AUD-C07", "severity": "moderate",
     "finding": "log2 |image| bit cost is fractional for non-power-of-two class counts; fixed-length binary wires require ceil(log2 |image|).",
     "required_revision": "Declare either integer class-count capacities or variable-length/fractional bit accounting; do not mix silently."},
    {"id": "R19AUD-C08", "severity": "moderate",
     "finding": "Fanout free copying and uncharged boundary functions ambiguity; whether copied edges pay capacity and whether topology is fixed/optimized changes triviality.",
     "required_revision": "State per-edge capacity charging, boundary resources, fixed vs optimized topology, direct-edge allowance."},
    {"id": "R19AUD-C09", "severity": "moderate",
     "finding": "No formal reduction/unification theorem links base model to tensor restriction, cybernetics, behavioral systems, categorical operads; those are analogies or require added linear/entropy/compositional structure.",
     "required_revision": "Remove unification overclaim; present as deterministic finite specialization with related literatures."},
    {"id": "R19AUD-C10", "severity": "minor",
     "finding": "Data exchange universal solutions/cores are homomorphism-minimal structures, not identical to partition-lattice CSP; overlap is dependency/FD vocabulary only.",
     "required_revision": "Cite as related literature, do not claim equivalence without a reduction."},
    {"id": "R19AUD-C11", "severity": "minor",
     "finding": "Gacs-Korner common information/Wyner and graph entropy are missing from BRIEF vocabulary; deterministic common function corresponds to join of kernels.",
     "required_revision": "Add common-information/graph-entropy discussion and deterministic special-case mapping."},
    {"id": "R19AUD-C12", "severity": "informational",
     "finding": "Hastad tensor rank NP-hardness does not directly imply hardness of finite-alphabet partition-lattice CSP; Zhuk/Bulatov dichotomy is for fixed finite templates whereas Pi(X) grows with |X|.",
     "required_revision": "State complexity claims as separate open problems/conjectures with reduction certificates."},
    {"id": "R19AUD-C13", "severity": "informational",
     "finding": "Provenance limits: DFE 2005 PDF 404, Bulatov PDF aborted, Witsenhausen/Korner/GK original PDFs not text-extracted; some quotes are secondary/search summaries.",
     "required_revision": "Coordinator should re-fetch primary PDFs before promoting any theorem-number citation from those records."},
]

RECOMMENDATIONS = [
    "Revise ROUND19_BRIEF to declare finite set-partition conventions (empty meet = top), exact capacity/cost accounting, fanout/copy charging, boundary resource charging, fixed vs optimized topology, and local-gate restrictions.",
    "Reframe the programme from 'Theory of Necessary Organization' unification to a declared finite deterministic specialization: minimum-cost deterministic zero-error message networks over Pi(X), with explicit relation to network computing/one-way communication/footprint.",
    "Add a mandatory prior-art paragraph/ledger to the final manuscript citing Armstrong 1974, Witsenhausen 1976, Korner 1973, Lovasz 1979, Gacs-Korner 1973, Koulgi et al. 2003, Ahlswede et al. 2000, Li-Yeung-Cai 2003, Appuswamy et al. 2011, Yang 2017, Zhang-Yeung 1998, Dougherty-Freiling-Zeger 2005, Moore 1956, Willems 2007, Rutten 2000, Ashby 1958, Conant-Ashby 1970, Denning 1976, Fagin-Kolaitis-Popa 2005, CVZ 2023, Hastad 1990.",
    "Define the local relaxation via a restriction map preserving declared cost; prove every global realization gives a relaxed feasible object of equal cost; state Delta only after that proof.",
    "Separate exact partition realizability from scalar class-count/cut/Shannon/polymatroid bounds; include exact finite counterexamples (M_3/N_5, class-count/meet witness, scalar inequality witness) in the manuscript.",
    "State three scope tiers (trivial single-source/unlimited; bounded finite exact enumeration; asymptotic families requiring analytic proofs) and forbid promotion of finite checks.",
    "For first theorems, designate T1-T2 as classical/folklore-with-proof, T3-T4 as prior-literature transfer under explicit hypotheses, T5 as bounded exact certificate, T6 complexity as open/conjecture, T7 witness classification as narrow candidate contribution.",
    "Rename 'spacetime network' or add explicit sequential time/state/feedback semantics before comparing to CA spacetime, automata minimization or behavioral systems.",
    "Add Gacs-Korner common information, graph entropy and Witsenhausen footprint to the model vocabulary; map deterministic joins/meets exactly.",
    "Keep cybernetics/good regulator as motivation/constraint analogy only; do not claim regulation/agency or a good-regulator theorem from the finite partition model.",
    "Keep tensor restriction/network coding linear theory as contextual prior art; if a reduction is claimed, specify linear/algebraic structures on edge alphabets and prove direction/hypotheses.",
    "Coordinator must re-fetch DFE 2005, Bulatov 2017, Witsenhausen 1976, Korner 1973 and Gacs-Korner 1973 primary texts before promoting exact theorem numbers from this lane's secondary records.",
]


def _read_root_text(rel: str) -> str:
    root = Path(__file__).resolve().parents[2]
    return (root / rel).read_text(encoding="utf-8")


def reconciliation_report() -> dict:
    """Read-only root-document snapshot and missing-prior-art marker checks."""
    root = Path(__file__).resolve().parents[2]
    files = ["ROUND19_BRIEF.md", "manuscript_cellular_spacetime.md",
             "README.md", "GOAL_SPEC.md", "STATUS.md"]
    hashes = {}
    sizes = {}
    texts = {}
    for rel in files:
        p = root / rel
        if p.exists():
            b = p.read_bytes()
            hashes[rel] = sha256_bytes(b)
            sizes[rel] = len(b)
            texts[rel] = b.decode("utf-8")
        else:
            hashes[rel] = "missing"
            sizes[rel] = 0
            texts[rel] = ""
    brief = texts.get("ROUND19_BRIEF.md", "")
    man = texts.get("manuscript_cellular_spacetime.md", "")
    markers = ["Armstrong", "Witsenhausen", "Korner", "Lovasz", "Appuswamy",
               "Ahlswede", "Zhang", "Yeung", "Myhill", "Nerode", "Willems",
               "Ashby", "Moore", "Gacs", "Hastad", "network coding",
               "partition lattice", "empty intersection"]
    brief_marker_counts = {m: brief.count(m) for m in markers}
    brief_has_citations = any(brief_marker_counts[m] > 0 for m in markers)
    brief_has_empty_intersection_rule = "empty intersection" in brief.lower()
    brief_has_cost_accounting_ambiguity_warning = ("copy" in brief.lower() and "capacity" in brief.lower())
    man_has_partition_network = ("ker(" in man or "partition" in man.lower())
    return {
        "root_files": [{"path": f, "sha256": hashes[f], "bytes": sizes[f]} for f in files],
        "brief_marker_counts": brief_marker_counts,
        "brief_has_prior_art_citations_in_marker_scan": bool(brief_has_citations),
        "brief_has_empty_intersection_rule": bool(brief_has_empty_intersection_rule),
        "brief_mentions_copy_and_capacity": bool(brief_has_cost_accounting_ambiguity_warning),
        "manuscript_mentions_partition_or_ker": bool(man_has_partition_network),
        "note": "Read-only snapshot at this worktree commit; root docs are coordinator-owned and not edited in this lane.",
    }


def open_ledger() -> list:
    return [
        "Exact complexity class of minimum-cost partition-lattice realization over declared topology/capacity families is open; no polynomial algorithm or hardness proof certified in this lane.",
        "Unbounded-gap transfer from Appuswamy et al. Theorem IV.7 to the BRIEF's exact finite-alphabet deterministic model with explicit capacities is not formally proved here; requires a block/rate-to-finite-X translation.",
        "Whether a clean narrow contribution survives (bounded-exact atlas + witness classification + complexity separation) requires coordinator/lane choice; no broad priority claim.",
        "Primary texts of DFE 2005, Bulatov 2017, Witsenhausen 1976, Korner 1973, Gacs-Korner 1973 were not all fetched as text; theorem numbers from those records require re-fetch.",
        "Categorical/operadic and tensor-network relations are only audited at abstract level; no functor/reduction theorem is established or refuted beyond scope mismatch.",
        "Finite checks cover small sets only (|X|<=4, 16 binary 2x2 matrices, Pi_3/Pi_4); they do not certify any asymptotic claim.",
    ]


def residual_risks() -> list:
    return [
        "Some quote transcriptions are ASCII paraphrases/OCR-normalized, not remote byte hashes; hashes bind declared strings only.",
        "Residual risk that older graph-entropy/Witsenhausen theorem numbers or Gacs-Korner terminology differ from secondary summaries; re-fetch before final manuscript citation.",
        "Search-bounded absence of prior match for the narrow atlas is not proof of novelty; other literatures (e.g. secret sharing/polymatroid network coding, index coding) may overlap further.",
        "Cost-accounting conventions in the BRIEF remain ambiguous until coordinator revision; different conventions yield different Delta signs.",
        "BRIEF's mention of 'unification' is not formal; our audit rejects formal unification claims but does not exhaustively prove no future reduction exists.",
        "Root docs/manifests are coordinator-owned; this lane does not register itself in tools/build_claims.py, tools/reproduce.sh or tools/verify_manifests.py.",
    ]


def _process_sources() -> list:
    out = []
    for spec in SOURCE_SPECS:
        rec = dict(spec)
        quotes = []
        for q in rec["quotes"]:
            qq = dict(q)
            qq["sha256"] = core.sha256_text(qq["text"])
            quotes.append(qq)
        rec["quotes"] = quotes
        payload = {k: v for k, v in rec.items() if k != "record_sha256"}
        rec["record_sha256"] = core.sha256_text(canonical_json(payload))
        out.append(rec)
    return out


def build_all() -> dict:
    checks = core.run_checks()
    sources = _process_sources()
    passed = sum(1 for c in checks if c["ok"])
    failed = [c["name"] for c in checks if not c["ok"]]
    summary = {
        "check_count": len(checks),
        "checks_passed": passed,
        "checks_failed": len(failed),
        "all_checks_passed": len(failed) == 0,
        "failed_checks": failed,
        "source_count": len(sources),
        "search_count": len(STARTUP_SEARCHES),
        "fetch_count": len(FETCH_RECORDS),
        "novelty_verdict_count": len(NOVELTY_VERDICTS),
        "clash_count": len(CLASH_REGISTER),
        "recommendation_count": len(RECOMMENDATIONS),
        "open_count": len(open_ledger()),
        "residual_risk_count": len(residual_risks()),
    }
    return {
        "definitions": {
            "lane_scope": "primary-source and adversarial audit of ROUND19_BRIEF foundational construction",
            "exact_arithmetic": "int/bool/finite-set partitions only; no floats, RNG, clock, third-party or sibling imports",
            "quote_hash_convention": "sha256 over declared ASCII transcription string (not remote PDF bytes)",
            "record_hash_convention": "sha256 over canonical sorted JSON of source record excluding record_sha256",
            "caps": {
                "X_size_checks": "<=4",
                "binary_2x2_communication_matrices": 16,
                "partition_lattices": [3, 4],
                "no_floats_rng_clock": True,
            },
        },
        "startup_searches": STARTUP_SEARCHES,
        "fetch_records": FETCH_RECORDS,
        "sources": sources,
        "checks": checks,
        "summary": summary,
        "critique": CRITIQUE,
        "novelty_verdicts": NOVELTY_VERDICTS,
        "clash_register": CLASH_REGISTER,
        "recommendations": RECOMMENDATIONS,
        "reconciliation": reconciliation_report(),
        "open_ledger": open_ledger(),
        "residual_risks": residual_risks(),
    }
