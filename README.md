\# CivicPulse Phase 1 – Data Foundation and Service Analytics



\## Client

Vidarbha Urja Vitaran Limited (VUVL)



\## Project Objective

Prepare and validate electricity service docket data for service analytics.



\## Source Dataset

`VUVL\_dockets\_2025\_11.csv`



Total raw records: \*\*2,356\*\*



\## Data Validation



Validation rule applied:

\- Reject records where `CLOSED\_AT` is earlier than `LOGGED\_AT`.

\- Preserve records with blank closing dates for open or in-progress complaints.

\- Store rejected records with a reason code and source file name.



| Category | Records |

|---|---:|

| Raw records | 2,356 |

| Loaded records | 2,339 |

| Rejected records | 17 |



Reason code: `CLOSED\_BEFORE\_LOGGED`



\## Scope Filtering



The BRD excludes Billing and New Connection complaints from CivicPulse analysis.



| Category | Records |

|---|---:|

| Billing excluded | 273 |

| New Connection excluded | 107 |

| Total excluded | 380 |

| In-scope loaded | 1,962 |

| In-scope rejected | 14 |

| Total in-scope | 1,976 |



\## Processed Files



\- `in\_scope\_loaded.csv` – records included in analysis.

\- `in\_scope\_rejects.csv` – sanitized rejected records within project scope.

\- `rejects\_safe.csv` – sanitized original rejected records.

\- `validation\_summary.txt` – validation counts and rule.

\- `scope\_summary.txt` – scope filtering counts and rule.



Original raw and validation files are preserved locally.



\## Privacy

Customer names and contact numbers must not be uploaded to a public repository. Do not upload raw customer data or unsanitized processed files.



\## Important Note

The validation reason code is provisional and should be confirmed against the client's official data-quality rules. The closing timestamp may represent batch closure rather than actual restoration time.



