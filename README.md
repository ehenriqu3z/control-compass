# Control Compass

Ask a security question in plain English and get an answer based on the NIST SP 800-53 control catalog, with the control IDs named, or an honest "not covered."

> **Q:** Someone quit and their login still works. How fast do we have to shut it off?
>
> **A:** PS-4 covers this case. It requires your organization to cut off a departed employee's system access within a window it defines, and NIST leaves that window to you, so check your own policy for the value. Terminating or revoking the individual's authenticators and credentials is a separate PS-4 requirement, so confirm that the departed person's passwords and tokens were also dealt with.

**Status:** early and in progress. The right control is in the 10 sent to the model for 9 of 16 practice questions. The final test hasn't been run yet.

## Why

People describe security problems in everyday words. NIST's 1,014 controls are written in formal ones. In the question above, "someone quit" is "personnel termination" in the catalog, and keyword search ranked the right control 391st.

## How it works

```mermaid
flowchart LR
    Q[Question] --> ID{Names a control ID?}
    ID -->|Yes| L[Look it up]
    ID -->|No| V[Search by meaning]
    L --> C[10 controls]
    V --> C
    C --> M[Claude answers using only those controls]
    M --> S{Cites only what it was given?}
    S -->|Yes| A[Answer]
    S -->|No| W[Withheld]
```

When a question names a control ID, search by meaning fills the remaining places.

## Results so far

Measured on 16 practice questions that have an answer in the catalog. Each cell is how many had a correct control in the top 5 or top 10.

| Search method | Top 5 | Top 10 |
|---|---|---|
| Keyword (BM25) | 1 | 1 |
| Keyword + vector (reciprocal rank fusion) | 3 | 4 |
| **Vector** | **5** | **9** |

These are development scores on a small set, so a difference of one or two questions could be chance. Another 30 questions are held back for the final score, and the written answers haven't been graded yet.

## Run it

You need Python 3.13 and access to the Claude API. Asking a question costs a small fraction of a cent.

```bash
git clone https://github.com/ehenriqu3z/control-compass.git
cd control-compass
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python download.py    # get the NIST catalog
python parse.py       # clean it into 1,014 records
python embed.py       # prepare them for search
```

Score the search methods (no API access needed):

```bash
python evaluate.py
```

Ask Claude the sample questions. To ask your own, edit the list at the bottom of `answer.py`.

```bash
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
python answer.py
```

## Decisions

- **One chunk per control.** Each control is already a complete idea with its own ID, so splitting it would separate requirements from their source.
- **No hybrid search.** I expected combining keyword and vector search to win. It scored lower, because the keyword rankings were mostly noise on everyday language. Exact control IDs are looked up directly instead.
- **No vector database.** With 1,014 controls, a NumPy array is enough.
- **Citations are checked in code.** The prompt asks Claude to use only the controls provided. The code then withholds any answer that names a control it wasn't given.

## Where it fails

Three practice questions where the expected control wasn't in the top 10:

| Question | Expected | Top result | What likely went wrong |
|---|---|---|---|
| "The same person can set up a new vendor and approve the payment to them. Is that a problem?" | AC-5, Separation of Duties | IA-5(5), Change Authenticators Prior to Delivery | The question describes the risk without naming the idea behind it |
| "if our data center floods where are we supposed to run things from?" | CP-7, Alternate Processing Site | SC-5(2), Capacity, Bandwidth, and Redundancy | It found capacity and backup topics but not the alternate site |
| "we're sending a pile of old laptops to recycling. do we have to do anything to them first?" | MP-6, Media Sanitization | MP-6(1), an enhancement of MP-6 | A near miss: right topic, but not the main control |

## Limitations

- **Not audit or compliance advice.** Check every answer against the catalog.
- **It can misstate a real control.** The code confirms that a cited control was provided, not that the claim about it is right.
- **"Not covered" can be wrong.** It means none of the controls that search found answer the question.
- **The test questions are mostly AI-drafted.** I reviewed them, but real users may ask differently.
- **Four long controls, including AC-2, are partly cut off** by the search model's length limit.
- **It covers NIST SP 800-53 only,** not SOX, PCI DSS, ISO 27001 or your company's policies.

## Next

- Translate everyday questions into NIST's terms before searching
- Grade the written answers, then run the 30 held-back questions
- Build a simple web page

## Data

[NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), release 5.2.0, from NIST's [OSCAL content repository](https://github.com/usnistgov/oscal-content). This project isn't affiliated with or endorsed by NIST.
