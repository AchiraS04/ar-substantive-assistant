"""Flag -> (rationale, standard, procedure, confidence) mapping.

Standards and confidence levels are taken verbatim from SPEC.md section 3.
Rationale and procedure wording follows USER_MANUAL.md section 5.
Flags are risk indicators requiring auditor judgment, never conclusions.
"""

REFERENCES = {
    "DATA_ANOMALY": {
        "rationale": "Date inconsistency (e.g. invoice dated after period-end) "
                     "signals the listing itself may be unreliable as audit evidence.",
        "standard": "TSA 500 / ISA 500",
        "procedure": "Investigate data integrity before relying on the listing.",
        "confidence": "High",
    },
    "PAST_DUE_90+": {
        "rationale": "Balance outstanding more than 90 days past due indicates "
                     "elevated recoverability risk.",
        "standard": "TFRS 9 / IFRS 9; TSA 315",
        "procedure": "Check subsequent receipts; assess adequacy of the allowance.",
        "confidence": "High",
    },
    "CONCENTRATION": {
        "rationale": "Customer represents more than 10% of total AR, concentrating "
                     "credit risk in a single counterparty.",
        "standard": "TSA 315; TFRS 9",
        "procedure": "Confirm the balance; assess the customer's credit standing.",
        "confidence": "High",
    },
    "RELATED_PARTY": {
        "rationale": "Related-party balance requires scrutiny of disclosure and "
                     "whether terms are at arm's length.",
        "standard": "TAS 24 / IAS 24; TSA 550",
        "procedure": "Check disclosure and arm's-length terms.",
        "confidence": "High",
    },
    "CREDIT_BALANCE": {
        "rationale": "Negative receivable may represent an overpayment or unapplied "
                     "credit that belongs in liabilities.",
        "standard": "TSA 500",
        "procedure": "Inspect the credit memo; consider reclassification.",
        "confidence": "Medium",
    },
    "ROUND_DOLLAR": {
        "rationale": "Unusually round large amount relative to the population may "
                     "indicate an estimated or fabricated entry.",
        "standard": "TSA 240 / ISA 240",
        "procedure": "Trace to supporting documents.",
        "confidence": "Medium",
    },
    "POSSIBLE_DUPLICATE_REVIEW": {
        "rationale": "Same customer and amount within a short window may be a "
                     "duplicate billing; repeat orders are a common innocent cause.",
        "standard": "TSA 240; TSA 500",
        "procedure": "Trace both invoices to source documents.",
        "confidence": "Low",
    },
}
