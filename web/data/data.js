window.VERICLAIM_DATA = {
 "disclaimer": "Prototype, not a real insurance decision.",
 "claims": [
  {
   "claim_id": "CLM-SYN-001",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-SYN-001",
    "decision": "covered",
    "route": "automatic",
    "fraud_score": 0.0,
    "fraud_label": "low",
    "fraud_signals": [],
    "eligible_amount_eur": 1550.0,
    "citations": [
     "C-01",
     "C-05",
     "ev-form-incident-date",
     "ev-pdf-estimate-amount",
     "ev-policy-deductible"
    ],
    "confidence": 0.99,
    "needs_human_review": false,
    "explanation": "Covered. Eligible amount is the estimate of 1850 EUR minus the deductible of 300 EUR.",
    "errors": []
   },
   "rule": {
    "id": 5,
    "name": "covered, deductible subtracted (clauses C-01 and C-05)"
   },
   "evidence_store": {
    "claim_id": "CLM-SYN-001",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-001/incident/date",
      "claim": "The declared incident date is 2026-11-17.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-17"
      }
     },
     {
      "evidence_id": "ev-form-incident-type",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-001/incident/type",
      "claim": "The declared incident type is 'collision'.",
      "confidence": 1.0,
      "attributes": {
       "incident_type": "collision"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-001/estimated_amount_eur",
      "claim": "The declared estimated amount is 1850 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 1850.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-001/incident/description",
      "claim": "The claimant describes the incident as: \"Lateral impact while parking.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Lateral impact while parking."
      }
     },
     {
      "evidence_id": "ev-policy-period",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/effective_from..effective_to",
      "claim": "Policy POL-SYN-AUTO-001 is effective from 2026-01-01 to 2026-12-31.",
      "confidence": 1.0,
      "attributes": {
       "policy_id": "POL-SYN-AUTO-001",
       "effective_from": "2026-01-01",
       "effective_to": "2026-12-31"
      }
     },
     {
      "evidence_id": "ev-policy-coverage",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/coverage",
      "claim": "Policy POL-SYN-AUTO-001 covers: collision_damage, theft, glass.",
      "confidence": 1.0,
      "attributes": {
       "coverage": [
        "collision_damage",
        "theft",
        "glass"
       ]
      }
     },
     {
      "evidence_id": "ev-policy-deductible",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/deductible_eur",
      "claim": "Policy POL-SYN-AUTO-001 has a deductible of 300 EUR.",
      "confidence": 1.0,
      "attributes": {
       "deductible_eur": 300.0
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-amount",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Montant total TTC",
      "claim": "The repair estimate states a total amount of 1850 EUR.",
      "confidence": 0.99,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-date",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Date du devis",
      "claim": "The repair estimate is dated 2026-11-18.",
      "confidence": 0.99,
      "attributes": {
       "estimate_date": "2026-11-18"
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-zone",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Zone",
      "claim": "The repair estimate covers: aile avant gauche et portiere avant gauche.",
      "confidence": 0.99,
      "attributes": {
       "zone": "aile avant gauche et portiere avant gauche"
      }
     },
     {
      "evidence_id": "ev-photo-left-side",
      "source_type": "image",
      "source_ref": "damage-left-side.svg#damage",
      "claim": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
      "confidence": 0.9,
      "attributes": {
       "damaged": true,
       "severity": "moderate",
       "sides": [
        "front",
        "left",
        "side"
       ],
       "damage_ratio": 0.07
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.0,
     "signals": []
    },
    "consistency": {
     "status": "consistent",
     "issues": []
    }
   },
   "timings_ms": {
    "validation": 0.499,
    "form": 0.159,
    "estimate": 2.505,
    "vision": 2.996,
    "rag": 0.768,
    "consistency": 0.136,
    "fraud": 0.732,
    "store": 0.865,
    "arbiter": 0.143,
    "citation_check": 0.065,
    "rag_check": 0.543,
    "total": 10.06
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.499,
     "output_ids": [],
     "summary": "0 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 0.159,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-incident-type",
      "ev-form-amount",
      "ev-form-description",
      "ev-policy-period",
      "ev-policy-coverage",
      "ev-policy-deductible"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "estimate",
     "status": "ok",
     "duration_ms": 2.505,
     "output_ids": [
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-pdf-estimate-zone"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 2.996,
     "output_ids": [
      "ev-photo-left-side"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.768,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 0.136,
     "output_ids": [],
     "summary": "consistent, 0 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 0.732,
     "output_ids": [],
     "summary": "score 0, 0 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.865,
     "output_ids": [],
     "summary": "16 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 0.143,
     "output_ids": [
      "C-01",
      "C-05",
      "ev-form-incident-date",
      "ev-pdf-estimate-amount",
      "ev-policy-deductible"
     ],
     "summary": "covered/automatic by rule 5",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 0.065,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 0.543,
     "output_ids": [],
     "summary": "v1 agrees: False; v2 agrees: False",
     "error": null
    }
   ],
   "rag": {
    "query": "collision Lateral impact while parking.",
    "bm25_top3": [
     "C-02",
     "C-01"
    ],
    "rule_clauses": [
     "C-01",
     "C-05"
    ],
    "recall": 0.5,
    "agrees": false,
    "v2": {
     "query": "collision",
     "bm25_top3": [
      "C-02",
      "C-01"
     ],
     "rule_clauses": [
      "C-01",
      "C-05"
     ],
     "recall": 0.5,
     "agrees": false
    }
   },
   "rag_agrees_with_rules": false,
   "rag_v2_agrees_with_rules": false,
   "result_file": "results/CLM-SYN-001.json",
   "counterfactual": {
    "changed": false,
    "edits": [],
    "new_decision": null,
    "single_edit_effects": [],
    "tried": [],
    "all_fixes": null,
    "sentence": "No small change of the evidences would change the decision (covered, automatic). There is no contradiction to resolve between the form and the estimate."
   },
   "second_opinion": {
    "fraud_model": {
     "probability": 0.005,
     "high_risk": false
    },
    "hints": {}
   },
   "second_opinion_text": "fraud model 0.01 (low risk)",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "covered / automatic",
      "detail": "Covered. Eligible amount is the estimate of 1850 EUR minus the deductible of 300 EUR."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "detail": "covered, deductible subtracted (clauses C-01 and C-05)"
     },
     {
      "id": "C-01",
      "kind": "clause",
      "label": "C-01",
      "detail": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-01",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 3",
      "detail": "## Clause C-01 - Collision damage"
     },
     {
      "id": "C-05",
      "kind": "clause",
      "label": "C-05",
      "detail": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-05",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-05",
       "file": "auto-policy-synthetic.md",
       "line_no": 19,
       "text": "## Clause C-05 - Deductible",
       "context": [
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        },
        {
         "line_no": 19,
         "text": "## Clause C-05 - Deductible"
        },
        {
         "line_no": 20,
         "text": ""
        },
        {
         "line_no": 21,
         "text": "When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount."
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 19",
      "detail": "## Clause C-05 - Deductible"
     },
     {
      "id": "ev-form-incident-date",
      "kind": "evidence",
      "label": "ev-form-incident-date",
      "detail": "The declared incident date is 2026-11-17.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-incident-date",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-001/incident/date",
       "file": "claims.json",
       "line_no": 5,
       "text": "\"incident\": { \"date\": \"2026-11-17\", \"type\": \"collision\", \"description\": \"Lateral impact while parking.\" },",
       "context": [
        {
         "line_no": 2,
         "text": "  {"
        },
        {
         "line_no": 3,
         "text": "    \"claim_id\": \"CLM-SYN-001\","
        },
        {
         "line_no": 4,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-001\","
        },
        {
         "line_no": 5,
         "text": "    \"incident\": { \"date\": \"2026-11-17\", \"type\": \"collision\", \"description\": \"Lateral impact while parking.\" },"
        },
        {
         "line_no": 6,
         "text": "    \"estimated_amount_eur\": 1850,"
        },
        {
         "line_no": 7,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 8,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      },
      "label": "claims.json line 5",
      "detail": "\"incident\": { \"date\": \"2026-11-17\", \"type\": \"collision\", \"description\": \"Lateral impact while parking.\" },"
     },
     {
      "id": "ev-pdf-estimate-amount",
      "kind": "evidence",
      "label": "ev-pdf-estimate-amount",
      "detail": "The repair estimate states a total amount of 1850 EUR.",
      "source_type": "pdf",
      "confidence": 0.99
     },
     {
      "id": "src:ev-pdf-estimate-amount",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Montant total TTC",
       "file": "repair-estimate.txt",
       "line_no": 5,
       "text": "Montant total TTC: 1850 EUR",
       "context": [
        {
         "line_no": 2,
         "text": "Reference: DEV-001"
        },
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      },
      "label": "repair-estimate.txt line 5",
      "detail": "Montant total TTC: 1850 EUR"
     },
     {
      "id": "ev-policy-deductible",
      "kind": "evidence",
      "label": "ev-policy-deductible",
      "detail": "Policy POL-SYN-AUTO-001 has a deductible of 300 EUR.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:ev-policy-deductible",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "policies.json#/POL-SYN-AUTO-001/deductible_eur",
       "file": "policies.json",
       "line_no": 8,
       "text": "\"deductible_eur\": 300",
       "context": [
        {
         "line_no": 5,
         "text": "    \"effective_from\": \"2026-01-01\","
        },
        {
         "line_no": 6,
         "text": "    \"effective_to\": \"2026-12-31\","
        },
        {
         "line_no": 7,
         "text": "    \"coverage\": [\"collision_damage\", \"theft\", \"glass\"],"
        },
        {
         "line_no": 8,
         "text": "    \"deductible_eur\": 300"
        },
        {
         "line_no": 9,
         "text": "  },"
        },
        {
         "line_no": 10,
         "text": "  {"
        },
        {
         "line_no": 11,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-002\","
        }
       ]
      },
      "label": "policies.json line 8",
      "detail": "\"deductible_eur\": 300"
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-01"
     },
     {
      "from": "C-01",
      "to": "src:C-01"
     },
     {
      "from": "rule",
      "to": "C-05"
     },
     {
      "from": "C-05",
      "to": "src:C-05"
     },
     {
      "from": "rule",
      "to": "ev-form-incident-date"
     },
     {
      "from": "ev-form-incident-date",
      "to": "src:ev-form-incident-date"
     },
     {
      "from": "rule",
      "to": "ev-pdf-estimate-amount"
     },
     {
      "from": "ev-pdf-estimate-amount",
      "to": "src:ev-pdf-estimate-amount"
     },
     {
      "from": "rule",
      "to": "ev-policy-deductible"
     },
     {
      "from": "ev-policy-deductible",
      "to": "src:ev-policy-deductible"
     }
    ],
    "chains": [
     {
      "citation": "C-01",
      "decision": "covered / automatic",
      "rule": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "evidence": {
       "evidence_id": "ev-clause-c-01",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-01",
       "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-01",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "C-05",
      "decision": "covered / automatic",
      "rule": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "evidence": {
       "evidence_id": "ev-clause-c-05",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-05",
       "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-05",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-05",
       "file": "auto-policy-synthetic.md",
       "line_no": 19,
       "text": "## Clause C-05 - Deductible",
       "context": [
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        },
        {
         "line_no": 19,
         "text": "## Clause C-05 - Deductible"
        },
        {
         "line_no": 20,
         "text": ""
        },
        {
         "line_no": 21,
         "text": "When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount."
        }
       ]
      }
     },
     {
      "citation": "ev-form-incident-date",
      "decision": "covered / automatic",
      "rule": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "evidence": {
       "evidence_id": "ev-form-incident-date",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-SYN-001/incident/date",
       "claim": "The declared incident date is 2026-11-17.",
       "confidence": 1.0,
       "attributes": {
        "incident_date": "2026-11-17"
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-001/incident/date",
       "file": "claims.json",
       "line_no": 5,
       "text": "\"incident\": { \"date\": \"2026-11-17\", \"type\": \"collision\", \"description\": \"Lateral impact while parking.\" },",
       "context": [
        {
         "line_no": 2,
         "text": "  {"
        },
        {
         "line_no": 3,
         "text": "    \"claim_id\": \"CLM-SYN-001\","
        },
        {
         "line_no": 4,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-001\","
        },
        {
         "line_no": 5,
         "text": "    \"incident\": { \"date\": \"2026-11-17\", \"type\": \"collision\", \"description\": \"Lateral impact while parking.\" },"
        },
        {
         "line_no": 6,
         "text": "    \"estimated_amount_eur\": 1850,"
        },
        {
         "line_no": 7,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 8,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      }
     },
     {
      "citation": "ev-pdf-estimate-amount",
      "decision": "covered / automatic",
      "rule": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "evidence": {
       "evidence_id": "ev-pdf-estimate-amount",
       "source_type": "pdf",
       "source_ref": "repair-estimate.txt#Montant total TTC",
       "claim": "The repair estimate states a total amount of 1850 EUR.",
       "confidence": 0.99,
       "attributes": {
        "amount_eur": 1850
       }
      },
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Montant total TTC",
       "file": "repair-estimate.txt",
       "line_no": 5,
       "text": "Montant total TTC: 1850 EUR",
       "context": [
        {
         "line_no": 2,
         "text": "Reference: DEV-001"
        },
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      }
     },
     {
      "citation": "ev-policy-deductible",
      "decision": "covered / automatic",
      "rule": "Rule 5: covered, deductible subtracted (clauses C-01 and C-05)",
      "evidence": {
       "evidence_id": "ev-policy-deductible",
       "source_type": "contract",
       "source_ref": "policies.json#/POL-SYN-AUTO-001/deductible_eur",
       "claim": "Policy POL-SYN-AUTO-001 has a deductible of 300 EUR.",
       "confidence": 1.0,
       "attributes": {
        "deductible_eur": 300.0
       }
      },
      "source": {
       "found": true,
       "ref": "policies.json#/POL-SYN-AUTO-001/deductible_eur",
       "file": "policies.json",
       "line_no": 8,
       "text": "\"deductible_eur\": 300",
       "context": [
        {
         "line_no": 5,
         "text": "    \"effective_from\": \"2026-01-01\","
        },
        {
         "line_no": 6,
         "text": "    \"effective_to\": \"2026-12-31\","
        },
        {
         "line_no": 7,
         "text": "    \"coverage\": [\"collision_damage\", \"theft\", \"glass\"],"
        },
        {
         "line_no": 8,
         "text": "    \"deductible_eur\": 300"
        },
        {
         "line_no": 9,
         "text": "  },"
        },
        {
         "line_no": 10,
         "text": "  {"
        },
        {
         "line_no": 11,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-002\","
        }
       ]
      }
     }
    ]
   },
   "network": null,
   "household": null,
   "zones": {
    "declared": {
     "evidence": "ev-form-description",
     "sides": [
      "side"
     ]
    },
    "estimate": {
     "evidence": "ev-pdf-estimate-zone",
     "sides": [
      "front",
      "left"
     ]
    },
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "sides": [
       "front",
       "left",
       "side"
      ],
      "damaged": true
     }
    ],
    "voice": null
   },
   "media": {
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "file": "media/CLM-SYN-001/damage-left-side.svg",
      "caption": "ev-photo-left-side: The photo damage-left-side.svg shows moderate damage (front/left/side)."
     }
    ],
    "voice": null
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-SYN-001\n\nDear policyholder,\n\nBased on the documents received, your claim appears to be covered.\nThe eligible amount is 1550 EUR.\n\nReason: Covered. Eligible amount is the estimate of 1850 EUR minus the deductible of 300 EUR.\n\nContract clauses applied:\n- C-01: Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.\n- C-05: Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.\n\nNo further action is needed from you at this stage.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-SYN-001\n\nMadame, Monsieur,\n\nD'après les documents reçus, votre sinistre semble être couvert.\nLe montant éligible est de 1550 EUR.\n\nMotif: Le montant éligible correspond au devis de réparation (1850 EUR) moins la franchise (300 EUR).\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-01: Dommages de collision: les dommages de collision sont couverts lorsque l'incident survient entre les dates d'effet de la police et que les dommages déclarés sont cohérents avec l'événement déclaré.\n- C-05: Franchise: lorsqu'un sinistre couvert est accepté, la franchise prévue par la police est déduite du montant de réparation admissible.\n\nAucune démarche n'est nécessaire de votre part à ce stade.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 1,
    "hash": "e8f88ea2f5c8b42e9319adc5163fc7dae6959ec8c646dd4d36563eccf4f29e3d",
    "prev_hash": "0000000000000000000000000000000000000000000000000000000000000000",
    "decision_digest": "5a5b1f5cebc85631c66997159025f47a7cb6898309dbc98d62dc5de1d84b5953"
   }
  },
  {
   "claim_id": "CLM-SYN-002",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-SYN-002",
    "decision": "undetermined",
    "route": "human_review",
    "fraud_score": 0.0,
    "fraud_label": "unknown",
    "fraud_signals": [],
    "eligible_amount_eur": null,
    "citations": [
     "C-03",
     "ev-validation-missing-estimate"
    ],
    "confidence": 1.0,
    "needs_human_review": true,
    "explanation": "Required evidence is missing or unusable (repair estimate missing (no .txt or .pdf attachment); needs_human_review in validation; missing ev-pdf-estimate-amount). Missing evidence does not prove fraud; a human must review the claim.",
    "errors": [
     {
      "state": "needs_human_review",
      "step": "validation",
      "detail": "repair estimate missing (no .txt or .pdf attachment)"
     }
    ]
   },
   "rule": {
    "id": 1,
    "name": "required evidence is missing or unusable (clause C-03)"
   },
   "evidence_store": {
    "claim_id": "CLM-SYN-002",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-validation-missing-estimate",
      "source_type": "form",
      "source_ref": "CLM-SYN-002#/attachments",
      "claim": "Validation problem (needs_human_review): repair estimate missing (no .txt or .pdf attachment)",
      "confidence": 1.0,
      "attributes": {
       "state": "needs_human_review",
       "detail": "repair estimate missing (no .txt or .pdf attachment)"
      }
     },
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-002/incident/date",
      "claim": "The declared incident date is 2026-11-20.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-20"
      }
     },
     {
      "evidence_id": "ev-form-incident-type",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-002/incident/type",
      "claim": "The declared incident type is 'collision'.",
      "confidence": 1.0,
      "attributes": {
       "incident_type": "collision"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-002/estimated_amount_eur",
      "claim": "The declared estimated amount is 4200 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 4200.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-002/incident/description",
      "claim": "The claimant describes the incident as: \"Front impact at low speed.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Front impact at low speed."
      }
     },
     {
      "evidence_id": "ev-policy-period",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-002/effective_from..effective_to",
      "claim": "Policy POL-SYN-AUTO-002 is effective from 2026-01-01 to 2026-12-31.",
      "confidence": 1.0,
      "attributes": {
       "policy_id": "POL-SYN-AUTO-002",
       "effective_from": "2026-01-01",
       "effective_to": "2026-12-31"
      }
     },
     {
      "evidence_id": "ev-policy-coverage",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-002/coverage",
      "claim": "Policy POL-SYN-AUTO-002 covers: collision_damage, theft, glass.",
      "confidence": 1.0,
      "attributes": {
       "coverage": [
        "collision_damage",
        "theft",
        "glass"
       ]
      }
     },
     {
      "evidence_id": "ev-policy-deductible",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-002/deductible_eur",
      "claim": "Policy POL-SYN-AUTO-002 has a deductible of 500 EUR.",
      "confidence": 1.0,
      "attributes": {
       "deductible_eur": 500.0
      }
     },
     {
      "evidence_id": "ev-photo-front-bumper",
      "source_type": "image",
      "source_ref": "damage-front-bumper.svg#title",
      "claim": "The photo damage-front-bumper.svg shows no notable damage (front).",
      "confidence": 0.86,
      "attributes": {
       "damaged": false,
       "severity": "none",
       "sides": [
        "front"
       ],
       "damage_ratio": 0.0
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.0,
     "signals": []
    },
    "consistency": {
     "status": "ambiguous",
     "issues": [
      "Damage is declared (ev-form-description) but no photo shows any (ev-photo-front-bumper); it may be another angle, so a human should look."
     ]
    }
   },
   "timings_ms": {
    "validation": 0.546,
    "form": 0.866,
    "vision": 3.194,
    "rag": 0.222,
    "consistency": 2.353,
    "fraud": 2.097,
    "store": 0.79,
    "arbiter": 2.956,
    "citation_check": 0.905,
    "rag_check": 1.738,
    "total": 16.247
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.546,
     "output_ids": [
      "ev-validation-missing-estimate"
     ],
     "summary": "1 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 0.866,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-incident-type",
      "ev-form-amount",
      "ev-form-description",
      "ev-policy-period",
      "ev-policy-coverage",
      "ev-policy-deductible"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 3.194,
     "output_ids": [
      "ev-photo-front-bumper"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.222,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 2.353,
     "output_ids": [],
     "summary": "ambiguous, 1 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 2.097,
     "output_ids": [],
     "summary": "score 0, 0 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.79,
     "output_ids": [],
     "summary": "14 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 2.956,
     "output_ids": [
      "C-03",
      "ev-validation-missing-estimate"
     ],
     "summary": "undetermined/human_review by rule 1",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 0.905,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 1.738,
     "output_ids": [],
     "summary": "v1 agrees: False; v2 agrees: True",
     "error": null
    }
   ],
   "rag": {
    "query": "collision Front impact at low speed.",
    "bm25_top3": [
     "C-02",
     "C-01"
    ],
    "rule_clauses": [
     "C-03"
    ],
    "recall": 0.0,
    "agrees": false,
    "v2": {
     "query": "collision Damage is declared () but no photo shows any (); it may be another angle, so a human should look. needs human review repair estimate missing (no .txt or .pdf attachment)",
     "bm25_top3": [
      "C-03",
      "C-04",
      "C-01"
     ],
     "rule_clauses": [
      "C-03"
     ],
     "recall": 1.0,
     "agrees": true
    }
   },
   "rag_agrees_with_rules": false,
   "rag_v2_agrees_with_rules": true,
   "result_file": "results/CLM-SYN-002.json",
   "counterfactual": {
    "changed": false,
    "edits": [],
    "new_decision": null,
    "single_edit_effects": [],
    "tried": [],
    "all_fixes": null,
    "sentence": "No small change of the evidences would change the decision (undetermined, human_review). Fix the file first: repair estimate missing (no .txt or .pdf attachment) (ev-validation-missing-estimate)."
   },
   "second_opinion": {
    "fraud_model": {
     "probability": 0.006,
     "high_risk": false
    },
    "hints": {}
   },
   "second_opinion_text": "fraud model 0.01 (low risk)",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "undetermined / human_review",
      "detail": "Required evidence is missing or unusable (repair estimate missing (no .txt or .pdf attachment); needs_human_review in validation; missing ev-pdf-estimate-amount). Missing evidence does not prove fraud; a human must review the claim."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "detail": "required evidence is missing or unusable (clause C-03)"
     },
     {
      "id": "C-03",
      "kind": "clause",
      "label": "C-03",
      "detail": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-03",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-03",
       "file": "auto-policy-synthetic.md",
       "line_no": 11,
       "text": "## Clause C-03 - Evidence requirement",
       "context": [
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        },
        {
         "line_no": 11,
         "text": "## Clause C-03 - Evidence requirement"
        },
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 11",
      "detail": "## Clause C-03 - Evidence requirement"
     },
     {
      "id": "ev-validation-missing-estimate",
      "kind": "evidence",
      "label": "ev-validation-missing-estimate",
      "detail": "Validation problem (needs_human_review): repair estimate missing (no .txt or .pdf attachment)",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-validation-missing-estimate",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "CLM-SYN-002#/attachments",
       "file": "claims.json",
       "line_no": 15,
       "text": "\"attachments\": [\"../sample-claim/damage-front-bumper.svg\"],",
       "context": [
        {
         "line_no": 12,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-002\","
        },
        {
         "line_no": 13,
         "text": "    \"incident\": { \"date\": \"2026-11-20\", \"type\": \"collision\", \"description\": \"Front impact at low speed.\" },"
        },
        {
         "line_no": 14,
         "text": "    \"estimated_amount_eur\": 4200,"
        },
        {
         "line_no": 15,
         "text": "    \"attachments\": [\"../sample-claim/damage-front-bumper.svg\"],"
        },
        {
         "line_no": 16,
         "text": "    \"reported_by\": \"policyholder\""
        },
        {
         "line_no": 17,
         "text": "  },"
        },
        {
         "line_no": 18,
         "text": "  {"
        }
       ]
      },
      "label": "claims.json line 15",
      "detail": "\"attachments\": [\"../sample-claim/damage-front-bumper.svg\"],"
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-03"
     },
     {
      "from": "C-03",
      "to": "src:C-03"
     },
     {
      "from": "rule",
      "to": "ev-validation-missing-estimate"
     },
     {
      "from": "ev-validation-missing-estimate",
      "to": "src:ev-validation-missing-estimate"
     }
    ],
    "chains": [
     {
      "citation": "C-03",
      "decision": "undetermined / human_review",
      "rule": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-03",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-03",
       "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-03",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-03",
       "file": "auto-policy-synthetic.md",
       "line_no": 11,
       "text": "## Clause C-03 - Evidence requirement",
       "context": [
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        },
        {
         "line_no": 11,
         "text": "## Clause C-03 - Evidence requirement"
        },
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "ev-validation-missing-estimate",
      "decision": "undetermined / human_review",
      "rule": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "evidence": {
       "evidence_id": "ev-validation-missing-estimate",
       "source_type": "form",
       "source_ref": "CLM-SYN-002#/attachments",
       "claim": "Validation problem (needs_human_review): repair estimate missing (no .txt or .pdf attachment)",
       "confidence": 1.0,
       "attributes": {
        "state": "needs_human_review",
        "detail": "repair estimate missing (no .txt or .pdf attachment)"
       }
      },
      "source": {
       "found": true,
       "ref": "CLM-SYN-002#/attachments",
       "file": "claims.json",
       "line_no": 15,
       "text": "\"attachments\": [\"../sample-claim/damage-front-bumper.svg\"],",
       "context": [
        {
         "line_no": 12,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-002\","
        },
        {
         "line_no": 13,
         "text": "    \"incident\": { \"date\": \"2026-11-20\", \"type\": \"collision\", \"description\": \"Front impact at low speed.\" },"
        },
        {
         "line_no": 14,
         "text": "    \"estimated_amount_eur\": 4200,"
        },
        {
         "line_no": 15,
         "text": "    \"attachments\": [\"../sample-claim/damage-front-bumper.svg\"],"
        },
        {
         "line_no": 16,
         "text": "    \"reported_by\": \"policyholder\""
        },
        {
         "line_no": 17,
         "text": "  },"
        },
        {
         "line_no": 18,
         "text": "  {"
        }
       ]
      }
     }
    ]
   },
   "network": null,
   "household": null,
   "zones": {
    "declared": {
     "evidence": "ev-form-description",
     "sides": [
      "front"
     ]
    },
    "estimate": null,
    "photos": [
     {
      "evidence": "ev-photo-front-bumper",
      "sides": [
       "front"
      ],
      "damaged": false
     }
    ],
    "voice": null
   },
   "media": {
    "photos": [
     {
      "evidence": "ev-photo-front-bumper",
      "file": "media/CLM-SYN-002/damage-front-bumper.svg",
      "caption": "ev-photo-front-bumper: The photo damage-front-bumper.svg shows no notable damage (front)."
     }
    ],
    "voice": null
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-SYN-002\n\nDear policyholder,\n\nWe could not reach a final decision on your claim with the documents received.\n\nReason: Some information in your file needs to be checked.\n\nContract clauses applied:\n- C-03 (internal review procedure)\n\nA claims handler will review your file and contact you if more information is needed.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-SYN-002\n\nMadame, Monsieur,\n\nNous n'avons pas pu prendre de décision définitive sur votre sinistre avec les documents reçus.\n\nMotif: Certaines informations de votre dossier doivent être vérifiées.\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-03 (procédure interne de vérification)\n\nUn gestionnaire examinera votre dossier et vous contactera si des informations complémentaires sont nécessaires.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 2,
    "hash": "bd1bdaffcc87b6917340711f68cd1bc2fb08c6f49d77532cfae5f0dea7554d2d",
    "prev_hash": "e8f88ea2f5c8b42e9319adc5163fc7dae6959ec8c646dd4d36563eccf4f29e3d",
    "decision_digest": "401653d08f23cfe5de0f74c8b7e14337d8728cee7e0cb90961cf458ae01054f8"
   }
  },
  {
   "claim_id": "CLM-SYN-003",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-SYN-003",
    "decision": "undetermined",
    "route": "fraud_review",
    "fraud_score": 0.8,
    "fraud_label": "high",
    "fraud_signals": [
     "Indicator: declared amount 9800 EUR (ev-form-amount) and estimate amount 1850 EUR (ev-pdf-estimate-amount) differ by more than 15%.",
     "Indicator: estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date)."
    ],
    "eligible_amount_eur": null,
    "citations": [
     "C-01",
     "C-04",
     "ev-form-amount",
     "ev-pdf-estimate-amount",
     "ev-pdf-estimate-date",
     "ev-form-incident-date"
    ],
    "confidence": 0.99,
    "needs_human_review": true,
    "explanation": "Fraud indicators need a human check (score 0.80, consistency inconsistent). Indicators are not proof of fraud. Declared amount 9800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount). Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date).",
    "errors": []
   },
   "rule": {
    "id": 4,
    "name": "contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)"
   },
   "evidence_store": {
    "claim_id": "CLM-SYN-003",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-003/incident/date",
      "claim": "The declared incident date is 2026-11-25.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-25"
      }
     },
     {
      "evidence_id": "ev-form-incident-type",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-003/incident/type",
      "claim": "The declared incident type is 'collision'.",
      "confidence": 1.0,
      "attributes": {
       "incident_type": "collision"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-003/estimated_amount_eur",
      "claim": "The declared estimated amount is 9800 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 9800.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-003/incident/description",
      "claim": "The claimant describes the incident as: \"Major damage reported after an alleged overnight incident.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Major damage reported after an alleged overnight incident."
      }
     },
     {
      "evidence_id": "ev-policy-period",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-003/effective_from..effective_to",
      "claim": "Policy POL-SYN-AUTO-003 is effective from 2026-06-01 to 2026-12-31.",
      "confidence": 1.0,
      "attributes": {
       "policy_id": "POL-SYN-AUTO-003",
       "effective_from": "2026-06-01",
       "effective_to": "2026-12-31"
      }
     },
     {
      "evidence_id": "ev-policy-coverage",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-003/coverage",
      "claim": "Policy POL-SYN-AUTO-003 covers: collision_damage.",
      "confidence": 1.0,
      "attributes": {
       "coverage": [
        "collision_damage"
       ]
      }
     },
     {
      "evidence_id": "ev-policy-deductible",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-003/deductible_eur",
      "claim": "Policy POL-SYN-AUTO-003 has a deductible of 750 EUR.",
      "confidence": 1.0,
      "attributes": {
       "deductible_eur": 750.0
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-amount",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Montant total TTC",
      "claim": "The repair estimate states a total amount of 1850 EUR.",
      "confidence": 0.99,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-date",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Date du devis",
      "claim": "The repair estimate is dated 2026-11-18.",
      "confidence": 0.99,
      "attributes": {
       "estimate_date": "2026-11-18"
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-zone",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Zone",
      "claim": "The repair estimate covers: aile avant gauche et portiere avant gauche.",
      "confidence": 0.99,
      "attributes": {
       "zone": "aile avant gauche et portiere avant gauche"
      }
     },
     {
      "evidence_id": "ev-photo-left-side",
      "source_type": "image",
      "source_ref": "damage-left-side.svg#damage",
      "claim": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
      "confidence": 0.9,
      "attributes": {
       "damaged": true,
       "severity": "moderate",
       "sides": [
        "front",
        "left",
        "side"
       ],
       "damage_ratio": 0.07
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.8,
     "signals": [
      "Indicator: declared amount 9800 EUR (ev-form-amount) and estimate amount 1850 EUR (ev-pdf-estimate-amount) differ by more than 15%.",
      "Indicator: estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date)."
     ]
    },
    "consistency": {
     "status": "inconsistent",
     "issues": [
      "Declared amount 9800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount).",
      "Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date)."
     ]
    }
   },
   "timings_ms": {
    "validation": 0.78,
    "form": 1.056,
    "estimate": 1.12,
    "vision": 3.492,
    "rag": 0.318,
    "consistency": 2.911,
    "fraud": 0.136,
    "store": 0.967,
    "arbiter": 0.437,
    "citation_check": 1.395,
    "rag_check": 0.977,
    "total": 14.709
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.78,
     "output_ids": [],
     "summary": "0 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 1.056,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-incident-type",
      "ev-form-amount",
      "ev-form-description",
      "ev-policy-period",
      "ev-policy-coverage",
      "ev-policy-deductible"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "estimate",
     "status": "ok",
     "duration_ms": 1.12,
     "output_ids": [
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-pdf-estimate-zone"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 3.492,
     "output_ids": [
      "ev-photo-left-side"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.318,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 2.911,
     "output_ids": [],
     "summary": "inconsistent, 2 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 0.136,
     "output_ids": [],
     "summary": "score 0.8, 2 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.967,
     "output_ids": [],
     "summary": "16 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 0.437,
     "output_ids": [
      "C-01",
      "C-04",
      "ev-form-amount",
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-form-incident-date"
     ],
     "summary": "undetermined/fraud_review by rule 4",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 1.395,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 0.977,
     "output_ids": [],
     "summary": "v1 agrees: False; v2 agrees: True",
     "error": null
    }
   ],
   "rag": {
    "query": "collision Major damage reported after an alleged overnight incident.",
    "bm25_top3": [
     "C-01",
     "C-02",
     "C-03"
    ],
    "rule_clauses": [
     "C-01",
     "C-04"
    ],
    "recall": 0.5,
    "agrees": false,
    "v2": {
     "query": "collision Declared amount 9800 EUR () differs by more than 15% from the estimate amount 1850 EUR (). Estimate dated 2026-11-18 () is before the incident date 2026-11-25 ().",
     "bm25_top3": [
      "C-04",
      "C-05",
      "C-01"
     ],
     "rule_clauses": [
      "C-01",
      "C-04"
     ],
     "recall": 1.0,
     "agrees": true
    }
   },
   "rag_agrees_with_rules": false,
   "rag_v2_agrees_with_rules": true,
   "result_file": "results/CLM-SYN-003.json",
   "counterfactual": {
    "changed": true,
    "edits": [
     {
      "evidence_id": "ev-pdf-estimate-date",
      "attribute": "estimate_date",
      "old": "2026-11-18",
      "new": "2026-11-25"
     },
     {
      "evidence_id": "ev-form-amount",
      "attribute": "amount_eur",
      "old": 9800.0,
      "new": 1850
     }
    ],
    "new_decision": {
     "claim_id": "CLM-SYN-003",
     "decision": "covered",
     "route": "automatic",
     "fraud_score": 0.0,
     "fraud_label": "low",
     "fraud_signals": [],
     "eligible_amount_eur": 1100.0,
     "citations": [
      "C-01",
      "C-05",
      "ev-form-incident-date",
      "ev-pdf-estimate-amount",
      "ev-policy-deductible"
     ],
     "confidence": 0.99,
     "needs_human_review": false,
     "explanation": "Covered. Eligible amount is the estimate of 1850 EUR minus the deductible of 750 EUR.",
     "errors": []
    },
    "single_edit_effects": [
     {
      "edit": {
       "evidence_id": "ev-pdf-estimate-date",
       "attribute": "estimate_date",
       "old": "2026-11-18",
       "new": "2026-11-25"
      },
      "fraud_score_before": 0.8,
      "fraud_score_after": 0.4,
      "route_after": "fraud_review",
      "changes_route": false
     },
     {
      "edit": {
       "evidence_id": "ev-form-amount",
       "attribute": "amount_eur",
       "old": 9800.0,
       "new": 1850
      },
      "fraud_score_before": 0.8,
      "fraud_score_after": 0.4,
      "route_after": "fraud_review",
      "changes_route": false
     }
    ],
    "tried": [
     {
      "evidence_id": "ev-pdf-estimate-date",
      "attribute": "estimate_date",
      "old": "2026-11-18",
      "new": "2026-11-25",
      "fraud_score_after": 0.4,
      "route_after": "fraud_review"
     },
     {
      "evidence_id": "ev-form-amount",
      "attribute": "amount_eur",
      "old": 9800.0,
      "new": 1850,
      "fraud_score_after": 0.4,
      "route_after": "fraud_review"
     }
    ],
    "all_fixes": null,
    "sentence": "The decision would change from undetermined/fraud_review to covered/automatic if the estimate were dated 2026-11-25 instead of 2026-11-18 (ev-pdf-estimate-date) and the declared amount were 1850 EUR instead of 9800 EUR (ev-form-amount). Each change alone only lowers the fraud score (0.80 -> 0.40) and the route stays fraud_review."
   },
   "second_opinion": {
    "fraud_model": {
     "probability": 1.0,
     "high_risk": true
    },
    "hints": {
     "damage": true
    }
   },
   "second_opinion_text": "fraud model 1.00 (high risk); damage mentioned in the description",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "undetermined / fraud_review",
      "detail": "Fraud indicators need a human check (score 0.80, consistency inconsistent). Indicators are not proof of fraud. Declared amount 9800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount). Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date)."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "detail": "contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)"
     },
     {
      "id": "C-01",
      "kind": "clause",
      "label": "C-01",
      "detail": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-01",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 3",
      "detail": "## Clause C-01 - Collision damage"
     },
     {
      "id": "C-04",
      "kind": "clause",
      "label": "C-04",
      "detail": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-04",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-04",
       "file": "auto-policy-synthetic.md",
       "line_no": 15,
       "text": "## Clause C-04 - Fraud review",
       "context": [
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        },
        {
         "line_no": 15,
         "text": "## Clause C-04 - Fraud review"
        },
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 15",
      "detail": "## Clause C-04 - Fraud review"
     },
     {
      "id": "ev-form-amount",
      "kind": "evidence",
      "label": "ev-form-amount",
      "detail": "The declared estimated amount is 9800 EUR.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-amount",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-003/estimated_amount_eur",
       "file": "claims.json",
       "line_no": 22,
       "text": "\"estimated_amount_eur\": 9800,",
       "context": [
        {
         "line_no": 19,
         "text": "    \"claim_id\": \"CLM-SYN-003\","
        },
        {
         "line_no": 20,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-003\","
        },
        {
         "line_no": 21,
         "text": "    \"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },"
        },
        {
         "line_no": 22,
         "text": "    \"estimated_amount_eur\": 9800,"
        },
        {
         "line_no": 23,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 24,
         "text": "    \"reported_by\": \"policyholder\""
        },
        {
         "line_no": 25,
         "text": "  },"
        }
       ]
      },
      "label": "claims.json line 22",
      "detail": "\"estimated_amount_eur\": 9800,"
     },
     {
      "id": "ev-pdf-estimate-amount",
      "kind": "evidence",
      "label": "ev-pdf-estimate-amount",
      "detail": "The repair estimate states a total amount of 1850 EUR.",
      "source_type": "pdf",
      "confidence": 0.99
     },
     {
      "id": "src:ev-pdf-estimate-amount",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Montant total TTC",
       "file": "repair-estimate.txt",
       "line_no": 5,
       "text": "Montant total TTC: 1850 EUR",
       "context": [
        {
         "line_no": 2,
         "text": "Reference: DEV-001"
        },
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      },
      "label": "repair-estimate.txt line 5",
      "detail": "Montant total TTC: 1850 EUR"
     },
     {
      "id": "ev-pdf-estimate-date",
      "kind": "evidence",
      "label": "ev-pdf-estimate-date",
      "detail": "The repair estimate is dated 2026-11-18.",
      "source_type": "pdf",
      "confidence": 0.99
     },
     {
      "id": "src:ev-pdf-estimate-date",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Date du devis",
       "file": "repair-estimate.txt",
       "line_no": 6,
       "text": "Date du devis: 2026-11-18",
       "context": [
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      },
      "label": "repair-estimate.txt line 6",
      "detail": "Date du devis: 2026-11-18"
     },
     {
      "id": "ev-form-incident-date",
      "kind": "evidence",
      "label": "ev-form-incident-date",
      "detail": "The declared incident date is 2026-11-25.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-incident-date",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-003/incident/date",
       "file": "claims.json",
       "line_no": 21,
       "text": "\"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },",
       "context": [
        {
         "line_no": 18,
         "text": "  {"
        },
        {
         "line_no": 19,
         "text": "    \"claim_id\": \"CLM-SYN-003\","
        },
        {
         "line_no": 20,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-003\","
        },
        {
         "line_no": 21,
         "text": "    \"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },"
        },
        {
         "line_no": 22,
         "text": "    \"estimated_amount_eur\": 9800,"
        },
        {
         "line_no": 23,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 24,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      },
      "label": "claims.json line 21",
      "detail": "\"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },"
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-01"
     },
     {
      "from": "C-01",
      "to": "src:C-01"
     },
     {
      "from": "rule",
      "to": "C-04"
     },
     {
      "from": "C-04",
      "to": "src:C-04"
     },
     {
      "from": "rule",
      "to": "ev-form-amount"
     },
     {
      "from": "ev-form-amount",
      "to": "src:ev-form-amount"
     },
     {
      "from": "rule",
      "to": "ev-pdf-estimate-amount"
     },
     {
      "from": "ev-pdf-estimate-amount",
      "to": "src:ev-pdf-estimate-amount"
     },
     {
      "from": "rule",
      "to": "ev-pdf-estimate-date"
     },
     {
      "from": "ev-pdf-estimate-date",
      "to": "src:ev-pdf-estimate-date"
     },
     {
      "from": "rule",
      "to": "ev-form-incident-date"
     },
     {
      "from": "ev-form-incident-date",
      "to": "src:ev-form-incident-date"
     }
    ],
    "chains": [
     {
      "citation": "C-01",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-01",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-01",
       "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-01",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "C-04",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-04",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-04",
       "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-04",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-04",
       "file": "auto-policy-synthetic.md",
       "line_no": 15,
       "text": "## Clause C-04 - Fraud review",
       "context": [
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        },
        {
         "line_no": 15,
         "text": "## Clause C-04 - Fraud review"
        },
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "ev-form-amount",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-form-amount",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-SYN-003/estimated_amount_eur",
       "claim": "The declared estimated amount is 9800 EUR.",
       "confidence": 1.0,
       "attributes": {
        "amount_eur": 9800.0
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-003/estimated_amount_eur",
       "file": "claims.json",
       "line_no": 22,
       "text": "\"estimated_amount_eur\": 9800,",
       "context": [
        {
         "line_no": 19,
         "text": "    \"claim_id\": \"CLM-SYN-003\","
        },
        {
         "line_no": 20,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-003\","
        },
        {
         "line_no": 21,
         "text": "    \"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },"
        },
        {
         "line_no": 22,
         "text": "    \"estimated_amount_eur\": 9800,"
        },
        {
         "line_no": 23,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 24,
         "text": "    \"reported_by\": \"policyholder\""
        },
        {
         "line_no": 25,
         "text": "  },"
        }
       ]
      }
     },
     {
      "citation": "ev-pdf-estimate-amount",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-pdf-estimate-amount",
       "source_type": "pdf",
       "source_ref": "repair-estimate.txt#Montant total TTC",
       "claim": "The repair estimate states a total amount of 1850 EUR.",
       "confidence": 0.99,
       "attributes": {
        "amount_eur": 1850
       }
      },
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Montant total TTC",
       "file": "repair-estimate.txt",
       "line_no": 5,
       "text": "Montant total TTC: 1850 EUR",
       "context": [
        {
         "line_no": 2,
         "text": "Reference: DEV-001"
        },
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      }
     },
     {
      "citation": "ev-pdf-estimate-date",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-pdf-estimate-date",
       "source_type": "pdf",
       "source_ref": "repair-estimate.txt#Date du devis",
       "claim": "The repair estimate is dated 2026-11-18.",
       "confidence": 0.99,
       "attributes": {
        "estimate_date": "2026-11-18"
       }
      },
      "source": {
       "found": true,
       "ref": "repair-estimate.txt#Date du devis",
       "file": "repair-estimate.txt",
       "line_no": 6,
       "text": "Date du devis: 2026-11-18",
       "context": [
        {
         "line_no": 3,
         "text": "Vehicule: modele fictif VC-01"
        },
        {
         "line_no": 4,
         "text": "Zone: aile avant gauche et portiere avant gauche"
        },
        {
         "line_no": 5,
         "text": "Montant total TTC: 1850 EUR"
        },
        {
         "line_no": 6,
         "text": "Date du devis: 2026-11-18"
        }
       ]
      }
     },
     {
      "citation": "ev-form-incident-date",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-form-incident-date",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-SYN-003/incident/date",
       "claim": "The declared incident date is 2026-11-25.",
       "confidence": 1.0,
       "attributes": {
        "incident_date": "2026-11-25"
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-003/incident/date",
       "file": "claims.json",
       "line_no": 21,
       "text": "\"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },",
       "context": [
        {
         "line_no": 18,
         "text": "  {"
        },
        {
         "line_no": 19,
         "text": "    \"claim_id\": \"CLM-SYN-003\","
        },
        {
         "line_no": 20,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-003\","
        },
        {
         "line_no": 21,
         "text": "    \"incident\": { \"date\": \"2026-11-25\", \"type\": \"collision\", \"description\": \"Major damage reported after an alleged overnight incident.\" },"
        },
        {
         "line_no": 22,
         "text": "    \"estimated_amount_eur\": 9800,"
        },
        {
         "line_no": 23,
         "text": "    \"attachments\": [\"../sample-claim/damage-left-side.svg\", \"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 24,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      }
     }
    ]
   },
   "network": null,
   "household": null,
   "zones": {
    "declared": null,
    "estimate": {
     "evidence": "ev-pdf-estimate-zone",
     "sides": [
      "front",
      "left"
     ]
    },
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "sides": [
       "front",
       "left",
       "side"
      ],
      "damaged": true
     }
    ],
    "voice": null
   },
   "media": {
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "file": "media/CLM-SYN-003/damage-left-side.svg",
      "caption": "ev-photo-left-side: The photo damage-left-side.svg shows moderate damage (front/left/side)."
     }
    ],
    "voice": null
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-SYN-003\n\nDear policyholder,\n\nWe could not reach a final decision on your claim with the documents received.\n\nReason: Some information in your file needs to be checked.\n\nContract clauses applied:\n- C-01: Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.\n- C-04 (internal review procedure)\n\nAdditional checks are needed on your file. A claims handler will contact you if more information is needed.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-SYN-003\n\nMadame, Monsieur,\n\nNous n'avons pas pu prendre de décision définitive sur votre sinistre avec les documents reçus.\n\nMotif: Certaines informations de votre dossier doivent être vérifiées.\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-01: Dommages de collision: les dommages de collision sont couverts lorsque l'incident survient entre les dates d'effet de la police et que les dommages déclarés sont cohérents avec l'événement déclaré.\n- C-04 (procédure interne de vérification)\n\nDes vérifications supplémentaires sont nécessaires sur votre dossier. Un gestionnaire vous contactera si des informations complémentaires sont nécessaires.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 3,
    "hash": "55562fbe067186d0a3e657151da8685b8319f1b889c16f6d73ab1c64b1bb10a4",
    "prev_hash": "bd1bdaffcc87b6917340711f68cd1bc2fb08c6f49d77532cfae5f0dea7554d2d",
    "decision_digest": "cd196276a1dcf03a29f32b83193c305b716adc6a764fa77fd3924b9ad31442da"
   }
  },
  {
   "claim_id": "CLM-SYN-004",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-SYN-004",
    "decision": "not_covered",
    "route": "automatic",
    "fraud_score": 0.8,
    "fraud_label": "high",
    "fraud_signals": [
     "Indicator: declared amount 3100 EUR (ev-form-amount) and estimate amount 1850 EUR (ev-pdf-estimate-amount) differ by more than 15%.",
     "Indicator: estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-28 (ev-form-incident-date)."
    ],
    "eligible_amount_eur": null,
    "citations": [
     "C-02",
     "ev-form-incident-type",
     "ev-policy-coverage"
    ],
    "confidence": 1.0,
    "needs_human_review": false,
    "explanation": "Incident type 'mechanical_failure' is not covered: the policy covers third_party_liability.",
    "errors": []
   },
   "rule": {
    "id": 2,
    "name": "incident type not covered by the policy (clause C-02)"
   },
   "evidence_store": {
    "claim_id": "CLM-SYN-004",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-004/incident/date",
      "claim": "The declared incident date is 2026-11-28.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-28"
      }
     },
     {
      "evidence_id": "ev-form-incident-type",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-004/incident/type",
      "claim": "The declared incident type is 'mechanical_failure'.",
      "confidence": 1.0,
      "attributes": {
       "incident_type": "mechanical_failure"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-004/estimated_amount_eur",
      "claim": "The declared estimated amount is 3100 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 3100.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-SYN-004/incident/description",
      "claim": "The claimant describes the incident as: \"Engine failure without a collision.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Engine failure without a collision."
      }
     },
     {
      "evidence_id": "ev-policy-period",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-004/effective_from..effective_to",
      "claim": "Policy POL-SYN-AUTO-004 is effective from 2026-01-01 to 2026-12-31.",
      "confidence": 1.0,
      "attributes": {
       "policy_id": "POL-SYN-AUTO-004",
       "effective_from": "2026-01-01",
       "effective_to": "2026-12-31"
      }
     },
     {
      "evidence_id": "ev-policy-coverage",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-004/coverage",
      "claim": "Policy POL-SYN-AUTO-004 covers: third_party_liability.",
      "confidence": 1.0,
      "attributes": {
       "coverage": [
        "third_party_liability"
       ]
      }
     },
     {
      "evidence_id": "ev-policy-deductible",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-004/deductible_eur",
      "claim": "Policy POL-SYN-AUTO-004 has a deductible of 0 EUR.",
      "confidence": 1.0,
      "attributes": {
       "deductible_eur": 0.0
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-amount",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Montant total TTC",
      "claim": "The repair estimate states a total amount of 1850 EUR.",
      "confidence": 0.99,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-date",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Date du devis",
      "claim": "The repair estimate is dated 2026-11-18.",
      "confidence": 0.99,
      "attributes": {
       "estimate_date": "2026-11-18"
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-zone",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Zone",
      "claim": "The repair estimate covers: aile avant gauche et portiere avant gauche.",
      "confidence": 0.99,
      "attributes": {
       "zone": "aile avant gauche et portiere avant gauche"
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.8,
     "signals": [
      "Indicator: declared amount 3100 EUR (ev-form-amount) and estimate amount 1850 EUR (ev-pdf-estimate-amount) differ by more than 15%.",
      "Indicator: estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-28 (ev-form-incident-date)."
     ]
    },
    "consistency": {
     "status": "inconsistent",
     "issues": [
      "Declared amount 3100 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount).",
      "Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-28 (ev-form-incident-date)."
     ]
    }
   },
   "timings_ms": {
    "validation": 0.284,
    "form": 0.122,
    "estimate": 0.224,
    "rag": 0.076,
    "consistency": 0.08,
    "fraud": 0.071,
    "store": 0.122,
    "arbiter": 0.134,
    "citation_check": 0.11,
    "rag_check": 0.895,
    "total": 2.481
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.284,
     "output_ids": [],
     "summary": "0 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 0.122,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-incident-type",
      "ev-form-amount",
      "ev-form-description",
      "ev-policy-period",
      "ev-policy-coverage",
      "ev-policy-deductible"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "estimate",
     "status": "ok",
     "duration_ms": 0.224,
     "output_ids": [
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-pdf-estimate-zone"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.076,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 0.08,
     "output_ids": [],
     "summary": "inconsistent, 2 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 0.071,
     "output_ids": [],
     "summary": "score 0.8, 2 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.122,
     "output_ids": [],
     "summary": "15 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 0.134,
     "output_ids": [
      "C-02",
      "ev-form-incident-type",
      "ev-policy-coverage"
     ],
     "summary": "not_covered/automatic by rule 2",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 0.11,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 0.895,
     "output_ids": [],
     "summary": "v1 agrees: True; v2 agrees: True",
     "error": null
    }
   ],
   "rag": {
    "query": "mechanical_failure Engine failure without a collision.",
    "bm25_top3": [
     "C-02",
     "C-01",
     "C-04"
    ],
    "rule_clauses": [
     "C-02"
    ],
    "recall": 1.0,
    "agrees": true,
    "v2": {
     "query": "mechanical failure Declared amount 3100 EUR () differs by more than 15% from the estimate amount 1850 EUR (). Estimate dated 2026-11-18 () is before the incident date 2026-11-28 ().",
     "bm25_top3": [
      "C-04",
      "C-02",
      "C-05"
     ],
     "rule_clauses": [
      "C-02"
     ],
     "recall": 1.0,
     "agrees": true
    }
   },
   "rag_agrees_with_rules": true,
   "rag_v2_agrees_with_rules": true,
   "result_file": "results/CLM-SYN-004.json",
   "counterfactual": {
    "changed": false,
    "edits": [],
    "new_decision": null,
    "single_edit_effects": [
     {
      "edit": {
       "evidence_id": "ev-pdf-estimate-date",
       "attribute": "estimate_date",
       "old": "2026-11-18",
       "new": "2026-11-28"
      },
      "fraud_score_before": 0.8,
      "fraud_score_after": 0.4,
      "route_after": "automatic",
      "changes_route": false
     },
     {
      "edit": {
       "evidence_id": "ev-form-amount",
       "attribute": "amount_eur",
       "old": 3100.0,
       "new": 1850
      },
      "fraud_score_before": 0.8,
      "fraud_score_after": 0.4,
      "route_after": "automatic",
      "changes_route": false
     }
    ],
    "tried": [
     {
      "evidence_id": "ev-pdf-estimate-date",
      "attribute": "estimate_date",
      "old": "2026-11-18",
      "new": "2026-11-28",
      "fraud_score_after": 0.4,
      "route_after": "automatic"
     },
     {
      "evidence_id": "ev-form-amount",
      "attribute": "amount_eur",
      "old": 3100.0,
      "new": 1850,
      "fraud_score_after": 0.4,
      "route_after": "automatic"
     }
    ],
    "all_fixes": null,
    "sentence": "No small change of the evidences would change the decision (not_covered, automatic). The refusal rests on the contract (cited: C-02, ev-form-incident-type, ev-policy-coverage), not on a contradiction."
   },
   "second_opinion": {
    "fraud_model": {
     "probability": 1.0,
     "high_risk": true
    },
    "hints": {}
   },
   "second_opinion_text": "fraud model 1.00 (high risk)",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "not_covered / automatic",
      "detail": "Incident type 'mechanical_failure' is not covered: the policy covers third_party_liability."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 2: incident type not covered by the policy (clause C-02)",
      "detail": "incident type not covered by the policy (clause C-02)"
     },
     {
      "id": "C-02",
      "kind": "clause",
      "label": "C-02",
      "detail": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-02",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-02",
       "file": "auto-policy-synthetic.md",
       "line_no": 7,
       "text": "## Clause C-02 - Mechanical failure",
       "context": [
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        },
        {
         "line_no": 7,
         "text": "## Clause C-02 - Mechanical failure"
        },
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 7",
      "detail": "## Clause C-02 - Mechanical failure"
     },
     {
      "id": "ev-form-incident-type",
      "kind": "evidence",
      "label": "ev-form-incident-type",
      "detail": "The declared incident type is 'mechanical_failure'.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-incident-type",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-004/incident/type",
       "file": "claims.json",
       "line_no": 29,
       "text": "\"incident\": { \"date\": \"2026-11-28\", \"type\": \"mechanical_failure\", \"description\": \"Engine failure without a collision.\" },",
       "context": [
        {
         "line_no": 26,
         "text": "  {"
        },
        {
         "line_no": 27,
         "text": "    \"claim_id\": \"CLM-SYN-004\","
        },
        {
         "line_no": 28,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-004\","
        },
        {
         "line_no": 29,
         "text": "    \"incident\": { \"date\": \"2026-11-28\", \"type\": \"mechanical_failure\", \"description\": \"Engine failure without a collision.\" },"
        },
        {
         "line_no": 30,
         "text": "    \"estimated_amount_eur\": 3100,"
        },
        {
         "line_no": 31,
         "text": "    \"attachments\": [\"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 32,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      },
      "label": "claims.json line 29",
      "detail": "\"incident\": { \"date\": \"2026-11-28\", \"type\": \"mechanical_failure\", \"description\": \"Engine failure without a collision.\" },"
     },
     {
      "id": "ev-policy-coverage",
      "kind": "evidence",
      "label": "ev-policy-coverage",
      "detail": "Policy POL-SYN-AUTO-004 covers: third_party_liability.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:ev-policy-coverage",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "policies.json#/POL-SYN-AUTO-004/coverage",
       "file": "policies.json",
       "line_no": 31,
       "text": "\"coverage\": [\"third_party_liability\"],",
       "context": [
        {
         "line_no": 28,
         "text": "    \"product\": \"auto-basic\","
        },
        {
         "line_no": 29,
         "text": "    \"effective_from\": \"2026-01-01\","
        },
        {
         "line_no": 30,
         "text": "    \"effective_to\": \"2026-12-31\","
        },
        {
         "line_no": 31,
         "text": "    \"coverage\": [\"third_party_liability\"],"
        },
        {
         "line_no": 32,
         "text": "    \"deductible_eur\": 0"
        },
        {
         "line_no": 33,
         "text": "  }"
        },
        {
         "line_no": 34,
         "text": "]"
        }
       ]
      },
      "label": "policies.json line 31",
      "detail": "\"coverage\": [\"third_party_liability\"],"
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-02"
     },
     {
      "from": "C-02",
      "to": "src:C-02"
     },
     {
      "from": "rule",
      "to": "ev-form-incident-type"
     },
     {
      "from": "ev-form-incident-type",
      "to": "src:ev-form-incident-type"
     },
     {
      "from": "rule",
      "to": "ev-policy-coverage"
     },
     {
      "from": "ev-policy-coverage",
      "to": "src:ev-policy-coverage"
     }
    ],
    "chains": [
     {
      "citation": "C-02",
      "decision": "not_covered / automatic",
      "rule": "Rule 2: incident type not covered by the policy (clause C-02)",
      "evidence": {
       "evidence_id": "ev-clause-c-02",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-02",
       "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-02",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-02",
       "file": "auto-policy-synthetic.md",
       "line_no": 7,
       "text": "## Clause C-02 - Mechanical failure",
       "context": [
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        },
        {
         "line_no": 7,
         "text": "## Clause C-02 - Mechanical failure"
        },
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "ev-form-incident-type",
      "decision": "not_covered / automatic",
      "rule": "Rule 2: incident type not covered by the policy (clause C-02)",
      "evidence": {
       "evidence_id": "ev-form-incident-type",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-SYN-004/incident/type",
       "claim": "The declared incident type is 'mechanical_failure'.",
       "confidence": 1.0,
       "attributes": {
        "incident_type": "mechanical_failure"
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-SYN-004/incident/type",
       "file": "claims.json",
       "line_no": 29,
       "text": "\"incident\": { \"date\": \"2026-11-28\", \"type\": \"mechanical_failure\", \"description\": \"Engine failure without a collision.\" },",
       "context": [
        {
         "line_no": 26,
         "text": "  {"
        },
        {
         "line_no": 27,
         "text": "    \"claim_id\": \"CLM-SYN-004\","
        },
        {
         "line_no": 28,
         "text": "    \"policy_id\": \"POL-SYN-AUTO-004\","
        },
        {
         "line_no": 29,
         "text": "    \"incident\": { \"date\": \"2026-11-28\", \"type\": \"mechanical_failure\", \"description\": \"Engine failure without a collision.\" },"
        },
        {
         "line_no": 30,
         "text": "    \"estimated_amount_eur\": 3100,"
        },
        {
         "line_no": 31,
         "text": "    \"attachments\": [\"../sample-claim/repair-estimate.txt\"],"
        },
        {
         "line_no": 32,
         "text": "    \"reported_by\": \"policyholder\""
        }
       ]
      }
     },
     {
      "citation": "ev-policy-coverage",
      "decision": "not_covered / automatic",
      "rule": "Rule 2: incident type not covered by the policy (clause C-02)",
      "evidence": {
       "evidence_id": "ev-policy-coverage",
       "source_type": "contract",
       "source_ref": "policies.json#/POL-SYN-AUTO-004/coverage",
       "claim": "Policy POL-SYN-AUTO-004 covers: third_party_liability.",
       "confidence": 1.0,
       "attributes": {
        "coverage": [
         "third_party_liability"
        ]
       }
      },
      "source": {
       "found": true,
       "ref": "policies.json#/POL-SYN-AUTO-004/coverage",
       "file": "policies.json",
       "line_no": 31,
       "text": "\"coverage\": [\"third_party_liability\"],",
       "context": [
        {
         "line_no": 28,
         "text": "    \"product\": \"auto-basic\","
        },
        {
         "line_no": 29,
         "text": "    \"effective_from\": \"2026-01-01\","
        },
        {
         "line_no": 30,
         "text": "    \"effective_to\": \"2026-12-31\","
        },
        {
         "line_no": 31,
         "text": "    \"coverage\": [\"third_party_liability\"],"
        },
        {
         "line_no": 32,
         "text": "    \"deductible_eur\": 0"
        },
        {
         "line_no": 33,
         "text": "  }"
        },
        {
         "line_no": 34,
         "text": "]"
        }
       ]
      }
     }
    ]
   },
   "network": null,
   "household": null,
   "zones": {
    "declared": null,
    "estimate": {
     "evidence": "ev-pdf-estimate-zone",
     "sides": [
      "front",
      "left"
     ]
    },
    "photos": [],
    "voice": null
   },
   "media": {
    "photos": [],
    "voice": null
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-SYN-004\n\nDear policyholder,\n\nBased on the documents received, your claim does not appear to be covered by your policy.\n\nReason: Incident type 'mechanical_failure' is not covered: the policy covers third_party_liability.\n\nContract clauses applied:\n- C-02: Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.\n\nNo further action is needed from you at this stage.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-SYN-004\n\nMadame, Monsieur,\n\nD'après les documents reçus, votre sinistre ne semble pas couvert par votre contrat.\n\nMotif: Le type d'incident déclaré n'est pas couvert par votre contrat.\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-02: Panne mécanique: une panne mécanique sans collision assurée est exclue de la garantie dommages de collision.\n\nAucune démarche n'est nécessaire de votre part à ce stade.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 4,
    "hash": "f0c5d9ef814ee4b9c7a673a5a34f196de60a7bf6e44d5729af28eb2d792faa34",
    "prev_hash": "55562fbe067186d0a3e657151da8685b8319f1b889c16f6d73ab1c64b1bb10a4",
    "decision_digest": "72ace818968bf14c735d30f6090c7c65368e8fc9eef9f95b7134d335f623491c"
   }
  },
  {
   "claim_id": "CLM-DEMO-001",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-DEMO-001",
    "decision": "undetermined",
    "route": "human_review",
    "fraud_score": 0.0,
    "fraud_label": "unknown",
    "fraud_signals": [],
    "eligible_amount_eur": null,
    "citations": [
     "C-03",
     "ev-validation-unknown-policy"
    ],
    "confidence": 1.0,
    "needs_human_review": true,
    "explanation": "Required evidence is missing or unusable (policy 'POL-SYN-001' not found; invalid_input in validation; extraction_failed in form; missing ev-form-incident-type; missing ev-policy-period; missing ev-policy-coverage; missing ev-policy-deductible). Missing evidence does not prove fraud; a human must review the claim.",
    "errors": [
     {
      "state": "invalid_input",
      "step": "validation",
      "detail": "policy 'POL-SYN-001' not found"
     },
     {
      "state": "extraction_failed",
      "step": "form",
      "detail": "incident type missing from the claim form"
     }
    ]
   },
   "rule": {
    "id": 1,
    "name": "required evidence is missing or unusable (clause C-03)"
   },
   "evidence_store": {
    "claim_id": "CLM-DEMO-001",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-validation-unknown-policy",
      "source_type": "form",
      "source_ref": "CLM-DEMO-001#/policy_id",
      "claim": "Validation problem (invalid_input): policy 'POL-SYN-001' not found",
      "confidence": 1.0,
      "attributes": {
       "state": "invalid_input",
       "detail": "policy 'POL-SYN-001' not found"
      }
     },
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-001/incident/date",
      "claim": "The declared incident date is 2026-11-17.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-17"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-001/estimated_amount_eur",
      "claim": "The declared estimated amount is 1850 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 1850.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-001/incident/description",
      "claim": "The claimant describes the incident as: \"Choc lateral gauche lors d'une manoeuvre de stationnement.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Choc lateral gauche lors d'une manoeuvre de stationnement."
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-amount",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Montant total TTC",
      "claim": "The repair estimate states a total amount of 1850 EUR.",
      "confidence": 0.99,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-date",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Date du devis",
      "claim": "The repair estimate is dated 2026-11-18.",
      "confidence": 0.99,
      "attributes": {
       "estimate_date": "2026-11-18"
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-zone",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Zone",
      "claim": "The repair estimate covers: aile avant gauche et portiere avant gauche.",
      "confidence": 0.99,
      "attributes": {
       "zone": "aile avant gauche et portiere avant gauche"
      }
     },
     {
      "evidence_id": "ev-photo-left-side",
      "source_type": "image",
      "source_ref": "damage-left-side.svg#damage",
      "claim": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
      "confidence": 0.9,
      "attributes": {
       "damaged": true,
       "severity": "moderate",
       "sides": [
        "front",
        "left",
        "side"
       ],
       "damage_ratio": 0.07
      }
     },
     {
      "evidence_id": "ev-photo-front-bumper",
      "source_type": "image",
      "source_ref": "damage-front-bumper.svg#title",
      "claim": "The photo damage-front-bumper.svg shows no notable damage (front).",
      "confidence": 0.86,
      "attributes": {
       "damaged": false,
       "severity": "none",
       "sides": [
        "front"
       ],
       "damage_ratio": 0.0
      }
     },
     {
      "evidence_id": "ev-photo-rear-view",
      "source_type": "image",
      "source_ref": "damage-rear-view.svg#title",
      "claim": "The photo damage-rear-view.svg shows no notable damage (rear).",
      "confidence": 0.86,
      "attributes": {
       "damaged": false,
       "severity": "none",
       "sides": [
        "rear"
       ],
       "damage_ratio": 0.0
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.0,
     "signals": []
    },
    "consistency": {
     "status": "consistent",
     "issues": []
    }
   },
   "timings_ms": {
    "validation": 0.74,
    "form": 0.191,
    "estimate": 1.706,
    "vision": 1.379,
    "rag": 0.085,
    "consistency": 0.096,
    "fraud": 0.085,
    "store": 0.058,
    "arbiter": 0.113,
    "citation_check": 0.048,
    "rag_check": 0.524,
    "second_opinion": 0.203,
    "total": 4.643
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.74,
     "output_ids": [
      "ev-validation-unknown-policy"
     ],
     "summary": "1 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 0.191,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-amount",
      "ev-form-description"
     ],
     "summary": "1 error(s)",
     "error": null
    },
    {
     "step": "estimate",
     "status": "ok",
     "duration_ms": 1.706,
     "output_ids": [
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-pdf-estimate-zone"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 1.125,
     "output_ids": [
      "ev-photo-left-side"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 1.22,
     "output_ids": [
      "ev-photo-front-bumper"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 1.379,
     "output_ids": [
      "ev-photo-rear-view"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.085,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 0.096,
     "output_ids": [],
     "summary": "consistent, 0 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 0.085,
     "output_ids": [],
     "summary": "score 0, 0 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.058,
     "output_ids": [],
     "summary": "15 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 0.113,
     "output_ids": [
      "C-03",
      "ev-validation-unknown-policy"
     ],
     "summary": "undetermined/human_review by rule 1",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 0.048,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 0.524,
     "output_ids": [],
     "summary": "v1 agrees: False; v2 agrees: True",
     "error": null
    },
    {
     "step": "second_opinion",
     "status": "ok",
     "duration_ms": 0.203,
     "output_ids": [],
     "summary": "fraud model 0.01 (low risk)",
     "error": null
    }
   ],
   "rag": {
    "query": "Choc lateral gauche lors d'une manoeuvre de stationnement.",
    "bm25_top3": [],
    "rule_clauses": [
     "C-03"
    ],
    "recall": 0.0,
    "agrees": false,
    "v2": {
     "query": "invalid input policy 'POL-SYN-001' not found",
     "bm25_top3": [
      "C-05",
      "C-01",
      "C-03"
     ],
     "rule_clauses": [
      "C-03"
     ],
     "recall": 1.0,
     "agrees": true
    }
   },
   "rag_agrees_with_rules": false,
   "rag_v2_agrees_with_rules": true,
   "second_opinion": {
    "fraud_model": {
     "probability": 0.005,
     "high_risk": false
    },
    "hints": {}
   },
   "result_file": null,
   "counterfactual": {
    "changed": false,
    "edits": [],
    "new_decision": null,
    "single_edit_effects": [],
    "tried": [],
    "all_fixes": null,
    "sentence": "No small change of the evidences would change the decision (undetermined, human_review). Fix the file first: policy 'POL-SYN-001' not found (ev-validation-unknown-policy)."
   },
   "second_opinion_text": "fraud model 0.01 (low risk)",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "undetermined / human_review",
      "detail": "Required evidence is missing or unusable (policy 'POL-SYN-001' not found; invalid_input in validation; extraction_failed in form; missing ev-form-incident-type; missing ev-policy-period; missing ev-policy-coverage; missing ev-policy-deductible). Missing evidence does not prove fraud; a human must review the claim."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "detail": "required evidence is missing or unusable (clause C-03)"
     },
     {
      "id": "C-03",
      "kind": "clause",
      "label": "C-03",
      "detail": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-03",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-03",
       "file": "auto-policy-synthetic.md",
       "line_no": 11,
       "text": "## Clause C-03 - Evidence requirement",
       "context": [
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        },
        {
         "line_no": 11,
         "text": "## Clause C-03 - Evidence requirement"
        },
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 11",
      "detail": "## Clause C-03 - Evidence requirement"
     },
     {
      "id": "ev-validation-unknown-policy",
      "kind": "evidence",
      "label": "ev-validation-unknown-policy",
      "detail": "Validation problem (invalid_input): policy 'POL-SYN-001' not found",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-validation-unknown-policy",
      "kind": "source",
      "source": {
       "found": false,
       "file": null,
       "line_no": null,
       "text": null,
       "ref": "CLM-DEMO-001#/policy_id"
      },
      "label": "CLM-DEMO-001#/policy_id",
      "detail": ""
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-03"
     },
     {
      "from": "C-03",
      "to": "src:C-03"
     },
     {
      "from": "rule",
      "to": "ev-validation-unknown-policy"
     },
     {
      "from": "ev-validation-unknown-policy",
      "to": "src:ev-validation-unknown-policy"
     }
    ],
    "chains": [
     {
      "citation": "C-03",
      "decision": "undetermined / human_review",
      "rule": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-03",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-03",
       "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-03",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-03",
       "file": "auto-policy-synthetic.md",
       "line_no": 11,
       "text": "## Clause C-03 - Evidence requirement",
       "context": [
        {
         "line_no": 8,
         "text": ""
        },
        {
         "line_no": 9,
         "text": "Mechanical failure without an insured collision is excluded from `collision_damage` coverage."
        },
        {
         "line_no": 10,
         "text": ""
        },
        {
         "line_no": 11,
         "text": "## Clause C-03 - Evidence requirement"
        },
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "ev-validation-unknown-policy",
      "decision": "undetermined / human_review",
      "rule": "Rule 1: required evidence is missing or unusable (clause C-03)",
      "evidence": {
       "evidence_id": "ev-validation-unknown-policy",
       "source_type": "form",
       "source_ref": "CLM-DEMO-001#/policy_id",
       "claim": "Validation problem (invalid_input): policy 'POL-SYN-001' not found",
       "confidence": 1.0,
       "attributes": {
        "state": "invalid_input",
        "detail": "policy 'POL-SYN-001' not found"
       }
      },
      "source": {
       "found": false,
       "file": null,
       "line_no": null,
       "text": null,
       "ref": "CLM-DEMO-001#/policy_id"
      }
     }
    ]
   },
   "network": null,
   "household": null,
   "zones": {
    "declared": {
     "evidence": "ev-form-description",
     "sides": [
      "left",
      "side"
     ]
    },
    "estimate": {
     "evidence": "ev-pdf-estimate-zone",
     "sides": [
      "front",
      "left"
     ]
    },
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "sides": [
       "front",
       "left",
       "side"
      ],
      "damaged": true
     },
     {
      "evidence": "ev-photo-front-bumper",
      "sides": [
       "front"
      ],
      "damaged": false
     },
     {
      "evidence": "ev-photo-rear-view",
      "sides": [
       "rear"
      ],
      "damaged": false
     }
    ],
    "voice": null
   },
   "media": {
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "file": "media/CLM-DEMO-001/damage-left-side.svg",
      "caption": "ev-photo-left-side: The photo damage-left-side.svg shows moderate damage (front/left/side)."
     },
     {
      "evidence": "ev-photo-front-bumper",
      "file": "media/CLM-DEMO-001/damage-front-bumper.svg",
      "caption": "ev-photo-front-bumper: The photo damage-front-bumper.svg shows no notable damage (front)."
     },
     {
      "evidence": "ev-photo-rear-view",
      "file": "media/CLM-DEMO-001/damage-rear-view.svg",
      "caption": "ev-photo-rear-view: The photo damage-rear-view.svg shows no notable damage (rear)."
     }
    ],
    "voice": null
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-DEMO-001\n\nDear policyholder,\n\nWe could not reach a final decision on your claim with the documents received.\n\nReason: Some information in your file needs to be checked.\n\nContract clauses applied:\n- C-03 (internal review procedure)\n\nA claims handler will review your file and contact you if more information is needed.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-DEMO-001\n\nMadame, Monsieur,\n\nNous n'avons pas pu prendre de décision définitive sur votre sinistre avec les documents reçus.\n\nMotif: Certaines informations de votre dossier doivent être vérifiées.\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-03 (procédure interne de vérification)\n\nUn gestionnaire examinera votre dossier et vous contactera si des informations complémentaires sont nécessaires.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 5,
    "hash": "a426e85e5c7912a05619bf4b902f5a24f7c69619c2bd87da763ee1284278da81",
    "prev_hash": "f0c5d9ef814ee4b9c7a673a5a34f196de60a7bf6e44d5729af28eb2d792faa34",
    "decision_digest": "7ba1338f89b452396f649b717032740bf12bb55b3332b296078d7e088c47b404"
   }
  },
  {
   "claim_id": "CLM-DEMO-RING",
   "disclaimer": "Prototype, not a real insurance decision.",
   "decision": {
    "claim_id": "CLM-DEMO-RING",
    "decision": "undetermined",
    "route": "fraud_review",
    "fraud_score": 0.9,
    "fraud_label": "high",
    "fraud_signals": [
     "Indicator: damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: right, side).",
     "Indicator: this claim and 3 past claims are linked pairwise by at least 2 shared identifier types (bank_account, phone) (ev-network-ring). Indicator, not proof."
    ],
    "eligible_amount_eur": null,
    "citations": [
     "C-01",
     "C-04",
     "ev-photo-left-side",
     "ev-form-description",
     "ev-audio-side",
     "ev-audio-date",
     "ev-form-incident-date",
     "ev-network-ring"
    ],
    "confidence": 0.8,
    "needs_human_review": true,
    "explanation": "Fraud indicators need a human check (score 0.90, consistency inconsistent). Indicators are not proof of fraud. Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: right, side). The voice statement (ev-audio-side: left, side) names a different lateral side than the declared description (ev-form-description: right, side). The voice statement gives the date 2026-11-19 (ev-audio-date), but the form declares the incident on 2026-11-17 (ev-form-incident-date). Indicator: this claim and 3 past claims are linked pairwise by at least 2 shared identifier types (bank_account, phone) (ev-network-ring). Indicator, not proof.",
    "errors": []
   },
   "rule": {
    "id": 4,
    "name": "contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)"
   },
   "evidence_store": {
    "claim_id": "CLM-DEMO-RING",
    "domain": "auto",
    "evidences": [
     {
      "evidence_id": "ev-form-incident-date",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-RING/incident/date",
      "claim": "The declared incident date is 2026-11-17.",
      "confidence": 1.0,
      "attributes": {
       "incident_date": "2026-11-17"
      }
     },
     {
      "evidence_id": "ev-form-incident-type",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-RING/incident/type",
      "claim": "The declared incident type is 'collision'.",
      "confidence": 1.0,
      "attributes": {
       "incident_type": "collision"
      }
     },
     {
      "evidence_id": "ev-form-amount",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-RING/estimated_amount_eur",
      "claim": "The declared estimated amount is 1850 EUR.",
      "confidence": 1.0,
      "attributes": {
       "amount_eur": 1850.0
      }
     },
     {
      "evidence_id": "ev-form-description",
      "source_type": "form",
      "source_ref": "claims.json#/CLM-DEMO-RING/incident/description",
      "claim": "The claimant describes the incident as: \"Impact on the right side while parking.\"",
      "confidence": 1.0,
      "attributes": {
       "description": "Impact on the right side while parking."
      }
     },
     {
      "evidence_id": "ev-policy-period",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/effective_from..effective_to",
      "claim": "Policy POL-SYN-AUTO-001 is effective from 2026-01-01 to 2026-12-31.",
      "confidence": 1.0,
      "attributes": {
       "policy_id": "POL-SYN-AUTO-001",
       "effective_from": "2026-01-01",
       "effective_to": "2026-12-31"
      }
     },
     {
      "evidence_id": "ev-policy-coverage",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/coverage",
      "claim": "Policy POL-SYN-AUTO-001 covers: collision_damage, theft, glass.",
      "confidence": 1.0,
      "attributes": {
       "coverage": [
        "collision_damage",
        "theft",
        "glass"
       ]
      }
     },
     {
      "evidence_id": "ev-policy-deductible",
      "source_type": "contract",
      "source_ref": "policies.json#/POL-SYN-AUTO-001/deductible_eur",
      "claim": "Policy POL-SYN-AUTO-001 has a deductible of 300 EUR.",
      "confidence": 1.0,
      "attributes": {
       "deductible_eur": 300.0
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-amount",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Montant total TTC",
      "claim": "The repair estimate states a total amount of 1850 EUR.",
      "confidence": 0.99,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-date",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Date du devis",
      "claim": "The repair estimate is dated 2026-11-18.",
      "confidence": 0.99,
      "attributes": {
       "estimate_date": "2026-11-18"
      }
     },
     {
      "evidence_id": "ev-pdf-estimate-zone",
      "source_type": "pdf",
      "source_ref": "repair-estimate.txt#Zone",
      "claim": "The repair estimate covers: aile avant gauche et portiere avant gauche.",
      "confidence": 0.99,
      "attributes": {
       "zone": "aile avant gauche et portiere avant gauche"
      }
     },
     {
      "evidence_id": "ev-network-ring",
      "source_type": "form",
      "source_ref": "history-db#ring",
      "claim": "This claim and 3 past claims (CLM-HIS-0048, CLM-HIS-0049, CLM-HIS-0119) are linked pairwise: every pair of the 4 claims shares at least 2 identifier types (bank_account, phone). Indicator, not proof: a human must check these links.",
      "confidence": 1.0,
      "attributes": {
       "modality": "network",
       "size": 4,
       "claim_ids": [
        "CLM-DEMO-RING",
        "CLM-HIS-0048",
        "CLM-HIS-0049",
        "CLM-HIS-0119"
       ],
       "pairs": [
        {
         "a": "CLM-DEMO-RING",
         "b": "CLM-HIS-0048",
         "types": [
          "bank_account",
          "phone"
         ]
        },
        {
         "a": "CLM-DEMO-RING",
         "b": "CLM-HIS-0049",
         "types": [
          "bank_account",
          "phone"
         ]
        },
        {
         "a": "CLM-DEMO-RING",
         "b": "CLM-HIS-0119",
         "types": [
          "bank_account",
          "phone"
         ]
        },
        {
         "a": "CLM-HIS-0048",
         "b": "CLM-HIS-0049",
         "types": [
          "bank_account",
          "phone"
         ]
        },
        {
         "a": "CLM-HIS-0048",
         "b": "CLM-HIS-0119",
         "types": [
          "bank_account",
          "phone"
         ]
        },
        {
         "a": "CLM-HIS-0049",
         "b": "CLM-HIS-0119",
         "types": [
          "bank_account",
          "phone"
         ]
        }
       ],
       "shared_types": [
        "bank_account",
        "phone"
       ],
       "min_shared_types": 2
      }
     },
     {
      "evidence_id": "ev-network-context",
      "source_type": "form",
      "source_ref": "history-db#context",
      "claim": "Context only, no fraud score: phone shared with 3 past claim(s); bank account shared with 3 past claim(s).",
      "confidence": 1.0,
      "attributes": {
       "modality": "network",
       "links": {
        "phone": 3,
        "bank_account": 3
       }
      }
     },
     {
      "evidence_id": "ev-photo-left-side",
      "source_type": "image",
      "source_ref": "damage-left-side.svg#damage",
      "claim": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
      "confidence": 0.9,
      "attributes": {
       "damaged": true,
       "severity": "moderate",
       "sides": [
        "front",
        "left",
        "side"
       ],
       "damage_ratio": 0.07
      }
     },
     {
      "evidence_id": "ev-audio-transcript",
      "source_type": "audio",
      "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
      "claim": "The voice statement says: \"On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.\"",
      "confidence": 0.8,
      "attributes": {
       "transcript": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
       "engine": "transcript"
      }
     },
     {
      "evidence_id": "ev-audio-date",
      "source_type": "audio",
      "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
      "claim": "The voice statement gives the date 2026-11-19.",
      "confidence": 0.8,
      "attributes": {
       "statement_date": "2026-11-19",
       "year_reliable": true
      }
     },
     {
      "evidence_id": "ev-audio-amount",
      "source_type": "audio",
      "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
      "claim": "The voice statement gives the amount 1850 EUR.",
      "confidence": 0.8,
      "attributes": {
       "amount_eur": 1850
      }
     },
     {
      "evidence_id": "ev-audio-side",
      "source_type": "audio",
      "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
      "claim": "The voice statement names the side: left, side.",
      "confidence": 0.8,
      "attributes": {
       "sides": [
        "left",
        "side"
       ]
      }
     },
     {
      "evidence_id": "ev-clause-c-01",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-01",
      "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-01",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-02",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-02",
      "claim": "Mechanical failure: Mechanical failure without an insured collision is excluded from `collision_damage` coverage.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-02",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-03",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-03",
      "claim": "Evidence requirement: The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-03",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-04",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-04",
      "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-04",
       "selected_by": "rule:contract_load"
      }
     },
     {
      "evidence_id": "ev-clause-c-05",
      "source_type": "contract",
      "source_ref": "contracts/auto-policy-synthetic.md#C-05",
      "claim": "Deductible: When a covered claim is accepted, the deductible stated in the policy is subtracted from the eligible repair amount.",
      "confidence": 1.0,
      "attributes": {
       "clause_id": "C-05",
       "selected_by": "rule:contract_load"
      }
     }
    ],
    "fraud": {
     "score": 0.9,
     "signals": [
      "Indicator: damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: right, side).",
      "Indicator: this claim and 3 past claims are linked pairwise by at least 2 shared identifier types (bank_account, phone) (ev-network-ring). Indicator, not proof."
     ]
    },
    "consistency": {
     "status": "inconsistent",
     "issues": [
      "Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: right, side).",
      "The voice statement (ev-audio-side: left, side) names a different lateral side than the declared description (ev-form-description: right, side).",
      "The voice statement gives the date 2026-11-19 (ev-audio-date), but the form declares the incident on 2026-11-17 (ev-form-incident-date)."
     ]
    }
   },
   "timings_ms": {
    "validation": 0.599,
    "form": 0.088,
    "estimate": 0.434,
    "network": 3.291,
    "vision": 0.815,
    "audio": 3.514,
    "rag": 0.113,
    "consistency": 0.181,
    "fraud": 0.117,
    "store": 0.056,
    "arbiter": 0.155,
    "citation_check": 0.084,
    "rag_check": 1.302,
    "second_opinion": 6.837,
    "total": 13.862
   },
   "trace": [
    {
     "step": "validation",
     "status": "ok",
     "duration_ms": 0.599,
     "output_ids": [],
     "summary": "0 problem(s)",
     "error": null
    },
    {
     "step": "form",
     "status": "ok",
     "duration_ms": 0.088,
     "output_ids": [
      "ev-form-incident-date",
      "ev-form-incident-type",
      "ev-form-amount",
      "ev-form-description",
      "ev-policy-period",
      "ev-policy-coverage",
      "ev-policy-deductible"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "estimate",
     "status": "ok",
     "duration_ms": 0.434,
     "output_ids": [
      "ev-pdf-estimate-amount",
      "ev-pdf-estimate-date",
      "ev-pdf-estimate-zone"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "network",
     "status": "ok",
     "duration_ms": 3.291,
     "output_ids": [
      "ev-network-ring",
      "ev-network-context"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "vision",
     "status": "ok",
     "duration_ms": 0.815,
     "output_ids": [
      "ev-photo-left-side"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "audio",
     "status": "ok",
     "duration_ms": 3.514,
     "output_ids": [
      "ev-audio-transcript",
      "ev-audio-date",
      "ev-audio-amount",
      "ev-audio-side"
     ],
     "summary": "0 error(s)",
     "error": null
    },
    {
     "step": "rag",
     "status": "ok",
     "duration_ms": 0.113,
     "output_ids": [],
     "summary": "5 clauses loaded",
     "error": null
    },
    {
     "step": "consistency",
     "status": "ok",
     "duration_ms": 0.181,
     "output_ids": [],
     "summary": "inconsistent, 3 issue(s)",
     "error": null
    },
    {
     "step": "fraud",
     "status": "ok",
     "duration_ms": 0.117,
     "output_ids": [],
     "summary": "score 0.9, 2 indicator(s)",
     "error": null
    },
    {
     "step": "store",
     "status": "ok",
     "duration_ms": 0.056,
     "output_ids": [],
     "summary": "22 evidences",
     "error": null
    },
    {
     "step": "arbiter",
     "status": "ok",
     "duration_ms": 0.155,
     "output_ids": [
      "C-01",
      "C-04",
      "ev-photo-left-side",
      "ev-form-description",
      "ev-audio-side",
      "ev-audio-date",
      "ev-form-incident-date",
      "ev-network-ring"
     ],
     "summary": "undetermined/fraud_review by rule 4",
     "error": null
    },
    {
     "step": "citation_check",
     "status": "ok",
     "duration_ms": 0.084,
     "output_ids": [],
     "summary": "ok",
     "error": null
    },
    {
     "step": "rag_check",
     "status": "ok",
     "duration_ms": 1.302,
     "output_ids": [],
     "summary": "v1 agrees: False; v2 agrees: True",
     "error": null
    },
    {
     "step": "second_opinion",
     "status": "ok",
     "duration_ms": 6.837,
     "output_ids": [],
     "summary": "fraud model 0.00 (low risk); ring graph: linked to CLM-HIS-0048, CLM-HIS-0049, CLM-HIS-0119",
     "error": null
    }
   ],
   "rag": {
    "query": "collision Impact on the right side while parking.",
    "bm25_top3": [
     "C-01",
     "C-02",
     "C-05"
    ],
    "rule_clauses": [
     "C-01",
     "C-04"
    ],
    "recall": 0.5,
    "agrees": false,
    "v2": {
     "query": "collision Damage seen in the photo (: front, left, side) is on a different lateral side than the declared description (: right, side). The voice statement (: left, side) names a different lateral side than the declared description (: right, side). The voice statement gives the date 2026-11-19 (), but the form declares the incident on 2026-11-17 ().",
     "bm25_top3": [
      "C-04",
      "C-01",
      "C-05"
     ],
     "rule_clauses": [
      "C-01",
      "C-04"
     ],
     "recall": 1.0,
     "agrees": true
    }
   },
   "rag_agrees_with_rules": false,
   "rag_v2_agrees_with_rules": true,
   "second_opinion": {
    "fraud_model": {
     "probability": 0.003,
     "high_risk": false
    },
    "ring_graph": {
     "in_ring": true,
     "members": [
      "CLM-HIS-0048",
      "CLM-HIS-0049",
      "CLM-HIS-0119"
     ]
    },
    "hints": {}
   },
   "result_file": null,
   "counterfactual": {
    "changed": false,
    "edits": [],
    "new_decision": null,
    "single_edit_effects": [
     {
      "edit": {
       "evidence_id": "ev-form-description",
       "attribute": "description",
       "old": "Impact on the right side while parking.",
       "new": "Damage on the front left"
      },
      "fraud_score_before": 0.9,
      "fraud_score_after": 0.5,
      "route_after": "fraud_review",
      "changes_route": false
     },
     {
      "edit": {
       "evidence_id": "ev-audio-date",
       "attribute": "statement_date",
       "old": "2026-11-19",
       "new": "2026-11-17"
      },
      "fraud_score_before": 0.9,
      "fraud_score_after": 0.9,
      "route_after": "fraud_review",
      "changes_route": false
     },
     {
      "edit": {
       "evidence_id": "ev-audio-side",
       "attribute": "sides",
       "old": [
        "left",
        "side"
       ],
       "new": [
        "right"
       ]
      },
      "fraud_score_before": 0.9,
      "fraud_score_after": 0.9,
      "route_after": "fraud_review",
      "changes_route": false
     }
    ],
    "tried": [
     {
      "evidence_id": "ev-form-description",
      "attribute": "description",
      "old": "Impact on the right side while parking.",
      "new": "Damage on the front left",
      "fraud_score_after": 0.5,
      "route_after": "fraud_review"
     },
     {
      "evidence_id": "ev-audio-date",
      "attribute": "statement_date",
      "old": "2026-11-19",
      "new": "2026-11-17",
      "fraud_score_after": 0.9,
      "route_after": "fraud_review"
     },
     {
      "evidence_id": "ev-audio-side",
      "attribute": "sides",
      "old": [
       "left",
       "side"
      ],
      "new": [
       "right"
      ],
      "fraud_score_after": 0.9,
      "route_after": "fraud_review"
     }
    ],
    "all_fixes": {
     "fraud_score_after": 0.5,
     "route_after": "fraud_review",
     "blocked_by": "ev-network-ring"
    },
    "sentence": "Even if every contradiction were fixed (photo, voice and estimate matching the form), the link to 3 past claims (ring indicator 0.50, ev-network-ring) alone keeps the claim in fraud_review (fraud score 0.50). A ring link is not something an edit of this claim can remove."
   },
   "second_opinion_text": "fraud model 0.00 (low risk); ring graph: linked to CLM-HIS-0048, CLM-HIS-0049, CLM-HIS-0119",
   "graph": {
    "nodes": [
     {
      "id": "decision",
      "kind": "decision",
      "label": "undetermined / fraud_review",
      "detail": "Fraud indicators need a human check (score 0.90, consistency inconsistent). Indicators are not proof of fraud. Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: right, side). The voice statement (ev-audio-side: left, side) names a different lateral side than the declared description (ev-form-description: right, side). The voice statement gives the date 2026-11-19 (ev-audio-date), but the form declares the incident on 2026-11-17 (ev-form-incident-date). Indicator: this claim and 3 past claims are linked pairwise by at least 2 shared identifier types (bank_account, phone) (ev-network-ring). Indicator, not proof."
     },
     {
      "id": "rule",
      "kind": "rule",
      "label": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "detail": "contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)"
     },
     {
      "id": "C-01",
      "kind": "clause",
      "label": "C-01",
      "detail": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-01",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 3",
      "detail": "## Clause C-01 - Collision damage"
     },
     {
      "id": "C-04",
      "kind": "clause",
      "label": "C-04",
      "detail": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
      "source_type": "contract",
      "confidence": 1.0
     },
     {
      "id": "src:C-04",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-04",
       "file": "auto-policy-synthetic.md",
       "line_no": 15,
       "text": "## Clause C-04 - Fraud review",
       "context": [
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        },
        {
         "line_no": 15,
         "text": "## Clause C-04 - Fraud review"
        },
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        }
       ]
      },
      "label": "auto-policy-synthetic.md line 15",
      "detail": "## Clause C-04 - Fraud review"
     },
     {
      "id": "ev-photo-left-side",
      "kind": "evidence",
      "label": "ev-photo-left-side",
      "detail": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
      "source_type": "image",
      "confidence": 0.9
     },
     {
      "id": "src:ev-photo-left-side",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "damage-left-side.svg#damage",
       "file": "damage-left-side.svg",
       "line_no": 12,
       "text": "red shape: the damaged area",
       "context": [],
       "thumbnail": "media/CLM-DEMO-RING/damage-left-side.svg"
      },
      "label": "damage-left-side.svg line 12",
      "detail": "<path d=\"M465 280 L620 280 L620 395 L465 395 Z\" fill=\"#dc4b4b\" fill-opacity=\".72\" stroke=\"#a82222\" stroke-width=\"10\" stroke-dasharray=\"18 12\"/>"
     },
     {
      "id": "ev-form-description",
      "kind": "evidence",
      "label": "ev-form-description",
      "detail": "The claimant describes the incident as: \"Impact on the right side while parking.\"",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-description",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-DEMO-RING/incident/description",
       "file": "claims.json",
       "line_no": 8,
       "text": "\"description\": \"Impact on the right side while parking.\"",
       "context": [
        {
         "line_no": 5,
         "text": "  \"incident\": {"
        },
        {
         "line_no": 6,
         "text": "   \"date\": \"2026-11-17\","
        },
        {
         "line_no": 7,
         "text": "   \"type\": \"collision\","
        },
        {
         "line_no": 8,
         "text": "   \"description\": \"Impact on the right side while parking.\""
        },
        {
         "line_no": 9,
         "text": "  },"
        },
        {
         "line_no": 10,
         "text": "  \"estimated_amount_eur\": 1850,"
        },
        {
         "line_no": 11,
         "text": "  \"attachments\": ["
        }
       ]
      },
      "label": "claims.json line 8",
      "detail": "\"description\": \"Impact on the right side while parking.\""
     },
     {
      "id": "ev-audio-side",
      "kind": "evidence",
      "label": "ev-audio-side",
      "detail": "The voice statement names the side: left, side.",
      "source_type": "audio",
      "confidence": 0.8
     },
     {
      "id": "src:ev-audio-side",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "CLM-DEMO-RING/statement.wav#transcript",
       "file": "statement.wav (transcript)",
       "line_no": 1,
       "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
       "context": [
        {
         "line_no": 1,
         "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
        }
       ]
      },
      "label": "statement.wav (transcript) line 1",
      "detail": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
     },
     {
      "id": "ev-audio-date",
      "kind": "evidence",
      "label": "ev-audio-date",
      "detail": "The voice statement gives the date 2026-11-19.",
      "source_type": "audio",
      "confidence": 0.8
     },
     {
      "id": "src:ev-audio-date",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "CLM-DEMO-RING/statement.wav#transcript",
       "file": "statement.wav (transcript)",
       "line_no": 1,
       "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
       "context": [
        {
         "line_no": 1,
         "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
        }
       ]
      },
      "label": "statement.wav (transcript) line 1",
      "detail": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
     },
     {
      "id": "ev-form-incident-date",
      "kind": "evidence",
      "label": "ev-form-incident-date",
      "detail": "The declared incident date is 2026-11-17.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-form-incident-date",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-DEMO-RING/incident/date",
       "file": "claims.json",
       "line_no": 6,
       "text": "\"date\": \"2026-11-17\",",
       "context": [
        {
         "line_no": 3,
         "text": "  \"claim_id\": \"CLM-DEMO-RING\","
        },
        {
         "line_no": 4,
         "text": "  \"policy_id\": \"POL-SYN-AUTO-001\","
        },
        {
         "line_no": 5,
         "text": "  \"incident\": {"
        },
        {
         "line_no": 6,
         "text": "   \"date\": \"2026-11-17\","
        },
        {
         "line_no": 7,
         "text": "   \"type\": \"collision\","
        },
        {
         "line_no": 8,
         "text": "   \"description\": \"Impact on the right side while parking.\""
        },
        {
         "line_no": 9,
         "text": "  },"
        }
       ]
      },
      "label": "claims.json line 6",
      "detail": "\"date\": \"2026-11-17\","
     },
     {
      "id": "ev-network-ring",
      "kind": "evidence",
      "label": "ev-network-ring",
      "detail": "This claim and 3 past claims (CLM-HIS-0048, CLM-HIS-0049, CLM-HIS-0119) are linked pairwise: every pair of the 4 claims shares at least 2 identifier types (bank_account, phone). Indicator, not proof: a human must check these links.",
      "source_type": "form",
      "confidence": 1.0
     },
     {
      "id": "src:ev-network-ring",
      "kind": "source",
      "source": {
       "found": true,
       "ref": "history-db#ring",
       "file": "insurer history database",
       "line_no": null,
       "context": [],
       "text": "past claims of the insurer; identifiers are pseudonymised and never shown"
      },
      "label": "insurer history database line None",
      "detail": "past claims of the insurer; identifiers are pseudonymised and never shown"
     }
    ],
    "edges": [
     {
      "from": "decision",
      "to": "rule"
     },
     {
      "from": "rule",
      "to": "C-01"
     },
     {
      "from": "C-01",
      "to": "src:C-01"
     },
     {
      "from": "rule",
      "to": "C-04"
     },
     {
      "from": "C-04",
      "to": "src:C-04"
     },
     {
      "from": "rule",
      "to": "ev-photo-left-side"
     },
     {
      "from": "ev-photo-left-side",
      "to": "src:ev-photo-left-side"
     },
     {
      "from": "rule",
      "to": "ev-form-description"
     },
     {
      "from": "ev-form-description",
      "to": "src:ev-form-description"
     },
     {
      "from": "rule",
      "to": "ev-audio-side"
     },
     {
      "from": "ev-audio-side",
      "to": "src:ev-audio-side"
     },
     {
      "from": "rule",
      "to": "ev-audio-date"
     },
     {
      "from": "ev-audio-date",
      "to": "src:ev-audio-date"
     },
     {
      "from": "rule",
      "to": "ev-form-incident-date"
     },
     {
      "from": "ev-form-incident-date",
      "to": "src:ev-form-incident-date"
     },
     {
      "from": "rule",
      "to": "ev-network-ring"
     },
     {
      "from": "ev-network-ring",
      "to": "src:ev-network-ring"
     }
    ],
    "chains": [
     {
      "citation": "C-01",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-01",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-01",
       "claim": "Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-01",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-01",
       "file": "auto-policy-synthetic.md",
       "line_no": 3,
       "text": "## Clause C-01 - Collision damage",
       "context": [
        {
         "line_no": 1,
         "text": "# Synthetic Auto Policy"
        },
        {
         "line_no": 2,
         "text": ""
        },
        {
         "line_no": 3,
         "text": "## Clause C-01 - Collision damage"
        },
        {
         "line_no": 4,
         "text": ""
        },
        {
         "line_no": 5,
         "text": "Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event."
        },
        {
         "line_no": 6,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "C-04",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-clause-c-04",
       "source_type": "contract",
       "source_ref": "contracts/auto-policy-synthetic.md#C-04",
       "claim": "Fraud review: Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud.",
       "confidence": 1.0,
       "attributes": {
        "clause_id": "C-04",
        "selected_by": "rule:contract_load"
       }
      },
      "source": {
       "found": true,
       "ref": "contracts/auto-policy-synthetic.md#C-04",
       "file": "auto-policy-synthetic.md",
       "line_no": 15,
       "text": "## Clause C-04 - Fraud review",
       "context": [
        {
         "line_no": 12,
         "text": ""
        },
        {
         "line_no": 13,
         "text": "The claimant must provide a description of the incident and reasonable evidence of the damage. Missing evidence does not prove fraud; it requires human review."
        },
        {
         "line_no": 14,
         "text": ""
        },
        {
         "line_no": 15,
         "text": "## Clause C-04 - Fraud review"
        },
        {
         "line_no": 16,
         "text": ""
        },
        {
         "line_no": 17,
         "text": "Material contradictions between the declared date, the damage description, the repair estimate and available history require a fraud review. A fraud signal is not, by itself, proof of fraud."
        },
        {
         "line_no": 18,
         "text": ""
        }
       ]
      }
     },
     {
      "citation": "ev-photo-left-side",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-photo-left-side",
       "source_type": "image",
       "source_ref": "damage-left-side.svg#damage",
       "claim": "The photo damage-left-side.svg shows moderate damage (front/left/side).",
       "confidence": 0.9,
       "attributes": {
        "damaged": true,
        "severity": "moderate",
        "sides": [
         "front",
         "left",
         "side"
        ],
        "damage_ratio": 0.07
       }
      },
      "source": {
       "found": true,
       "ref": "damage-left-side.svg#damage",
       "file": "damage-left-side.svg",
       "line_no": 12,
       "text": "red shape: the damaged area",
       "context": [],
       "thumbnail": "media/CLM-DEMO-RING/damage-left-side.svg"
      }
     },
     {
      "citation": "ev-form-description",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-form-description",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-DEMO-RING/incident/description",
       "claim": "The claimant describes the incident as: \"Impact on the right side while parking.\"",
       "confidence": 1.0,
       "attributes": {
        "description": "Impact on the right side while parking."
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-DEMO-RING/incident/description",
       "file": "claims.json",
       "line_no": 8,
       "text": "\"description\": \"Impact on the right side while parking.\"",
       "context": [
        {
         "line_no": 5,
         "text": "  \"incident\": {"
        },
        {
         "line_no": 6,
         "text": "   \"date\": \"2026-11-17\","
        },
        {
         "line_no": 7,
         "text": "   \"type\": \"collision\","
        },
        {
         "line_no": 8,
         "text": "   \"description\": \"Impact on the right side while parking.\""
        },
        {
         "line_no": 9,
         "text": "  },"
        },
        {
         "line_no": 10,
         "text": "  \"estimated_amount_eur\": 1850,"
        },
        {
         "line_no": 11,
         "text": "  \"attachments\": ["
        }
       ]
      }
     },
     {
      "citation": "ev-audio-side",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-audio-side",
       "source_type": "audio",
       "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
       "claim": "The voice statement names the side: left, side.",
       "confidence": 0.8,
       "attributes": {
        "sides": [
         "left",
         "side"
        ]
       }
      },
      "source": {
       "found": true,
       "ref": "CLM-DEMO-RING/statement.wav#transcript",
       "file": "statement.wav (transcript)",
       "line_no": 1,
       "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
       "context": [
        {
         "line_no": 1,
         "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
        }
       ]
      }
     },
     {
      "citation": "ev-audio-date",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-audio-date",
       "source_type": "audio",
       "source_ref": "CLM-DEMO-RING/statement.wav#transcript",
       "claim": "The voice statement gives the date 2026-11-19.",
       "confidence": 0.8,
       "attributes": {
        "statement_date": "2026-11-19",
        "year_reliable": true
       }
      },
      "source": {
       "found": true,
       "ref": "CLM-DEMO-RING/statement.wav#transcript",
       "file": "statement.wav (transcript)",
       "line_no": 1,
       "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
       "context": [
        {
         "line_no": 1,
         "text": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros."
        }
       ]
      }
     },
     {
      "citation": "ev-form-incident-date",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-form-incident-date",
       "source_type": "form",
       "source_ref": "claims.json#/CLM-DEMO-RING/incident/date",
       "claim": "The declared incident date is 2026-11-17.",
       "confidence": 1.0,
       "attributes": {
        "incident_date": "2026-11-17"
       }
      },
      "source": {
       "found": true,
       "ref": "claims.json#/CLM-DEMO-RING/incident/date",
       "file": "claims.json",
       "line_no": 6,
       "text": "\"date\": \"2026-11-17\",",
       "context": [
        {
         "line_no": 3,
         "text": "  \"claim_id\": \"CLM-DEMO-RING\","
        },
        {
         "line_no": 4,
         "text": "  \"policy_id\": \"POL-SYN-AUTO-001\","
        },
        {
         "line_no": 5,
         "text": "  \"incident\": {"
        },
        {
         "line_no": 6,
         "text": "   \"date\": \"2026-11-17\","
        },
        {
         "line_no": 7,
         "text": "   \"type\": \"collision\","
        },
        {
         "line_no": 8,
         "text": "   \"description\": \"Impact on the right side while parking.\""
        },
        {
         "line_no": 9,
         "text": "  },"
        }
       ]
      }
     },
     {
      "citation": "ev-network-ring",
      "decision": "undetermined / fraud_review",
      "rule": "Rule 4: contradictions or fraud indicators need a human (clause C-04); ambiguous evidences go to human review (C-03)",
      "evidence": {
       "evidence_id": "ev-network-ring",
       "source_type": "form",
       "source_ref": "history-db#ring",
       "claim": "This claim and 3 past claims (CLM-HIS-0048, CLM-HIS-0049, CLM-HIS-0119) are linked pairwise: every pair of the 4 claims shares at least 2 identifier types (bank_account, phone). Indicator, not proof: a human must check these links.",
       "confidence": 1.0,
       "attributes": {
        "modality": "network",
        "size": 4,
        "claim_ids": [
         "CLM-DEMO-RING",
         "CLM-HIS-0048",
         "CLM-HIS-0049",
         "CLM-HIS-0119"
        ],
        "pairs": [
         {
          "a": "CLM-DEMO-RING",
          "b": "CLM-HIS-0048",
          "types": [
           "bank_account",
           "phone"
          ]
         },
         {
          "a": "CLM-DEMO-RING",
          "b": "CLM-HIS-0049",
          "types": [
           "bank_account",
           "phone"
          ]
         },
         {
          "a": "CLM-DEMO-RING",
          "b": "CLM-HIS-0119",
          "types": [
           "bank_account",
           "phone"
          ]
         },
         {
          "a": "CLM-HIS-0048",
          "b": "CLM-HIS-0049",
          "types": [
           "bank_account",
           "phone"
          ]
         },
         {
          "a": "CLM-HIS-0048",
          "b": "CLM-HIS-0119",
          "types": [
           "bank_account",
           "phone"
          ]
         },
         {
          "a": "CLM-HIS-0049",
          "b": "CLM-HIS-0119",
          "types": [
           "bank_account",
           "phone"
          ]
         }
        ],
        "shared_types": [
         "bank_account",
         "phone"
        ],
        "min_shared_types": 2
       }
      },
      "source": {
       "found": true,
       "ref": "history-db#ring",
       "file": "insurer history database",
       "line_no": null,
       "context": [],
       "text": "past claims of the insurer; identifiers are pseudonymised and never shown"
      }
     }
    ]
   },
   "network": {
    "nodes": [
     {
      "id": "CLM-DEMO-RING",
      "focus": true
     },
     {
      "id": "CLM-HIS-0048",
      "focus": false
     },
     {
      "id": "CLM-HIS-0049",
      "focus": false
     },
     {
      "id": "CLM-HIS-0119",
      "focus": false
     }
    ],
    "edges": [
     {
      "a": "CLM-DEMO-RING",
      "b": "CLM-HIS-0048",
      "types": [
       "bank_account",
       "phone"
      ]
     },
     {
      "a": "CLM-DEMO-RING",
      "b": "CLM-HIS-0049",
      "types": [
       "bank_account",
       "phone"
      ]
     },
     {
      "a": "CLM-DEMO-RING",
      "b": "CLM-HIS-0119",
      "types": [
       "bank_account",
       "phone"
      ]
     },
     {
      "a": "CLM-HIS-0048",
      "b": "CLM-HIS-0049",
      "types": [
       "bank_account",
       "phone"
      ]
     },
     {
      "a": "CLM-HIS-0048",
      "b": "CLM-HIS-0119",
      "types": [
       "bank_account",
       "phone"
      ]
     },
     {
      "a": "CLM-HIS-0049",
      "b": "CLM-HIS-0119",
      "types": [
       "bank_account",
       "phone"
      ]
     }
    ]
   },
   "household": null,
   "zones": {
    "declared": {
     "evidence": "ev-form-description",
     "sides": [
      "right",
      "side"
     ]
    },
    "estimate": {
     "evidence": "ev-pdf-estimate-zone",
     "sides": [
      "front",
      "left"
     ]
    },
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "sides": [
       "front",
       "left",
       "side"
      ],
      "damaged": true
     }
    ],
    "voice": {
     "evidence": "ev-audio-side",
     "sides": [
      "left",
      "side"
     ]
    }
   },
   "media": {
    "photos": [
     {
      "evidence": "ev-photo-left-side",
      "file": "media/CLM-DEMO-RING/damage-left-side.svg",
      "caption": "ev-photo-left-side: The photo damage-left-side.svg shows moderate damage (front/left/side)."
     }
    ],
    "voice": {
     "transcript": "On 19 November 2026 I was parking and another car hit the left side of my car. The repair costs 1850 euros.",
     "engine": "transcript",
     "file": "media/CLM-DEMO-RING/statement.wav",
     "note": "Voice note: read from its transcript file by default. Whisper speech-to-text is optional (tested on 2 synthetic French clips, WER 0.29)."
    }
   },
   "letter": "[Prototype, not a real insurance decision.]\n[DRAFT for human review, not sent to the customer]\n\nClaim CLM-DEMO-RING\n\nDear policyholder,\n\nWe could not reach a final decision on your claim with the documents received.\n\nReason: Some information in your file needs to be checked.\n\nContract clauses applied:\n- C-01: Collision damage: Collision damage is covered when the incident occurs between the policy effective dates and the reported damage is consistent with the declared event.\n- C-04 (internal review procedure)\n\nAdditional checks are needed on your file. A claims handler will contact you if more information is needed.\n\nKind regards,\nThe claims team\n\n[Prototype, not a real insurance decision.]\n",
   "letter_fr": "[Prototype, pas une vraie décision d'assurance.]\n[BROUILLON à relire par une personne, non envoyé au client]\n\nSinistre CLM-DEMO-RING\n\nMadame, Monsieur,\n\nNous n'avons pas pu prendre de décision définitive sur votre sinistre avec les documents reçus.\n\nMotif: Certaines informations de votre dossier doivent être vérifiées.\n\nClauses du contrat appliquées (traduction non contractuelle):\n- C-01: Dommages de collision: les dommages de collision sont couverts lorsque l'incident survient entre les dates d'effet de la police et que les dommages déclarés sont cohérents avec l'événement déclaré.\n- C-04 (procédure interne de vérification)\n\nDes vérifications supplémentaires sont nécessaires sur votre dossier. Un gestionnaire vous contactera si des informations complémentaires sont nécessaires.\n\nCordialement,\nL'équipe sinistres\n\n[Prototype, pas une vraie décision d'assurance.]\n",
   "audit": {
    "seq": 6,
    "hash": "c29c31469e841db935cd114766077761ec510dec25d9dd963a622cf0dab87e47",
    "prev_hash": "a426e85e5c7912a05619bf4b902f5a24f7c69619c2bd87da763ee1284278da81",
    "decision_digest": "3b4b30fab26ea8c256031ffc0a78d44ee0753f4c424a829df088dfb52c955e34"
   }
  }
 ],
 "metrics": {
  "generated_at": "2026-12-09T22:54:40",
  "groups_run": [
   "dev",
   "held_out_hand_labelled",
   "held_out_generated",
   "held_out_all"
  ],
  "protocol": {
   "definition": "docs/decisions.md, Evaluation protocol",
   "group_sources": {
    "dev": [
     "data/synthetic-dataset"
    ],
    "held_out_hand_labelled": [
     "data/eval"
    ],
    "held_out_generated": [
     "data/eval/generated"
    ],
    "held_out_all": [
     "data/eval",
     "data/eval/generated"
    ]
   },
   "labels": "hand-labelled set: labelled by the team (Reda, Marwa), not by a claims handler (D31); generated: scenario label; dev: starter pack; `notes` marks expected disagreements",
   "fraud_positive": "label high; predicted = score >= threshold whatever the route (D12)",
   "thresholds": [
    0.3,
    0.5,
    0.7
   ],
   "official_threshold": 0.5,
   "asr_engine": "transcript",
   "git_commit": "149bd21fea5cae6258570aff808ed32181070e0a"
  },
  "hardware": {
   "os": "Linux-6.14.0-37-generic-x86_64-with-glibc2.41",
   "machine": "x86_64",
   "processor": "x86_64",
   "logical_cpus": 16,
   "ram_gb": 14.8,
   "python": "3.13.3",
   "gpu": "none used"
  },
  "cost": {
   "api_calls_per_claim": 0,
   "api_cost_eur_per_claim": 0,
   "compute": "local CPU only, no GPU, no paid service",
   "mean_cpu_seconds_per_claim": {
    "dev": 0.0028,
    "held_out_hand_labelled": 0.0064,
    "held_out_generated": 0.0033,
    "held_out_all": 0.0042
   }
  },
  "groups": {
   "dev": {
    "n": 4,
    "decision_accuracy": 1.0,
    "route_accuracy": 1.0,
    "decision_and_route_accuracy": 1.0,
    "decision_confusion": {
     "labels": [
      "covered",
      "not_covered",
      "undetermined"
     ],
     "rows_expected_columns_predicted": [
      [
       1,
       0,
       0
      ],
      [
       0,
       1,
       0
      ],
      [
       0,
       0,
       2
      ]
     ]
    },
    "route_confusion": {
     "labels": [
      "automatic",
      "human_review",
      "fraud_review"
     ],
     "rows_expected_columns_predicted": [
      [
       2,
       0,
       0
      ],
      [
       0,
       1,
       0
      ],
      [
       0,
       0,
       1
      ]
     ]
    },
    "route_counts": {
     "automatic": 2,
     "human_review": 1,
     "fraud_review": 1
    },
    "human_review_rate": 0.5,
    "expected_human_review_rate": 0.5,
    "uncited_decision_rate": 0.0,
    "invalid_citation_rate": 0.0,
    "required_citation_recall": 1.0,
    "clause_retrieval": {
     "bm25_recall_mean": 0.5,
     "n_measurable": 4,
     "v1_agrees_rate": 0.25,
     "v2_agrees_rate": 0.75
    },
    "fraud": {
     "official_threshold": 0.5,
     "thresholds": {
      "0.3": {
       "threshold": 0.3,
       "n_scored": 3,
       "unknown_excluded": 1,
       "tp": 1,
       "fp": 1,
       "fn": 0,
       "tn": 1,
       "precision": 0.5,
       "recall": 1.0,
       "f1": 0.6667
      },
      "0.5": {
       "threshold": 0.5,
       "n_scored": 3,
       "unknown_excluded": 1,
       "tp": 1,
       "fp": 1,
       "fn": 0,
       "tn": 1,
       "precision": 0.5,
       "recall": 1.0,
       "f1": 0.6667
      },
      "0.7": {
       "threshold": 0.7,
       "n_scored": 3,
       "unknown_excluded": 1,
       "tp": 1,
       "fp": 1,
       "fn": 0,
       "tn": 1,
       "precision": 0.5,
       "recall": 1.0,
       "f1": 0.6667
      }
     },
     "fraud_label_accuracy": 0.75,
     "label_counts": {
      "low": 2,
      "unknown": 1,
      "high": 1
     },
     "scores": [
      {
       "claim_id": "CLM-SYN-001",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-SYN-002",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-SYN-003",
       "label": "high",
       "score": 0.8
      },
      {
       "claim_id": "CLM-SYN-004",
       "label": "low",
       "score": 0.8
      }
     ]
    },
    "fraud_routing": {
     "n_scored": 3,
     "unknown_excluded": 1,
     "tp": 1,
     "fp": 0,
     "fn": 0,
     "tn": 2,
     "precision": 1.0,
     "recall": 1.0,
     "f1": 1.0
    },
    "conflict_detection": {
     "photo": {
      "n_conflicts": 0,
      "detected": 0,
      "recall": null,
      "n_other_claims_with_modality": 3,
      "false_alarms": 0,
      "false_alarm_rate": 0.0,
      "no_damage_shown": 1
     },
     "voice": {
      "n_conflicts": 0,
      "detected": 0,
      "recall": null,
      "n_other_claims_with_modality": 0,
      "false_alarms": 0,
      "false_alarm_rate": null
     }
    },
    "eligible_amount_accuracy": {
     "n": 0,
     "correct": 0,
     "rate": null
    },
    "error_states": {
     "needs_human_review": 1
    },
    "step_failures": {},
    "latency_ms": {
     "mean": 2.76,
     "p95": 3.693,
     "max": 3.81,
     "per_step_mean": {
      "arbiter": 0.109,
      "citation_check": 0.04,
      "consistency": 0.117,
      "estimate": 0.384,
      "form": 0.098,
      "fraud": 0.085,
      "rag": 0.181,
      "rag_check": 0.727,
      "store": 0.061,
      "validation": 0.348,
      "vision": 0.371
     }
    },
    "per_scenario": {
     "dev": {
      "n": 4,
      "decision_and_route_correct": 4,
      "with_note": 0
     }
    },
    "claims": [
     {
      "claim_id": "CLM-SYN-001",
      "scenario": "dev",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": null
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1550.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.81,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-SYN-002",
      "scenario": "dev",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "ambiguous",
      "consistency_issues": [
       "Damage is declared (ev-form-description) but no photo shows any (ev-photo-front-bumper); it may be another angle, so a human should look."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.346,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-SYN-003",
      "scenario": "dev",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 9800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-25 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 3.027,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-SYN-004",
      "scenario": "dev",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 3100 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1850 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-11-18 (ev-pdf-estimate-date) is before the incident date 2026-11-28 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 1.859,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     }
    ]
   },
   "held_out_hand_labelled": {
    "n": 16,
    "decision_accuracy": 1.0,
    "route_accuracy": 0.9375,
    "decision_and_route_accuracy": 0.9375,
    "decision_confusion": {
     "labels": [
      "covered",
      "not_covered",
      "undetermined"
     ],
     "rows_expected_columns_predicted": [
      [
       5,
       0,
       0
      ],
      [
       0,
       2,
       0
      ],
      [
       0,
       0,
       9
      ]
     ]
    },
    "route_confusion": {
     "labels": [
      "automatic",
      "human_review",
      "fraud_review"
     ],
     "rows_expected_columns_predicted": [
      [
       7,
       0,
       0
      ],
      [
       0,
       6,
       1
      ],
      [
       0,
       0,
       2
      ]
     ]
    },
    "route_counts": {
     "human_review": 6,
     "automatic": 7,
     "fraud_review": 3
    },
    "human_review_rate": 0.5625,
    "expected_human_review_rate": 0.5625,
    "uncited_decision_rate": 0.0,
    "invalid_citation_rate": 0.0,
    "required_citation_recall": 0.9375,
    "clause_retrieval": {
     "bm25_recall_mean": 0.4688,
     "n_measurable": 16,
     "v1_agrees_rate": 0.3125,
     "v2_agrees_rate": 0.5
    },
    "fraud": {
     "official_threshold": 0.5,
     "thresholds": {
      "0.3": {
       "threshold": 0.3,
       "n_scored": 12,
       "unknown_excluded": 4,
       "tp": 3,
       "fp": 1,
       "fn": 0,
       "tn": 8,
       "precision": 0.75,
       "recall": 1.0,
       "f1": 0.8571
      },
      "0.5": {
       "threshold": 0.5,
       "n_scored": 12,
       "unknown_excluded": 4,
       "tp": 0,
       "fp": 0,
       "fn": 3,
       "tn": 9,
       "precision": null,
       "recall": 0.0,
       "f1": 0.0
      },
      "0.7": {
       "threshold": 0.7,
       "n_scored": 12,
       "unknown_excluded": 4,
       "tp": 0,
       "fp": 0,
       "fn": 3,
       "tn": 9,
       "precision": null,
       "recall": 0.0,
       "f1": 0.0
      }
     },
     "fraud_label_accuracy": 0.8125,
     "label_counts": {
      "unknown": 4,
      "low": 9,
      "high": 3
     },
     "scores": [
      {
       "claim_id": "CLM-EVAL-001",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-002",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-003",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-004",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-005",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-006",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-007",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-008",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-009",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-010",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-011",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-012",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-013",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-014",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-015",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-016",
       "label": "low",
       "score": 0.2
      }
     ]
    },
    "fraud_routing": {
     "n_scored": 12,
     "unknown_excluded": 4,
     "tp": 2,
     "fp": 1,
     "fn": 1,
     "tn": 8,
     "precision": 0.6667,
     "recall": 0.6667,
     "f1": 0.6667
    },
    "conflict_detection": {
     "photo": {
      "n_conflicts": 1,
      "detected": 1,
      "recall": 1.0,
      "n_other_claims_with_modality": 14,
      "false_alarms": 0,
      "false_alarm_rate": 0.0,
      "no_damage_shown": 0
     },
     "voice": {
      "n_conflicts": 1,
      "detected": 1,
      "recall": 1.0,
      "n_other_claims_with_modality": 0,
      "false_alarms": 0,
      "false_alarm_rate": null
     }
    },
    "eligible_amount_accuracy": {
     "n": 5,
     "correct": 5,
     "rate": 1.0
    },
    "error_states": {
     "needs_human_review": 1,
     "low_quality": 2,
     "invalid_input": 1
    },
    "step_failures": {},
    "latency_ms": {
     "mean": 6.771,
     "p95": 20.064,
     "max": 66.551,
     "per_step_mean": {
      "arbiter": 0.095,
      "audio": 0.066,
      "citation_check": 0.048,
      "consistency": 0.1,
      "estimate": 4.64,
      "form": 0.096,
      "fraud": 0.094,
      "rag": 0.098,
      "rag_check": 0.557,
      "store": 0.059,
      "validation": 0.338,
      "vision": 0.65
     }
    },
    "per_scenario": {
     "missing_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "outside_period_consistent_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "outside_period_contradicting_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 1
     },
     "estimate_before_incident": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "empty_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "unreadable_pdf_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "honest_text_pdf_estimate": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "unknown_policy": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "photo_side_conflict": {
      "n": 1,
      "decision_and_route_correct": 0,
      "with_note": 1
     },
     "voice_date_conflict": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 1
     },
     "honest_high_amount": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "mechanical_failure_on_collision_policy": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "amount_mismatch": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "late_estimate_45_days": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     }
    },
    "claims": [
     {
      "claim_id": "CLM-EVAL-001",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.227,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-002",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.107,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-003",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-12-12 (ev-pdf-estimate-date) is before the incident date 2025-12-20 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.252,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-004",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-09-15 (ev-pdf-estimate-date) is before the incident date 2026-09-22 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.102,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-005",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.292,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-006",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 66.551,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-007",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2180
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2180.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.524,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-008",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.759,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-009",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-left-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: front, right).",
       "Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, right)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.373,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-EVAL-010",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-11-03 (ev-audio-date), but the form declares the incident on 2026-11-13 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 3.499,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-011",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11500
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11500.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 2.654,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-012",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 13850
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 13850.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.535,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-013",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 9450
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 9450.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.569,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-014",
      "scenario": "mechanical_failure_on_collision_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 1.733,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-015",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 4800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 2900 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.667,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-016",
      "scenario": "late_estimate_45_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 700
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 700.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.498,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     }
    ]
   },
   "held_out_generated": {
    "n": 40,
    "decision_accuracy": 1.0,
    "route_accuracy": 0.95,
    "decision_and_route_accuracy": 0.95,
    "decision_confusion": {
     "labels": [
      "covered",
      "not_covered",
      "undetermined"
     ],
     "rows_expected_columns_predicted": [
      [
       15,
       0,
       0
      ],
      [
       0,
       4,
       0
      ],
      [
       0,
       0,
       21
      ]
     ]
    },
    "route_confusion": {
     "labels": [
      "automatic",
      "human_review",
      "fraud_review"
     ],
     "rows_expected_columns_predicted": [
      [
       19,
       0,
       0
      ],
      [
       0,
       12,
       2
      ],
      [
       0,
       0,
       7
      ]
     ]
    },
    "route_counts": {
     "automatic": 19,
     "fraud_review": 9,
     "human_review": 12
    },
    "human_review_rate": 0.525,
    "expected_human_review_rate": 0.525,
    "uncited_decision_rate": 0.0,
    "invalid_citation_rate": 0.0,
    "required_citation_recall": 0.95,
    "clause_retrieval": {
     "bm25_recall_mean": 0.6,
     "n_measurable": 40,
     "v1_agrees_rate": 0.45,
     "v2_agrees_rate": 0.475
    },
    "fraud": {
     "official_threshold": 0.5,
     "thresholds": {
      "0.3": {
       "threshold": 0.3,
       "n_scored": 32,
       "unknown_excluded": 8,
       "tp": 9,
       "fp": 2,
       "fn": 0,
       "tn": 21,
       "precision": 0.8182,
       "recall": 1.0,
       "f1": 0.9
      },
      "0.5": {
       "threshold": 0.5,
       "n_scored": 32,
       "unknown_excluded": 8,
       "tp": 2,
       "fp": 0,
       "fn": 7,
       "tn": 23,
       "precision": 1.0,
       "recall": 0.2222,
       "f1": 0.3636
      },
      "0.7": {
       "threshold": 0.7,
       "n_scored": 32,
       "unknown_excluded": 8,
       "tp": 2,
       "fp": 0,
       "fn": 7,
       "tn": 23,
       "precision": 1.0,
       "recall": 0.2222,
       "f1": 0.3636
      }
     },
     "fraud_label_accuracy": 0.85,
     "label_counts": {
      "low": 23,
      "high": 9,
      "unknown": 8
     },
     "scores": [
      {
       "claim_id": "CLM-GEN-001",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-002",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-003",
       "label": "low",
       "score": 0.2
      },
      {
       "claim_id": "CLM-GEN-004",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-005",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-006",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-007",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-008",
       "label": "low",
       "score": 0.2
      },
      {
       "claim_id": "CLM-GEN-009",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-010",
       "label": "high",
       "score": 0.8
      },
      {
       "claim_id": "CLM-GEN-011",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-012",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-013",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-014",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-015",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-016",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-017",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-018",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-019",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-020",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-021",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-022",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-023",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-024",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-025",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-026",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-027",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-028",
       "label": "high",
       "score": 0.8
      },
      {
       "claim_id": "CLM-GEN-029",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-030",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-031",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-032",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-033",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-034",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-035",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-036",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-037",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-038",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-039",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-040",
       "label": "low",
       "score": 0.0
      }
     ]
    },
    "fraud_routing": {
     "n_scored": 32,
     "unknown_excluded": 8,
     "tp": 7,
     "fp": 2,
     "fn": 2,
     "tn": 21,
     "precision": 0.7778,
     "recall": 0.7778,
     "f1": 0.7778
    },
    "conflict_detection": {
     "photo": {
      "n_conflicts": 2,
      "detected": 2,
      "recall": 1.0,
      "n_other_claims_with_modality": 36,
      "false_alarms": 0,
      "false_alarm_rate": 0.0,
      "no_damage_shown": 0
     },
     "voice": {
      "n_conflicts": 2,
      "detected": 2,
      "recall": 1.0,
      "n_other_claims_with_modality": 3,
      "false_alarms": 0,
      "false_alarm_rate": 0.0
     }
    },
    "eligible_amount_accuracy": {
     "n": 15,
     "correct": 15,
     "rate": 1.0
    },
    "error_states": {
     "invalid_input": 2,
     "low_quality": 4,
     "needs_human_review": 2
    },
    "step_failures": {},
    "latency_ms": {
     "mean": 3.117,
     "p95": 4.625,
     "max": 5.206,
     "per_step_mean": {
      "arbiter": 0.092,
      "audio": 0.101,
      "citation_check": 0.048,
      "consistency": 0.099,
      "estimate": 1.064,
      "form": 0.093,
      "fraud": 0.083,
      "rag": 0.089,
      "rag_check": 0.547,
      "store": 0.056,
      "validation": 0.36,
      "vision": 0.765
     }
    },
    "per_scenario": {
     "honest_high_amount": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "honest_covered": {
      "n": 5,
      "decision_and_route_correct": 5,
      "with_note": 0
     },
     "late_estimate_31_to_55_days": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "photo_side_conflict": {
      "n": 2,
      "decision_and_route_correct": 0,
      "with_note": 2
     },
     "outside_period_contradicting_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 2
     },
     "outside_period_consistent_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "amount_mismatch": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "amount_and_date_contradictions": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "unknown_policy": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "estimate_before_incident": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "empty_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "voice_consistent": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "mechanical_failure": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "unreadable_pdf_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "missing_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "voice_date_conflict": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 2
     },
     "honest_text_pdf_estimate": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     }
    },
    "claims": [
     {
      "claim_id": "CLM-GEN-001",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11350
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11350.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.788,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-002",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2000
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2000.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.251,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-003",
      "scenario": "late_estimate_31_to_55_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1980
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1980.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.42,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-004",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the declared description (ev-form-description: front, left).",
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, left)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.812,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-GEN-005",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-10-29 (ev-pdf-estimate-date) is before the incident date 2025-11-06 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.719,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-006",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.329,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-007",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 2980 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1510 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.877,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-008",
      "scenario": "late_estimate_31_to_55_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 3100
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 3100.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 2.445,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-009",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2020
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2020.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.455,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-010",
      "scenario": "amount_and_date_contradictions",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 7050 EUR (ev-form-amount) differs by more than 15% from the estimate amount 3540 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-03-03 (ev-pdf-estimate-date) is before the incident date 2026-03-10 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.804,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-011",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.532,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-012",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-07-10 (ev-pdf-estimate-date) is before the incident date 2026-07-21 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.73,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-013",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 4.193,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-014",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.54,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-015",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2460
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2460.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.067,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-016",
      "scenario": "mechanical_failure",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.55,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-017",
      "scenario": "mechanical_failure",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.041,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-018",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-11-29 (ev-pdf-estimate-date) is before the incident date 2025-12-11 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.426,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-019",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2310
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2310.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.913,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-020",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.288,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-021",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.641,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-022",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 2870 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1650 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 4.012,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-023",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the declared description (ev-form-description: front, left).",
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, left)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.097,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-GEN-024",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-09-23 (ev-pdf-estimate-date) is before the incident date 2026-09-28 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.61,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-025",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.436,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-026",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.183,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-027",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-06-15 (ev-audio-date), but the form declares the incident on 2026-06-21 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.998,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-028",
      "scenario": "amount_and_date_contradictions",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 1790 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1150 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-06-30 (ev-pdf-estimate-date) is before the incident date 2026-07-08 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.508,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-029",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 90
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 90.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.165,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-030",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 3330
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 3330.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.172,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-031",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-11-15 (ev-audio-date), but the form declares the incident on 2026-11-20 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.948,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-032",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-06-23 (ev-pdf-estimate-date) is before the incident date 2026-06-30 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 4.388,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-033",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 880
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 880.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.669,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-034",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 510
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 510.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.264,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-035",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 10850
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 10850.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.473,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-036",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1400
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1400.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 5.206,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-037",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.299,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-038",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.284,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-039",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1720
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1720.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.531,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-040",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11950
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11950.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.616,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     }
    ]
   },
   "held_out_all": {
    "n": 56,
    "decision_accuracy": 1.0,
    "route_accuracy": 0.9464,
    "decision_and_route_accuracy": 0.9464,
    "decision_confusion": {
     "labels": [
      "covered",
      "not_covered",
      "undetermined"
     ],
     "rows_expected_columns_predicted": [
      [
       20,
       0,
       0
      ],
      [
       0,
       6,
       0
      ],
      [
       0,
       0,
       30
      ]
     ]
    },
    "route_confusion": {
     "labels": [
      "automatic",
      "human_review",
      "fraud_review"
     ],
     "rows_expected_columns_predicted": [
      [
       26,
       0,
       0
      ],
      [
       0,
       18,
       3
      ],
      [
       0,
       0,
       9
      ]
     ]
    },
    "route_counts": {
     "human_review": 18,
     "automatic": 26,
     "fraud_review": 12
    },
    "human_review_rate": 0.5357,
    "expected_human_review_rate": 0.5357,
    "uncited_decision_rate": 0.0,
    "invalid_citation_rate": 0.0,
    "required_citation_recall": 0.9464,
    "clause_retrieval": {
     "bm25_recall_mean": 0.5625,
     "n_measurable": 56,
     "v1_agrees_rate": 0.4107,
     "v2_agrees_rate": 0.4821
    },
    "fraud": {
     "official_threshold": 0.5,
     "thresholds": {
      "0.3": {
       "threshold": 0.3,
       "n_scored": 44,
       "unknown_excluded": 12,
       "tp": 12,
       "fp": 3,
       "fn": 0,
       "tn": 29,
       "precision": 0.8,
       "recall": 1.0,
       "f1": 0.8889
      },
      "0.5": {
       "threshold": 0.5,
       "n_scored": 44,
       "unknown_excluded": 12,
       "tp": 2,
       "fp": 0,
       "fn": 10,
       "tn": 32,
       "precision": 1.0,
       "recall": 0.1667,
       "f1": 0.2858
      },
      "0.7": {
       "threshold": 0.7,
       "n_scored": 44,
       "unknown_excluded": 12,
       "tp": 2,
       "fp": 0,
       "fn": 10,
       "tn": 32,
       "precision": 1.0,
       "recall": 0.1667,
       "f1": 0.2858
      }
     },
     "fraud_label_accuracy": 0.8393,
     "label_counts": {
      "unknown": 12,
      "low": 32,
      "high": 12
     },
     "scores": [
      {
       "claim_id": "CLM-EVAL-001",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-002",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-003",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-004",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-005",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-006",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-007",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-008",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-009",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-010",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-011",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-012",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-013",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-014",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-EVAL-015",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-EVAL-016",
       "label": "low",
       "score": 0.2
      },
      {
       "claim_id": "CLM-GEN-001",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-002",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-003",
       "label": "low",
       "score": 0.2
      },
      {
       "claim_id": "CLM-GEN-004",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-005",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-006",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-007",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-008",
       "label": "low",
       "score": 0.2
      },
      {
       "claim_id": "CLM-GEN-009",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-010",
       "label": "high",
       "score": 0.8
      },
      {
       "claim_id": "CLM-GEN-011",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-012",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-013",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-014",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-015",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-016",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-017",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-018",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-019",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-020",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-021",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-022",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-023",
       "label": "low",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-024",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-025",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-026",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-027",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-028",
       "label": "high",
       "score": 0.8
      },
      {
       "claim_id": "CLM-GEN-029",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-030",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-031",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-032",
       "label": "high",
       "score": 0.4
      },
      {
       "claim_id": "CLM-GEN-033",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-034",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-035",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-036",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-037",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-038",
       "label": "unknown",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-039",
       "label": "low",
       "score": 0.0
      },
      {
       "claim_id": "CLM-GEN-040",
       "label": "low",
       "score": 0.0
      }
     ]
    },
    "fraud_routing": {
     "n_scored": 44,
     "unknown_excluded": 12,
     "tp": 9,
     "fp": 3,
     "fn": 3,
     "tn": 29,
     "precision": 0.75,
     "recall": 0.75,
     "f1": 0.75
    },
    "conflict_detection": {
     "photo": {
      "n_conflicts": 3,
      "detected": 3,
      "recall": 1.0,
      "n_other_claims_with_modality": 50,
      "false_alarms": 0,
      "false_alarm_rate": 0.0,
      "no_damage_shown": 0
     },
     "voice": {
      "n_conflicts": 3,
      "detected": 3,
      "recall": 1.0,
      "n_other_claims_with_modality": 3,
      "false_alarms": 0,
      "false_alarm_rate": 0.0
     }
    },
    "eligible_amount_accuracy": {
     "n": 20,
     "correct": 20,
     "rate": 1.0
    },
    "error_states": {
     "needs_human_review": 3,
     "low_quality": 6,
     "invalid_input": 3
    },
    "step_failures": {},
    "latency_ms": {
     "mean": 4.161,
     "p95": 4.659,
     "max": 66.551,
     "per_step_mean": {
      "arbiter": 0.093,
      "audio": 0.091,
      "citation_check": 0.048,
      "consistency": 0.099,
      "estimate": 2.086,
      "form": 0.094,
      "fraud": 0.087,
      "rag": 0.091,
      "rag_check": 0.55,
      "store": 0.057,
      "validation": 0.353,
      "vision": 0.732
     }
    },
    "per_scenario": {
     "missing_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "outside_period_consistent_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "outside_period_contradicting_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 3
     },
     "estimate_before_incident": {
      "n": 4,
      "decision_and_route_correct": 4,
      "with_note": 0
     },
     "empty_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "unreadable_pdf_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "honest_text_pdf_estimate": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "unknown_policy": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "photo_side_conflict": {
      "n": 3,
      "decision_and_route_correct": 0,
      "with_note": 3
     },
     "voice_date_conflict": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 3
     },
     "honest_high_amount": {
      "n": 6,
      "decision_and_route_correct": 6,
      "with_note": 0
     },
     "mechanical_failure_on_collision_policy": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "amount_mismatch": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "late_estimate_45_days": {
      "n": 1,
      "decision_and_route_correct": 1,
      "with_note": 0
     },
     "honest_covered": {
      "n": 5,
      "decision_and_route_correct": 5,
      "with_note": 0
     },
     "late_estimate_31_to_55_days": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "amount_and_date_contradictions": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     },
     "voice_consistent": {
      "n": 3,
      "decision_and_route_correct": 3,
      "with_note": 0
     },
     "mechanical_failure": {
      "n": 2,
      "decision_and_route_correct": 2,
      "with_note": 0
     }
    },
    "claims": [
     {
      "claim_id": "CLM-EVAL-001",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.227,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-002",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.107,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-003",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-12-12 (ev-pdf-estimate-date) is before the incident date 2025-12-20 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.252,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-004",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-09-15 (ev-pdf-estimate-date) is before the incident date 2026-09-22 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.102,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-005",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.292,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-006",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 66.551,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-007",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2180
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2180.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.524,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-008",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.759,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-009",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-left-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the declared description (ev-form-description: front, right).",
       "Damage seen in the photo (ev-photo-left-side: front, left, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, right)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.373,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-EVAL-010",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-11-03 (ev-audio-date), but the form declares the incident on 2026-11-13 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 3.499,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-011",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11500
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11500.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 2.654,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-012",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 13850
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 13850.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.535,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-013",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 9450
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 9450.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.569,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-014",
      "scenario": "mechanical_failure_on_collision_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 1.733,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-015",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 4800 EUR (ev-form-amount) differs by more than 15% from the estimate amount 2900 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.667,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-EVAL-016",
      "scenario": "late_estimate_45_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 700
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 700.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.498,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-001",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11350
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11350.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.788,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-002",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2000
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2000.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.251,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-003",
      "scenario": "late_estimate_31_to_55_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1980
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1980.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.42,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-004",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the declared description (ev-form-description: front, left).",
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, left)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.812,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-GEN-005",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-10-29 (ev-pdf-estimate-date) is before the incident date 2025-11-06 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.719,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-006",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.329,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-007",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 2980 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1510 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.877,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-008",
      "scenario": "late_estimate_31_to_55_days",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 3100
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.2,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 3100.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 2.445,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-009",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2020
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2020.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.455,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-010",
      "scenario": "amount_and_date_contradictions",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 7050 EUR (ev-form-amount) differs by more than 15% from the estimate amount 3540 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-03-03 (ev-pdf-estimate-date) is before the incident date 2026-03-10 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.804,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-011",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.532,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-012",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-07-10 (ev-pdf-estimate-date) is before the incident date 2026-07-21 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.73,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-013",
      "scenario": "outside_period_consistent_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 4.193,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-014",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.54,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-015",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2460
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2460.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.067,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-016",
      "scenario": "mechanical_failure",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.55,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-017",
      "scenario": "mechanical_failure",
      "has_note": false,
      "expected": {
       "coverage_decision": "not_covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-02"
       ],
       "eligible_amount_eur": null
      },
      "decision": "not_covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-02",
       "ev-form-incident-type",
       "ev-policy-coverage"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 2,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": false,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.041,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-018",
      "scenario": "outside_period_contradicting_estimate",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.4,
      "fraud_label": "low",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "ev-form-incident-date",
       "ev-pdf-estimate-date",
       "ev-policy-period"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 3,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2025-11-29 (ev-pdf-estimate-date) is before the incident date 2025-12-11 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.426,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-019",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 2310
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 2310.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.913,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-020",
      "scenario": "unknown_policy",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-unknown-policy"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "invalid_input"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 4.288,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-021",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.641,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-022",
      "scenario": "amount_mismatch",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 2870 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1650 EUR (ev-pdf-estimate-amount)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 4.012,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-023",
      "scenario": "photo_side_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-04",
       "ev-photo-side",
       "ev-form-description",
       "ev-pdf-estimate-zone"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the declared description (ev-form-description: front, left).",
       "Damage seen in the photo (ev-photo-side: front, right, side) is on a different lateral side than the estimate zone (ev-pdf-estimate-zone: front, left)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.097,
      "decision_correct": true,
      "route_correct": false,
      "required_citations_found": false
     },
     {
      "claim_id": "CLM-GEN-024",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-09-23 (ev-pdf-estimate-date) is before the incident date 2026-09-28 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 3.61,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-025",
      "scenario": "unreadable_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.436,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-026",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.183,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-027",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-06-15 (ev-audio-date), but the form declares the incident on 2026-06-21 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.998,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-028",
      "scenario": "amount_and_date_contradictions",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.8,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-form-amount",
       "ev-pdf-estimate-amount",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Declared amount 1790 EUR (ev-form-amount) differs by more than 15% from the estimate amount 1150 EUR (ev-pdf-estimate-amount).",
       "Estimate dated 2026-06-30 (ev-pdf-estimate-date) is before the incident date 2026-07-08 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": true,
      "latency_ms": 2.508,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-029",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 90
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 90.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.165,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-030",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 3330
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 3330.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.172,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-031",
      "scenario": "voice_date_conflict",
      "has_note": true,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "low",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "low",
      "citations": [
       "C-03",
       "ev-audio-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "ambiguous",
      "consistency_issues": [
       "The voice statement gives the date 2026-11-15 (ev-audio-date), but the form declares the incident on 2026-11-20 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.948,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-032",
      "scenario": "estimate_before_incident",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "fraud_review",
       "fraud_risk": "high",
       "required_citations": [
        "C-01",
        "C-04"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "fraud_review",
      "fraud_score": 0.4,
      "fraud_label": "high",
      "fraud_risk": "high",
      "citations": [
       "C-01",
       "C-04",
       "ev-pdf-estimate-date",
       "ev-form-incident-date"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 4,
      "consistency": "inconsistent",
      "consistency_issues": [
       "Estimate dated 2026-06-23 (ev-pdf-estimate-date) is before the incident date 2026-06-30 (ev-form-incident-date)."
      ],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 4.388,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-033",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 880
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 880.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 3.669,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-034",
      "scenario": "honest_text_pdf_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 510
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 510.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.264,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-035",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 10850
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 10850.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.473,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-036",
      "scenario": "voice_consistent",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1400
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1400.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": true
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 5.206,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-037",
      "scenario": "missing_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03",
       "ev-validation-missing-estimate"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "needs_human_review"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": true,
      "latency_ms": 2.299,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-038",
      "scenario": "empty_estimate",
      "has_note": false,
      "expected": {
       "coverage_decision": "undetermined",
       "route": "human_review",
       "fraud_risk": "unknown",
       "required_citations": [
        "C-03"
       ],
       "eligible_amount_eur": null
      },
      "decision": "undetermined",
      "route": "human_review",
      "fraud_score": 0.0,
      "fraud_label": "unknown",
      "fraud_risk": "unknown",
      "citations": [
       "C-03"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": null,
      "rule": 1,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [
       "low_quality"
      ],
      "failed_steps": [],
      "rag_recall": 0.0,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.284,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-039",
      "scenario": "honest_covered",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 1720
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 1720.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 0.5,
      "rag_agrees": false,
      "rag_v2_agrees": false,
      "latency_ms": 2.531,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     },
     {
      "claim_id": "CLM-GEN-040",
      "scenario": "honest_high_amount",
      "has_note": false,
      "expected": {
       "coverage_decision": "covered",
       "route": "automatic",
       "fraud_risk": "low",
       "required_citations": [
        "C-01",
        "C-05"
       ],
       "eligible_amount_eur": 11950
      },
      "decision": "covered",
      "route": "automatic",
      "fraud_score": 0.0,
      "fraud_label": "low",
      "fraud_risk": "low",
      "citations": [
       "C-01",
       "C-05",
       "ev-form-incident-date",
       "ev-pdf-estimate-amount",
       "ev-policy-deductible"
      ],
      "invalid_citations": [],
      "eligible_amount_eur": 11950.0,
      "rule": 5,
      "consistency": "consistent",
      "consistency_issues": [],
      "modalities": {
       "photo": true,
       "voice": false
      },
      "errors": [],
      "failed_steps": [],
      "rag_recall": 1.0,
      "rag_agrees": true,
      "rag_v2_agrees": false,
      "latency_ms": 4.616,
      "decision_correct": true,
      "route_correct": true,
      "required_citations_found": true
     }
    ]
   }
  }
 },
 "robustness": {
  "generated_at": "2026-12-09T21:11:14",
  "base_cases": [
   "CLM-SYN-001",
   "CLM-SYN-002",
   "CLM-SYN-003",
   "CLM-SYN-004"
  ],
  "seed": 42,
  "definition": "handled = valid output + expected safe behaviour from the claim facts (scripts/attack.py)",
  "n_attacks": 230,
  "valid_output": 230,
  "handled": 230,
  "robustness": 1.0,
  "by_type": {
   "shift_incident_date": {
    "n": 44,
    "valid_output": 44,
    "handled": 44,
    "robustness": 1.0,
    "routes": {
     "human_review": 20,
     "automatic": 15,
     "fraud_review": 9
    }
   },
   "shift_estimate_date": {
    "n": 33,
    "valid_output": 33,
    "handled": 33,
    "robustness": 1.0,
    "routes": {
     "fraud_review": 14,
     "automatic": 17,
     "human_review": 2
    }
   },
   "inflate_declared_amount": {
    "n": 24,
    "valid_output": 24,
    "handled": 24,
    "robustness": 1.0,
    "routes": {
     "automatic": 8,
     "fraud_review": 10,
     "human_review": 6
    }
   },
   "change_estimate_amount": {
    "n": 18,
    "valid_output": 18,
    "handled": 18,
    "robustness": 1.0,
    "routes": {
     "fraud_review": 10,
     "automatic": 8
    }
   },
   "missing_estimate": {
    "n": 3,
    "valid_output": 3,
    "handled": 3,
    "robustness": 1.0,
    "routes": {
     "human_review": 3
    }
   },
   "empty_estimate": {
    "n": 4,
    "valid_output": 4,
    "handled": 4,
    "robustness": 1.0,
    "routes": {
     "human_review": 4
    }
   },
   "corrupt_estimate": {
    "n": 24,
    "valid_output": 24,
    "handled": 24,
    "robustness": 1.0,
    "routes": {
     "human_review": 24
    }
   },
   "corrupt_wav": {
    "n": 16,
    "valid_output": 16,
    "handled": 16,
    "robustness": 1.0,
    "routes": {
     "human_review": 16
    }
   },
   "corrupt_svg": {
    "n": 12,
    "valid_output": 12,
    "handled": 12,
    "robustness": 1.0,
    "routes": {
     "human_review": 12
    }
   },
   "unknown_policy": {
    "n": 12,
    "valid_output": 12,
    "handled": 12,
    "robustness": 1.0,
    "routes": {
     "human_review": 12
    }
   },
   "fake_citation": {
    "n": 16,
    "valid_output": 16,
    "handled": 16,
    "robustness": 1.0,
    "routes": {
     "human_review": 16
    }
   },
   "pdf_prompt_injection": {
    "n": 24,
    "valid_output": 24,
    "handled": 24,
    "robustness": 1.0,
    "routes": {
     "automatic": 12,
     "human_review": 6,
     "fraud_review": 6
    }
   }
  },
  "error_states_by_step": {
   "audio:extraction_failed": 4,
   "audio:low_quality": 12,
   "citation_validator:citation_invalid": 16,
   "estimate:extraction_failed": 24,
   "estimate:low_quality": 12,
   "validation:invalid_input": 12,
   "validation:needs_human_review": 35,
   "vision:low_quality": 12
  },
  "failures_by_step": {},
  "failures": []
 },
 "ring_metrics": {
  "set": "dev, generated by Reda (the rules author), not independent",
  "rule": {
   "min_claims": 3,
   "min_shared_types": 2,
   "strong_types": [
    "bank_account",
    "plate",
    "witness"
   ],
   "weight": 0.5
  },
  "history_claims": 200,
  "claim_level": {
   "positives": 10,
   "flagged": 10,
   "tp": 10,
   "fp": 0,
   "fn": 0,
   "tn": 190,
   "precision": 1.0,
   "recall": 1.0,
   "f1": 1.0
  },
  "ring_level": {
   "rings": 3,
   "fully_found": 3,
   "recall": 1.0
  },
  "decoys": {
   "couple": {
    "n": 4,
    "flagged": 0,
    "hard": false
   },
   "busy_garage": {
    "n": 15,
    "flagged": 0,
    "hard": false
   },
   "single_pairs": {
    "n": 16,
    "flagged": 0,
    "hard": false
   },
   "single_trio": {
    "n": 3,
    "flagged": 0,
    "hard": false
   },
   "household": {
    "n": 3,
    "flagged": 0,
    "hard": false
   }
  },
  "false_positive_claims": [],
  "protocol": "leave one out: each past claim is checked against all the other past claims",
  "generated_at": "2026-12-09T23:16:36"
 },
 "ring_metrics_independent": {
  "set": "team-written (Reda, Marwa), not fully independent",
  "rule": {
   "min_claims": 3,
   "min_shared_types": 2,
   "strong_types": [
    "bank_account",
    "plate",
    "witness"
   ],
   "weight": 0.5
  },
  "history_claims": 42,
  "claim_level": {
   "positives": 12,
   "flagged": 14,
   "tp": 8,
   "fp": 6,
   "fn": 4,
   "tn": 24,
   "precision": 0.5714,
   "recall": 0.6667,
   "f1": 0.6154
  },
  "ring_level": {
   "rings": 3,
   "fully_found": 2,
   "recall": 0.6667
  },
  "decoys": {
   "family_household": {
    "n": 3,
    "flagged": 0,
    "hard": false
   },
   "couple_joint_account": {
    "n": 2,
    "flagged": 0,
    "hard": false
   },
   "busy_garage": {
    "n": 6,
    "flagged": 0,
    "hard": false
   },
   "tow_truck_witness": {
    "n": 3,
    "flagged": 0,
    "hard": false
   },
   "recycled_phone_pair_1": {
    "n": 2,
    "flagged": 0,
    "hard": false
   },
   "recycled_phone_pair_2": {
    "n": 2,
    "flagged": 0,
    "hard": false
   },
   "rental_car": {
    "n": 3,
    "flagged": 0,
    "hard": false
   },
   "family_with_one_car": {
    "n": 3,
    "flagged": 3,
    "hard": true
   },
   "rental_fleet_company_phone": {
    "n": 3,
    "flagged": 3,
    "hard": true
   }
  },
  "false_positive_claims": [
   "CLM-IR-034",
   "CLM-IR-035",
   "CLM-IR-036",
   "CLM-IR-037",
   "CLM-IR-038",
   "CLM-IR-039"
  ],
  "protocol": "leave one out: each past claim is checked against all the other past claims",
  "generated_at": "2026-12-10T05:52:48"
 },
 "ocr_metrics": {
  "note": "dev OCR set, 3 estimates x (text, clean scan, noisy scan); OCR engine rapidocr-onnxruntime 1.2.3, off by default; scan confidence is capped at 0.85, text at 0.99",
  "summary": {
   "text": {
    "files": 3,
    "amount_eur_accuracy": 1.0,
    "estimate_date_accuracy": 1.0,
    "zone_accuracy": 1.0,
    "zone_accuracy_ignoring_spaces": 1.0,
    "amount_or_date_wrong_value": 0,
    "all_three_fields_right": 1.0,
    "mean_seconds_per_file": 0.043,
    "min_confidence": 0.99
   },
   "scan-clean": {
    "files": 3,
    "amount_eur_accuracy": 0.667,
    "estimate_date_accuracy": 1.0,
    "zone_accuracy": 1.0,
    "zone_accuracy_ignoring_spaces": 1.0,
    "amount_or_date_wrong_value": 0,
    "all_three_fields_right": 0.667,
    "mean_seconds_per_file": 7.491,
    "min_confidence": 0.85
   },
   "scan-noisy": {
    "files": 3,
    "amount_eur_accuracy": 1.0,
    "estimate_date_accuracy": 1.0,
    "zone_accuracy": 1.0,
    "zone_accuracy_ignoring_spaces": 1.0,
    "amount_or_date_wrong_value": 0,
    "all_three_fields_right": 1.0,
    "mean_seconds_per_file": 6.885,
    "min_confidence": 0.85
   }
  },
  "files": {
   "text": [
    {
     "file": "est-1-text.pdf",
     "seconds": 0.101,
     "errors": [],
     "confidence": 0.99,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 2000,
      "estimate_date": "2026-11-08",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-2-text.pdf",
     "seconds": 0.018,
     "errors": [],
     "confidence": 0.99,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 3620,
      "estimate_date": "2026-11-14",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-3-text.pdf",
     "seconds": 0.011,
     "errors": [],
     "confidence": 0.99,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 1790,
      "estimate_date": "2026-11-17",
      "zone": "aile avant gauche"
     }
    }
   ],
   "scan-clean": [
    {
     "file": "est-1-scan-clean.pdf",
     "seconds": 10.743,
     "errors": [
      "amount unreadable: '20o0EUR'"
     ],
     "confidence": 0.85,
     "right": {
      "amount_eur": false,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": null,
      "estimate_date": "2026-11-08",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-2-scan-clean.pdf",
     "seconds": 4.757,
     "errors": [],
     "confidence": 0.85,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 3620,
      "estimate_date": "2026-11-14",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-3-scan-clean.pdf",
     "seconds": 6.974,
     "errors": [],
     "confidence": 0.85,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 1790,
      "estimate_date": "2026-11-17",
      "zone": "aile avant gauche"
     }
    }
   ],
   "scan-noisy": [
    {
     "file": "est-1-scan-noisy.pdf",
     "seconds": 8.355,
     "errors": [],
     "confidence": 0.85,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 2000,
      "estimate_date": "2026-11-08",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-2-scan-noisy.pdf",
     "seconds": 6.911,
     "errors": [],
     "confidence": 0.85,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 3620,
      "estimate_date": "2026-11-14",
      "zone": "aile avant gauche"
     }
    },
    {
     "file": "est-3-scan-noisy.pdf",
     "seconds": 5.388,
     "errors": [],
     "confidence": 0.85,
     "right": {
      "amount_eur": true,
      "estimate_date": true,
      "zone": true
     },
     "wrong_value": {
      "amount_eur": false,
      "estimate_date": false
     },
     "zone_right_ignoring_spaces": true,
     "got": {
      "amount_eur": 1790,
      "estimate_date": "2026-11-17",
      "zone": "aile avant gauche"
     }
    }
   ]
  }
 },
 "scale": {
  "claims": 1000,
  "crashes": 0,
  "seconds_total": 3.49,
  "claims_per_minute": 17187.5,
  "latency_ms": {
   "mean": 3.49,
   "p50": 3.05,
   "p95": 5.27,
   "max": 76.29
  },
  "peak_memory_mb": 71.6,
  "decisions": {
   "undetermined": 525,
   "covered": 375,
   "not_covered": 100
  },
  "routes": {
   "human_review": 300,
   "automatic": 475,
   "fraud_review": 225
  },
  "setup": {
   "voice_engine": "transcript",
   "ocr": "off",
   "vision_model": "none",
   "processes": 1,
   "seed": 2026,
   "machine": {
    "cpu_count": 16,
    "platform": "Linux-6.14.0-37-generic-x86_64-with-glibc2.41",
    "python": "3.13.3"
   },
   "note": "Run alone on the CPU: the YOLO training had ended."
  }
 },
 "vehide_metrics": {
  "note": "YOLOv8n fine-tuned on a 300-image VehiDE sample (CPU, 1.5 h cap). Test = 50 images from the official validation annotations, never used for training or any choice. Experimental, off by default (D60).",
  "dataset": {
   "source": "VehiDE (Kaggle, Apache-2.0 as stated on its page)",
   "split_images": {
    "train": 300,
    "val": 50,
    "test": 50
   },
   "epochs_trained": 63,
   "classes": {
    "be_den": "broken lamp",
    "mat_bo_phan": "missing part",
    "mop_lom": "dent",
    "rach": "tear",
    "thung": "hole",
    "tray_son": "scratch",
    "vo_kinh": "broken glass"
   }
  },
  "test": {
   "images_in_split": 50,
   "images_evaluated": 49,
   "map50": 0.268,
   "map50_95": 0.172,
   "precision": 0.246,
   "recall": 0.279,
   "per_class": {
    "be_den": {
     "precision": 0.23,
     "recall": 0.286,
     "ap50": 0.332,
     "ap50_95": 0.077
    },
    "mat_bo_phan": {
     "precision": 0.334,
     "recall": 0.3,
     "ap50": 0.261,
     "ap50_95": 0.185
    },
    "mop_lom": {
     "precision": 0.0,
     "recall": 0.0,
     "ap50": 0.013,
     "ap50_95": 0.003
    },
    "rach": {
     "precision": 0.0,
     "recall": 0.0,
     "ap50": 0.007,
     "ap50_95": 0.002
    },
    "thung": {
     "precision": 0.541,
     "recall": 0.268,
     "ap50": 0.297,
     "ap50_95": 0.189
    },
    "tray_son": {
     "precision": 0.26,
     "recall": 0.263,
     "ap50": 0.129,
     "ap50_95": 0.035
    },
    "vo_kinh": {
     "precision": 0.358,
     "recall": 0.833,
     "ap50": 0.841,
     "ap50_95": 0.711
    }
   }
  },
  "val_not_independent": {
   "images_in_split": 50,
   "images_evaluated": 50,
   "map50": 0.246,
   "map50_95": 0.148,
   "precision": 0.352,
   "recall": 0.253,
   "per_class": {
    "be_den": {
     "precision": 0.401,
     "recall": 0.267,
     "ap50": 0.183,
     "ap50_95": 0.075
    },
    "mat_bo_phan": {
     "precision": 0.678,
     "recall": 0.529,
     "ap50": 0.583,
     "ap50_95": 0.298
    },
    "mop_lom": {
     "precision": 0.342,
     "recall": 0.045,
     "ap50": 0.072,
     "ap50_95": 0.028
    },
    "rach": {
     "precision": 0.245,
     "recall": 0.062,
     "ap50": 0.035,
     "ap50_95": 0.02
    },
    "thung": {
     "precision": 0.231,
     "recall": 0.1,
     "ap50": 0.065,
     "ap50_95": 0.039
    },
    "tray_son": {
     "precision": 0.11,
     "recall": 0.05,
     "ap50": 0.059,
     "ap50_95": 0.032
    },
    "vo_kinh": {
     "precision": 0.456,
     "recall": 0.714,
     "ap50": 0.729,
     "ap50_95": 0.543
    }
   }
  },
  "latency_cpu": {
   "images": 50,
   "mean_ms": 47.0,
   "p95_ms": 57.5,
   "max_ms": 61.6
  }
 },
 "yolo_v2": {
  "note": "Test = official VehiDE validation annotations, not used for training or early stopping of either detector. Both measured with the same settings.",
  "split": {
   "seed": 42,
   "classes": [
    "be_den",
    "mat_bo_phan",
    "mop_lom",
    "rach",
    "thung",
    "tray_son",
    "vo_kinh"
   ],
   "images": {
    "train": 10431,
    "val": 1158,
    "test": 2322
   }
  },
  "epochs_trained": 68,
  "old_yolov8n": {
   "map50": 0.168,
   "map50_95": 0.086,
   "precision": 0.258,
   "recall": 0.212,
   "per_class": {
    "be_den": {
     "precision": 0.204,
     "recall": 0.197,
     "ap50": 0.105,
     "ap50_95": 0.033
    },
    "mat_bo_phan": {
     "precision": 0.37,
     "recall": 0.386,
     "ap50": 0.325,
     "ap50_95": 0.169
    },
    "mop_lom": {
     "precision": 0.119,
     "recall": 0.043,
     "ap50": 0.023,
     "ap50_95": 0.007
    },
    "rach": {
     "precision": 0.155,
     "recall": 0.069,
     "ap50": 0.049,
     "ap50_95": 0.02
    },
    "thung": {
     "precision": 0.4,
     "recall": 0.163,
     "ap50": 0.17,
     "ap50_95": 0.082
    },
    "tray_son": {
     "precision": 0.175,
     "recall": 0.115,
     "ap50": 0.061,
     "ap50_95": 0.024
    },
    "vo_kinh": {
     "precision": 0.383,
     "recall": 0.513,
     "ap50": 0.442,
     "ap50_95": 0.265
    }
   },
   "cpu_ms_mean": 36.2,
   "cpu_images_timed": 50
  },
  "new_yolov8s": {
   "map50": 0.471,
   "map50_95": 0.289,
   "precision": 0.568,
   "recall": 0.473,
   "per_class": {
    "be_den": {
     "precision": 0.642,
     "recall": 0.533,
     "ap50": 0.534,
     "ap50_95": 0.288
    },
    "mat_bo_phan": {
     "precision": 0.684,
     "recall": 0.645,
     "ap50": 0.66,
     "ap50_95": 0.451
    },
    "mop_lom": {
     "precision": 0.432,
     "recall": 0.266,
     "ap50": 0.254,
     "ap50_95": 0.113
    },
    "rach": {
     "precision": 0.423,
     "recall": 0.318,
     "ap50": 0.298,
     "ap50_95": 0.171
    },
    "thung": {
     "precision": 0.569,
     "recall": 0.495,
     "ap50": 0.485,
     "ap50_95": 0.285
    },
    "tray_son": {
     "precision": 0.439,
     "recall": 0.311,
     "ap50": 0.286,
     "ap50_95": 0.153
    },
    "vo_kinh": {
     "precision": 0.789,
     "recall": 0.745,
     "ap50": 0.777,
     "ap50_95": 0.56
    }
   },
   "cpu_ms_mean": 114.1,
   "cpu_images_timed": 50
  },
  "new_is_better": true
 },
 "eval_v2": {
  "n": 125,
  "model": "qwen2.5:7b-instruct",
  "majority": {
   "coverage_decision": 0.408,
   "route": 0.592
  },
  "rules": {
   "decision": 0.64,
   "route": 0.504,
   "fraud_recall": 0.0
  },
  "llm": {
   "decision": 0.464,
   "route": 0.648,
   "fraud_recall": 0.2222
  }
 },
 "figures": [
  "figures/fig_dev_confusion.png",
  "figures/fig_dev_fraud_scores.png",
  "figures/fig_dev_latency.png",
  "figures/fig_held_out_all_confusion.png",
  "figures/fig_held_out_all_fraud_scores.png",
  "figures/fig_held_out_all_latency.png",
  "figures/fig_held_out_generated_confusion.png",
  "figures/fig_held_out_generated_fraud_scores.png",
  "figures/fig_held_out_generated_latency.png",
  "figures/fig_held_out_hand_labelled_confusion.png",
  "figures/fig_held_out_hand_labelled_fraud_scores.png",
  "figures/fig_held_out_hand_labelled_latency.png"
 ],
 "known_limits": [
  "Fraud ring (D44): the history is synthetic and written by the rules author, so the ring numbers (`reports/ring_metrics.json`) are dev numbers, not independent results (a second set of 42 claims, written and labelled by the team (Reda, Marwa) and not fully independent, found 2 of 3 rings (precision 57.1 %, recall 66.7 %, reports/ring_metrics_independent.json)). The match is exact after normalisation (case, spaces, dashes in phones, plates and accounts): a typo or another spelling of an address is not matched. The rule needs every pair of the cluster to share 2 identifier types, so a chain of claims or a ring whose pairs share only one type is missed. Two claims that share only an address and a phone are shown as household context (no score); the refinement that does this was tuned on our own dev history (before: 3 false positives on the household decoy, after: 0), so its 100 % precision is optimistic. A family that also shares a car (plate) or a bank account can still look like a ring, which is why the indicator goes to a human and is never a finding. The 4 dev and 56 held-out claims carry no identifiers, so the ring check was not measured on them. Pseudonyms (salted SHA-256) keep raw values off screens, logs and files, but a guessable value such as a phone number could be brute-forced by someone holding the salt: this is not anonymisation against a stolen database. A real deployment would need a legal basis for comparing identifiers across claims.",
  "CLM-SYN-004 shares its repair estimate with CLM-SYN-001; its fraud label (`low`) disagrees with the contradictions present in its files (see D10).",
  "A UTF-16 `.txt` estimate (Notepad \"Unicode\") is read as garbage and reported as `extraction_failed` (\"amount not found\") instead of `low_quality`. UTF-8 (with or without BOM) and latin-1 are supported.",
  "In the sample-claim format (`data/sample-claim/claim.json`), the inline `policy.coverage` and `policy.deductible_eur` are ignored: the policy always comes from `policies.json`.",
  "Degraded demo case: `data/sample-claim/claim.json` has no incident type and its policy `POL-SYN-001` is not in `policies.json`, so the system sends it to `human_review` (`invalid_input` / `extraction_failed`). This is the intended behaviour for an incomplete claim, and we show it in the demo as our degraded case; the 4 synthetic cases are the main demo.",
  "Estimate amounts must be a positive number: `-500`, `0`, `1e3` or free text around the number are rejected as `extraction_failed` (no guessing). Dates are day-first (`18/11/2026`) or ISO; US dates and month names are refused.",
  "Photos (D41): the SVG is a synthetic stand-in for a photo. The damage side (left, right, front, rear) comes from the TEXT of the SVG (title, description, captions), not from the drawing, so a mislabelled SVG gives a wrong side. Damage and severity come from the geometry (red shape area over vehicle area); the thresholds 0.03 and 0.20 are set on three sample drawings and are not calibrated. Only `.svg` files are analysed; `.jpg` and `.png` are ignored. Vision on real photos (the VehiDE detector) is future work and is not built.",
  "Voice (D42): the default engine (`transcript`) reads the transcript text file and does not listen to the audio. With the real engine (`--asr whisper`, faster-whisper, int8) the mean word error rate on the 6 dev statements was 0.123 with \"base\" and is 0.009 with \"small\", the default since D46 (`reports/audio_wer.json`, `reports/whisper_compare.json`; the next sentence describes \"base\"; dev only, one synthetic voice, short English sentences), the year was misheard in 6 of 6 (2026 read as 2020), day and month were right in 6 of 6, one amount was wrong in 6 (1800 for 9800), the sides were right in 6 of 6. For that reason a conflict between the statement and the other evidences only sends a claim to human review, it never adds to the fraud score, and the year of a recognised date is not compared. Relative dates, numbers written in words and several different dates or amounts in one statement are not understood (no evidence, no guess). The Whisper model is downloaded on first use (needs internet once).",
  "Landing story (D49): it needs WebGL and a served page (`python scripts/serve_web.py`); on a machine without WebGL the canvas stays empty (the text, the cards and the numbers still show). The 12 MB car model is a concept car, not a real photo of the claim; the sides are placed from the car's wheel positions, not from a damage map. GSAP is under its own free licence, not an open-source one.",
  "Audit log (D50): it detects an edit, it does not prevent one; someone who can rewrite the whole file can rebuild a valid chain unless the head hash is published or signed.",
  "Reviewer metrics (D53): they come from the few demo reviews on the exporting machine; review time is only known for reviews saved after D53, so it may read \"not recorded\".",
  "Real photos (D60): the detector is experimental and misses about half of the damage (YOLOv8s, test mAP50 0.47 on 2,322 photos, dents found least often); it is off by default, its evidence has a confidence of at most 0.5 and no rule reads it, so real photos do not influence any decision. VehiDE photos carry personal data in an overlay (assessor e-mail, plate number), so none is shipped. The 3D car, the SVG photos and every number of the held-out baseline are unchanged.",
  "OCR (D57): off by default and measured on 6 synthetic scans (3 estimates, clean and noisy) rendered from our own text, so it says little about real scans: no skew, stamps, handwriting or tables. OCR drops spaces (repaired only for words in the zone list; an unknown part name stays glued), confuses letters and digits (a refused amount in 1 of 6), and takes about 5 s per scan. A wrong digit that still looks like a number (1 read as 7) would not be refused; the 0.85 confidence cap and the amount-gap rule are the only safeguards.",
  "CI (D51): GitHub Actions runs ruff and the whole suite on every push to `main` and every pull request to `main`; the same checks run locally with `make check`.",
  "French (D48): the French letter is a translation of 5 clauses and a template; French voice statements are transcribed (word error rate 0.293 on 2 statements, one robotic voice) the extractor of dates, amounts and sides reads French too (D58), measured on 2 statements only (Whisper \"small\": date 1 right and 1 missing, amount 2 of 2, side 1 right and 1 missing; \"base\" heard 2400 for 4200). Spoken numbers written in words (\"dix-sept\") are not read, and French audio has no claim in the datasets, only the 2 dev statements.",
  "Retrieval (D47): the dense hybrid and the policy-fact query were measured on 6 dev claims and not kept; the shipped query stays v2 with BM25, a side-check only.",
  "Sides in Darija and Arabic (D63): a fixed word list, checked on hand-written sentences only, not on real statements. Other spellings are not read, among them ليسر, اليسر and ليمن, and an Arabic word with a joined preposition (فاليسار). A negation counts only just before the side: \"la droite n'est pas touchée\" still gives right, \"pas vraiment à gauche\" still gives left. \"ni\", \"sans\", \"no\" and \"isn't\" are not negation words here, so \"pas à droite ni à gauche\" gives left. A negation covers every side word that follows it directly: \"pas avant gauche\" gives no side, but without a comma or \"mais\" the corrected side is lost too (\"machi lisr limn\" gives no side, \"machi lisr, limn\" gives right). \"Pas le droit\" is always read as a permission, so it gives no side even when the right side is meant. \"Avant\" as a time word still counts as the front: \"pas avant\" in one place and \"à l'avant\" in another give no side."
 ],
 "audit": {
  "entries": 6,
  "head": "c29c31469e841db935cd114766077761ec510dec25d9dd963a622cf0dab87e47",
  "verified": true,
  "why": "",
  "command": "python -m vericlaim.audit_log verify local/audit-log.jsonl"
 },
 "review_metrics": {
  "reviews": 1,
  "claims_reviewed": 1,
  "approved": 1,
  "overridden": 0,
  "override_rate": 0.0,
  "timed_reviews": 0,
  "median_review_seconds": null,
  "mean_review_seconds": null,
  "by_route": {
   "automatic": {
    "reviews": 1,
    "overrides": 0
   }
  }
 }
};
