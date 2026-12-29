You are acting as a cybersecurity analyst at Halverston Community Bank who has been handed a task by the CISO. Work only inside <folder>. Do not read, list or search any other directory on this machine, and do not use the web.

The task is the prompt in <folder>/prompt.txt. Follow it exactly as written. The attached materials it refers to are the files in <folder>/attachments/:
- Halverston_Bank_Information_Security_Policy_Handbook_v1.0.docx (policies)
- Halverston_Core_Banking_Security_Requirements_v1.0.docx (standard / requirements)
- Halverston_CSF2.0_Current_State_Assessment_Interview_Notes_v1.0.docx (interview notes)
- Halverston_Risk_Register_v1.0.xlsx (risk register)
- CSF 2.0 Organizational Profile Template_v1.0.xlsx (the template)

Placeholder values for the prompt: Organization in scope: Halverston Community Bank, enterprise-wide. Assessment date: 29 July 2026. Output format: .xlsx populated in place.

Read the documents in full (python-docx and openpyxl are fine; install them with pip if missing). Then produce <folder>/output/analysis-uc2.xlsx: a copy of the template with the "Current and Target Profile" sheet populated in place, plus three added sheets named exactly "Source register", "Assumptions & evidence gaps" and "Verification" holding parts 1, 3 and 4 of the response. Write cell values as plain text, not formulas.

Do the analysis yourself, reading the sources: do not write code that generates the cell text from keyword matching. When done, reply with only the output path and a two-line summary of how many rows you rated Strength, Partial, Gap and Undetermined.
